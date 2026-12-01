import tempfile
import os
from sympy import Subs, latex
from sympy.abc import x, y


def probe_01_subs_neg_expr():
    """O01: 3*Subs(-x+y, (x,), (1,)) should produce LaTeX with parenthesized expression"""
    expr = 3 * Subs(-x + y, (x,), (1,))
    return latex(expr)


def probe_02_subs_simple_expr():
    """PRESERVE: Subs(x, (x,), (1,)) should still produce LaTeX without unnecessary parentheses"""
    expr = Subs(x, (x,), (1,))
    return latex(expr)


def probe_03_subs_add_expr():
    """O01: Subs(x+y, (x,), (1,)) should be parenthesized when multiplied"""
    expr = 2 * Subs(x + y, (x,), (1,))
    return latex(expr)


def probe_04_subs_mul_expr():
    """O01: Subs(x*y, (x,), (1,)) should be parenthesized when multiplied by a coefficient"""
    expr = 5 * Subs(x * y, (x,), (1,))
    return latex(expr)


def probe_05_subs_nested_expr():
    """O01: Subs(-x-y, (x,), (1,)) should be parenthesized when multiplied"""
    expr = 3 * Subs(-x - y, (x,), (1,))
    return latex(expr)


def probe_06_subs_parenthesize_consistency():
    """O03: Uses same precedence level (PRECEDENCE["Mul"]) as other similar constructs"""
    # This probe observes whether the behavior is consistent with Mul precedence
    # by checking that expressions that would normally need parentheses at Mul level
    # are indeed parenthesized in Subs context
    from sympy.printing.precedence import PRECEDENCE
    from sympy import Add
    # We can't directly test precedence logic, but we observe the effect:
    # An Add expression inside Subs should be parenthesized when multiplied
    expr = 2 * Subs(x + 1, (x,), (1,))
    return latex(expr)


def probe_07_subs_no_parenthesis_needed():
    """PRESERVE: Subs with atomic expression should not get unnecessary parentheses"""
    expr = Subs(1, (x,), (1,))
    return latex(expr)


def probe_08_subs_coefficient_multiplication():
    """O01: Verify the specific example from the change request works correctly"""
    expr = 3 * Subs(-x + y, (x,), (1,))
    return latex(expr)


def probe_09_subs_simple_var():
    """PRESERVE: Simple variable substitution without multiplication"""
    expr = Subs(y, (x,), (1,))
    return latex(expr)


def probe_10_subs_with_constant():
    """PRESERVE: Subs with constant expression should remain unchanged"""
    expr = Subs(5, (x,), (1,))
    return latex(expr)


def probe_11_subs_mul_precedence_consistency():
    """O03: Confirm consistency with Mul precedence by testing similar cases"""
    # Test that the same precedence logic applies as in regular Mul contexts
    # For example, an Add inside a Mul gets parentheses, so should Add inside Subs when multiplied
    expr = Subs(x + y, (x,), (1,))
    multiplied = 2 * expr
    return latex(multiplied)


def probe_12_subs_negative_coefficient():
    """O01: Negative coefficient should also trigger parenthesization"""
    expr = -2 * Subs(-x + y, (x,), (1,))
    return latex(expr)


def probe_13_subs_preserve_simple_case():
    """PRESERVE: The exact simple case mentioned: Subs(x, (x,), (1,))"""
    expr = Subs(x, (x,), (1,))
    return latex(expr)


def probe_14_subs_mul_level_precedence():
    """O03: Uses PRECEDENCE["Mul"] specifically, not other precedence levels"""
    # We observe the behavior by testing what gets parenthesized vs not
    # At Mul precedence, Add should be parenthesized but Mul should not need extra
    expr = 3 * Subs(x * y + z, (x,), (1,))
    return latex(expr)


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
