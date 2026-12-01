def probe_01_greek_subscript_unicode():
    """PRESERVE: Greek letters with subscripts should render with Unicode subscripts when unicode is enabled"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test Greek letter with subscript - should use Unicode subscript, not ASCII
    s = Symbol('t_0')
    result = pretty(s, use_unicode=True)
    return result

def probe_02_omega_subscript_issue():
    """O03: omega with subscript should render as ω₀ not ω0"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # The issue shows omega with subscript rendering as 'ω0' instead of 'ω₀'
    s = Symbol('ω_0')  # omega with subscript
    result = pretty(s, use_unicode=True)
    return result

def probe_03_t_subscript_omega_subscript():
    """O03: t₀⋅ω₀ should render with proper subscripts, not t₀⋅ω0"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol, Mul
    # Create expression like in the example: t₀⋅ω₀
    t0 = Symbol('t_0')
    w0 = Symbol('ω_0')
    expr = Mul(t0, w0)
    result = pretty(expr, use_unicode=True)
    return result

def probe_04_greek_letter_subscript_compatibility():
    """PRESERVE: Greek letters without subscripts should still render correctly"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test basic Greek letters work
    s1 = Symbol('alpha')
    s2 = Symbol('beta')
    s3 = Symbol('omega')
    results = [pretty(s1, use_unicode=True), pretty(s2, use_unicode=True), pretty(s3, use_unicode=True)]
    return results

def probe_05_multiple_subscripts():
    """O03: Multiple subscripts on Greek letters should all be Unicode"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test omega with multiple digit subscript
    s = Symbol('ω_10')
    result = pretty(s, use_unicode=True)
    return result

def probe_06_mixed_greek_and_latin_subscripts():
    """O03: Mixed Greek and Latin subscripts should both use Unicode"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol, Mul
    # t₀⋅w₀ from the good example
    t0 = Symbol('t_0')
    w0 = Symbol('w_0')
    expr = Mul(t0, w0)
    result = pretty(expr, use_unicode=True)
    return result

def probe_07_omega_vs_w_subscript_comparison():
    """O03: Compare ω₀ vs w₀ to see if they render differently (should both use subscripts)"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    omega0 = Symbol('ω_0')
    w0 = Symbol('w_0')
    results = [pretty(omega0, use_unicode=True), pretty(w0, use_unicode=True)]
    return results

def probe_08_matrix_expression_with_greek():
    """O03: Matrix expressions with Greek subscripts should format correctly"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol, Matrix
    # Create a simple matrix like in the example: [ -t₀⋅w₀   -t₁⋅w₀   -t₂⋅w₀]
    t0, t1, t2 = Symbol('t_0'), Symbol('t_1'), Symbol('t_2')
    w0 = Symbol('w_0')
    row = [-t0*w0, -t1*w0, -t2*w0]
    matrix = Matrix([row])
    result = pretty(matrix, use_unicode=True)
    return result

def probe_09_unicode_setting_impact():
    """PRESERVE: Unicode setting should affect output (test with ASCII fallback)"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    s = Symbol('t_0')
    unicode_result = pretty(s, use_unicode=True)
    ascii_result = pretty(s, use_unicode=False)
    return {'unicode': unicode_result, 'ascii': ascii_result}

def probe_10_greek_subscript_edge_cases():
    """O03: Edge cases for Greek subscripts (empty, single char, complex)"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test various Greek subscript patterns
    test_cases = ['ω_0', 'α_1', 'β_12', 'γ_abc']  # last one may not have Unicode mapping
    results = []
    for case in test_cases:
        try:
            s = Symbol(case)
            result = pretty(s, use_unicode=True)
            results.append(result)
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    return results

def probe_11_subscript_detection_in_symbols():
    """PRESERVE: Subscript detection should work for standard symbol names"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test that subscript parsing works for various patterns
    cases = ['x_0', 'y_1', 'z_10', 'a_b', 'f_i_j']
    results = []
    for case in cases:
        s = Symbol(case)
        result = pretty(s, use_unicode=True)
        results.append(result)
    return results

def probe_12_omega_subscript_in_multiplication():
    """O03: Multiplication involving ω₀ should preserve subscript formatting"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol, Mul
    # Create multiplication: t₀ * ω₀
    t0 = Symbol('t_0')
    omega0 = Symbol('ω_0')
    expr = Mul(t0, omega0)
    result = pretty(expr, use_unicode=True)
    return result

def probe_13_greek_letter_mapping_consistency():
    """PRESERVE: Consistent mapping of Greek letters to Unicode"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test consistency across different Greek letters with same subscript
    greeks = ['alpha', 'beta', 'gamma', 'delta', 'omega']
    results = {}
    for g in greeks:
        try:
            s = Symbol(f'{g}_0')
            results[g] = pretty(s, use_unicode=True)
        except Exception as e:
            results[g] = f"ERROR: {type(e).__name__}"
    return results

def probe_14_subscript_position_handling():
    """O03: Subscript position should be correct (not adjacent characters)"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test that subscript appears as proper Unicode subscript, not as separate characters
    s = Symbol('ω_0')
    result = pretty(s, use_unicode=True)
    # Check if result contains Unicode subscript zero (U+2080) rather than ASCII '0'
    return {'result': result, 'has_unicode_subscript': '₀' in result}

def probe_15_complex_expression_with_greek():
    """O03: Complex expression with Greek subscripts throughout"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol, Add, Mul
    # Create expression like: -t₀⋅ω₀ + t₁⋅ω₁ - t₂⋅ω₂
    t0, t1, t2 = Symbol('t_0'), Symbol('t_1'), Symbol('t_2')
    w0, w1, w2 = Symbol('ω_0'), Symbol('ω_1'), Symbol('ω_2')
    expr = Add(Mul(-1, t0, w0), Mul(t1, w1), Mul(-1, t2, w2))
    result = pretty(expr, use_unicode=True)
    return result

def probe_16_unicode_subscript_availability():
    """PRESERVE: Verify Unicode subscript availability for digits"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test various digit subscripts
    digits = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
    results = {}
    for d in digits:
        s = Symbol(f'ω_{d}')
        try:
            result = pretty(s, use_unicode=True)
            results[d] = {'result': result, 'has_subscript': '₀' in result or f'_{d}' not in result}
        except Exception as e:
            results[d] = f"ERROR: {type(e).__name__}"
    return results

def probe_17_omega_without_subscript():
    """PRESERVE: Omega without subscript should render as ω"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    s = Symbol('omega')
    result = pretty(s, use_unicode=True)
    return result

def probe_18_subscript_in_function_arguments():
    """O03: Subscripts in function arguments should be preserved"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol, Function
    # Test function with subscripted argument
    f = Function('f')
    arg = Symbol('ω_0')
    expr = f(arg)
    result = pretty(expr, use_unicode=True)
    return result

def probe_19_mixed_case_subscripts():
    """O03: Mixed case subscripts on Greek letters"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test uppercase and lowercase combinations
    cases = ['ω_0', 'Ω_0', 'ω_10', 'Ω_10']
    results = []
    for case in cases:
        try:
            s = Symbol(case)
            result = pretty(s, use_unicode=True)
            results.append(result)
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    return results

def probe_20_nested_subscripts():
    """O03: Nested subscripts on Greek letters (if supported)"""
    from sympy.printing.pretty import pretty
    from sympy import Symbol
    # Test double subscript notation
    cases = ['ω_0_1', 'ω_10_20']
    results = []
    for case in cases:
        try:
            s = Symbol(case)
            result = pretty(s, use_unicode=True)
            results.append(result)
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    return results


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
