import sys

def probe_01_nested_fraction_str():
    """O02: Parse nested fraction and return string representation of result.
    Tests whether the parsed expression has correct bracketing in string form.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return str(expr)

def probe_02_nested_fraction_srepr():
    """O02: Parse nested fraction and return srepr for structural comparison.
    Tests internal structure differences that affect bracketing behavior.
    """
    from sympy.parsing.latex import parse_latex
    from sympy import srepr
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return srepr(expr)

def probe_03_simple_fraction():
    """O03: Parse simple fraction \\frac{a}{b} and return string representation.
    PRESERVE: Must continue to produce correct results for simple fractions.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b}")
    return str(expr)

def probe_04_differential_fraction():
    """O04: Parse differential fraction \\frac{d}{dx} and return string representation.
    PRESERVE: Must continue to handle differential fractions correctly.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{d}{dx}")
    return str(expr)

def probe_05_partial_derivative():
    """O05: Parse partial derivative \\frac{\\partial f}{\\partial x} and return string representation.
    PRESERVE: Must continue to handle partial derivative fractions correctly.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\partial f}{\\partial x}")
    return str(expr)

def probe_06_nested_fraction_equality():
    """O02 [A vs B vs C vs D]: Parse nested fraction and test equality with expected expression.
    Tests mathematical equivalence, which may differ between patches due to bracketing changes.
    """
    from sympy.parsing.latex import parse_latex
    from sympy import symbols, simplify
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    a, b, c = symbols('a b c')
    expected = ((a**3 + b)/c)/(1/(c**2))
    return simplify(expr - expected) == 0

def probe_07_nested_fraction_simplify():
    """O02 [A vs B vs C vs D]: Parse nested fraction and return simplified form.
    Different bracketing approaches may affect simplification behavior.
    """
    from sympy.parsing.latex import parse_latex
    from sympy import simplify
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return str(simplify(expr))

def probe_08_nested_fraction_args():
    """O02 [A vs B vs C vs D]: Parse nested fraction and return args tuple length.
    Structural differences in Mul/Pow construction affect argument count.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return len(expr.args)

def probe_09_nested_fraction_func():
    """O02 [A vs B vs C vs D]: Parse nested fraction and return function type.
    Different implementations may use different expression types (Mul vs Pow).
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return type(expr).__name__

def probe_10_fraction_with_number():
    """O03 [A vs B vs C vs D]: Parse fraction with number numerator \\frac{2}{x}.
    Tests interaction between numeric constants and bracketing logic.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{2}{x}")
    return str(expr)

def probe_11_fraction_with_power():
    """O03 [A vs B vs C vs D]: Parse fraction with power denominator \\frac{a}{x^2}.
    Tests how different patches handle powers in denominators.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{x^2}")
    return str(expr)

def probe_12_nested_fraction_precedence():
    """O02 [A vs B vs C vs D]: Parse nested fraction and check if it contains nested Pow.
    Tests whether denominator is properly wrapped as Pow with negative exponent.
    """
    from sympy.parsing.latex import parse_latex
    from sympy import Pow
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    # Count nested Pow objects in the expression tree
    def count_pow_nodes(e):
        count = 0
        if isinstance(e, Pow):
            count += 1
        if hasattr(e, 'args'):
            for arg in e.args:
                count += count_pow_nodes(arg)
        return count
    return count_pow_nodes(expr)

def probe_13_fraction_with_complex_numerator():
    """O02 [A vs B vs C vs D]: Parse fraction with complex numerator \\frac{a+b+c}{d}.
    Tests bracketing behavior with multi-term numerators.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a+b+c}{d}")
    return str(expr)

def probe_14_fraction_with_complex_denominator():
    """O02 [A vs B vs C vs D]: Parse fraction with complex denominator \\frac{a}{b+c+d}.
    Tests bracketing behavior with multi-term denominators.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b+c+d}")
    return str(expr)

def probe_15_nested_fraction_structure():
    """O02 [A vs B vs C vs D]: Parse nested fraction and return structural signature.
    Returns tuple of (func_name, arg_count, first_arg_func, second_arg_func) for comparison.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    func_name = type(expr).__name__
    arg_count = len(expr.args) if hasattr(expr, 'args') else 0
    first_arg_func = type(expr.args[0]).__name__ if arg_count > 0 else None
    second_arg_func = type(expr.args[1]).__name__ if arg_count > 1 else None
    return (func_name, arg_count, first_arg_func, second_arg_func)

def probe_16_fraction_with_fraction_denominator():
    """O02 [A vs B vs C vs D]: Parse \\frac{a}{\\frac{b}{c}} to test simple nested case.
    Simpler than the main test case but reveals bracketing differences.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\frac{b}{c}}")
    return str(expr)

def probe_17_fraction_with_fraction_numerator():
    """O02 [A vs B vs C vs D]: Parse \\frac{\\frac{a}{b}}{c} to test numerator nesting.
    Tests whether numerator bracketing is affected by the change.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a}{b}}{c}")
    return str(expr)

def probe_18_fraction_with_one_numerator():
    """O01 [A vs B vs C vs D]: Parse \\frac{1}{x} to test special case handling.
    Tests whether the 'expr_top == 1' optimization is preserved or changed.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{1}{x}")
    return str(expr)

def probe_19_fraction_with_minus_one_numerator():
    """O01 [A vs B vs C vs D]: Parse \\frac{-1}{x} to test negative constant handling.
    Tests interaction between sign handling and bracketing logic.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{-1}{x}")
    return str(expr)

def probe_20_fraction_with_pi():
    """PRESERVE: Parse \\frac{\\pi}{2} to test symbolic constant handling.
    Tests that mathematical constants are handled correctly across all patches.
    """
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\pi}{2}")
    return str(expr)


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
