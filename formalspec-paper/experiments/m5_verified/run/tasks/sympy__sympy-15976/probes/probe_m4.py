"""
PROBES for MathML symbol visibility change request.
Each probe observes behavior without asserting. Returns plain data.
Probes are run on unchanged code and all patches to distinguish behavior.
"""

def probe_01_symbol_with_trailing_digit():
    """O01: Symbol ending with a number (e.g., 'x2') is made invisible when printing with MathML presentation"""
    import sympy
    from sympy.printing.mathml import mathml
    x2, z = sympy.symbols('x2 z')
    expr = x2 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_symbol_without_trailing_digit():
    """PRESERVE: Symbol without trailing digit (e.g., 'x') renders normally in MathML presentation"""
    import sympy
    from sympy.printing.mathml import mathml
    x, z = sympy.symbols('x z')
    expr = x * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_symbol_with_multiple_digits():
    """O01: Symbol ending with multiple digits (e.g., 'x12') is made invisible when printing with MathML presentation"""
    import sympy
    from sympy.printing.mathml import mathml
    x12, z = sympy.symbols('x12 z')
    expr = x12 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_symbol_with_leading_digit():
    """PRESERVE: Symbol with leading digit (e.g., '2x') should render normally (not affected by change)"""
    import sympy
    from sympy.printing.mathml import mathml
    _2x, z = sympy.symbols('2x z')
    expr = _2x * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_symbol_with_internal_digit():
    """PRESERVE: Symbol with internal digit (e.g., 'x2y') should render normally (not affected by change)"""
    import sympy
    from sympy.printing.mathml import mathml
    x2y, z = sympy.symbols('x2y z')
    expr = x2y * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_symbol_with_underscore_and_digit():
    """O01: Symbol ending with underscore and digit (e.g., 'x_2') - check if underscore affects behavior"""
    import sympy
    from sympy.printing.mathml import mathml
    x_2, z = sympy.symbols('x_2 z')
    expr = x_2 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_symbol_with_only_digits():
    """O01: Symbol consisting only of digits (e.g., '123') - edge case for digit-only symbols"""
    import sympy
    from sympy.printing.mathml import mathml
    _123, z = sympy.symbols('123 z')
    expr = _123 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_symbol_with_greek_prefix_and_digit():
    """O01: Symbol with Greek letter prefix and trailing digit (e.g., 'alpha1')"""
    import sympy
    from sympy.printing.mathml import mathml
    alpha1, z = sympy.symbols('alpha1 z')
    expr = alpha1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_symbol_with_subscript_notation():
    """PRESERVE: Symbol with explicit subscript notation (e.g., 'x_1') should use proper MathML msub"""
    import sympy
    from sympy.printing.mathml import mathml
    x_1, z = sympy.symbols('x_1 z')
    expr = x_1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_symbol_with_superscript_notation():
    """PRESERVE: Symbol with explicit superscript notation (e.g., 'x^1') should use proper MathML msup"""
    import sympy
    from sympy.printing.mathml import mathml
    # Note: sympy uses ** for powers, not ^; but symbol names can contain '^'
    x1, z = sympy.symbols('x^1 z')
    expr = x1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_symbol_with_mixed_alphanumeric():
    """O01: Symbol ending with digit but with mixed alphanumeric (e.g., 'var1')"""
    import sympy
    from sympy.printing.mathml import mathml
    var1, z = sympy.symbols('var1 z')
    expr = var1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_symbol_with_single_letter_and_digit():
    """O01: Symbol with single letter and single digit (e.g., 'a1') - minimal case"""
    import sympy
    from sympy.printing.mathml import mathml
    a1, z = sympy.symbols('a1 z')
    expr = a1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_symbol_with_trailing_digit_in_power():
    """O01: Symbol ending with digit used in power (e.g., 'x2**3')"""
    import sympy
    from sympy.printing.mathml import mathml
    x2, z = sympy.symbols('x2 z')
    expr = x2**3 + z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_symbol_with_trailing_digit_in_sum():
    """O01: Symbol ending with digit used in sum (e.g., 'x2 + y2')"""
    import sympy
    from sympy.printing.mathml import mathml
    x2, y2, z = sympy.symbols('x2 y2 z')
    expr = x2 + y2 + z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_symbol_with_trailing_digit_in_complex_expr():
    """O01: Symbol ending with digit in complex expression (e.g., 'x2*z + x2**3')"""
    import sympy
    from sympy.printing.mathml import mathml
    x2, y, z = sympy.symbols('x2 y z')
    expr = x2*z + x2**3
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_empty_symbol_name():
    """PRESERVE: Empty symbol name edge case (should raise or handle gracefully)"""
    import sympy
    from sympy.printing.mathml import mathml
    try:
        # This may raise an exception - that's an observation
        s = sympy.Symbol('')
        expr = s * 2
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_symbol_with_unicode_letter_and_digit():
    """O01: Symbol with Unicode letter and trailing digit (e.g., 'α1')"""
    import sympy
    from sympy.printing.mathml import mathml
    α1, z = sympy.symbols('α1 z')
    expr = α1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_symbol_with_underscore_and_multiple_digits():
    """O01: Symbol ending with underscore and digits (e.g., 'x_12')"""
    import sympy
    from sympy.printing.mathml import mathml
    x_12, z = sympy.symbols('x_12 z')
    expr = x_12 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_symbol_with_dot_and_digit():
    """O01: Symbol ending with dot and digit (e.g., 'x.1')"""
    import sympy
    from sympy.printing.mathml import mathml
    x_dot_1, z = sympy.symbols('x.1 z')
    expr = x_dot_1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_symbol_with_hyphen_and_digit():
    """O01: Symbol ending with hyphen and digit (e.g., 'x-1')"""
    import sympy
    from sympy.printing.mathml import mathml
    x_minus_1, z = sympy.symbols('x-1 z')
    expr = x_minus_1 * z
    try:
        result = mathml(expr, printer='presentation')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
