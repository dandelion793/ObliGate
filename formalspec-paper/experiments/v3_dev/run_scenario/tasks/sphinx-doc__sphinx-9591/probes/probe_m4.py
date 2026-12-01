import tempfile
import os
import shutil
import subprocess
import sys
from pathlib import Path

def probe_01_property_type_annotation_crossref():
    """O01: Property return type annotation should be cross-referenced when autodoc_typehints is not 'none'
    
    Replicates the scenario where a property's -> Point annotation should create a cross-reference
    to the Point class in the generated documentation.
    """
    # Create minimal Sphinx project structure
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create source code file with the exact example from the bug report
        src_code = '''from typing import Optional


class Point:
    """
    A class representing a point.

    Attributes:
        x: Position X.
        y: Position Y.
    """
    x: int
    y: int


class Square:
    """A class representing a square figure."""
    #: Square's start position (top-left corner).
    start: Point
    #: Square width.
    width: int
    #: Square height.
    height: int

    @property
    def end(self) -> Point:
        """Square's end position (bottom-right corner)."""
        return Point(self.start.x + self.width, self.start.y + self.height)


class Rectangle:
    """
    A class representing a square figure.

    Attributes:
        start: Rectangle's start position (top-left corner).
        width: Rectangle width.
        height: Rectangle width.
    """
    start: Point
    width: int
    height: int

    @property
    def end(self) -> Point:
        """Rectangle's end position (bottom-right corner)."""
        return Point(self.start.x + self.width, self.start.y + self.height)
'''
        
        # Write the module
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        # Create docs directory structure
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        # Create conf.py
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
''')
        
        # Create index.rst
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''Welcome to test docs
====================

.. automodule:: test_module
   :members:
   :undoc-members:
   :show-inheritance:
''')
        
        # Build HTML
        try:
            # Run sphinx-build
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            # Read the generated HTML
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # Look for cross-reference patterns - should contain links to Point class
            # In proper cross-referencing, we expect href references to Point or class references
            # The key is that the property signature should contain a linkable reference to Point
            has_point_ref = 'Point' in html_content and ('href=' in html_content or 'class="reference"' in html_content)
            
            # More specifically, look for property signature containing Point with link markup
            # Sphinx typically generates something like: <code class="sig-prename descclassname">test_module.</code><code class="sig-name descname">end</code><code class="sig-paren">(</code><code class="sig-paren">)</code><code class="sig-return"> &#8594; <a class="reference internal" href="#test_module.Point" title="test_module.Point">Point</a></code>
            has_property_point_link = 'end' in html_content and '->' in html_content and 'Point' in html_content and 'href=' in html_content
            
            return {
                'has_point_in_html': 'Point' in html_content,
                'has_property_signature': 'end(' in html_content or 'end)' in html_content,
                'has_crossref_markup': has_property_point_link,
                'html_snippet': html_content[:500] if html_content else ''
            }
            
        except subprocess.TimeoutExpired:
            return "BUILD_TIMEOUT"
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_02_autodoc_typehints_none_preserves_behavior():
    """O03: Existing behavior must be preserved when autodoc_typehints is 'none'
    
    Tests that when autodoc_typehints is set to 'none', no type annotations appear in the output,
    preserving the current behavior.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Same source code as before
        src_code = '''from typing import Optional


class Point:
    """A simple point class."""
    x: int
    y: int


class Square:
    """A square class."""
    @property
    def end(self) -> Point:
        """Return end point."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        # conf.py with autodoc_typehints = 'none'
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'none'
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # When autodoc_typehints='none', there should be no type annotations in the output
            # Specifically, no '-> Point' should appear in the property signature
            has_no_return_annotation = '-> Point' not in html_content and '->' not in html_content
            
            return {
                'no_return_annotation': has_no_return_annotation,
                'html_contains_end_property': 'end' in html_content,
                'html_snippet': html_content[:300] if html_content else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_03_property_without_annotation_still_works():
    """PRESERVE: Properties without type annotations should continue to work unchanged
    
    Tests that properties without return type annotations are documented correctly,
    which is existing behavior that must be preserved.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        src_code = '''class Point:
    """A simple point class."""
    x: int
    y: int


class Square:
    """A square class."""
    @property
    def end(self):
        """Return end point."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # Should have the property documented without any type annotation issues
            has_end_property = 'end' in html_content
            # Should not have any error about missing annotations
            has_no_annotation_error = 'annotation' not in html_content.lower() or 'error' not in html_content.lower()
            
            return {
                'has_end_property': has_end_property,
                'no_annotation_errors': has_no_annotation_error,
                'html_snippet': html_content[:300] if html_content else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_04_method_documenter_consistency():
    """O02: PropertyDocumenter should use same type annotation processing logic as MethodDocumenter
    
    Tests that both method and property with identical type annotations produce similar
    cross-reference behavior in the output.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        src_code = '''class Point:
    """A simple point class."""
    x: int
    y: int


class Square:
    """A square class."""
    @property
    def end(self) -> Point:
        """Return end point."""
        return Point()
    
    def get_end(self) -> Point:
        """Return end point."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # Both method and property should have Point references
            has_property_point = 'end' in html_content and 'Point' in html_content
            has_method_point = 'get_end' in html_content and 'Point' in html_content
            
            return {
                'property_has_point': has_property_point,
                'method_has_point': has_method_point,
                'both_have_point': has_property_point and has_method_point,
                'html_snippet': html_content[:400] if html_content else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_05_invalid_annotation_handling():
    """O05: Error handling should remain the same for invalid type annotations
    
    Tests that invalid type annotations (like syntax errors) are handled gracefully
    without breaking the build, maintaining current error handling behavior.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Invalid type annotation that would cause parsing issues
        src_code = '''class Point:
    """A simple point class."""
    x: int
    y: int


class Square:
    """A square class."""
    @property
    def end(self) -> Point[invalid]:
        """Return end point."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            # With invalid annotation, we expect either success (graceful fallback) or specific error
            # Current behavior should handle this without crashing
            if result.returncode == 0:
                html_path = docs_dir / "_build" / "html" / "index.html"
                if html_path.exists():
                    html_content = html_path.read_text()
                    return {
                        'build_success': True,
                        'html_contains_end': 'end' in html_content,
                        'html_snippet': html_content[:300] if html_content else ''
                    }
            
            # If build failed, check if it's an expected annotation-related error
            error_msg = result.stderr.lower()
            is_annotation_error = 'annotation' in error_msg or 'syntax' in error_msg or 'parse' in error_msg
            
            return {
                'build_failed': result.returncode != 0,
                'annotation_error': is_annotation_error,
                'stderr_snippet': result.stderr[:200] if result.stderr else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_06_unqualified_type_names_support():
    """O04: Cross-references should link using same mechanism as other cross-referenced types
    
    Tests that unqualified type names (like just 'Point' instead of 'test_module.Point') 
    are properly cross-referenced when python_use_unqualified_type_names is enabled.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        src_code = '''class Point:
    """A simple point class."""
    x: int
    y: int


class Square:
    """A square class."""
    @property
    def end(self) -> Point:
        """Return end point."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
python_use_unqualified_type_names = True
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # With unqualified names, we should see short name 'Point' in the output
            # but still have proper cross-reference markup
            has_short_point = 'Point' in html_content and 'test_module.Point' not in html_content
            has_crossref_markup = '<a' in html_content and 'Point' in html_content
            
            return {
                'has_short_point_name': has_short_point,
                'has_crossref_links': has_crossref_markup,
                'html_snippet': html_content[:400] if html_content else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_07_multiple_properties_with_same_type():
    """O01: Multiple properties with the same type annotation should all be cross-referenced
    
    Tests the scenario from the bug report with both Square.end and Rectangle.end properties
    both having -> Point annotations.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        src_code = '''from typing import Optional


class Point:
    """A class representing a point."""
    x: int
    y: int


class Square:
    """A class representing a square figure."""
    @property
    def end(self) -> Point:
        """Square's end position."""
        return Point()


class Rectangle:
    """A class representing a rectangle."""
    @property
    def end(self) -> Point:
        """Rectangle's end position."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # Should have both Square.end and Rectangle.end properties with Point references
            has_square_end = 'Square' in html_content and 'end' in html_content and 'Square.end' in html_content
            has_rectangle_end = 'Rectangle' in html_content and 'end' in html_content and 'Rectangle.end' in html_content
            has_both_points = html_content.count('Point') >= 2
            
            return {
                'has_square_end': has_square_end,
                'has_rectangle_end': has_rectangle_end,
                'has_both_point_refs': has_both_points,
                'point_count': html_content.count('Point'),
                'html_snippet': html_content[:500] if html_content else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


def probe_08_attribute_annotations_vs_property_annotations():
    """PRESERVE: Attribute type annotations should continue working while property ones are fixed
    
    Tests that class attribute annotations (like start: Point) continue to work
    alongside the new property annotation support.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        src_code = '''class Point:
    """A simple point class."""
    x: int
    y: int


class Square:
    """A square class."""
    #: Start position
    start: Point
    
    @property
    def end(self) -> Point:
        """End position."""
        return Point()
'''
        
        module_path = tmpdir / "test_module.py"
        module_path.write_text(src_code)
        
        docs_dir = tmpdir / "docs"
        docs_dir.mkdir()
        
        conf_py = docs_dir / "conf.py"
        conf_py.write_text('''import os
import sys
sys.path.insert(0, os.path.abspath('..'))

extensions = ['sphinx.ext.autodoc']
autodoc_typehints = 'signature'
''')
        
        index_rst = docs_dir / "index.rst"
        index_rst.write_text('''.. automodule:: test_module
   :members:
   :undoc-members:
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", str(docs_dir), str(docs_dir / "_build" / "html")],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"BUILD_FAILED: {result.stderr}"
            
            html_path = docs_dir / "_build" / "html" / "index.html"
            if not html_path.exists():
                return "HTML_NOT_GENERATED"
                
            html_content = html_path.read_text()
            
            # Should have both attribute annotation (start: Point) and property annotation (-> Point)
            has_attribute_point = 'start:' in html_content and 'Point' in html_content
            has_property_point = 'end' in html_content and '->' in html_content and 'Point' in html_content
            
            return {
                'has_attribute_annotation': has_attribute_point,
                'has_property_annotation': has_property_point,
                'both_work': has_attribute_point and has_property_point,
                'html_snippet': html_content[:400] if html_content else ''
            }
            
        except Exception as e:
            return f"BUILD_ERROR: {str(e)}"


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
