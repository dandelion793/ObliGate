import tempfile
import os
import shutil
import subprocess
import sys
from pathlib import Path

def probe_01_literal_true():
    """O03: The nitpick warning should not be triggered for Literal[True] when nitpicky mode is enabled."""
    # Create minimal Sphinx project with the failing example
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create source directory
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        # Create conf.py
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        # Create index.rst
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        # Create module.py with the failing example
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
@typing.overload
def foo(x: "typing.Literal[True]") -> int: ...
@typing.overload
def foo(x: "typing.Literal[False]") -> str: ...
def foo(x: bool):
    """a func"""
    return 1 if x else "foo"
''')
        
        # Create build directory
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        # Run sphinx-build with nitpicky mode
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            # Return the stderr output which contains nitpick warnings
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_02_literal_false():
    """O03: The nitpick warning should not be triggered for Literal[False] when nitpicky mode is enabled."""
    # Create minimal Sphinx project with Literal[False]
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
@typing.overload
def foo(x: "typing.Literal[False]") -> str: ...
def foo(x: bool):
    """a func"""
    return "foo"
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_03_literal_none():
    """O03: The nitpick warning should not be triggered for Literal[None] when nitpicky mode is enabled."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
@typing.overload
def foo(x: "typing.Literal[None]") -> None: ...
def foo(x):
    """a func"""
    pass
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_04_literal_string():
    """O03: The nitpick warning should not be triggered for Literal['string'] when nitpicky mode is enabled."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
@typing.overload
def foo(x: "typing.Literal['hello']") -> str: ...
def foo(x: str):
    """a func"""
    return x
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_05_typing_extensions_literal():
    """O04: The fix should handle Literal values from both typing.Literal and typing_extensions.Literal."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        # Create a module that uses typing_extensions.Literal
        # We'll create a minimal typing_extensions stub since it might not be installed
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
try:
    import typing_extensions
    Literal = typing_extensions.Literal
except ImportError:
    import typing
    Literal = typing.Literal

@typing.overload
def foo(x: "Literal[True]") -> int: ...
def foo(x: bool):
    """a func"""
    return 1 if x else 0
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_06_class_annotation_preserved():
    """PRESERVE: The fix should not change the displayed text/formatting of Literal annotations."""
    # This probe checks that the annotation still appears as 'Literal[True]' in the documentation
    # We'll check the generated HTML content to verify the text is preserved
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. autofunction:: module.foo
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
def foo(x: "typing.Literal[True]") -> int:
    """a func"""
    return 1
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Check if the HTML file contains the literal annotation text
            html_file = builddir / "index.html"
            if html_file.exists():
                html_content = html_file.read_text()
                # Look for the annotation in the HTML
                if 'Literal[True]' in html_content:
                    return "Literal[True] found in HTML"
                else:
                    return "Literal[True] not found in HTML"
            else:
                return "HTML file not generated"
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_07_regular_class_reference():
    """O02: type_to_xref should preserve existing behavior for all other type annotations (classes)."""
    # Test that regular class references still work correctly
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
class MyClass:
    """A test class"""

def foo(x: "MyClass") -> "MyClass":
    """a func"""
    return x
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            # Should not have nitpick warnings for regular classes
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_08_builtin_type_reference():
    """O02: type_to_xref should preserve existing behavior for all other type annotations (builtins)."""
    # Test that builtin types like 'int', 'str' still work correctly
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
def foo(x: "int") -> "str":
    """a func"""
    return str(x)
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_09_multiple_literals():
    """O03: The nitpick warning should not be triggered for multiple Literal values in one annotation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
@typing.overload
def foo(x: "typing.Literal[True, False, None]") -> int: ...
def foo(x: bool):
    """a func"""
    return 1 if x else 0
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_10_nested_literal():
    """O03: The nitpick warning should not be triggered for nested Literal usage."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
from typing import List
def foo(x: "List[typing.Literal[True]]") -> int:
    """a func"""
    return len(x)
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_11_no_nitpick_warnings():
    """O03: Verify that no nitpick warnings are generated for Literal values."""
    # This probe specifically looks for the nitpick warning pattern
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. autofunction:: module.foo
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
def foo(x: "typing.Literal[True]") -> int:
    """a func"""
    return 1
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Check if the output contains nitpick warnings about Literal values
            stderr = result.stderr.strip()
            # Look for common nitpick warning patterns
            if "undefined label" in stderr.lower() or "unresolved reference" in stderr.lower():
                return "NITPICK_WARNING_PRESENT"
            elif result.returncode != 0 and "WARNING" in stderr:
                return "BUILD_FAILED_WITH_WARNINGS"
            else:
                return "NO_NITPICK_WARNINGS"
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"

def probe_12_literal_with_union():
    """O03: The nitpick warning should not be triggered for Literal in Union types."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        sourcedir = tmpdir / "source"
        sourcedir.mkdir()
        
        conf_py = sourcedir / "conf.py"
        conf_py.write_text('''\
extensions = ['sphinx.ext.autodoc']
nitpicky = True
''')
        
        index_rst = sourcedir / "index.rst"
        index_rst.write_text('''\
.. automodule:: module
   :noindex:
''')
        
        module_py = sourcedir / "module.py"
        module_py.write_text('''\
import typing
def foo(x: "typing.Union[typing.Literal[True], int]") -> int:
    """a func"""
    return 1 if x is True else x
''')
        
        builddir = tmpdir / "build"
        builddir.mkdir()
        
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'sphinx', '-b', 'html', '-W', '-n', 
                 str(sourcedir), str(builddir)],
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.stderr.strip()
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
        except Exception as e:
            return f"ERROR: {e}"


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
