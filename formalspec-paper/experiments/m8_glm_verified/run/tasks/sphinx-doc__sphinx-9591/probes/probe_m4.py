"""
Behaviour probes for the PropertyDocumenter cross-reference fix.
Each probe observes; it never asserts.
"""

import tempfile
import os
import sys
import shutil
import re


def _build_docs(module_code, rst_content, conf_extras=''):
    """Build a minimal Sphinx project and return the generated HTML content."""
    tmpdir = tempfile.mkdtemp(prefix='sphinx_probe_')
    src_dir = os.path.join(tmpdir, 'src')
    docs_dir = os.path.join(tmpdir, 'docs')
    build_dir = os.path.join(tmpdir, 'build')
    old_sys_path = sys.path[:]

    try:
        os.makedirs(src_dir)
        with open(os.path.join(src_dir, 'probe_mod.py'), 'w') as f:
            f.write(module_code)

        os.makedirs(docs_dir)
        conf = (
            "import sys\n"
            f"sys.path.insert(0, {repr(src_dir)})\n"
            "project = 'Probe'\n"
            "extensions = ['sphinx.ext.autodoc']\n"
            + conf_extras
        )
        with open(os.path.join(docs_dir, 'conf.py'), 'w') as f:
            f.write(conf)
        with open(os.path.join(docs_dir, 'index.rst'), 'w') as f:
            f.write(rst_content)

        from sphinx.application import Sphinx
        app = Sphinx(
            srcdir=docs_dir, confdir=docs_dir,
            outdir=build_dir,
            doctreedir=os.path.join(build_dir, '.doctrees'),
            buildername='html', warningiserror=False,
        )
        app.build()

        html_path = os.path.join(build_dir, 'index.html')
        if os.path.exists(html_path):
            with open(html_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ''
    finally:
        sys.path[:] = old_sys_path
        shutil.rmtree(tmpdir, ignore_errors=True)


def _has_xref_link(html, type_name):
    """Check whether *type_name* appears inside a Sphinx cross-reference <a> tag."""
    pattern = (
        r'<a\s[^>]*class="reference\s+internal"[^>]*>'
        r'[^<]*<code\s[^>]*xref\s+py\s+py-class[^>]*>'
        r'[^<]*<span[^>]*>\s*' + re.escape(type_name) + r'\s*</span>'
    )
    return bool(re.search(pattern, html))


def _has_plain_type(html, type_name):
    """Check whether *type_name* appears as plain (non-xref) code in a property sig."""
    # Look for <code class="docutils literal"> without xref class nearby
    pattern = (
        r'<code\s+class="docutils\s+literal\s+notranslate">'
        r'\s*<span\s+class="pre">\s*' + re.escape(type_name) + r'\s*</span>'
    )
    return bool(re.search(pattern, html))


def _extract_type_line(html, prop_name):
    """Extract the raw text around the type annotation for a property named *prop_name*."""
    # Find the dt for the property and grab surrounding text
    dt_pattern = (
        r'<dt[^>]*id="[^"]*\.' + re.escape(prop_name) + r'"[^>]*>'
        r'(.*?)</dt>'
    )
    m = re.search(dt_pattern, html, re.DOTALL)
    if m:
        return m.group(1)
    return ''


# ---------------------------------------------------------------------------
# O01: PropertyDocumenter should produce cross-referenceable :type: for
#       user-defined class return annotations
# ---------------------------------------------------------------------------

def probe_01_property_user_class_xref():
    """O01: Property returning a user-defined class should have a cross-reference link for the type."""
    module = '''
class Point:
    """A point."""
    x: int
    y: int

class Square:
    """A square."""
    @property
    def end(self) -> Point:
        """End position."""
        return Point()
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Point
   :members:

.. autoclass:: probe_mod.Square
   :members:
'''
    html = _build_docs(module, rst)
    return _has_xref_link(html, 'Point')


def probe_02_property_user_class_xref_in_sig():
    """O01: Property signature area should contain xref link for user-defined return type."""
    module = '''
class Color:
    """A color."""

class Widget:
    """A widget."""
    @property
    def color(self) -> Color:
        """Widget color."""
        return Color()
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Color
   :members:

.. autoclass:: probe_mod.Widget
   :members:
'''
    html = _build_docs(module, rst)
    sig_text = _extract_type_line(html, 'color')
    has_xref = 'xref py py-class' in sig_text
    return has_xref


# ---------------------------------------------------------------------------
# O02: Type string should be formatted so Python domain can resolve it
#       (e.g., using :class: role), consistent with AttributeDocumenter
# ---------------------------------------------------------------------------

def probe_03_property_type_uses_class_role():
    """O02: Property :type: value for user-defined class should use :class: role (xref py py-class in HTML)."""
    module = '''
class Vertex:
    """A vertex."""

class Graph:
    """A graph."""
    @property
    def root(self) -> Vertex:
        """Root vertex."""
        return Vertex()
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Vertex
   :members:

.. autoclass:: probe_mod.Graph
   :members:
'''
    html = _build_docs(module, rst)
    # The xref class marker indicates :class: role was used
    return 'xref py py-class' in html and 'Vertex' in html


def probe_04_property_attribute_type_consistency():
    """O02: Property and attribute with same user-defined type should both produce xref links."""
    module = '''
class Coord:
    """A coordinate."""

class Shape:
    """A shape."""
    origin: Coord

    @property
    def center(self) -> Coord:
        """Center coordinate."""
        return Coord()
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Coord
   :members:

.. autoclass:: probe_mod.Shape
   :members:
'''
    html = _build_docs(module, rst)
    # Count how many xref links to Coord exist (should be at least 2: attribute + property)
    xref_count = len(re.findall(r'xref py py-class[^>]*>[^<]*<span[^>]*>\s*Coord\s*</span>', html))
    return xref_count


# ---------------------------------------------------------------------------
# O03: Existing behaviour for built-in types, None, Parameter.empty preserved
# ---------------------------------------------------------------------------

def probe_05_property_int_type_plain():
    """O03: Property returning int should emit :type: with plain representation (no xref class link)."""
    module = '''
class Counter:
    """A counter."""
    @property
    def value(self) -> int:
        """Current count."""
        return 0
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Counter
   :members:
'''
    html = _build_docs(module, rst)
    # int is a built-in; it may or may not be xref'd, but the type line must exist
    has_type = 'int' in html
    return has_type


def probe_06_property_str_type():
    """O03: Property returning str should emit :type: with plain string representation."""
    module = '''
class Label:
    """A label."""
    @property
    def text(self) -> str:
        """Label text."""
        return ""
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Label
   :members:
'''
    html = _build_docs(module, rst)
    return 'str' in html


def probe_07_property_none_return():
    """O03: Property returning None should still emit :type: line with None."""
    module = '''
class NullHolder:
    """Holds nothing."""
    @property
    def nothing(self) -> None:
        """Returns nothing."""
        return None
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.NullHolder
   :members:
'''
    html = _build_docs(module, rst)
    return 'None' in html


def probe_08_property_no_annotation():
    """O03: Property with no return annotation should omit :type: line (Parameter.empty)."""
    module = '''
class Mystery:
    """Mystery class."""
    @property
    def unknown(self):
        """Unknown type."""
        return 42
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Mystery
   :members:
'''
    html = _build_docs(module, rst)
    # The property should still be documented, but without a type annotation
    has_property = 'unknown' in html
    # Check that there's no arrow + type in the signature
    sig_text = _extract_type_line(html, 'unknown')
    has_arrow_type = '&#x2192;' in sig_text or '&rarr;' in sig_text or '→' in sig_text
    return {'has_property': has_property, 'has_arrow_type': has_arrow_type}


# ---------------------------------------------------------------------------
# O04: AttributeDocumenter behaviour must remain unchanged
# ---------------------------------------------------------------------------

def probe_09_attribute_user_class_xref():
    """PRESERVE: AttributeDocumenter should still cross-reference user-defined class types."""
    module = '''
class Position:
    """A position."""

class Marker:
    """A marker."""
    pos: Position
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Position
   :members:

.. autoclass:: probe_mod.Marker
   :members:
'''
    html = _build_docs(module, rst)
    return _has_xref_link(html, 'Position')


def probe_10_attribute_builtin_type():
    """PRESERVE: AttributeDocumenter should still handle built-in types for attributes."""
    module = '''
class Config:
    """Configuration."""
    timeout: int
    name: str
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Config
   :members:
'''
    html = _build_docs(module, rst)
    return {'has_int': 'int' in html, 'has_str': 'str' in html}


def probe_11_attribute_complex_type():
    """PRESERVE: AttributeDocumenter should still handle complex type annotations."""
    module = '''
from typing import Optional

class Node:
    """A node."""
    parent: Optional['Node']
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Node
   :members:
'''
    html = _build_docs(module, rst)
    return 'Optional' in html


# ---------------------------------------------------------------------------
# O05: autodoc_typehints='none' should omit :type: line for PropertyDocumenter
# ---------------------------------------------------------------------------

def probe_12_typehints_none_omits_type():
    """O05: When autodoc_typehints is 'none', PropertyDocumenter should omit :type: line."""
    module = '''
class Target:
    """A target."""

class Shooter:
    """A shooter."""
    @property
    def aim(self) -> Target:
        """Aim target."""
        return Target()
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Target
   :members:

.. autoclass:: probe_mod.Shooter
   :members:
'''
    html = _build_docs(module, rst, conf_extras="autodoc_typehints = 'none'\n")
    sig_text = _extract_type_line(html, 'aim')
    has_arrow_type = '&#x2192;' in sig_text or '&rarr;' in sig_text or '→' in sig_text
    return has_arrow_type


# ---------------------------------------------------------------------------
# Additional edge-case probes
# ---------------------------------------------------------------------------

def probe_13_property_optional_user_class():
    """O01/O02: Property with Optional[UserClass] return type should cross-reference the class."""
    module = '''
from typing import Optional

class Item:
    """An item."""

class Container:
    """A container."""
    @property
    def first(self) -> Optional[Item]:
        """First item or None."""
        return None
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Item
   :members:

.. autoclass:: probe_mod.Container
   :members:
'''
    html = _build_docs(module, rst)
    return _has_xref_link(html, 'Item')


def probe_14_property_list_user_class():
    """O01/O02: Property with List[UserClass] return type should cross-reference the class."""
    module = '''
from typing import List

class Entry:
    """An entry."""

class Registry:
    """A registry."""
    @property
    def entries(self) -> List[Entry]:
        """All entries."""
        return []
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Entry
   :members:

.. autoclass:: probe_mod.Registry
   :members:
'''
    html = _build_docs(module, rst)
    return _has_xref_link(html, 'Entry')


def probe_15_property_float_type():
    """PRESERVE: Property returning float should emit :type: with plain representation."""
    module = '''
class Measurement:
    """A measurement."""
    @property
    def value(self) -> float:
        """Measured value."""
        return 0.0
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Measurement
   :members:
'''
    html = _build_docs(module, rst)
    return 'float' in html


def probe_16_property_bool_type():
    """PRESERVE: Property returning bool should emit :type: with plain representation."""
    module = '''
class Toggle:
    """A toggle."""
    @property
    def is_on(self) -> bool:
        """Whether toggle is on."""
        return True
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Toggle
   :members:
'''
    html = _build_docs(module, rst)
    return 'bool' in html


def probe_17_property_user_class_no_doc_target():
    """O01: Property type xref should still be attempted even when target class is not documented."""
    module = '''
class UndocumentedClass:
    """Not documented separately."""
    pass

class Holder:
    """A holder."""
    @property
    def item(self) -> UndocumentedClass:
        """Held item."""
        return UndocumentedClass()
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Holder
   :members:
'''
    html = _build_docs(module, rst)
    # Even without the target being documented, the :class: role should be used
    # (Sphinx may emit a warning but the role should still be in the output)
    has_xref = 'xref py py-class' in html and 'UndocumentedClass' in html
    return has_xref


def probe_18_typehints_none_preserves_attribute():
    """PRESERVE: autodoc_typehints='none' should also omit type for attributes."""
    module = '''
class Data:
    """Data class."""
    value: int
'''
    rst = '''
Test
====

.. autoclass:: probe_mod.Data
   :members:
'''
    html = _build_docs(module, rst, conf_extras="autodoc_typehints = 'none'\n")
    # With typehints=none, the type annotation should not appear in the signature
    # The attribute should still be listed
    has_attr = 'value' in html
    return has_attr


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
