def probe_01_arg_invariance_holds():
    """O01: String in sympy/codegen/ast.py should support argument invariance such that expr.func(*expr.args) == expr holds for any String instance expr"""
    from sympy.codegen.ast import String
    s = String('hello')
    reconstructed = s.func(*s.args)
    return s == reconstructed

def probe_02_args_contains_text():
    """O02: String in sympy/codegen/ast.py should have text included in its args property (so String('hello').args should be ('hello',))"""
    from sympy.codegen.ast import String
    s = String('hello')
    return s.args

def probe_03_text_attribute_preserved():
    """O03: String in sympy/codegen/ast.py should maintain its current behavior for all existing use cases, including String('hello').text == 'hello'"""
    from sympy.codegen.ast import String
    s = String('hello')
    return s.text

def probe_04_str_conversion_preserved():
    """O03: String in sympy/codegen/ast.py should maintain its current behavior for all existing use cases, including str(String('hello')) == 'hello'"""
    from sympy.codegen.ast import String
    s = String('hello')
    return str(s)

def probe_05_repr_preserved():
    """O03: String in sympy/codegen/ast.py should maintain its current behavior for all existing use cases, including repr(String('hello')) returning 'String('hello')'"""
    from sympy.codegen.ast import String
    s = String('hello')
    return repr(s)

def probe_06_empty_string_args():
    """O02: String with empty string should have args as ('',)"""
    from sympy.codegen.ast import String
    s = String('')
    return s.args

def probe_07_whitespace_string_args():
    """O02: String with whitespace should have args preserving whitespace"""
    from sympy.codegen.ast import String
    s = String('  \t\n  ')
    return s.args

def probe_08_inheritance_from_token():
    """O04: String in sympy/codegen/ast.py should continue to inherit from Token"""
    from sympy.codegen.ast import String, Token
    return issubclass(String, Token)

def probe_09_slots_definition():
    """O04: String in sympy/codegen/ast.py should maintain its current __slots__ = ('text',) definition"""
    from sympy.codegen.ast import String
    return String.__slots__

def probe_10_is_atom_property():
    """O05: String in sympy/codegen/ast.py should preserve its current is_Atom = True property"""
    from sympy.codegen.ast import String
    s = String('test')
    return s.is_Atom

def probe_11_copy_method_works():
    """PRESERVE: String.copy() should work and return equivalent object (inherited from Basic)"""
    from sympy.codegen.ast import String
    s = String('test')
    copied = s.copy()
    return s == copied and type(copied) is type(s)

def probe_12_hash_consistency():
    """PRESERVE: String instances with same text should have same hash"""
    from sympy.codegen.ast import String
    s1 = String('test')
    s2 = String('test')
    return hash(s1) == hash(s2)

def probe_13_equality_works():
    """PRESERVE: String equality should work correctly between identical instances"""
    from sympy.codegen.ast import String
    s1 = String('test')
    s2 = String('test')
    s3 = String('other')
    return (s1 == s2, s1 == s3)

def probe_14_getnewargs_returns_args():
    """PRESERVE: String.__getnewargs__() should return args tuple"""
    from sympy.codegen.ast import String
    s = String('test')
    return s.__getnewargs__()

def probe_15_basic_inheritance():
    """PRESERVE: String should inherit from Basic"""
    from sympy.codegen.ast import String
    from sympy.core.basic import Basic
    return issubclass(String, Basic)

def probe_16_args_length():
    """O02: String.args should be a tuple of length 1"""
    from sympy.codegen.ast import String
    s = String('test')
    return len(s.args)

def probe_17_args_element_type():
    """O02: String.args[0] should be the string text (not wrapped or transformed)"""
    from sympy.codegen.ast import String
    s = String('test')
    return type(s.args[0]), s.args[0]

def probe_18_func_attribute():
    """PRESERVE: String.func should be the String class itself"""
    from sympy.codegen.ast import String
    s = String('test')
    return s.func is String

def probe_19_none_text_handling():
    """O02/O03: String(None) should not be allowed (should raise TypeError) - testing error path"""
    from sympy.codegen.ast import String
    try:
        s = String(None)
        return "no_exception"
    except Exception as e:
        return type(e).__name__

def probe_20_unicode_string():
    """O02/O03: String with unicode characters should preserve them in args"""
    from sympy.codegen.ast import String
    s = String('café naïve')
    return s.args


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
