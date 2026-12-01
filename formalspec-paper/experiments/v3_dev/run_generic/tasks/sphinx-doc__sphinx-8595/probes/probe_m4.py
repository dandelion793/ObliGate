import sys
import tempfile
import os
from pathlib import Path

def probe_01_empty_all_returns_false_empty():
    """O01: get_object_members should return False, [] when self.__all__ is [] and want_all is True"""
    # Import inside function to avoid dependency issues in unchanged code
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    # Create a mock module with empty __all__
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    # Add some functions to the module
    def foo(): pass
    def bar(): pass
    mock_module.foo = foo
    mock_module.bar = bar
    
    # Call get_object_members with want_all=True
    # We need to construct a minimal object that has __all__ and members
    # Since we can't easily instantiate Documenter, we'll test the behavior by
    # examining what get_object_members does with a module object
    try:
        # In current implementation, get_object_members expects a documenter-like object
        # But for probing, we'll use the actual function signature and test with module
        # However, the requirement is about Documenter.get_object_members, so we need to
        # create a minimal Documenter-like context
        from sphinx.ext.autodoc import Documenter
        from unittest.mock import Mock
        
        # Create minimal mock directive and env
        mock_directive = Mock()
        mock_env = Mock()
        mock_app = Mock()
        mock_env.app = mock_app
        mock_directive.env = mock_env
        mock_directive.genopt = {}
        
        # Create a simple Documenter subclass for testing
        class TestDocumenter(Documenter):
            def __init__(self):
                # Minimal init - we only need __all__ and object attributes
                self.__all__ = []
                self.object = mock_module
                self.env = mock_env
                self.options = {}
                self.directive = mock_directive
        
        doc = TestDocumenter()
        # We need to simulate the call to get_object_members as it would be called
        # on a Documenter instance. Since the function is imported, we can call it directly
        # but it expects (obj, want_all) arguments
        result = get_object_members(mock_module, True)
        return result
    except Exception as e:
        # Return exception info as observation
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_02_none_all_returns_true_all_members():
    """O02: get_object_members should return True, list(members.values()) when self.__all__ is None and want_all is True"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    # Create a mock module without __all__
    mock_module = ModuleType('test_module')
    
    # Add some functions to the module
    def foo(): pass
    def bar(): pass
    mock_module.foo = foo
    mock_module.bar = bar
    
    try:
        result = get_object_members(mock_module, True)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_03_nonempty_all_filters_members():
    """O03: get_object_members should filter members to only those in self.__all__ when want_all is True and __all__ is non-empty"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    # Create a mock module with non-empty __all__
    mock_module = ModuleType('test_module')
    mock_module.__all__ = ['foo']
    
    # Add functions including one not in __all__
    def foo(): pass
    def bar(): pass
    mock_module.foo = foo
    mock_module.bar = bar
    
    try:
        result = get_object_members(mock_module, True)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_04_getall_returns_none_when_not_defined():
    """O04: inspect.getall should return None when __all__ is not defined"""
    from sphinx.util.inspect import getall
    from types import ModuleType
    
    # Create a module without __all__
    mock_module = ModuleType('test_module')
    
    try:
        result = getall(mock_module)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_05_getall_returns_empty_list_when_defined():
    """O04: inspect.getall should return [] when __all__ is defined as empty list"""
    from sphinx.util.inspect import getall
    from types import ModuleType
    
    # Create a module with empty __all__
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    try:
        result = getall(mock_module)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_06_getall_returns_nonempty_list_when_defined():
    """O04: inspect.getall should return the actual __all__ value when defined as non-empty list"""
    from sphinx.util.inspect import getall
    from types import ModuleType
    
    # Create a module with non-empty __all__
    mock_module = ModuleType('test_module')
    mock_module.__all__ = ['foo', 'bar']
    
    try:
        result = getall(mock_module)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_07_import_object_sets_all_to_getall_result():
    """O05: import_object should set self.__all__ to result of inspect.getall(self.object)"""
    from sphinx.ext.autodoc import import_object
    from sphinx.util.inspect import getall
    from types import ModuleType
    
    # Create a module with __all__ = []
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    # We need to create a minimal documenter to test import_object
    # Since import_object is used internally, we'll test the behavior by
    # checking what getall returns vs what import_object would set
    try:
        # Get what getall returns
        getall_result = getall(mock_module)
        # import_object would set self.__all__ to this value
        return getall_result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_08_import_object_handles_exceptions():
    """PRESERVE: import_object should handle exceptions as before when getting __all__"""
    from sphinx.ext.autodoc import import_object
    from types import ModuleType
    
    # Create a module where __all__ access raises an exception
    class BadModule(ModuleType):
        @property
        def __all__(self):
            raise AttributeError("simulated error")
    
    bad_module = BadModule('bad_module')
    
    try:
        # Try to import_object with bad module - this should handle the exception
        # Since we can't easily call import_object without full setup, 
        # we'll test the getall behavior which import_object depends on
        from sphinx.util.inspect import getall
        result = getall(bad_module)
        return f"getall_result: {result}"
    except Exception as e:
        return f"EXCEPTION_HANDLED: {type(e).__name__}"

def probe_09_get_object_members_with_false_want_all():
    """PRESERVE: get_object_members should preserve existing behavior when want_all is False"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    def foo(): pass
    mock_module.foo = foo
    
    try:
        result = get_object_members(mock_module, False)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_10_get_object_members_with_none_all_and_false_want_all():
    """PRESERVE: get_object_members should preserve existing behavior when __all__ is None and want_all is False"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    
    def foo(): pass
    mock_module.foo = foo
    
    try:
        result = get_object_members(mock_module, False)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_11_get_object_members_with_nonempty_all_and_false_want_all():
    """PRESERVE: get_object_members should preserve existing behavior when __all__ is non-empty and want_all is False"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = ['foo']
    
    def foo(): pass
    def bar(): pass
    mock_module.foo = foo
    mock_module.bar = bar
    
    try:
        result = get_object_members(mock_module, False)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_12_getall_with_non_module_object():
    """PRESERVE: inspect.getall should handle non-module objects gracefully"""
    from sphinx.util.inspect import getall
    
    # Test with a class instead of module
    class TestClass:
        pass
    
    try:
        result = getall(TestClass)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_13_getall_with_module_having_string_all():
    """PRESERVE: inspect.getall should handle __all__ that is not a list (though not required by spec, test behavior)"""
    from sphinx.util.inspect import getall
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = "not a list"
    
    try:
        result = getall(mock_module)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_14_get_object_members_with_complex_module():
    """O01/O02/O03: Comprehensive test with module having various member types"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    # Add different kinds of members
    def func(): pass
    class Cls: pass
    mock_module.func = func
    mock_module.Cls = Cls
    mock_module.__doc__ = "test doc"
    
    try:
        result = get_object_members(mock_module, True)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_15_import_object_with_empty_all():
    """O05: import_object should set __all__ to [] when module has empty __all__"""
    from sphinx.ext.autodoc import import_object
    from types import ModuleType
    
    # Create module with empty __all__
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    # We'll test by checking what getall returns, since import_object uses it
    from sphinx.util.inspect import getall
    try:
        result = getall(mock_module)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_16_get_object_members_returns_tuple_structure():
    """O01/O02/O03: Verify return structure is (bool, list)"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    def foo(): pass
    mock_module.foo = foo
    
    try:
        result = get_object_members(mock_module, True)
        return (isinstance(result, tuple), len(result) if isinstance(result, tuple) else None, type(result).__name__)
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_17_getall_with_builtin_module():
    """PRESERVE: inspect.getall should handle builtin modules"""
    from sphinx.util.inspect import getall
    import sys
    
    try:
        result = getall(sys)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_18_get_object_members_with_dunder_methods():
    """O03: Test filtering with __all__ containing dunder methods"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = ['__init__']
    
    def __init__(): pass
    def regular(): pass
    mock_module.__init__ = __init__
    mock_module.regular = regular
    
    try:
        result = get_object_members(mock_module, True)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_19_get_object_members_with_empty_module():
    """O01: Test with completely empty module (no members) and empty __all__"""
    from sphinx.ext.autodoc import get_object_members
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = []
    
    try:
        result = get_object_members(mock_module, True)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_20_getall_with_none_all():
    """O04: Test getall returns None when __all__ is explicitly set to None"""
    from sphinx.util.inspect import getall
    from types import ModuleType
    
    mock_module = ModuleType('test_module')
    mock_module.__all__ = None
    
    try:
        result = getall(mock_module)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"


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
