def probe_01_classmethod_property_docstring():
    """PRESERVE: Regular @property methods have accessible __doc__"""
    class TestClass:
        @property
        def prop(self):
            """Regular property docstring"""
            return 42
    return TestClass.prop.__doc__


def probe_02_classmethod_docstring():
    """PRESERVE: Regular @classmethod methods have accessible __doc__"""
    class TestClass:
        @classmethod
        def cls_method(cls):
            """Class method docstring"""
            return 42
    return TestClass.cls_method.__doc__


def probe_03_classmethod_property_type():
    """O03: @classmethod @property returns property object type in Python <3.9"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return 42
    return type(TestClass.cls_prop).__name__


def probe_04_classmethod_property_doc_access():
    """O03: @classmethod @property __doc__ accessibility varies by Python version"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return 42
    try:
        return getattr(TestClass.cls_prop, '__doc__', None)
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_05_classmethod_property_wrapped_attr():
    """O03: @classmethod @property has __wrapped__ attribute in Python >=3.10"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return 42
    return hasattr(TestClass.cls_prop, '__wrapped__')


def probe_06_classmethod_property_module_attr():
    """O03: @classmethod @property has __module__ attribute in Python >=3.10"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return 42
    return hasattr(TestClass.cls_prop, '__module__')


def probe_07_classmethod_property_name_attr():
    """O03: @classmethod @property has __name__ attribute in Python >=3.10"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return 42
    return hasattr(TestClass.cls_prop, '__name__')


def probe_08_classmethod_property_qualname_attr():
    """O03: @classmethod @property has __qualname__ attribute in Python >=3.10"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return 42
    return hasattr(TestClass.cls_prop, '__qualname__')


def probe_09_classmethod_property_annotations():
    """O03: @classmethod @property has __annotations__ attribute in Python >=3.10"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls) -> str:
            """Class property docstring"""
            return "test"
    return hasattr(TestClass.cls_prop, '__annotations__')


def probe_10_classmethod_property_call_result():
    """PRESERVE: @classmethod @property callable behavior"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return "result"
    # Try to call it like a classmethod (should work in >=3.9)
    try:
        return TestClass.cls_prop
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_11_abstract_classmethod_property():
    """O03: Abstract @classmethod @property behavior"""
    from abc import ABC, abstractmethod
    class TestAbstractClass(ABC):
        @classmethod
        @property
        @abstractmethod
        def abstract_cls_prop(cls):
            """Abstract class property docstring"""
            pass
    return type(TestAbstractClass.abstract_cls_prop).__name__


def probe_12_classmethod_property_inheritance():
    """O03: @classmethod @property inheritance behavior"""
    class Base:
        @classmethod
        @property
        def base_prop(cls):
            """Base class property docstring"""
            return "base"
    
    class Derived(Base):
        pass
    
    return hasattr(Derived.base_prop, '__doc__')


def probe_13_staticmethod_property_compatibility():
    """PRESERVE: @staticmethod @property behavior for comparison"""
    class TestClass:
        @staticmethod
        @property
        def static_prop():
            """Static property docstring"""
            return 42
    return type(TestClass.static_prop).__name__


def probe_14_classmethod_property_descriptor_protocol():
    """O03: @classmethod @property implements descriptor protocol"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return "value"
    
    obj = TestClass()
    try:
        # Check if it behaves like a descriptor (has __get__)
        has_get = hasattr(TestClass.cls_prop, '__get__')
        # Try to access via descriptor protocol
        try:
            result = TestClass.cls_prop.__get__(None, TestClass)
            return {'has_get': has_get, 'get_result_type': type(result).__name__}
        except Exception:
            return {'has_get': has_get, 'get_failed': True}
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_15_classmethod_property_direct_access():
    """O03: Direct access to @classmethod @property on class"""
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring"""
            return "direct"
    
    try:
        # Access directly on class (not instance)
        return TestClass.cls_prop
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
