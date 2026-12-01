"""
PROBES for the autodoc mock TypeError fix.

Each probe observes behavior without asserting. Probes are designed to distinguish
between patches A, B, C, D and the unchanged code by exercising scenarios where
they behave differently, especially around TypeVar handling in _make_subclass.
"""

def probe_01_typevar_module_concat():
    """O01 [A vs B vs C vs D]: _make_subclass with TypeVar as module parameter should not raise TypeError.
    Tests the core bug: concatenating TypeVar with string in __display_name__.
    Uses TypeVar from typing module as module argument (not name) to trigger the TypeError.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _make_subclass
    
    T = TypeVar('T')
    # This is the problematic call pattern: module=T (not name=T)
    # In unchanged code, this raises TypeError when building __display_name__
    try:
        cls = _make_subclass('Test', T)
        return {'display_name': getattr(cls, '__display_name__', None),
                'module': getattr(cls, '__module__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_02_string_module_preserve():
    """PRESERVE [all]: _make_subclass with string module should preserve existing behavior.
    Ensures normal string usage still works identically.
    """
    from sphinx.ext.autodoc.mock import _make_subclass
    
    cls = _make_subclass('Test', 'mymodule')
    return {'display_name': getattr(cls, '__display_name__', None),
            'module': getattr(cls, '__module__', None)}


def probe_03_typevar_name_concat():
    """O01 [A vs C vs D]: _make_subclass with TypeVar as name parameter should handle conversion.
    The bug report mentions TypeVar in module, but patches also handle name differently.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _make_subclass
    
    T = TypeVar('T')
    try:
        cls = _make_subclass(T, 'mymodule')
        return {'display_name': getattr(cls, '__display_name__', None),
                'module': getattr(cls, '__module__', None),
                'class_name': cls.__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_04_none_module_handling():
    """O01 [B]: _make_subclass with None module should handle gracefully (Patch B's explicit None check).
    Patch B has special None handling; others may crash or behave differently.
    """
    from sphinx.ext.autodoc.mock import _make_subclass
    
    try:
        cls = _make_subclass('Test', None)
        return {'display_name': getattr(cls, '__display_name__', None),
                'module': getattr(cls, '__module__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_05_repr_fallback():
    """O01 [B]: _make_subclass with unstr-able module should use repr fallback (Patch B's exception handling).
    Test with an object that raises in str() but works in repr().
    """
    from sphinx.ext.autodoc.mock import _make_subclass
    
    class Unstrable:
        def __str__(self):
            raise ValueError("no str")
        def __repr__(self):
            return "Unstrable()"
    
    try:
        cls = _make_subclass('Test', Unstrable())
        return {'display_name': getattr(cls, '__display_name__', None),
                'module': getattr(cls, '__module__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_06_mockobject_getattr_typevar():
    """O03 [A vs C vs D]: _MockObject.__getattr__ with TypeVar should not crash.
    This exercises the path through __getattr__ -> _make_subclass with TypeVar.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _MockObject
    
    T = TypeVar('T')
    mock = _MockObject()
    try:
        # This triggers __getattr__ which calls _make_subclass(T, mock.__display_name__)
        attr = getattr(mock, T)
        return {'type': type(attr).__name__,
                'display_name': getattr(attr, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_07_mockmodule_getattr_typevar():
    """O03 [A vs C vs D]: _MockModule.__getattr__ with TypeVar should not crash.
    Exercises the path through _MockModule.__getattr__ -> _make_subclass.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _MockModule
    
    T = TypeVar('T')
    mock_mod = _MockModule('testmod')
    try:
        attr = getattr(mock_mod, T)
        return {'type': type(attr).__name__,
                'display_name': getattr(attr, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_08_make_subclass_attributes():
    """O01 [C]: _make_subclass with attributes dict should preserve attributes correctly.
    Patch C changes the class name passed to type(), which could affect attribute handling.
    """
    from sphinx.ext.autodoc.mock import _make_subclass
    
    attrs = {'custom_attr': 42}
    try:
        cls = _make_subclass('Test', 'mymodule', attributes=attrs)
        return {'custom_attr': getattr(cls, 'custom_attr', None),
                'display_name': getattr(cls, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_09_mockobject_new_typevar():
    """O04 [A vs C vs D]: _MockObject.__new__ with TypeVar in args should not crash.
    Tests the __new__ path that calls _make_subclass with TypeVar.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _MockObject
    
    T = TypeVar('T')
    try:
        # This triggers the subclassing path in __new__
        cls = _MockObject.__new__(_MockObject, T, (_MockObject,), {})
        return {'type': type(cls).__name__,
                'display_name': getattr(cls, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_10_typevar_name_sanitization():
    """O01 [D]: _make_subclass with non-identifier TypeVar name should sanitize class name.
    Patch D sanitizes class names; others don't. Check if class name is sanitized.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _make_subclass
    
    T = TypeVar('T with spaces')
    try:
        cls = _make_subclass(T, 'mymodule')
        return {'class_name': cls.__name__,
                'display_name': getattr(cls, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_11_nested_typevar():
    """O01 [D]: _make_subclass with nested/complex TypeVar should handle recursion.
    Patch D has recursive tuple handling; others may fail on nested structures.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _make_subclass
    
    T = TypeVar('T')
    # Simulate a complex structure that might appear in generics
    complex_name = (T, 'int')
    try:
        cls = _make_subclass(complex_name, 'mymodule')
        return {'display_name': getattr(cls, '__display_name__', None),
                'class_name': cls.__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_12_mockobject_getitem_typevar():
    """O03 [A vs C vs D]: _MockObject.__getitem__ with TypeVar should not crash.
    Exercises the __getitem__ path that calls _make_subclass.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _MockObject
    
    T = TypeVar('T')
    mock = _MockObject()
    try:
        item = mock[T]
        return {'type': type(item).__name__,
                'display_name': getattr(item, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_13_string_identity_preserve():
    """PRESERVE [all]: _make_subclass with identical string inputs should produce identical results.
    Ensures no patch breaks basic string identity.
    """
    from sphinx.ext.autodoc.mock import _make_subclass
    
    cls1 = _make_subclass('Test', 'mymodule')
    cls2 = _make_subclass('Test', 'mymodule')
    return {'same_class': cls1 is cls2,
            'name1': cls1.__name__,
            'name2': cls2.__name__}


def probe_14_mockmodule_init_preserve():
    """PRESERVE [all]: _MockModule.__init__ should work with normal strings.
    Tests basic functionality that shouldn't change.
    """
    from sphinx.ext.autodoc.mock import _MockModule
    
    mod = _MockModule('test.module')
    return {'name': mod.__name__,
            'repr': repr(mod)}


def probe_15_mockobject_init_preserve():
    """PRESERVE [all]: _MockObject.__init__ should work normally.
    Basic functionality preservation test.
    """
    from sphinx.ext.autodoc.mock import _MockObject
    
    mock = _MockObject()
    return {'display_name': mock.__display_name__,
            'repr': repr(mock)}


def probe_16_typevar_covariant():
    """O03 [C]: _make_subclass with covariant TypeVar should handle __name__ attribute.
    Patch C explicitly checks isinstance(name, TypeVar) and uses __name__.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _make_subclass
    
    T = TypeVar('T', covariant=True)
    try:
        cls = _make_subclass(T, 'mymodule')
        return {'name_attr': getattr(T, '__name__', None),
                'display_name': getattr(cls, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_17_typevar_bound():
    """O03 [C]: _make_subclass with bound TypeVar should handle __name__.
    Similar to probe_16 but with bound TypeVar.
    """
    from typing import TypeVar
    from sphinx.ext.autodoc.mock import _make_subclass
    
    T = TypeVar('T', int, str)
    try:
        cls = _make_subclass(T, 'mymodule')
        return {'name_attr': getattr(T, '__name__', None),
                'display_name': getattr(cls, '__display_name__', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


def probe_18_mockobject_len_preserve():
    """PRESERVE [all]: _MockObject.__len__ should return 0 consistently.
    Basic behavior preservation.
    """
    from sphinx.ext.autodoc.mock import _MockObject
    
    mock = _MockObject()
    return {'len': len(mock)}


def probe_19_mockobject_contains_preserve():
    """PRESERVE [all]: _MockObject.__contains__ should return False consistently.
    Basic behavior preservation.
    """
    from sphinx.ext.autodoc.mock import _MockObject
    
    mock = _MockObject()
    return {'contains': 'test' in mock}


def probe_20_mockobject_iter_preserve():
    """PRESERVE [all]: _MockObject.__iter__ should return empty iterator.
    Basic behavior preservation.
    """
    from sphinx.ext.autodoc.mock import _MockObject
    
    mock = _MockObject()
    return {'iter_len': len(list(iter(mock)))}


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
