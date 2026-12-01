"""
PROBES for the autodoc mock generic-typed classes fix.

Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
They exercise concrete scenarios through public API and return plain data (no exceptions caught).
"""

def probe_01_make_subclass_with_string_module():
    """O01: _make_subclass with string module parameter should concatenate normally"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", "mymodule")
    return cls.__display_name__


def probe_02_make_subclass_with_typevar_module():
    """O01: _make_subclass with TypeVar module should convert to string before concatenation"""
    from sphinx.ext.autodoc.mock import _make_subclass
    from typing import TypeVar
    t = TypeVar("T")
    # This should not raise TypeError; returns class with display_name like "<class '...'>.Test"
    cls = _make_subclass("Test", t)
    return cls.__display_name__


def probe_03_make_subclass_with_none_module():
    """O01: _make_subclass with None module should convert to string before concatenation"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", None)
    return cls.__display_name__


def probe_04_make_subclass_with_int_module():
    """O01: _make_subclass with int module should convert to string before concatenation"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", 42)
    return cls.__display_name__


def probe_05_make_subclass_with_list_module():
    """O01: _make_subclass with list module should convert to string before concatenation"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", ["a", "b"])
    return cls.__display_name__


def probe_06_make_subclass_preserves_superclass():
    """O02: _make_subclass preserves superclass when module is string"""
    from sphinx.ext.autodoc.mock import _make_subclass, _MockObject
    cls = _make_subclass("Test", "mymodule", superclass=_MockObject)
    return issubclass(cls, _MockObject)


def probe_07_make_subclass_preserves_attributes():
    """O02: _make_subclass preserves attributes dict when module is string"""
    from sphinx.ext.autodoc.mock import _make_subclass
    attrs = {"custom_attr": 42}
    cls = _make_subclass("Test", "mymodule", attributes=attrs)
    return cls.custom_attr


def probe_08_mockobject_new_with_string_module():
    """O04: _MockObject.__new__ with string module names works as before"""
    from sphinx.ext.autodoc.mock import _MockObject
    # Trigger subclassing path: args[0]=name, args[1]=(superclass,), args[2]={}
    # We'll use a simple case that exercises __new__ logic without requiring full setup
    # Instead, test basic instantiation which uses __new__ and doesn't trigger subclassing
    obj = _MockObject()
    return hasattr(obj, '__display_name__')


def probe_09_mockobject_getattr_with_string():
    """O05: _MockObject.__getattr__ returns _MockObject instance with correct display_name"""
    from sphinx.ext.autodoc.mock import _MockObject
    obj = _MockObject()
    attr_obj = obj.some_attr
    return attr_obj.__display_name__


def probe_10_mockmodule_getattr_with_string():
    """O06: _MockModule.__getattr__ returns _MockObject instance with correct display_name"""
    from sphinx.ext.autodoc.mock import _MockModule
    mod = _MockModule("testmod")
    attr_obj = mod.some_attr
    return attr_obj.__display_name__


def probe_11_generic_typevar_integration():
    """O03: Generic-typed classes (TypeVar usage) do not cause TypeError in _make_subclass"""
    from sphinx.ext.autodoc.mock import _make_subclass
    from typing import TypeVar
    T = TypeVar('T')
    # This simulates the failing scenario from the bug report
    # Should not raise TypeError
    cls = _make_subclass("GenericClass", T)
    return cls.__module__


def probe_12_make_subclass_module_attribute():
    """PRESERVE: _make_subclass sets __module__ attribute correctly for string input"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", "mymodule")
    return cls.__module__


def probe_13_make_subclass_display_name_format():
    """PRESERVE: _make_subclass __display_name__ format is 'module.name' for string input"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("MyClass", "pkg.mod")
    return cls.__display_name__


def probe_14_mockobject_repr():
    """PRESERVE: _MockObject.__repr__ returns __display_name__"""
    from sphinx.ext.autodoc.mock import _MockObject
    obj = _MockObject()
    return repr(obj)


def probe_15_mockmodule_repr():
    """PRESERVE: _MockModule.__repr__ returns __name__"""
    from sphinx.ext.autodoc.mock import _MockModule
    mod = _MockModule("test.module")
    return repr(mod)


def probe_16_mockobject_getattr_chain():
    """PRESERVE: _MockObject.__getattr__ chaining works (attr1.attr2)"""
    from sphinx.ext.autodoc.mock import _MockObject
    obj = _MockObject()
    chained = obj.attr1.attr2
    return chained.__display_name__


def probe_17_mockmodule_getattr_chain():
    """PRESERVE: _MockModule.__getattr__ chaining works (attr1.attr2)"""
    from sphinx.ext.autodoc.mock import _MockModule
    mod = _MockModule("testmod")
    chained = mod.attr1.attr2
    return chained.__display_name__


def probe_18_make_subclass_with_empty_string():
    """O02: _make_subclass with empty string module preserves behavior"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", "")
    return cls.__display_name__


def probe_19_make_subclass_with_unicode_string():
    """O02: _make_subclass with unicode string module preserves behavior"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", "café")
    return cls.__display_name__


def probe_20_make_subclass_with_bytes_module():
    """O01: _make_subclass with bytes module converts to string before concatenation"""
    from sphinx.ext.autodoc.mock import _make_subclass
    cls = _make_subclass("Test", b"mymodule")
    return cls.__display_name__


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
