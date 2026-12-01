"""
Behaviour probes for the Mod(3*i, 2) simplification change request.
Each probe observes; it never asserts.
"""

def probe_01_mod_3i_2_integer():
    """O01: Mod(3*i, 2) with integer i should simplify to Mod(i, 2)"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3 * i, 2)
    return str(result)


def probe_02_mod_5i_3_integer():
    """O01: Mod(5*i, 3) with integer i — edge case where coefficient mod modulus != 1"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(5 * i, 3)
    return str(result)


def probe_03_mod_6i_3_integer():
    """O01: Mod(6*i, 3) with integer i — coefficient divisible by modulus, should be 0"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(6 * i, 3)
    return str(result)


def probe_04_mod_3x_2_generic():
    """O01: Mod(3*x, 2) with generic (non-integer) symbol x — should remain unchanged"""
    from sympy import Symbol, Mod
    x = Symbol('x')
    result = Mod(3 * x, 2)
    return str(result)


def probe_05_mod_3i_6_integer():
    """O01: Mod(3*i, 6) with integer i — non-coprime coefficient and modulus edge case"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3 * i, 6)
    return str(result)


def probe_06_mod_7i_5_integer():
    """O01: Mod(7*i, 5) with integer i — another coprime coefficient case"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(7 * i, 5)
    return str(result)


def probe_07_distributive_mod_l_nonempty():
    """O02: Distributive simplification with non-empty mod_l — Mod(3*Mod(x,2), 2)"""
    from sympy import Symbol, Mod
    x = Symbol('x')
    result = Mod(3 * Mod(x, 2), 2)
    return str(result)


def probe_08_distributive_gcd_path():
    """O02: Distributive simplification via gcd path — Mod(3*i*x, 2*i*y) with integer i"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    x = Symbol('x')
    y = Symbol('y')
    result = Mod(3 * i * x, 2 * i * y)
    return str(result)


def probe_09_mod_4i_4():
    """O03: Mod(4*i, 4) with integer i should return 0"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(4 * i, 4)
    return str(result)


def probe_10_mod_2i_2():
    """O03: Mod(2*i, 2) with integer i should return 0"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(2 * i, 2)
    return str(result)


def probe_11_test_file_assertion():
    """O04: Check test_arit.py contains the assertion Mod(3*i, 2) == Mod(i, 2)"""
    import os
    import sympy
    test_path = os.path.join(
        os.path.dirname(sympy.__file__), 'core', 'tests', 'test_arit.py'
    )
    with open(test_path, 'r') as f:
        content = f.read()
    return "Mod(3*i, 2)" in content and "Mod(i, 2)" in content


def probe_12_add_branch():
    """PRESERVE: Add branch — Mod(Mod(x,n) + Mod(y,n), n) should simplify to Mod(x+y, n)"""
    from sympy import Symbol, Mod
    x = Symbol('x')
    y = Symbol('y')
    n = Symbol('n', positive=True, integer=True)
    result = Mod(Mod(x, n) + Mod(y, n), n)
    return str(result)


def probe_13_denesting():
    """PRESERVE: Denesting — Mod(Mod(x, 3), 2) should simplify to Mod(x, 2)"""
    from sympy import Symbol, Mod
    x = Symbol('x')
    result = Mod(Mod(x, 3), 2)
    return str(result)


def probe_14_numeric():
    """PRESERVE: Numeric evaluation — Mod(7, 3) should return 1"""
    from sympy import Mod
    result = Mod(7, 3)
    return int(result)


def probe_15_gcd_extraction():
    """PRESERVE: GCD extraction — Mod(2*x, 2*y) should simplify via gcd"""
    from sympy import Symbol, Mod
    x = Symbol('x')
    y = Symbol('y')
    result = Mod(2 * x, 2 * y)
    return str(result)


def probe_16_negative_mod():
    """PRESERVE: Python-convention negative modulo — Mod(-7, 3) should return 2"""
    from sympy import Mod
    result = Mod(-7, 3)
    return int(result)


def probe_17_mod_i_1():
    """PRESERVE: Mod(i, 1) with integer i should return 0"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(i, 1)
    return str(result)


def probe_18_substitution_verify():
    """O01: Verify Mod(3*i, 2) gives correct numeric value after substituting i=5 (3*5=15, 15%2=1)"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3 * i, 2)
    numeric = result.subs(i, 5)
    return str(numeric)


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
