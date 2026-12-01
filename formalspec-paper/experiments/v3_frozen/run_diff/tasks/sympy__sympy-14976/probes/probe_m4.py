import inspect
from sympy import Eq, rf, S, nsolve, Float, symbols, lambdify
from sympy.functions.combinatorial.factorials import RisingFactorial, FallingFactorial


def probe_01_rational_source_mpmath():
    """O04: The generated lambda function from `lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')` should contain `mpf('232/3')` instead of `232/3` in its source code when the expression contains rational numbers like `S(1)/3`;
    
    This probe checks the actual source code string for presence of mpf vs raw rational.
    """
    x = symbols('x')
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')
    source = inspect.getsource(f)
    return {
        'has_mpf': 'mpf(' in source,
        'has_raw_rational': '232/3' in source and 'mpf(' not in source,
        'source_contains_232_over_3': '232/3' in source,
        'source_contains_mpf_232_3': "mpf('232/3')" in source or 'mpf("232/3")' in source or "mpf('232/3'" in source or "mpf('232" in source and "/3')" in source
    }


def probe_02_rational_evaluation_mpmath():
    """O01: `lambdify` in `sympy/utilities/lambdify.py` should convert rational numbers like `S(1)/3` to mpmath's high-precision representation (e.g., `mpf('1/3')`) when `modules='mpmath'` is specified, so that numerical computations maintain full precision;
    
    This probe evaluates a simple rational expression and checks the type and value precision.
    """
    from sympy.abc import y
    f = lambdify(y, S(1)/3, 'mpmath')
    result = f(0)  # argument doesn't matter for constant
    return {
        'type_name': type(result).__name__,
        'is_mpf': hasattr(result, '_mpf_'),
        'str_result': str(result),
        'repr_result': repr(result)
    }


def probe_03_rising_factorial_preserve():
    """PRESERVE: `lambdify` in `sympy/utilities/lambdify.py` should preserve existing behavior for expressions containing `RisingFactorial`, `FallingFactorial`, and other special functions when using mpmath module;
    
    This probe checks that RisingFactorial is still present in generated source and callable.
    """
    x = symbols('x')
    expr = RisingFactorial(18, x)
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    # Also test evaluation
    try:
        result = f(2)
        has_rf = 'RisingFactorial' in source or 'rf(' in source
        return {
            'has_rising_factorial_in_source': has_rf,
            'evaluation_works': isinstance(result, (int, float)) or hasattr(result, '_mpf_'),
            'result_type': type(result).__name__
        }
    except Exception as e:
        return {'error': str(e)}


def probe_04_falling_factorial_preserve():
    """PRESERVE: `lambdify` in `sympy/utilities/lambdify.py` should preserve existing behavior for expressions containing `RisingFactorial`, `FallingFactorial`, and other special functions when using mpmath module;
    
    This probe checks FallingFactorial behavior similarly.
    """
    x = symbols('x')
    expr = FallingFactorial(10, x)
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    try:
        result = f(2)
        has_ff = 'FallingFactorial' in source or 'ff(' in source
        return {
            'has_falling_factorial_in_source': has_ff,
            'evaluation_works': isinstance(result, (int, float)) or hasattr(result, '_mpf_'),
            'result_type': type(result).__name__
        }
    except Exception as e:
        return {'error': str(e)}


def probe_05_math_module_unchanged():
    """PRESERVE: `lambdify` in `sympy/utilities/lambdify.py` should preserve existing behavior for all other modules ('math', 'numpy', 'sympy', etc.) and for all non-rational numeric types (integers, floats, etc.);
    
    This probe checks that math module lambdify still produces raw Python rationals.
    """
    from sympy.abc import y
    f = lambdify(y, S(1)/3, 'math')
    source = inspect.getsource(f)
    return {
        'math_source_has_mpf': 'mpf(' in source,
        'math_source_has_raw_rational': '1/3' in source and 'mpf(' not in source,
        'source': source.strip()
    }


def probe_06_numpy_module_unchanged():
    """PRESERVE: `lambdify` in `sympy/utilities/lambdify.py` should preserve existing behavior for all other modules ('math', 'numpy', 'sympy', etc.) and for all non-rational numeric types (integers, floats, etc.);
    
    This probe checks numpy module lambdify behavior with rationals.
    """
    try:
        from sympy.abc import y
        f = lambdify(y, S(1)/3, 'numpy')
        source = inspect.getsource(f)
        return {
            'numpy_source_has_mpf': 'mpf(' in source,
            'numpy_source_has_raw_rational': '1/3' in source and 'mpf(' not in source,
            'source': source.strip()
        }
    except ImportError:
        return {'numpy_unavailable': True}


def probe_07_negative_rational():
    """O01 [A vs B vs C vs D]: Different patches handle negative rationals differently - some use string format, some arithmetic, some sign handling.
    
    This probe tests S(-1)/3 to see how negative rationals are formatted.
    """
    from sympy.abc import y
    f = lambdify(y, S(-1)/3, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_negative_sign_before_mpf': source.strip().startswith('def') and ('-' in source and 'mpf(' in source and 'mpf(' in source.split('-')[1] if '-' in source else False),
        'has_negative_in_string': "mpf('-1/3')" in source or "mpf(\"-1/3\")" in source,
        'has_arithmetic_negation': 'mpf(1)/mpf(3)' in source and '-' in source
    }


def probe_08_integer_rational():
    """O01 [A vs B vs C vs D]: Different patches handle integer rationals (like S(5)/1) differently - some convert to mpf('5'), some to mpf(5)/mpf(1), some to mpf('5/1').
    
    This probe tests S(5)/1.
    """
    from sympy.abc import y
    f = lambdify(y, S(5)/1, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_mpf_5': 'mpf(5)' in source or "mpf('5')" in source or "mpf(\"5\")" in source,
        'has_mpf_5_over_1': 'mpf(5)/mpf(1)' in source or "mpf('5/1')" in source or "mpf(\"5/1\")" in source,
        'has_raw_5': '5' in source and 'mpf(' not in source[:source.find('5')+10]
    }


def probe_09_zero_rational():
    """O01 [A vs B vs C vs D]: Different patches handle zero (S(0)/1 or S(0)) differently - some produce mpf('0'), some mpf(0), some 0.
    
    This probe tests S(0)/1.
    """
    from sympy.abc import y
    f = lambdify(y, S(0)/1, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_mpf_0': 'mpf(0)' in source or "mpf('0')" in source or "mpf(\"0\")" in source,
        'has_raw_0': '0' in source and 'mpf(' not in source[:source.find('0')+10],
        'has_zero_division': '0/1' in source
    }


def probe_10_large_rational():
    """O01 [A vs B vs C vs D]: Different patches handle large numerators/denominators differently - string format preserves exactness, arithmetic may lose precision.
    
    This probe tests S(123456789)/S(987654321).
    """
    from sympy.abc import y
    large_rational = S(123456789)/S(987654321)
    f = lambdify(y, large_rational, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_string_format': "mpf('123456789/987654321')" in source or 'mpf("123456789/987654321")' in source,
        'has_arithmetic_format': 'mpf(123456789)/mpf(987654321)' in source,
        'has_tuple_format': 'mpf(' in source and '(' in source and ')' in source and ',' in source
    }


def probe_11_complex_expression_with_rational():
    """O04 [A vs B vs C vs D]: Different patches produce different source representations for complex expressions containing rationals.
    
    This probe tests rf(5,x) - S(1)/3 to see how the rational is embedded.
    """
    x = symbols('x')
    expr = rf(5, x) - S(1)/3
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_rf_and_mpf': 'rf(' in source and 'mpf(' in source,
        'has_rf_and_raw_rational': 'rf(' in source and '1/3' in source and 'mpf(' not in source,
        'mpf_appears_after_minus': ' - mpf(' in source or 'mpf(' in source.split('-')[-1] if '-' in source else False
    }


def probe_12_float_vs_rational_distinction():
    """O02: `lambdify` in `sympy/utilities/lambdify.py` should preserve existing behavior for all other modules ('math', 'numpy', 'sympy', etc.) and for all non-rational numeric types (integers, floats, etc.);
    
    This probe ensures Float(1.5) and S(3)/2 are handled differently - Float should go through _print_Float, Rational through new method.
    """
    from sympy.abc import y
    # Test Float
    f_float = lambdify(y, Float('1.5', 15), 'mpmath')
    float_source = inspect.getsource(f_float)
    # Test Rational
    f_rational = lambdify(y, S(3)/2, 'mpmath')
    rational_source = inspect.getsource(f_rational)
    return {
        'float_source_has_tuple': 'mpf((' in float_source,
        'rational_source_has_string_or_arithmetic': "mpf('" in rational_source or 'mpf(' in rational_source and '/' in rational_source,
        'both_have_mpf': 'mpf(' in float_source and 'mpf(' in rational_source,
        'float_and_rational_sources_differ': float_source != rational_source
    }


def probe_13_sympy_module_unchanged():
    """PRESERVE: `lambdify` in `sympy/utilities/lambdify.py` should preserve existing behavior for all other modules ('math', 'numpy', 'sympy', etc.) and for all non-rational numeric types (integers, floats, etc.);
    
    This probe checks sympy module lambdify behavior with rationals.
    """
    from sympy.abc import y
    try:
        f = lambdify(y, S(1)/3, 'sympy')
        source = inspect.getsource(f)
        return {
            'sympy_source_has_mpf': 'mpf(' in source,
            'sympy_source_has_raw_rational': '1/3' in source and 'mpf(' not in source,
            'source': source.strip()
        }
    except Exception as e:
        return {'error': str(e)}


def probe_14_mixed_rational_and_integer():
    """O01 [A vs B vs C vs D]: Different patches handle mixed expressions like S(1)/3 + 5 differently.
    
    This probe tests S(1)/3 + 5 to see if both parts get wrapped.
    """
    from sympy.abc import y
    expr = S(1)/3 + 5
    f = lambdify(y, expr, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_mpf_for_rational': "mpf('" in source or 'mpf(1)/mpf(3)' in source,
        'has_mpf_for_integer': 'mpf(5)' in source or "mpf('5')" in source,
        'has_raw_integer': '5' in source and 'mpf(5)' not in source and "mpf('5')" not in source
    }


def probe_15_fraction_with_large_denominator():
    """O01 [A vs B vs C vs D]: Different patches handle fractions like S(1)/1000000000000000000000000000000 differently - string format preserves exactness.
    
    This probe tests extreme denominator.
    """
    from sympy.abc import y
    huge_denom = 10**30
    expr = S(1)/huge_denom
    f = lambdify(y, expr, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_string_format_with_huge': f"mpf('1/{huge_denom}')" in source,
        'has_arithmetic_format_with_huge': f'mpf(1)/mpf({huge_denom})' in source,
        'has_raw_fraction': f'1/{huge_denom}' in source and 'mpf(' not in source
    }


def probe_16_rational_in_equation_context():
    """O04 [A vs B vs C vs D]: Different patches affect how rationals appear in equation-based lambdify calls.
    
    This probe tests the exact scenario from the issue: Eq(rf(18,x), 77 + S(1)/3)
    """
    x = symbols('x')
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'contains_232_over_3': '232/3' in source,
        'contains_mpf_232_3': "mpf('232/3')" in source or "mpf(\"232/3\")" in source or "mpf('232" in source and "/3')" in source,
        'contains_mpf_arithmetic': 'mpf(232)/mpf(3)' in source,
        'contains_mpf_negated': 'mpf(-232)/mpf(3)' in source or '-mpf(232)/mpf(3)' in source
    }


def probe_17_rational_subtraction():
    """O01 [A vs B vs C vs D]: Different patches handle subtraction of rationals differently - some preserve sign in string, some in arithmetic.
    
    This probe tests S(2)/3 - S(1)/3.
    """
    from sympy.abc import y
    expr = S(2)/3 - S(1)/3
    f = lambdify(y, expr, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_single_mpf': "mpf('1/3')" in source or "mpf('0.3333333333333333')" in source,
        'has_two_mpf_terms': 'mpf(2)/mpf(3)' in source and 'mpf(1)/mpf(3)' in source,
        'has_arithmetic_subtraction': '-' in source and 'mpf(' in source
    }


def probe_18_rational_with_variables():
    """O01 [A vs B vs C vs D]: Different patches handle rationals in expressions with variables differently - some may incorrectly wrap variable names.
    
    This probe tests x + S(1)/3 to ensure only the rational is wrapped.
    """
    x = symbols('x')
    expr = x + S(1)/3
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return {
        'source': source.strip(),
        'has_x_unwrapped': 'x' in source and 'mpf(' not in source.split('x')[0][-10:] and 'mpf(' not in source.split('x')[1][:10],
        'has_rational_wrapped': "mpf('" in source or 'mpf(1)/mpf(3)' in source,
        'no_x_in_mpf': 'mpf(x)' not in source and "mpf('x')" not in source
    }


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
