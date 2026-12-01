"""
Behaviour probes for the Subs LaTeX parenthesization change request.
Each probe observes; it never asserts.
"""

def probe_01_latex_subs_add_inner():
    """O01: LaTeX of Subs with Add inner expression should parenthesize"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    result = latex(Subs(-x + y, (x,), (1,)))
    return result


def probe_02_latex_3mul_subs_add():
    """O01: LaTeX of 3*Subs(-x+y, (x,), (1,)) - the motivating example"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    result = latex(3 * Subs(-x + y, (x,), (1,)))
    return result


def probe_03_latex_subs_mul_inner():
    """O01: LaTeX of Subs with Mul inner expression (precedence == Mul, strict boundary)"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    result = latex(Subs(x * y, (x,), (1,)))
    return result


def probe_04_latex_subs_neg_coeff_mul():
    """O01: LaTeX of Subs with -x inner expression (Mul with negative coefficient)"""
    from sympy import Subs, latex
    from sympy.abc import x
    result = latex(Subs(-x, (x,), (1,)))
    return result


def probe_05_latex_subs_symbol_inner():
    """O02: LaTeX of Subs with single symbol should not parenthesize"""
    from sympy import Subs, latex
    from sympy.abc import x
    result = latex(Subs(x, (x,), (1,)))
    return result


def probe_06_latex_subs_pow_inner():
    """O02: LaTeX of Subs with Pow inner expression should not parenthesize"""
    from sympy import Subs, latex
    from sympy.abc import x
    result = latex(Subs(x ** 2, (x,), (1,)))
    return result


def probe_07_latex_subs_positive_number():
    """O02: LaTeX of Subs with positive number (Atom) should not parenthesize"""
    from sympy import Subs, latex, S
    from sympy.abc import x
    result = latex(Subs(S(5), (x,), (1,)))
    return result


def probe_08_latex_subs_negative_atom():
    """PRESERVE: LaTeX of Subs with negative integer (Atom, high precedence)"""
    from sympy import Subs, latex, S
    from sympy.abc import x
    result = latex(Subs(S(-3), (x,), (1,)))
    return result


def probe_09_pretty_subs_add():
    """O03: Pretty printer for Subs with Add should remain unchanged"""
    from sympy import Subs, pretty
    from sympy.abc import x, y
    result = pretty(Subs(-x + y, (x,), (1,)))
    return result


def probe_10_pretty_subs_symbol():
    """O03: Pretty printer for Subs with symbol should remain unchanged"""
    from sympy import Subs, pretty
    from sympy.abc import x
    result = pretty(Subs(x, (x,), (1,)))
    return result


def probe_11_str_subs_add():
    """O04: String printer for Subs with Add should remain unchanged"""
    from sympy import Subs, sstr
    from sympy.abc import x, y
    result = sstr(Subs(-x + y, (x,), (1,)))
    return result


def probe_12_str_subs_symbol():
    """O04: String printer for Subs with symbol should remain unchanged"""
    from sympy import Subs, sstr
    from sympy.abc import x
    result = sstr(Subs(x, (x,), (1,)))
    return result


def probe_13_latex_subs_multiple_vars():
    """PRESERVE: LaTeX of Subs with multiple substitution variables"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    result = latex(Subs(x + y, (x, y), (1, 2)))
    return result


def probe_14_latex_subs_function_inner():
    """PRESERVE: LaTeX of Subs with function expression (high precedence)"""
    from sympy import Subs, latex, Function
    from sympy.abc import x
    f = Function('f')
    result = latex(Subs(f(x), (x,), (1,)))
    return result


def probe_15_pretty_subs_mul():
    """PRESERVE: Pretty printer for Subs with Mul should remain unchanged"""
    from sympy import Subs, pretty
    from sympy.abc import x, y
    result = pretty(Subs(x * y, (x,), (1,)))
    return result


def probe_16_str_subs_mul():
    """PRESERVE: String printer for Subs with Mul should remain unchanged"""
    from sympy import Subs, sstr
    from sympy.abc import x, y
    result = sstr(Subs(x * y, (x,), (1,)))
    return result


def probe_17_latex_3mul_subs_mul():
    """O01: LaTeX of 3*Subs(x*y, (x,), (1,)) - Mul context with Mul inner"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    result = latex(3 * Subs(x * y, (x,), (1,)))
    return result


def probe_18_latex_subs_complex_add():
    """O01: LaTeX of Subs with complex Add (x*y + z) inner expression"""
    from sympy import Subs, latex
    from sympy.abc import x, y, z
    result = latex(Subs(x * y + z, (x,), (1,)))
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
