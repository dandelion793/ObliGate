def probe_01_arg_invariance():
    """O01: expr.func(*expr.args) == expr holds for any String instance"""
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
    return String('hello').text


def probe_04_str_conversion():
    """O03: str(String('hello')) == 'hello'"""
    from sympy.codegen.ast import String
    return str(String('hello'))


def probe_05_repr_string():
    """O03: repr(String('hello')) returns 'String('hello')'"""
    from sympy.codegen.ast import String
    return repr(String('hello'))


def probe_06_inheritance_token():
    """O04: String continues to inherit from Token"""
    from sympy.codegen.ast import String, Token
    return isinstance(String('test'), Token)


def probe_07_slots_definition():
    """O04: String maintains __slots__ = ('text',)"""
    from sympy.codegen.ast import String
    return String.__slots__


def probe_08_is_atom_property():
    """O05: String preserves is_Atom = True property"""
    from sympy.codegen.ast import String
    return String.is_Atom


def probe_09_args_empty_string():
    """O02 [A vs C]: String('').args should be ('',)"""
    from sympy.codegen.ast import String
    return String('').args


def probe_10_args_unicode_string():
    """O02 [A vs C]: String('αβγ').args should be ('αβγ',)"""
    from sympy.codegen.ast import String
    return String('αβγ').args


def probe_11_func_roundtrip():
    """O01 [A vs C]: String('test').func(*String('test').args) produces same type"""
    from sympy.codegen.ast import String
    expr = String('test')
    result = expr.func(*expr.args)
    return (type(result).__name__, result.text if hasattr(result, 'text') else None)


def probe_12_copy_method():
    """O01 [A vs C]: String('test').copy() should equal String('test')"""
    from sympy.codegen.ast import String
    expr = String('test')
    return expr.copy() == expr


def probe_13_hash_consistency():
    """PRESERVE: String('hello') hash should be consistent across patches"""
    from sympy.codegen.ast import String
    return hash(String('hello'))


def probe_14_equality_same_type():
    """PRESERVE: String('a') == String('a') should be True"""
    from sympy.codegen.ast import String
    return String('a') == String('a')


def probe_15_equality_different_text():
    """PRESERVE: String('a') == String('b') should be False"""
    from sympy.codegen.ast import String
    return String('a') == String('b')


def probe_16_getnewargs():
    """PRESERVE: String('x').__getnewargs__() should return ('x',)"""
    from sympy.codegen.ast import String
    return String('x').__getnewargs__()


def probe_17_hashable_content():
    """O01 [A vs C]: String('test')._hashable_content() should be ('test',)"""
    from sympy.codegen.ast import String
    return String('test')._hashable_content()


def probe_18_atoms_method():
    """PRESERVE: String('test').atoms() should return {String('test')}"""
    from sympy.codegen.ast import String
    return len(String('test').atoms())


def probe_19_matches_method():
    """O01 [B vs C]: String('test').matches(String('test')) should work without error"""
    from sympy.codegen.ast import String
    expr = String('test')
    try:
        result = expr.matches(expr)
        return result is not None or 'error'
    except Exception as e:
        return type(e).__name__


def probe_20_is_atom_in_atoms():
    """PRESERVE: String('x') should be included in atoms() call"""
    from sympy.codegen.ast import String
    # Check that String appears in atoms() result for itself
    s = String('x')
    atoms_set = s.atoms()
    return len(atoms_set) == 1 and isinstance(next(iter(atoms_set)), type(s))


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
