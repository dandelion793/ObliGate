import sys
from typing import Any, Type

def probe_01_mocked_class_bases_display():
    """O01: restify should format mocked classes with full qualified name (e.g., 'torch.nn.Module') instead of truncated names (e.g., 'torch.nn.')."""
    # Simulate a mocked class like torch.nn.Module that would be encountered in docs
    # We'll create a mock object that mimics the problematic behavior described
    class MockedModule:
        __module__ = "torch.nn"
        __qualname__ = "Module"
        __display_name__ = "torch.nn.Module"
    
    # Create a mock instance similar to what sphinx autodoc creates
    class MockInstance:
        def __init__(self):
            self.__class__ = MockedModule
    
    # Try to get restify behavior - we need to import and test the actual function
    try:
        from sphinx.util.typing import restify
        # Test with a mocked class instance
        result = restify(MockInstance())
        return result
    except ImportError:
        return "restify_not_available"

def probe_02_non_mocked_class_preserve():
    """PRESERVE: restify should preserve existing behavior for non-mocked classes."""
    try:
        from sphinx.util.typing import restify
        # Test with a regular built-in class
        result = restify(int)
        return result
    except ImportError:
        return "restify_not_available"

def probe_03_mocked_class_with_display_name():
    """O03: restify should handle mocked classes by using their __display_name__ attribute if available."""
    try:
        from sphinx.util.typing import restify
        # Create a mock class with __display_name__
        class MockWithDisplay:
            __display_name__ = "torch.nn.Module"
            __sphinx_mock__ = True
        
        result = restify(MockWithDisplay)
        return result
    except ImportError:
        return "restify_not_available"

def probe_04_mocked_class_without_display_name():
    """O03 [C vs D]: restify should construct proper qualified name from __module__ and class name when __display_name__ not available."""
    try:
        from sphinx.util.typing import restify
        # Create a mock class without __display_name__ but with __module__ and __name__
        class MockWithoutDisplay:
            __module__ = "torch.nn"
            __name__ = "Module"
            __sphinx_mock__ = True
        
        result = restify(MockWithoutDisplay)
        return result
    except ImportError:
        return "restify_not_available"

def probe_05_builtin_class_preserve():
    """PRESERVE: restify should preserve existing behavior for built-in classes."""
    try:
        from sphinx.util.typing import restify
        result = restify(str)
        return result
    except ImportError:
        return "restify_not_available"

def probe_06_typing_class_preserve():
    """PRESERVE: restify should preserve existing behavior for typing classes."""
    try:
        from sphinx.util.typing import restify
        from typing import List
        result = restify(List)
        return result
    except ImportError:
        return "restify_not_available"

def probe_07_none_input_preserve():
    """PRESERVE: restify should handle None input correctly."""
    try:
        from sphinx.util.typing import restify
        result = restify(None)
        return result
    except ImportError:
        return "restify_not_available"

def probe_08_ellipsis_input_preserve():
    """PRESERVE: restify should handle Ellipsis input correctly."""
    try:
        from sphinx.util.typing import restify
        result = restify(Ellipsis)
        return result
    except ImportError:
        return "restify_not_available"

def probe_09_mocked_class_mro_handling():
    """O04 [A vs B vs C vs D]: restify should not break existing functionality for any other type of class or type annotation - test with MRO containing mocks."""
    try:
        from sphinx.util.typing import restify
        # Create a class that inherits from a mock-like class
        class MockBase:
            __sphinx_mock__ = True
            __module__ = "torch.nn"
            __name__ = "Module"
        
        class InheritedClass(MockBase):
            pass
        
        result = restify(InheritedClass)
        return result
    except ImportError:
        return "restify_not_available"

def probe_10_string_input_preserve():
    """PRESERVE: restify should handle string inputs correctly."""
    try:
        from sphinx.util.typing import restify
        result = restify("str")
        return result
    except ImportError:
        return "restify_not_available"

def probe_11_mocked_class_qualname_fix():
    """O01 [A vs D]: restify should format mocked classes with full qualified name - test __qualname__ handling."""
    try:
        from sphinx.util.typing import restify
        # Test with a mock that has empty __qualname__ (Patch A's concern)
        class MockEmptyQualname:
            __module__ = "torch.nn"
            __qualname__ = ""
            __name__ = "Module"
            __sphinx_mock__ = True
        
        result = restify(MockEmptyQualname)
        return result
    except ImportError:
        return "restify_not_available"

def probe_12_mocked_class_inheritance_chain():
    """O03 [B vs D]: restify should handle mocked classes in inheritance chains properly."""
    try:
        from sphinx.util.typing import restify
        # Simulate the DeepKernel case: class inheriting from mocked torch.nn.Module
        class MockTorchModule:
            __module__ = "torch.nn"
            __name__ = "Module"
            __display_name__ = "torch.nn.Module"
            __sphinx_mock__ = True
        
        class DeepKernel(MockTorchModule):
            __module__ = "alibi_detect.utils.pytorch.kernels"
            __name__ = "DeepKernel"
        
        result = restify(DeepKernel)
        return result
    except ImportError:
        return "restify_not_available"

def probe_13_mocked_class_with_real_module():
    """O03 [D]: restify should use _real_module when available for mocked classes."""
    try:
        from sphinx.util.typing import restify
        # Create mock with _real_module attribute (Patch D's addition)
        class MockWithRealModule:
            __module__ = "torch.nn"
            __name__ = "Module"
            _real_module = "torch.nn"
            __sphinx_mock__ = True
        
        result = restify(MockWithRealModule)
        return result
    except ImportError:
        return "restify_not_available"

def probe_14_mocked_class_without_sphinx_mock_attr():
    """O04 [C vs D]: restify should not break when __sphinx_mock__ is not present on mocked classes."""
    try:
        from sphinx.util.typing import restify
        # Create mock without __sphinx_mock__ but with other mock indicators
        class MockWithoutSphinxMock:
            __module__ = "torch.nn"
            __name__ = "Module"
            # No __sphinx_mock__ attribute
        
        result = restify(MockWithoutSphinxMock)
        return result
    except ImportError:
        return "restify_not_available"

def probe_15_nested_mocked_class():
    """O04 [D]: restify should handle nested mocked classes correctly."""
    try:
        from sphinx.util.typing import restify
        # Create nested mock structure
        class OuterMock:
            __module__ = "torch.nn"
            __name__ = "nn"
            __sphinx_mock__ = True
        
        class InnerMock(OuterMock):
            __name__ = "Module"
            __module__ = "torch.nn"
        
        result = restify(InnerMock)
        return result
    except ImportError:
        return "restify_not_available"

def probe_16_mocked_class_with_mro_check():
    """O05 [D]: fix should be applied in _restify_py37 to handle mocked classes before __qualname__ check."""
    # Since we can't directly test internal function, test the public restify
    # with a case that would trigger the __qualname__ path vs mock path
    try:
        from sphinx.util.typing import restify
        # Create mock that would fail __qualname__ check but succeed with mock handling
        class MockQualnameProblem:
            __module__ = "torch.nn"
            __qualname__ = "torch.nn."  # Truncated as in the bug report
            __name__ = "Module"
            __sphinx_mock__ = True
        
        result = restify(MockQualnameProblem)
        return result
    except ImportError:
        return "restify_not_available"

def probe_17_user_defined_class_preserve():
    """PRESERVE: restify should preserve existing behavior for regular user-defined classes."""
    try:
        from sphinx.util.typing import restify
        # Define a simple user class
        class UserClass:
            pass
        
        result = restify(UserClass)
        return result
    except ImportError:
        return "restify_not_available"

def probe_18_mocked_class_display_name_priority():
    """O03 [C]: restify should use __display_name__ attribute if available (Patch C's approach)."""
    try:
        from sphinx.util.typing import restify
        # Create mock with both __display_name__ and __module__/__name__
        class MockWithDisplayName:
            __display_name__ = "torch.nn.Module"
            __module__ = "torch.nn"
            __name__ = "WrongName"
            __sphinx_mock__ = True
        
        result = restify(MockWithDisplayName)
        return result
    except ImportError:
        return "restify_not_available"

def probe_19_mocked_class_module_name_fallback():
    """O03 [D]: restify should construct qualified name from __module__ and __name__ when __display_name__ not available."""
    try:
        from sphinx.util.typing import restify
        # Create mock without __display_name__ but with __module__ and __name__
        class MockWithoutDisplayName:
            __module__ = "torch.nn"
            __name__ = "Module"
            __sphinx_mock__ = True
        
        result = restify(MockWithoutDisplayName)
        return result
    except ImportError:
        return "restify_not_available"

def probe_20_mocked_class_empty_module():
    """O04 [D]: restify should handle edge case where __module__ is empty or None."""
    try:
        from sphinx.util.typing import restify
        # Create mock with empty module
        class MockEmptyModule:
            __module__ = ""
            __name__ = "Module"
            __sphinx_mock__ = True
        
        result = restify(MockEmptyModule)
        return result
    except ImportError:
        return "restify_not_available"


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
