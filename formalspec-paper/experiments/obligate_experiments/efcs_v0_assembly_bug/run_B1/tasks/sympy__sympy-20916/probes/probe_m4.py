import re
from sympy import Symbol, pprint, pretty
from sympy.printing.pretty import PrettyPrinter
from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode, greek_unicode


def probe_b1g0_01_omega_subscript():
    """O01: pretty_symbol should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when _use_unicode is True"""
    # Test omega with subscript digit
    result = pretty_symbol('omega_0', _use_unicode=True)
    return result


def probe_b1g0_02_latin_subscript():
    """O02: pretty_symbol should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)"""
    result = pretty_symbol('t_0', _use_unicode=True)
    return result


def probe_b1g0_03_beta_subscript():
    """O03: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    result = pretty_symbol('beta_0', _use_unicode=True)
    return result


def probe_b1g0_04_omega_subscript_direct():
    """O04: pretty_symbol should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')"""
    result = pretty_symbol('omega_0', _use_unicode=True)
    return result


def probe_b1g0_05_all_greek_subscripts():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    # Check if omega has subscript mapping in greek_unicode
    omega_mapping = greek_unicode.get('omega')
    # Also check other Greek letters that should be supported
    alpha_mapping = greek_unicode.get('alpha')
    gamma_mapping = greek_unicode.get('gamma')
    return {
        'omega': omega_mapping,
        'alpha': alpha_mapping,
        'gamma': gamma_mapping
    }


def probe_b1g0_06_latin_digits_symbols():
    """O06: The change should not break existing Unicode subscript functionality for Latin letters, digits, and symbols"""
    # Test various subscript combinations
    results = {}
    results['a_0'] = pretty_symbol('a_0', _use_unicode=True)
    results['x_1'] = pretty_symbol('x_1', _use_unicode=True)
    results['n_2'] = pretty_symbol('n_2', _use_unicode=True)
    return results


def probe_b1g0_07_omega_no_subscript():
    """PRESERVE: omega without subscript should work as before"""
    result = pretty_symbol('omega', _use_unicode=True)
    return result


def probe_b1g0_08_beta_no_subscript():
    """PRESERVE: beta without subscript should work as before"""
    result = pretty_symbol('beta', _use_unicode=True)
    return result


def probe_b1g0_09_multidigit_subscript():
    """O01 [A vs B vs C vs D]: behavior with multi-digit subscripts like 'omega_10'"""
    result = pretty_symbol('omega_10', _use_unicode=True)
    return result


def probe_b1g0_10_mixed_subscript():
    """O01 [A vs B vs C vs D]: behavior with mixed Greek and Latin like 'omega_t0'"""
    result = pretty_symbol('omega_t0', _use_unicode=True)
    return result


def probe_b1g0_11_omega_capital():
    """O04 [A vs B vs C vs D]: behavior with capital omega 'Omega_0'"""
    result = pretty_symbol('Omega_0', _use_unicode=True)
    return result


def probe_b1g0_12_greek_name_parsing():
    """O05 [A vs B vs C vs D]: behavior when Greek name appears in middle of symbol like 'Fomega_0'"""
    result = pretty_symbol('Fomega_0', _use_unicode=True)
    return result


def probe_b1g0_13_unicode_detection():
    """PRESERVE: verify unicode detection works for basic cases"""
    # Test that unicode is enabled
    printer = PrettyPrinter({'use_unicode': True})
    return printer._use_unicode


def probe_b1g0_14_omega_subscript_pprint():
    """O04 [A vs B vs C vs D]: behavior through pprint interface with omega subscript"""
    # Create a symbol and pprint it
    s = Symbol('omega_0')
    # Capture pprint output
    from io import StringIO
    import sys
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    try:
        pprint(s, use_unicode=True)
        result = captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout
    return result


def probe_b1g0_15_alpha_subscript():
    """O01 [A vs B vs C vs D]: behavior with alpha subscript to test general Greek support"""
    result = pretty_symbol('alpha_0', _use_unicode=True)
    return result


def probe_b1g0_16_gamma_subscript():
    """O03 [A vs B vs C vs D]: behavior with gamma subscript (already supported)"""
    result = pretty_symbol('gamma_0', _use_unicode=True)
    return result


def probe_b1g0_17_phi_subscript():
    """O03 [A vs B vs C vs D]: behavior with phi subscript (already supported)"""
    result = pretty_symbol('phi_0', _use_unicode=True)
    return result


def probe_b1g0_18_chi_subscript():
    """O03 [A vs B vs C vs D]: behavior with chi subscript (already supported)"""
    result = pretty_symbol('chi_0', _use_unicode=True)
    return result


def probe_b1g0_19_rho_subscript():
    """O03 [A vs B vs C vs D]: behavior with rho subscript (already supported)"""
    result = pretty_symbol('rho_0', _use_unicode=True)
    return result


def probe_b1g0_20_omega_subscript_ascii():
    """PRESERVE: omega subscript with ASCII fallback should not use unicode"""
    result = pretty_symbol('omega_0', _use_unicode=False)
    return result




import re
from sympy import Symbol, pprint, pretty
from sympy.printing.pretty import PrettyPrinter
from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode, greek_unicode


def probe_b1g1_01_omega_subscript():
    """O01: pretty_symbol should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when _use_unicode is True"""
    # Test omega with subscript 0
    result = pretty_symbol('omega_0', _use_unicode=True)
    return result


def probe_b1g1_02_latin_subscript():
    """O02: pretty_symbol should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)"""
    result = pretty_symbol('t_0', _use_unicode=True)
    return result


def probe_b1g1_03_beta_subscript():
    """O03: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    result = pretty_symbol('beta_1', _use_unicode=True)
    return result


def probe_b1g1_04_omega_subscript_direct():
    """O04: pretty_symbol should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')"""
    result = pretty_symbol('omega_0', _use_unicode=True)
    return result


def probe_b1g1_05_all_greek_subscripts():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    # Check if omega has subscript mapping in greek_unicode
    omega_unicode = greek_unicode.get('omega')
    # Also check if other Greek letters like alpha, delta, etc. are present
    greek_keys = list(greek_unicode.keys())
    return {'omega_unicode': omega_unicode, 'greek_keys_count': len(greek_keys), 'greek_keys': sorted(greek_keys)}


def probe_b1g1_06_latin_digits_symbols():
    """O06: The change should not break existing Unicode subscript functionality for Latin letters, digits, and symbols"""
    # Test various subscript combinations
    results = {}
    results['a_1'] = pretty_symbol('a_1', _use_unicode=True)
    results['x_2'] = pretty_symbol('x_2', _use_unicode=True)
    results['n_3'] = pretty_symbol('n_3', _use_unicode=True)
    results['0_1'] = pretty_symbol('0_1', _use_unicode=True)  # digit with subscript
    return results


def probe_b1g1_07_omega_no_subscript():
    """PRESERVE: omega without subscript should still work"""
    result = pretty_symbol('omega', _use_unicode=True)
    return result


def probe_b1g1_08_gamma_subscript():
    """PRESERVE: gamma with subscript should still work as before"""
    result = pretty_symbol('gamma_2', _use_unicode=True)
    return result


def probe_b1g1_09_phi_subscript():
    """PRESERVE: phi with subscript should still work as before"""
    result = pretty_symbol('phi_3', _use_unicode=True)
    return result


def probe_b1g1_10_chi_subscript():
    """PRESERVE: chi with subscript should still work as before"""
    result = pretty_symbol('chi_4', _use_unicode=True)
    return result


def probe_b1g1_11_rho_subscript():
    """PRESERVE: rho with subscript should still work as before"""
    result = pretty_symbol('rho_5', _use_unicode=True)
    return result


def probe_b1g1_12_alpha_subscript():
    """O05 [B vs C vs D]: Different regex patterns affect which Greek letter names are matched for subscript processing"""
    # Test how different regex patterns would handle Greek letter names in symbol parsing
    # This probes the underlying convention regex behavior that affects subscript handling
    from sympy.printing.conventions import _name_with_digits_p
    test_cases = ['omega0', 'alpha1', 'beta2', 'gamma3', 'delta4', 'epsilon5']
    results = {}
    for case in test_cases:
        match = _name_with_digits_p.match(case)
        if match:
            results[case] = {'base': match.group(1), 'digits': match.group(2)}
        else:
            results[case] = None
    return results


def probe_b1g1_13_omega_multidigit():
    """O04 [A vs others]: omega with multi-digit subscript should be handled correctly"""
    result = pretty_symbol('omega_10', _use_unicode=True)
    return result


def probe_b1g1_14_omega_mixed():
    """O04 [A vs others]: omega with mixed subscript characters"""
    result = pretty_symbol('omega_01', _use_unicode=True)
    return result


def probe_b1g1_15_omega_underscore():
    """O04 [A vs others]: omega with underscore notation"""
    result = pretty_symbol('omega_0', _use_unicode=True)
    return result


def probe_b1g1_16_omega_dot_notation():
    """O04 [A vs others]: omega with dot notation (alternative subscript format)"""
    result = pretty_symbol('omega.0', _use_unicode=True)
    return result


def probe_b1g1_17_pprint_omega_matrix():
    """O01 [A vs others]: pprint of matrix containing omega subscript symbols"""
    # Create a simple expression that would use pretty_symbol internally
    # Since we can't create the exact matrix from the example without full sympy setup,
    # we test the printer's behavior with omega symbols
    printer = PrettyPrinter({'use_unicode': True})
    # Test with a symbol that would be formatted
    result = printer._print_symbol(Symbol('omega_0'))
    return str(result)


def probe_b1g1_18_omega_capital():
    """O04 [A vs others]: capital Omega with subscript"""
    result = pretty_symbol('Omega_0', _use_unicode=True)
    return result


def probe_b1g1_19_omega_complex():
    """O04 [A vs others]: omega with complex subscript notation"""
    result = pretty_symbol('omega_012', _use_unicode=True)
    return result


def probe_b1g1_20_omega_edge_case():
    """O04 [A vs others]: omega with empty subscript or edge cases"""
    results = {}
    results['omega_'] = pretty_symbol('omega_', _use_unicode=True)
    results['omega'] = pretty_symbol('omega', _use_unicode=True)
    results['omega__0'] = pretty_symbol('omega__0', _use_unicode=True)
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
