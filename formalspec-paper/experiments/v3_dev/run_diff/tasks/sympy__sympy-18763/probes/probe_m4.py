def probe_01_mul_subs_neg_expr():
    """O01: 3*Subs(-x+y, (x,), (1,)) should produce parenthesized inner expression.
    Returns the LaTeX string for this expression.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 3 * Subs(-x + y, (x,), (1,))
    return latex(expr)


def probe_02_simple_subs():
    """O02: Subs(x, (x,), (1,)) should remain unparenthesized.
    Returns the LaTeX string for this simple substitution.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(x, (x,), (1,))
    return latex(expr)


def probe_03_mul_precedence_consistency():
    """O03: _print_Subs should use PRECEDENCE["Mul"] for parenthesizing.
    This probe checks consistency by comparing with a known Mul-precedence construct: Derivative.
    Returns the precedence level used for Subs vs Derivative in parenthesize calls (indirectly via behavior).
    We observe whether Subs(-x+y) gets parenthesized like Derivative(-x+y) does in similar context.
    """
    from sympy import Subs, Derivative, latex
    from sympy.abc import x, y
    # Both should be parenthesized when multiplied, but we check base cases first
    # The key is that both should behave similarly under same precedence logic
    # We'll compare the raw _print behavior by constructing equivalent contexts
    # Since we can't call internal methods directly, we use the fact that
    # multiplication context reveals precedence handling
    subs_expr = Subs(-x + y, (x,), (1,))
    deriv_expr = Derivative(-x + y, x)
    # Multiply both by 3 to trigger parenthesization logic
    subs_mul = 3 * subs_expr
    deriv_mul = 3 * deriv_expr
    return (latex(subs_mul), latex(deriv_mul))


def probe_04_subs_addition():
    """O01: Subs(x+y, (x,), (1,)) in multiplication context should be parenthesized.
    Tests addition inside Subs.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 2 * Subs(x + y, (x,), (1,))
    return latex(expr)


def probe_05_subs_subtraction():
    """O01: Subs(x-y, (x,), (1,)) in multiplication context should be parenthesized.
    Tests subtraction inside Subs.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 2 * Subs(x - y, (x,), (1,))
    return latex(expr)


def probe_06_subs_single_atom():
    """PRESERVE: Subs(z, (x,), (1,)) where z is atomic should remain unparenthesized.
    Tests single symbol substitution.
    """
    from sympy import Subs, latex
    from sympy.abc import x, z
    expr = Subs(z, (x,), (1,))
    return latex(expr)


def probe_07_subs_number():
    """PRESERVE: Subs(5, (x,), (1,)) should remain unparenthesized (numbers don't need parens).
    Tests numeric substitution.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(5, (x,), (1,))
    return latex(expr)


def probe_08_subs_parenthesize_nested():
    """O01: Subs(x*(y+z), (x,), (1,)) should be parenthesized when multiplied.
    Tests nested multiplication inside Subs.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y, z
    expr = 2 * Subs(x * (y + z), (x,), (1,))
    return latex(expr)


def probe_09_subs_strict_true_effect():
    """O01 [B vs A]: strict=True vs strict=False difference.
    Tests whether strict=True causes different parenthesization for expressions
    that would not be parenthesized with strict=False (e.g., atoms or simple cases).
    Compares Subs(x, (x,), (1,)) behavior with and without strict flag (indirectly).
    Since we can't control strict flag externally, we observe if simple cases get over-parenthesized.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(x, (x,), (1,))
    return latex(expr)


def probe_10_subs_mul_precedence_import():
    """O03 [A vs B]: Patch A imports PRECEDENCE locally, Patch B uses existing import.
    This probe doesn't test behavior difference directly but verifies that PRECEDENCE is available
    in the printer context. We test by attempting to use it in a context that would fail if missing.
    Actually, since both patches work syntactically, we test the functional difference:
    Patch A uses default strict=False, Patch B uses strict=True.
    So this is really about strict behavior on edge cases.
    Test Subs(-1, (x,), (1,)) which has negative number - may trigger different behavior with strict.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = 2 * Subs(-1, (x,), (1,))
    return latex(expr)


def probe_11_subs_complex_expr():
    """O01: Subs(sin(x)+cos(y), (x,y), (1,2)) in multiplication context.
    Tests function application inside Subs.
    """
    from sympy import Subs, sin, cos, latex
    from sympy.abc import x, y
    expr = 2 * Subs(sin(x) + cos(y), (x, y), (1, 2))
    return latex(expr)


def probe_12_subs_multiplicative_identity():
    """PRESERVE: Subs(1*x, (x,), (1,)) should behave like Subs(x, (x,), (1,)) - no extra parens.
    Tests multiplicative identity doesn't force unnecessary parentheses.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(1 * x, (x,), (1,))
    return latex(expr)


def probe_13_subs_zero():
    """PRESERVE: Subs(0, (x,), (1,)) should remain unparenthesized.
    Tests zero substitution.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(0, (x,), (1,))
    return latex(expr)


def probe_14_subs_power():
    """O01: Subs(x**2, (x,), (1,)) in multiplication context should be parenthesized.
    Tests power inside Subs.
    """
    from sympy import Subs, latex
    from sympy.abc import x
    expr = 2 * Subs(x**2, (x,), (1,))
    return latex(expr)


def probe_15_subs_mul_vs_div():
    """O03 [D vs others]: Patch D adds Subs to PRECEDENCE_TRADITIONAL.
    This could affect precedence calculation for Subs itself in other contexts.
    Test precedence of Subs expression when used inside another operation that checks precedence.
    Since we can't call precedence() directly on Subs easily, we test through _needs_mul_brackets
    behavior by embedding Subs in a Mul with negative coefficient.
    """
    from sympy import Subs, latex, Mul
    from sympy.abc import x, y
    # Create -1 * Subs(...) and see if it gets brackets (which depends on precedence)
    # _needs_mul_brackets is called internally by printer for negative coefficients
    expr = Mul(-1, Subs(x + y, (x,), (1,)))
    return latex(expr)


def probe_16_subs_nested_subs():
    """O01: Nested Subs: Subs(Subs(x+y, (x,), (1,)), (y,), (2,)) should have inner properly parenthesized when multiplied.
    Tests nesting depth.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y
    inner = Subs(x + y, (x,), (1,))
    outer = Subs(inner, (y,), (2,))
    expr = 2 * outer
    return latex(expr)


def probe_17_subs_rational():
    """PRESERVE: Subs(Rational(1,2), (x,), (1,)) should remain unparenthesized.
    Tests rational number substitution.
    """
    from sympy import Subs, Rational, latex
    from sympy.abc import x
    expr = Subs(Rational(1, 2), (x,), (1,))
    return latex(expr)


def probe_18_subs_strict_true_required():
    """O01 [B vs A]: strict=True is required to parenthesize expressions like -x+y correctly.
    Test that without strict=True, -x+y might not be parenthesized when it should be.
    This probe compares the critical case that motivated the change.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 3 * Subs(-x + y, (x,), (1,))
    return latex(expr)


def probe_19_subs_mul_precedence_match():
    """O03: Verify Subs uses same precedence as other Mul-level constructs.
    Compare Subs(x+y) and Add(x,y) in same multiplication context - both should be parenthesized.
    """
    from sympy import Subs, Add, latex
    from sympy.abc import x, y
    subs_expr = 2 * Subs(x + y, (x,), (1,))
    add_expr = 2 * Add(x, y)
    return (latex(subs_expr), latex(add_expr))


def probe_20_subs_implicit_multiplication():
    """O01: Subs with implicit multiplication context: 3*Subs(x*y, (x,), (1,)).
    Tests multiplication inside Subs with implicit multiplication.
    """
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 3 * Subs(x * y, (x,), (1,))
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
