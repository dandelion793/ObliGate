import sys
from tempfile import TemporaryDirectory
from pathlib import Path

def probe_01_arg_invariance():
    """O01: expr.func(*expr.args) == expr holds for any String instance expr"""
    from sympy.codegen.ast import String
    expr = String('hello')
    return expr.func(*expr.args) == expr

def probe_02_args_contains_text():
    """O02: String('hello').args should be ('hello',)"""
    from sympy.codegen.ast import String
    return String('hello').args

def probe_03_text_attribute():
    """O03: String('hello').text == 'hello'"""
    from sympy.codegen.ast import String
    return String('hello').text == 'hello'

def probe_04_str_conversion():
    """O03: str(String('hello')) == 'hello'"""
    from sympy.codegen.ast import String
    return str(String('hello')) == 'hello'

def probe_05_repr_string():
    """O03: repr(String('hello')) returns 'String('hello')'"""
    from sympy.codegen.ast import String
    return repr(String('hello'))

def probe_06_inheritance_and_slots():
    """O04: String continues to inherit from Token and maintains __slots__ = ('text',)"""
    from sympy.codegen.ast import String, Token
    return (issubclass(String, Token) and 
            hasattr(String, '__slots__') and 
            String.__slots__ == ('text',))

def probe_07_is_atom_property():
    """O05: String preserves its current is_Atom = True property"""
    from sympy.codegen.ast import String
    return String.is_Atom

def probe_08_copy_method():
    """PRESERVE: String.copy() should work as expected (uses func(*args) internally)"""
    from sympy.codegen.ast import String
    expr = String('world')
    return expr.copy() == expr

def probe_09_getnewargs():
    """PRESERVE: String.__getnewargs__() should return expr.args"""
    from sympy.codegen.ast import String
    expr = String('test')
    return expr.__getnewargs__() == expr.args

def probe_10_hash_consistency():
    """PRESERVE: String instances with same text should have same hash"""
    from sympy.codegen.ast import String
    s1 = String('same')
    s2 = String('same')
    return hash(s1) == hash(s2)

def probe_11_equality():
    """PRESERVE: String instances with same text should be equal"""
    from sympy.codegen.ast import String
    s1 = String('equal')
    s2 = String('equal')
    return s1 == s2

def probe_12_inequality():
    """PRESERVE: String instances with different text should not be equal"""
    from sympy.codegen.ast import String
    s1 = String('first')
    s2 = String('second')
    return s1 != s2

def probe_13_basic_inheritance():
    """PRESERVE: String is a Basic subclass and supports basic operations"""
    from sympy.codegen.ast import String
    from sympy.core.basic import Basic
    expr = String('basic')
    return isinstance(expr, Basic) and hasattr(expr, 'args') and hasattr(expr, 'func')

def probe_14_token_subclass():
    """PRESERVE: String is a Token subclass and maintains Token behavior"""
    from sympy.codegen.ast import String, Token
    expr = String('token')
    return isinstance(expr, Token) and hasattr(expr, 'kwargs')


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
