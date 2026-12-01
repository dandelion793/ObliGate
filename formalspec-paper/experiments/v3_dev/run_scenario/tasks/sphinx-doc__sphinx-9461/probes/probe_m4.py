import tempfile
import os
import shutil
import sys
from pathlib import Path

def probe_01_classmethod_property_documented():
    """O01: PropertyDocumenter should document methods decorated with both @classmethod and @property when parent is ClassDocumenter.
    
    Replicates the scenario: class with @classmethod @property that should be documented.
    """
    # Create minimal test module with classmethod-property
    test_module = '''
class BaseClass:
    @classmethod
    @property
    def baseclass_class_property(cls):
        """Some class property."""
        return "property"
'''
    
    # Write to temporary file
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        # Add temp dir to Python path
        sys.path.insert(0, str(tmpdir))
        try:
            # Import the module
            import test_module
            
            # Try to get docstring via sphinx.util.inspect.getdoc
            # This is what autodoc would do internally
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.BaseClass.baseclass_class_property)
                return doc
            except ImportError:
                # If sphinx not available, just return the raw docstring
                return test_module.BaseClass.baseclass_class_property.__doc__
        finally:
            sys.path.pop(0)


def probe_02_can_document_member_returns_true():
    """O02: can_document_member should return True for classmethod-property combinations.
    
    Tests the specific condition: inspect.isclassmethod returns True and underlying function has __doc__.
    """
    # Create test class with classmethod-property
    test_module = '''
class TestClass:
    @classmethod
    @property
    def test_prop(cls):
        """Test docstring"""
        return 42
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            # Try to access PropertyDocumenter.can_document_member if available
            try:
                from sphinx.ext.autodoc import PropertyDocumenter
                import inspect
                
                # Get the member
                member = test_module.TestClass.test_prop
                # Check conditions manually as described in O02
                is_clsmethod = inspect.isclassmethod(member)
                # For classmethod-property, we need to check the underlying property's doc
                try:
                    # In Python 3.9+, classmethod wraps property, so we can access __func__
                    if hasattr(member, '__func__') and hasattr(member.__func__, '__doc__'):
                        has_doc = bool(member.__func__.__doc__)
                    else:
                        # Fallback: check if it's a property-like object with __doc__
                        has_doc = bool(getattr(member, '__doc__', None))
                    return is_clsmethod and has_doc
                except Exception:
                    return False
            except ImportError:
                # Without sphinx, just return the basic condition check
                import inspect
                member = test_module.TestClass.test_prop
                is_clsmethod = inspect.isclassmethod(member)
                return is_clsmethod and bool(getattr(member, '__doc__', None))
        finally:
            sys.path.pop(0)


def probe_03_regular_property_still_works():
    """PRESERVE: Regular @property decorated methods should continue to be documented by PropertyDocumenter."""
    test_module = '''
class TestClass:
    @property
    def regular_prop(self):
        """Regular property docstring"""
        return 42
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.TestClass.regular_prop)
                return doc
            except ImportError:
                return test_module.TestClass.regular_prop.__doc__
        finally:
            sys.path.pop(0)


def probe_04_regular_classmethod_still_works():
    """PRESERVE: Regular @classmethod decorated methods should continue to be documented by MethodDocumenter."""
    test_module = '''
class TestClass:
    @classmethod
    def regular_classmethod(cls):
        """Regular classmethod docstring"""
        return 42
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.TestClass.regular_classmethod)
                return doc
            except ImportError:
                return test_module.TestClass.regular_classmethod.__doc__
        finally:
            sys.path.pop(0)


def probe_05_getdoc_extracts_from_classmethod_property():
    """O05: getdoc should extract docstrings from classmethod-property combinations."""
    test_module = '''
class TestClass:
    @classmethod
    @property
    def class_prop(cls):
        """Class property docstring"""
        return "value"
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                # This is the key test: getdoc should work on the classmethod-property
                doc = getdoc(test_module.TestClass.class_prop)
                return doc
            except ImportError:
                # Fallback: try to get docstring directly
                return getattr(test_module.TestClass.class_prop, '__doc__', None)
        finally:
            sys.path.pop(0)


def probe_06_uses_property_doc_not_wrapper_doc():
    """O06: autodoc should use property's __doc__ attribute, not classmethod wrapper's docstring."""
    test_module = '''
class TestClass:
    @classmethod
    @property
    def class_prop(cls):
        """This is the property docstring that should be used"""
        return "value"
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            # Get the member
            member = test_module.TestClass.class_prop
            
            # Check what docstring is available at different levels
            try:
                from sphinx.util.inspect import getdoc
                sphinx_doc = getdoc(member)
                
                # Also get direct __doc__ access
                direct_doc = getattr(member, '__doc__', None)
                
                # For classmethod-property, the __doc__ should be the property's doc
                # not the classmethod's (which would be None or inherited)
                return {
                    'sphinx_getdoc': sphinx_doc,
                    'direct___doc__': direct_doc,
                    'has_doc': bool(sphinx_doc)
                }
            except ImportError:
                direct_doc = getattr(member, '__doc__', None)
                return {
                    'direct___doc__': direct_doc,
                    'has_doc': bool(direct_doc)
                }
        finally:
            sys.path.pop(0)


def probe_07_abstract_classmethod_property():
    """O01: Test abstract classmethod-property (mentioned in the change request)."""
    test_module = '''
from abc import ABC, abstractmethod

class AbstractBase(ABC):
    @classmethod
    @property
    @abstractmethod
    def abstract_class_prop(cls):
        """Abstract class property docstring"""
        pass
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.AbstractBase.abstract_class_prop)
                return doc
            except ImportError:
                return getattr(test_module.AbstractBase.abstract_class_prop, '__doc__', None)
        finally:
            sys.path.pop(0)


def probe_08_subclass_inheritance():
    """O01: Test subclass inheriting classmethod-property (mentioned in the change request)."""
    test_module = '''
class BaseClass:
    @classmethod
    @property
    def base_prop(cls):
        """Base class property docstring"""
        return "base"

class SubClass(BaseClass):
    pass
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.SubClass.base_prop)
                return doc
            except ImportError:
                return getattr(test_module.SubClass.base_prop, '__doc__', None)
        finally:
            sys.path.pop(0)


def probe_09_metaclass_class_property():
    """O01: Test metaclass classmethod-property (mentioned in the change request)."""
    test_module = '''
class MetaClass(type):
    @classmethod
    @property
    def metaclass_prop(cls):
        """Metaclass property docstring"""
        return "meta"

class TestClass(metaclass=MetaClass):
    pass
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.MetaClass.metaclass_prop)
                return doc
            except ImportError:
                return getattr(test_module.MetaClass.metaclass_prop, '__doc__', None)
        finally:
            sys.path.pop(0)


def probe_10_multiple_decorators_order():
    """O01: Test different decorator orders (classmethod @property vs property @classmethod)."""
    test_module = '''
class TestClass:
    @property
    @classmethod
    def prop_classmethod(cls):
        """Property-classmethod order docstring"""
        return "value"
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.TestClass.prop_classmethod)
                return doc
            except ImportError:
                return getattr(test_module.TestClass.prop_classmethod, '__doc__', None)
        finally:
            sys.path.pop(0)


def probe_11_staticmethod_property_still_fails():
    """PRESERVE: staticmethod@property should not be documented by PropertyDocumenter (not mentioned as working)."""
    test_module = '''
class TestClass:
    @staticmethod
    @property
    def static_prop():
        """Static property docstring"""
        return "value"
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            try:
                from sphinx.util.inspect import getdoc
                doc = getdoc(test_module.TestClass.static_prop)
                return doc
            except ImportError:
                return getattr(test_module.TestClass.static_prop, '__doc__', None)
        finally:
            sys.path.pop(0)


def probe_12_type_check_behavior():
    """O02: Verify type behavior as described in the change request: type() returns property vs actual type."""
    test_module = '''
class TestClass:
    @property
    def regular_prop(self):
        """Regular prop"""
        return "value"
    
    @classmethod
    @property
    def class_prop(cls):
        """Class prop"""
        return "value"
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            # Get types as described in the change request
            regular_type = type(test_module.TestClass.regular_prop)
            class_type = type(test_module.TestClass.class_prop)
            
            return {
                'regular_prop_type': regular_type.__name__,
                'class_prop_type': class_type.__name__,
                'regular_is_property': regular_type is property,
                'class_is_property': class_type is property
            }
        finally:
            sys.path.pop(0)


def probe_13_python_version_check():
    """O02: Check Python version behavior as mentioned in the change request (3.9+ support)."""
    import sys
    
    # Return Python version info as described in the change request
    return {
        'python_version': f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        'has_39_features': sys.version_info >= (3, 9),
        'has_310_features': sys.version_info >= (3, 10)
    }


def probe_14_sphinx_extension_integration():
    """O01: Test integration with sphinx.ext.autodoc (the main entry point mentioned)."""
    test_module = '''
class TestClass:
    @classmethod
    @property
    def integrated_prop(cls):
        """Integrated test property"""
        return "value"
'''
    
    with tempfile.TemporaryDirectory() as tmpdir:
        module_path = Path(tmpdir) / "test_module.py"
        module_path.write_text(test_module)
        
        sys.path.insert(0, str(tmpdir))
        try:
            import test_module
            
            # Try to simulate what autodoc does: check if PropertyDocumenter can handle it
            try:
                from sphinx.ext.autodoc import PropertyDocumenter
                import inspect
                
                # Check if PropertyDocumenter.can_document_member would return True
                # This is the core logic that needs to work
                member = test_module.TestClass.integrated_prop
                is_clsmethod = inspect.isclassmethod(member)
                
                # Check if it has a docstring accessible
                doc_available = bool(getattr(member, '__doc__', None))
                
                return {
                    'is_clsmethod': is_clsmethod,
                    'doc_available': doc_available,
                    'can_document': is_clsmethod and doc_available
                }
            except ImportError:
                # Without sphinx, just return basic info
                return {
                    'has_sphinx': False,
                    'member_type': type(test_module.TestClass.integrated_prop).__name__
                }
        finally:
            sys.path.pop(0)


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
