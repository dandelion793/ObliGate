"""
PROBES for the sphinx/util/typing.py restify mock class formatting change request.
Each probe observes behavior without asserting. Probes are run on unchanged code and patches.
"""

import sys
from typing import Any, Type

def probe_01_mock_class_with_display_name():
    """O03: Handle mocked classes with __display_name__ attribute"""
    # Import inside function to avoid early failure if module doesn't exist yet
    from sphinx.util.typing import restify
    
    # Create a mock class with __display_name__
    class MockClass:
        __module__ = "torch.nn"
        __qualname__ = "Module"
        __display_name__ = "torch.nn.Module"
    
    result = restify(MockClass)
    return result

def probe_02_mock_class_without_display_name():
    """O03: Handle mocked classes without __display_name__ (construct from module/name)"""
    from sphinx.util.typing import restify
    
    # Create a mock class without __display_name__
    class MockClass:
        __module__ = "torch.nn"
        __qualname__ = "Module"
    
    result = restify(MockClass)
    return result

def probe_03_builtin_class():
    """PRESERVE: Built-in class formatting should be unchanged"""
    from sphinx.util.typing import restify
    result = restify(int)
    return result

def probe_04_typing_class():
    """PRESERVE: Typing class formatting should be unchanged"""
    from sphinx.util.typing import restify
    from typing import List, Dict, Union
    result = restify(List[str])
    return result

def probe_05_user_defined_class():
    """PRESERVE: Regular user-defined class formatting should be unchanged"""
    from sphinx.util.typing import restify
    
    class RegularClass:
        __module__ = "test_module"
        __qualname__ = "RegularClass"
    
    result = restify(RegularClass)
    return result

def probe_06_mock_class_truncated_module():
    """O01: Detect truncated module names like 'torch.nn.' vs 'torch.nn.Module'"""
    from sphinx.util.typing import restify
    
    # Simulate the problematic case where module is 'torch.nn' but qualname is empty or problematic
    class TruncatedMock:
        __module__ = "torch.nn"
        __qualname__ = ""
    
    result = restify(TruncatedMock)
    return result

def probe_07_mock_class_empty_qualname():
    """O03: Handle mocked classes with empty __qualname__"""
    from sphinx.util.typing import restify
    
    class EmptyQualnameMock:
        __module__ = "torch.nn"
        __qualname__ = ""
    
    result = restify(EmptyQualnameMock)
    return result

def probe_08_mock_class_none_module():
    """O03: Handle mocked classes with None __module__"""
    from sphinx.util.typing import restify
    
    class NoneModuleMock:
        __module__ = None
        __qualname__ = "Module"
    
    result = restify(NoneModuleMock)
    return result

def probe_09_mock_class_none_qualname():
    """O03: Handle mocked classes with None __qualname__"""
    from sphinx.util.typing import restify
    
    class NoneQualnameMock:
        __module__ = "torch.nn"
        __qualname__ = None
    
    result = restify(NoneQualnameMock)
    return result

def probe_10_nested_mock_class():
    """O04: Nested mocked class should not break existing functionality"""
    from sphinx.util.typing import restify
    
    class OuterMock:
        __module__ = "torch.nn"
        __qualname__ = "Outer"
        
        class InnerMock:
            __module__ = "torch.nn"
            __qualname__ = "Outer.Inner"
    
    result = restify(OuterMock.InnerMock)
    return result

def probe_11_mock_class_with_special_chars():
    """O03: Mock class with special characters in module/name should be handled"""
    from sphinx.util.typing import restify
    
    class SpecialMock:
        __module__ = "torch.nn.utils"
        __qualname__ = "RNNCellBase"
    
    result = restify(SpecialMock)
    return result

def probe_12_mock_class_in_different_package():
    """O01: Mock class from different package (e.g., 'numpy') should be formatted correctly"""
    from sphinx.util.typing import restify
    
    class NumpyMock:
        __module__ = "numpy"
        __qualname__ = "ndarray"
        __display_name__ = "numpy.ndarray"
    
    result = restify(NumpyMock)
    return result

def probe_13_mock_class_with_underscore_module():
    """O03: Mock class with underscore in module name"""
    from sphinx.util.typing import restify
    
    class UnderscoreMock:
        __module__ = "torch._C"
        __qualname__ = "TensorBase"
    
    result = restify(UnderscoreMock)
    return result

def probe_14_mock_class_with_digit_module():
    """O03: Mock class with digit in module name"""
    from sphinx.util.typing import restify
    
    class DigitMock:
        __module__ = "torch.nn.functional"
        __qualname__ = "relu"
    
    result = restify(DigitMock)
    return result

def probe_15_mock_class_with_submodule():
    """O03: Mock class with deep submodule path"""
    from sphinx.util.typing import restify
    
    class SubmoduleMock:
        __module__ = "torch.nn.modules.activation"
        __qualname__ = "ReLU"
    
    result = restify(SubmoduleMock)
    return result

def probe_16_mock_class_with_alias():
    """O03: Mock class that might be aliased (should use actual module/qualname)"""
    from sphinx.util.typing import restify
    
    class AliasMock:
        __module__ = "torch.nn"
        __qualname__ = "Linear"
    
    result = restify(AliasMock)
    return result

def probe_17_mock_class_with_complex_qualname():
    """O03: Mock class with complex qualname (nested classes, generics)"""
    from sphinx.util.typing import restify
    
    class ComplexMock:
        __module__ = "torch.nn"
        __qualname__ = "Module.__init__"
    
    result = restify(ComplexMock)
    return result

def probe_18_mock_class_with_builtin_base():
    """PRESERVE: Mock class inheriting from builtin should preserve behavior"""
    from sphinx.util.typing import restify
    
    class BuiltinBaseMock(int):
        __module__ = "torch.nn"
        __qualname__ = "CustomInt"
    
    result = restify(BuiltinBaseMock)
    return result

def probe_19_mock_class_with_typing_base():
    """PRESERVE: Mock class with typing base should preserve behavior"""
    from sphinx.util.typing import restify
    from typing import Generic, TypeVar
    
    T = TypeVar('T')
    class TypingBaseMock(Generic[T]):
        __module__ = "torch.nn"
        __qualname__ = "GenericMock"
    
    result = restify(TypingBaseMock)
    return result

def probe_20_mock_class_with_no_module_attribute():
    """O03: Mock class missing __module__ attribute entirely"""
    from sphinx.util.typing import restify
    
    class NoModuleMock:
        __qualname__ = "Module"
    
    result = restify(NoModuleMock)
    return result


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
