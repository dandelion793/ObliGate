import os
import tempfile
import shutil
import subprocess
import sys
from pathlib import Path

def probe_01_instance_attr_linking():
    """O01: AttributeDocumenter should not create cross-references to other variables with the same name when documenting instance attributes.
    Reproduces the core bug: instance attribute 'limit' in one class linking to unrelated 'limit' variable in another package.
    Uses minimal standalone project that mirrors the reported scenario."""
    # Create minimal project structure mimicking the reported issue
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        # Create package structure: somepackage/subA/ and somepackage/subB/
        (project_dir / "somepackage").mkdir()
        (project_dir / "somepackage" / "__init__.py").write_text("")
        
        (project_dir / "somepackage" / "subA").mkdir()
        (project_dir / "somepackage" / "subA" / "__init__.py").write_text("")
        (project_dir / "somepackage" / "subA" / "foo.py").write_text('''
class Foo:
    """Database-oriented class"""
    def __init__(self):
        self.limit = 100  # instance attribute
''')
        
        (project_dir / "somepackage" / "subB").mkdir()
        (project_dir / "somepackage" / "subB" / "__init__.py").write_text("")
        (project_dir / "somepackage" / "subB" / "bar.py").write_text('''
class Bar:
    """Config-oriented class"""
    def __init__(self):
        self.limit = "default"  # instance attribute, unrelated to subA.Foo.limit
''')
        
        # Create docs directory with conf.py and index.rst
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc', 'sphinx.ext.viewcode']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Welcome to Test Docs
====================

.. automodule:: somepackage.subA.foo
   :noindex:

.. automodule:: somepackage.subB.bar
   :noindex:
''')
        
        # Run sphinx-build to generate HTML
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            # Check generated HTML for unwanted cross-references
            # Look for instance attribute documentation containing href links to other 'limit' variables
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                # Check if instance attribute 'limit' is linked to other 'limit' variables
                # The bug manifests as <a href="...">limit</a> in instance attribute documentation
                # We look for patterns where instance attributes are auto-linked
                import re
                # Look for instance attribute signatures with href links
                instance_limit_links = re.findall(r'<dt[^>]*>\s*<code[^>]*>limit</code>.*?<a\s+href=', html_content, re.DOTALL | re.IGNORECASE)
                if instance_limit_links:
                    return "instance_attr_linked_unexpectedly"
                
                # Also check for any links to 'limit' in the instance attribute section
                # Instance attributes are typically documented with 'ivar' role
                ivar_limit_links = re.findall(r'<span class="pre">limit</span>.*?<a\s+href=', html_content, re.DOTALL | re.IGNORECASE)
                if ivar_limit_links:
                    return "ivar_linked_unexpectedly"
                
                return "no_unwanted_links"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_02_global_vs_instance_attr():
    """O06: Instance attributes should be documented without automatic linking to any other variables, regardless of whether they share the same name as global variables.
    Tests the case where a module-level variable and an instance attribute have the same name."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        # Create package with global variable and class with same-named instance attribute
        (project_dir / "mymodule.py").write_text('''
# Global variable
limit = 42

class DatabaseConnection:
    """Class with instance attribute of same name"""
    def __init__(self):
        self.limit = 1000  # instance attribute, unrelated to global limit
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Global and Instance Limit
=========================

.. automodule:: mymodule
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                # Check if instance attribute 'limit' is linked to global 'limit'
                # Look for instance attribute documentation containing href to global variable
                import re
                # Pattern for instance attribute signature with link
                instance_links = re.findall(r'<dt[^>]*class="[^"]*attribute[^"]*"[^>]*>.*?limit.*?<a\s+href=', html_content, re.DOTALL | re.IGNORECASE)
                if instance_links:
                    return "global_instance_linked"
                
                # Also check for any links in the instance attribute section
                ivar_links = re.findall(r'<span class="pre">limit</span>.*?<a\s+href=', html_content, re.DOTALL | re.IGNORECASE)
                if ivar_links:
                    return "ivar_linked_to_global"
                
                return "no_global_instance_links"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_03_explicit_references_preserved():
    """O03: Instance attribute documentation should preserve existing behavior for cases where explicit references are intended (e.g., using :const:`somename`).
    Tests that explicit references like :const: still work correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        (project_dir / "mymodule.py").write_text('''
# Global constant
SOME_CONSTANT = "value"

class MyClass:
    """Class with instance attribute and explicit reference"""
    def __init__(self):
        self.somename = 42  # instance attribute
    
    def method(self):
        """Method that references the constant explicitly: :const:`SOME_CONSTANT`"""
        pass
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Explicit References
===================

.. automodule:: mymodule
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                # Check that explicit :const: reference is present and functional
                # Should contain the constant name in a way that indicates it's a reference
                import re
                const_refs = re.findall(r':const:`SOME_CONSTANT`', html_content)
                if const_refs:
                    return "explicit_const_reference_works"
                
                # Also check for the constant being rendered as a link
                const_links = re.findall(r'<a[^>]*href=[^>]*SOME_CONSTANT[^>]*>', html_content)
                if const_links:
                    return "explicit_const_link_works"
                
                return "explicit_const_missing"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_04_class_attribute_unchanged():
    """O04: The change should not affect documentation of non-instance attributes (module-level variables, class attributes, etc.).
    Tests that class attributes still get appropriate cross-references."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        (project_dir / "mymodule.py").write_text('''
class MyClass:
    """Class with class attribute"""
    CLASS_LIMIT = 100
    
    def __init__(self):
        self.instance_limit = 50  # instance attribute
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Class Attributes
================

.. automodule:: mymodule
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                import re
                # Class attributes should be documented with 'cvar' role and may have links
                # Check that class attribute is present and properly formatted
                class_attr_present = re.search(r'<dt[^>]*class="[^"]*cvar[^"]*"[^>]*>.*?CLASS_LIMIT', html_content, re.DOTALL | re.IGNORECASE)
                if class_attr_present:
                    return "class_attribute_documented"
                
                return "class_attribute_missing"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_05_functionality_preserved():
    """PRESERVE: The change should not break existing autodoc functionality for other object types (functions, classes, methods, etc.).
    Tests basic autodoc functionality for functions and classes remains intact."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        (project_dir / "mymodule.py").write_text('''
def my_function():
    """A simple function"""
    pass

class MyClass:
    """A simple class"""
    pass
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Function and Class Documentation
================================

.. automodule:: mymodule
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                import re
                # Check that function and class are documented
                function_doc = re.search(r'<dt[^>]*class="[^"]*function[^"]*"[^>]*>.*?my_function', html_content, re.DOTALL | re.IGNORECASE)
                class_doc = re.search(r'<dt[^>]*class="[^"]*class[^"]*"[^>]*>.*?MyClass', html_content, re.DOTALL | re.IGNORECASE)
                
                if function_doc and class_doc:
                    return "function_class_documented"
                
                if function_doc:
                    return "function_documented_only"
                
                if class_doc:
                    return "class_documented_only"
                
                return "function_class_missing"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_06_instance_attr_documenter():
    """O02: InstanceAttributeDocumenter should not create cross-references to other variables with the same name when documenting instance attributes.
    Tests the deprecated InstanceAttributeDocumenter specifically."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        # Create package with two classes having same-named instance attributes
        (project_dir / "package").mkdir()
        (project_dir / "package" / "__init__.py").write_text("")
        (project_dir / "package" / "module1.py").write_text('''
class ClassA:
    """First class"""
    def __init__(self):
        self.timeout = 30
''')
        (project_dir / "package" / "module2.py").write_text('''
class ClassB:
    """Second class"""
    def __init__(self):
        self.timeout = "never"  # same name, different meaning
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Instance Attribute Documenter Test
==================================

.. automodule:: package.module1
   :noindex:

.. automodule:: package.module2
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                import re
                # Look for instance attributes being auto-linked across modules
                # The bug would show timeout links from module1 to module2 or vice versa
                timeout_links = re.findall(r'<span class="pre">timeout</span>.*?<a\s+href=', html_content, re.DOTALL | re.IGNORECASE)
                if timeout_links:
                    return "instance_attr_cross_linked"
                
                # Check that instance attributes are documented without links
                instance_attrs = re.findall(r'<dt[^>]*class="[^"]*attribute[^"]*"[^>]*>.*?timeout', html_content, re.DOTALL | re.IGNORECASE)
                if instance_attrs:
                    return "instance_attr_documented_without_links"
                
                return "instance_attr_not_found"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_07_multiple_packages():
    """O06: Instance attributes should be documented without automatic linking to any other variables, regardless of whether they share the same name as instance attributes in other classes.
    Tests cross-package instance attribute naming conflict."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        # Create multiple packages with same-named instance attributes
        (project_dir / "db_package").mkdir()
        (project_dir / "db_package" / "__init__.py").write_text("")
        (project_dir / "db_package" / "connection.py").write_text('''
class DatabaseConnection:
    def __init__(self):
        self.limit = 1000  # database limit
''')
        
        (project_dir / "config_package").mkdir()
        (project_dir / "config_package" / "__init__.py").write_text("")
        (project_dir / "config_package" / "settings.py").write_text('''
class ConfigSettings:
    def __init__(self):
        self.limit = "unlimited"  # config limit
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
Multiple Packages Test
======================

.. automodule:: db_package.connection
   :noindex:

.. automodule:: config_package.settings
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                import re
                # Check for unwanted cross-package links
                cross_package_links = re.findall(r'limit.*?<a\s+href=[^>]*db_package[^>]*>.*?limit.*?<a\s+href=[^>]*config_package', html_content, re.DOTALL | re.IGNORECASE)
                if cross_package_links:
                    return "cross_package_linked"
                
                # Check that each limit appears in its proper context without links
                db_limit = re.search(r'db_package\.connection.*?limit', html_content, re.DOTALL | re.IGNORECASE)
                config_limit = re.search(r'config_package\.settings.*?limit', html_content, re.DOTALL | re.IGNORECASE)
                
                if db_limit and config_limit:
                    return "multi_package_separate"
                
                return "multi_package_incomplete"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"

def probe_08_no_autolinking():
    """O01: AttributeDocumenter should not create cross-references to other variables with the same name when documenting instance attributes.
    Direct test of the core requirement: no autolinking for instance attributes."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir)
        
        # Simple case: single module with instance attribute
        (project_dir / "test_module.py").write_text('''
class TestClass:
    """Test class with instance attribute"""
    def __init__(self):
        self.name = "test"  # instance attribute
''')
        
        (project_dir / "docs").mkdir()
        (project_dir / "docs" / "conf.py").write_text('''
extensions = ['sphinx.ext.autodoc']
autodoc_default_options = {'members': True, 'undoc-members': True}
''')
        (project_dir / "docs" / "index.rst").write_text('''
No Autolinking Test
===================

.. automodule:: test_module
   :noindex:
''')
        
        os.chdir(project_dir)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "sphinx", "-b", "html", "docs", "docs/_build/html"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                return f"build_failed: {result.stderr}"
            
            html_path = project_dir / "docs" / "_build" / "html" / "index.html"
            if html_path.exists():
                html_content = html_path.read_text()
                import re
                # The key test: instance attributes should NOT be wrapped in <a> tags
                # They should appear as plain text in the documentation
                instance_attr_links = re.findall(r'<dt[^>]*class="[^"]*attribute[^"]*"[^>]*>.*?<a\s+href=', html_content, re.DOTALL | re.IGNORECASE)
                if instance_attr_links:
                    return "instance_attr_autolinked"
                
                # Check that the instance attribute is documented at all
                instance_attr_doc = re.search(r'<dt[^>]*class="[^"]*attribute[^"]*"[^>]*>.*?name', html_content, re.DOTALL | re.IGNORECASE)
                if instance_attr_doc:
                    return "instance_attr_documented_no_links"
                
                return "instance_attr_not_documented"
            else:
                return "html_not_generated"
                
        except subprocess.TimeoutExpired:
            return "build_timeout"
        except Exception as e:
            return f"build_error: {str(e)}"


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
