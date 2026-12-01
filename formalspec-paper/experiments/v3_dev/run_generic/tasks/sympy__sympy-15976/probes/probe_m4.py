"""
PROBES for MathML symbol printing behavior change request.
Each probe observes; none assert. Probes are run on unchanged code and all patches.
"""

def probe_01_symbol_with_trailing_digit():
    """O01: _print_Symbol should generate visible MathML for symbols ending with numbers (x2) in presentation MathML."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x2 = sympy.Symbol('x2')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x2)
    # Return the outer XML string representation to observe content
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_02_symbol_without_trailing_digit():
    """O02: _print_Symbol should preserve existing behavior for symbols without trailing numbers (x)."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x = sympy.Symbol('x')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_03_symbol_with_trailing_digit_content():
    """O03: MathML output for symbols ending with numbers should include proper <mi> elements with symbol name as text content."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x2 = sympy.Symbol('x2')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x2)
    # Extract inner text content of mi elements if possible, otherwise return raw structure
    try:
        if hasattr(result, 'getElementsByTagName'):
            mi_nodes = result.getElementsByTagName('mi')
            if mi_nodes and mi_nodes[0].firstChild:
                return mi_nodes[0].firstChild.data.strip()
        # Fallback: convert to string and look for x2
        xml_str = result.toxml()
        return 'x2' in xml_str
    except Exception:
        return str(result)

def probe_04_symbol_with_multiple_digits():
    """O04: Handle symbol names with multiple trailing digits correctly (x123)."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x123 = sympy.Symbol('x123')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x123)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_05_symbol_with_interior_digits():
    """O04: Handle symbol names with interior digits correctly (x1y2), should not be treated as numeric literals."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x1y2 = sympy.Symbol('x1y2')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x1y2)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_06_symbol_with_leading_digit():
    """O04: Handle symbol names with leading digits (2x), should not be treated as numeric literals."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    _2x = sympy.Symbol('2x')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(_2x)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_07_symbol_with_only_digits():
    """O04: Handle symbol names that are only digits (123) - edge case."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    d123 = sympy.Symbol('123')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(d123)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_08_mathml_function_x2():
    """O05: mathml function should work correctly for x2 symbol in presentation mode."""
    import sympy
    from sympy.printing.mathml import mathml
    x2 = sympy.Symbol('x2')
    # Use presentation printer explicitly
    result = mathml(x2, printer='presentation')
    return result

def probe_09_mathml_function_x():
    """PRESERVE: mathml function should preserve existing behavior for plain x symbol."""
    import sympy
    from sympy.printing.mathml import mathml
    x = sympy.Symbol('x')
    result = mathml(x, printer='presentation')
    return result

def probe_10_mathml_function_expression_x2():
    """O05: mathml function should work correctly for expressions containing x2."""
    import sympy
    from sympy.printing.mathml import mathml
    x2, z = sympy.symbols('x2 z')
    expr = x2 * z + x2**3
    result = mathml(expr, printer='presentation')
    return result

def probe_11_mathml_function_expression_x():
    """PRESERVE: mathml function should preserve existing behavior for expressions with plain x."""
    import sympy
    from sympy.printing.mathml import mathml
    x, z = sympy.symbols('x z')
    expr = x * z + x**3
    result = mathml(expr, printer='presentation')
    return result

def probe_12_symbol_with_subscript():
    """O03: Symbol with subscript (x_1) should still render properly - ensure no regression in split_super_sub handling."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x_1 = sympy.Symbol('x_1')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x_1)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_13_symbol_with_superscript():
    """O03: Symbol with superscript (x^1) should still render properly."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x1 = sympy.Symbol('x^1')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x1)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_14_symbol_with_greek_name():
    """PRESERVE: Greek symbol names (alpha) should continue to work correctly."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    alpha = sympy.Symbol('alpha')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(alpha)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_15_symbol_with_unicode_name():
    """PRESERVE: Unicode symbol names should continue to work correctly."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    # Using a simple unicode character
    u_sym = sympy.Symbol('α')  # alpha unicode
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(u_sym)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_16_empty_symbol_name():
    """Edge case: symbol with empty name - should not crash."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    empty_sym = sympy.Symbol('')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(empty_sym)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_17_symbol_with_special_chars():
    """Edge case: symbol with special characters (x-1, x+1) - ensure no misparsing."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x_minus_1 = sympy.Symbol('x-1')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x_minus_1)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_18_mathml_content_printer_x2():
    """PRESERVE: Content MathML printer should not be affected by presentation changes."""
    import sympy
    from sympy.printing.mathml import MathMLContentPrinter
    x2 = sympy.Symbol('x2')
    printer = MathMLContentPrinter()
    result = printer._print_Symbol(x2)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_19_symbol_with_trailing_digit_and_subscript():
    """O04: Complex case: symbol ending with digit and having subscript (x2_1)."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x2_1 = sympy.Symbol('x2_1')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x2_1)
    return result.toxml() if hasattr(result, 'toxml') else str(result)

def probe_20_symbol_with_trailing_digit_and_superscript():
    """O04: Complex case: symbol ending with digit and having superscript (x2^1)."""
    import sympy
    from sympy.printing.mathml import MathMLPresentationPrinter
    x21 = sympy.Symbol('x2^1')
    printer = MathMLPresentationPrinter()
    result = printer._print_Symbol(x21)
    return result.toxml() if hasattr(result, 'toxml') else str(result)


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
