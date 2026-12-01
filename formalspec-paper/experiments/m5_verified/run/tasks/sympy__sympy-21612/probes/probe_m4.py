def probe_01_fraction_nested_denominator():
    """PRESERVE: Basic nested fraction parsing returns a Mul with Pow(-1) structure"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    # Observe structure: should be Mul(lhs, Pow(rhs, -1)) where rhs is the full denominator expression
    return type(expr).__name__, str(expr)


def probe_02_fraction_simple():
    """PRESERVE: Simple fraction parsing yields expected Mul(Pow) form"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b}")
    return type(expr).__name__, str(expr)


def probe_03_fraction_deeply_nested():
    """O03: Deeply nested fraction: \\frac{\\frac{\\frac{a}{b}}{c}}{d} preserves grouping in denominator"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{\\frac{a}{b}}{c}}{d}")
    return str(expr)


def probe_04_fraction_nested_numerator():
    """O03: Nested numerator only: \\frac{\\frac{a}{b}}{c} — denominator is atomic, no bracketing issue"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a}{b}}{c}")
    return str(expr)


def probe_05_fraction_nested_denominator_only():
    """O03: Nested denominator only: \\frac{a}{\\frac{b}{c}} — critical case: must not drop brackets around b/c"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\frac{b}{c}}")
    return str(expr)


def probe_06_fraction_three_level_denom():
    """O03: Three-level denominator: \\frac{x}{\\frac{\\frac{y}{z}}{w}} — tests associativity preservation"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{x}{\\frac{\\frac{y}{z}}{w}}")
    return str(expr)


def probe_07_fraction_mixed_nested():
    """O03: Mixed nesting: \\frac{\\frac{a}{b} + c}{\\frac{d}{e} - f} — denominator contains operator"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a}{b} + c}{\\frac{d}{e} - f}")
    return str(expr)


def probe_08_fraction_with_powers():
    """O03: Fraction with powers in denominator: \\frac{1}{\\frac{x^2}{y^3}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{1}{\\frac{x^2}{y^3}}")
    return str(expr)


def probe_09_fraction_with_addition_in_denom():
    """O03: Denominator contains addition: \\frac{a}{\\frac{b}{c} + d}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\frac{b}{c} + d}")
    return str(expr)


def probe_10_fraction_with_subtraction_in_denom():
    """O03: Denominator contains subtraction: \\frac{a}{\\frac{b}{c} - d}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\frac{b}{c} - d}")
    return str(expr)


def probe_11_fraction_zero_numerator():
    """PRESERVE: Zero numerator in nested fraction: \\frac{0}{\\frac{a}{b}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{0}{\\frac{a}{b}}")
    return str(expr)


def probe_12_fraction_one_numerator():
    """PRESERVE: Numerator 1 in nested fraction: \\frac{1}{\\frac{a}{b}} → should yield b/a, not 1/a/b"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{1}{\\frac{a}{b}}")
    return str(expr)


def probe_13_fraction_literal_numbers():
    """PRESERVE: Literal numbers only: \\frac{\\frac{2+3}{4}}{\\frac{1}{5}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{2+3}{4}}{\\frac{1}{5}}")
    return str(expr)


def probe_14_fraction_symbolic_with_subscripts():
    """O03: Subscripted symbols in nested fraction: \\frac{\\frac{a_i}{b_j}}{\\frac{c_k}{d_l}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a_i}{b_j}}{\\frac{c_k}{d_l}}")
    return str(expr)


def probe_15_fraction_with_parentheses_in_input():
    """PRESERVE: Input with explicit parentheses: \\frac{(\\frac{a}{b})}{(\\frac{c}{d})}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{(\\frac{a}{b})}{(\\frac{c}{d})}")
    return str(expr)


def probe_16_fraction_empty_denominator():
    """O03: Edge case — malformed input with empty denominator (should raise or produce error)"""
    from sympy.parsing.latex import parse_latex
    try:
        expr = parse_latex("\\frac{a}{}")
        return f"success:{str(expr)}"
    except Exception as e:
        return f"error:{type(e).__name__}"


def probe_17_fraction_backslash_frac_only():
    """PRESERVE: Minimal frac usage: \\frac{a}{b} — baseline correctness"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b}")
    return type(expr).__name__, [str(arg) for arg in expr.args] if hasattr(expr, 'args') else str(expr)


def probe_18_fraction_nested_twice_same_level():
    """O03: Two independent nested fractions in same expression: \\frac{a}{b} + \\frac{\\frac{c}{d}}{\\frac{e}{f}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b} + \\frac{\\frac{c}{d}}{\\frac{e}{f}}")
    return str(expr)


def probe_19_fraction_with_multichar_symbols():
    """O03: Multi-character symbol names in nested fraction: \\frac{\\frac{alpha}{beta}}{\\frac{gamma}{delta}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{alpha}{beta}}{\\frac{gamma}{delta}}")
    return str(expr)


def probe_20_fraction_complex_denominator_structure():
    """O03: Complex denominator: \\frac{x}{\\frac{\\frac{y}{z} \\cdot w}{v + u}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{x}{\\frac{\\frac{y}{z} \\cdot w}{v + u}}")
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
