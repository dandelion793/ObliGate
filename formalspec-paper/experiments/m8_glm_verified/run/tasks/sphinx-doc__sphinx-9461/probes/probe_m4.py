import sys
import inspect


def probe_01_can_document_classmethod_property():
    """O01: ClassPropertyDocumenter.can_document_member returns True for classmethod wrapping property when parent is ClassDocumenter."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter, ClassDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls):
            """A class property."""
            return 1

    member = TestClass.__dict__['cp']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ClassDocumenter(directive, 'TestClass')
    return ClassPropertyDocumenter.can_document_member(member, 'cp', False, parent)


def probe_02_objtype_and_directivetype():
    """O02: ClassPropertyDocumenter has objtype='property' and directivetype='property'."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    return {
        'objtype': getattr(ClassPropertyDocumenter, 'objtype', None),
        'directivetype': getattr(ClassPropertyDocumenter, 'directivetype', None),
    }


def probe_03_priority_above_attribute():
    """O03: ClassPropertyDocumenter.priority is higher than AttributeDocumenter.priority."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter, AttributeDocumenter
    cp_priority = getattr(ClassPropertyDocumenter, 'priority', None)
    attr_priority = getattr(AttributeDocumenter, 'priority', None)
    return {
        'classproperty_priority': cp_priority,
        'attribute_priority': attr_priority,
        'classproperty_higher': cp_priority > attr_priority if cp_priority is not None and attr_priority is not None else None,
    }


def probe_04_classmethod_option_in_output():
    """O04: ClassPropertyDocumenter.add_directive_header adds :classmethod: option."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls):
            """A class property."""
            return 1

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = TestClass.__dict__['cp']
    documenter.parent = TestClass
    documenter.objpath = ['TestClass', 'cp']
    documenter.options = Mock()
    documenter.options.noindex = False
    documenter.format_name = lambda: 'TestClass.cp'
    documenter.get_sourcename = lambda: 'test.rst'
    documenter.indent = ''

    documenter.add_directive_header('test.rst')
    lines = [result[i] for i in range(len(result))]
    return ':classmethod:' in '\n'.join(lines)


def probe_05_abstractmethod_option_in_output():
    """O05: ClassPropertyDocumenter.add_directive_header adds :abstractmethod: for abstract class property."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList
    import abc

    class TestClass(abc.ABC):
        @classmethod
        @property
        @abc.abstractmethod
        def cp(cls):
            """An abstract class property."""
            return 1

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = TestClass.__dict__['cp']
    documenter.parent = TestClass
    documenter.objpath = ['TestClass', 'cp']
    documenter.options = Mock()
    documenter.options.noindex = False
    documenter.format_name = lambda: 'TestClass.cp'
    documenter.get_sourcename = lambda: 'test.rst'
    documenter.indent = ''

    documenter.add_directive_header('test.rst')
    lines = [result[i] for i in range(len(result))]
    return ':abstractmethod:' in '\n'.join(lines)


def probe_06_docstring_extraction():
    """O06: ClassPropertyDocumenter extracts docstring from classmethod-wrapped property."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls):
            """My class property docstring."""
            return 1

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = TestClass.__dict__['cp']
    documenter.parent = TestClass
    documenter.objpath = ['TestClass', 'cp']
    documenter.options = Mock()
    documenter.options.noindex = False
    documenter.format_name = lambda: 'TestClass.cp'
    documenter.get_sourcename = lambda: 'test.rst'
    documenter.indent = ''

    documenter.add_directive_header('test.rst')
    lines = [result[i] for i in range(len(result))]
    return 'My class property docstring.' in '\n'.join(lines)


def probe_07_return_type_annotation():
    """O07: ClassPropertyDocumenter displays return type annotation via :type: option."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls) -> int:
            """A class property with return type."""
            return 1

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = TestClass.__dict__['cp']
    documenter.parent = TestClass
    documenter.objpath = ['TestClass', 'cp']
    documenter.options = Mock()
    documenter.options.noindex = False
    documenter.format_name = lambda: 'TestClass.cp'
    documenter.get_sourcename = lambda: 'test.rst'
    documenter.indent = ''

    documenter.add_directive_header('test.rst')
    lines = [result[i] for i in range(len(result))]
    joined = '\n'.join(lines)
    return ':type:' in joined


def probe_08_document_members_noop():
    """O08: ClassPropertyDocumenter.document_members is a no-op (pass)."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = None
    documenter.options = Mock()

    before_len = len(result)
    documenter.document_members(all_members=True)
    after_len = len(result)
    return after_len == before_len


def probe_09_registered_in_documenters():
    """O09: ClassPropertyDocumenter is registered in the autodoc documenters registry."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from sphinx.application import Sphinx
    from sphinx.registry import SphinxComponentRegistry

    registry = SphinxComponentRegistry()
    from sphinx.ext import autodoc
    autodoc.setup(Sphinx.__new__(Sphinx))
    doc_registry = getattr(Sphinx, '_registry', None)
    key = 'classproperty'
    has_key = key in registry.documenters if hasattr(registry, 'documenters') else False
    cls_name = ClassPropertyDocumenter.__name__
    objtype = getattr(ClassPropertyDocumenter, 'objtype', None)
    return {'class_name': cls_name, 'objtype': objtype}


def probe_10_property_documenter_regular_property():
    """O10: PropertyDocumenter.can_document_member returns True for regular @property (without @classmethod)."""
    from sphinx.ext.autodoc import PropertyDocumenter, ClassDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @property
        def regular_prop(self):
            """A regular property."""
            return 1

    member = TestClass.__dict__['regular_prop']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ClassDocumenter(directive, 'TestClass')
    return PropertyDocumenter.can_document_member(member, 'regular_prop', False, parent)


def probe_11_method_documenter_regular_classmethod():
    """O11: MethodDocumenter.can_document_member returns True for regular @classmethod (without @property)."""
    from sphinx.ext.autodoc import MethodDocumenter, ClassDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        def regular_cm(cls):
            """A regular classmethod."""
            return 1

    member = TestClass.__dict__['regular_cm']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ClassDocumenter(directive, 'TestClass')
    return MethodDocumenter.can_document_member(member, 'regular_cm', False, parent)


def probe_12_attribute_documenter_regular_attribute():
    """O12: AttributeDocumenter.can_document_member returns True for regular class attributes."""
    from sphinx.ext.autodoc import AttributeDocumenter, ClassDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        regular_attr = 42

    member = TestClass.__dict__['regular_attr']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ClassDocumenter(directive, 'TestClass')
    return AttributeDocumenter.can_document_member(member, 'regular_attr', True, parent)


def probe_13_events_emitted():
    """O13: autodoc-process-docstring and autodoc-process-signature events are emitted for class properties."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls):
            """A class property."""
            return 1

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.env.app = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    emitted_events = []

    def record_event(event_name, *args, **kwargs):
        emitted_events.append(event_name)

    app = directive.env.app
    app.emit = record_event

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = TestClass.__dict__['cp']
    documenter.parent = TestClass
    documenter.objpath = ['TestClass', 'cp']
    documenter.options = Mock()
    documenter.options.noindex = False
    documenter.format_name = lambda: 'TestClass.cp'
    documenter.get_sourcename = lambda: 'test.rst'
    documenter.indent = ''

    try:
        documenter.add_content('test.rst')
    except Exception:
        pass

    return {
        'autodoc-process-docstring': 'autodoc-process-docstring' in emitted_events,
        'autodoc-process-signature': 'autodoc-process-signature' in emitted_events,
    }


def probe_14_preserve_property_documenter_unaffected():
    """PRESERVE: PropertyDocumenter.objtype and directivetype remain unchanged for regular properties."""
    from sphinx.ext.autodoc import PropertyDocumenter
    return {
        'objtype': getattr(PropertyDocumenter, 'objtype', None),
        'directivetype': getattr(PropertyDocumenter, 'directivetype', None),
    }


def probe_15_preserve_method_documenter_unaffected():
    """PRESERVE: MethodDocumenter.objtype and directivetype remain unchanged for regular classmethods."""
    from sphinx.ext.autodoc import MethodDocumenter
    return {
        'objtype': getattr(MethodDocumenter, 'objtype', None),
        'directivetype': getattr(MethodDocumenter, 'directivetype', None),
    }


def probe_16_preserve_attribute_documenter_unaffected():
    """PRESERVE: AttributeDocumenter.objtype and directivetype remain unchanged for regular attributes."""
    from sphinx.ext.autodoc import AttributeDocumenter
    return {
        'objtype': getattr(AttributeDocumenter, 'objtype', None),
        'directivetype': getattr(AttributeDocumenter, 'directivetype', None),
    }


def probe_17_preserve_classproperty_not_claim_regular_property():
    """PRESERVE: ClassPropertyDocumenter.can_document_member returns False for regular @property (not classmethod-wrapped)."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter, ClassDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @property
        def regular_prop(self):
            """A regular property."""
            return 1

    member = TestClass.__dict__['regular_prop']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ClassDocumenter(directive, 'TestClass')
    return ClassPropertyDocumenter.can_document_member(member, 'regular_prop', False, parent)


def probe_18_preserve_classproperty_not_claim_regular_classmethod():
    """PRESERVE: ClassPropertyDocumenter.can_document_member returns False for regular @classmethod (not property-wrapped)."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter, ClassDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        def regular_cm(cls):
            """A regular classmethod."""
            return 1

    member = TestClass.__dict__['regular_cm']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ClassDocumenter(directive, 'TestClass')
    return ClassPropertyDocumenter.can_document_member(member, 'regular_cm', False, parent)


def probe_19_classproperty_not_claim_non_classdocumenter_parent():
    """O01 edge: ClassPropertyDocumenter.can_document_member returns False when parent is not a ClassDocumenter."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter, ModuleDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls):
            """A class property."""
            return 1

    member = TestClass.__dict__['cp']
    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    directive.result = StringList()
    parent = ModuleDocumenter(directive, 'test_module')
    return ClassPropertyDocumenter.can_document_member(member, 'cp', False, parent)


def probe_20_classproperty_with_no_return_annotation():
    """O07 edge: ClassPropertyDocumenter does not add :type: when no return annotation exists."""
    from sphinx.ext.autodoc import ClassPropertyDocumenter
    from unittest.mock import Mock
    from docutils.statemachine import StringList

    class TestClass:
        @classmethod
        @property
        def cp(cls):
            """A class property without return type."""
            return 1

    directive = Mock()
    directive.env = Mock()
    directive.env.config = Mock()
    directive.genopt = {}
    result = StringList()
    directive.result = result

    documenter = ClassPropertyDocumenter(directive, 'TestClass.cp')
    documenter.object = TestClass.__dict__['cp']
    documenter.parent = TestClass
    documenter.objpath = ['TestClass', 'cp']
    documenter.options = Mock()
    documenter.options.noindex = False
    documenter.format_name = lambda: 'TestClass.cp'
    documenter.get_sourcename = lambda: 'test.rst'
    documenter.indent = ''

    documenter.add_directive_header('test.rst')
    lines = [result[i] for i in range(len(result))]
    joined = '\n'.join(lines)
    return ':type:' not in joined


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
