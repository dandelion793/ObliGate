def probe_01_omega_subscript():
    """O01: pretty_symbol should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when _use_unicode is True"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    # Create a printer with unicode enabled
    printer = PrettyPrinter({"use_unicode": True})
    
    # Test omega with subscript 0
    result = pretty_symbol('omega_0', False)
    return result

def probe_02_latin_subscript():
    """O02: pretty_symbol should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('t_0', False)
    return result

def probe_03_beta_subscript():
    """O03: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('beta_0', False)
    return result

def probe_04_omega_direct():
    """O04: pretty_symbol should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('omega_0', False)
    return result

def probe_05_alpha_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('alpha_0', False)
    return result

def probe_06_gamma_subscript():
    """O06: The change should not break existing Unicode subscript functionality for Latin letters, digits, and symbols"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('gamma_1', False)
    return result

def probe_07_omega_no_subscript():
    """PRESERVE: omega without subscript should work normally"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('omega', False)
    return result

def probe_08_beta_no_subscript():
    """PRESERVE: beta without subscript should work normally"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('beta', False)
    return result

def probe_09_latin_multiple_digits():
    """PRESERVE: Latin letters with multiple digit subscripts should work"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('t_10', False)
    return result

def probe_10_greek_multiple_digits():
    """PRESERVE: Greek letters with multiple digit subscripts should work"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('omega_12', False)
    return result

def probe_11_mixed_subscript():
    """O01 [B vs C vs D]: Different regex patterns will handle mixed Greek/Latin names differently"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('omega12', False)  # no underscore
    return result

def probe_12_greek_letter_only():
    """O05 [B vs C vs D]: Different regex patterns may affect Greek letter detection"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('alpha', False)
    return result

def probe_13_omega_with_digits_no_underscore():
    """O04 [B vs C vs D]: How different regex patterns handle omega followed by digits without underscore"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('omega0', False)
    return result

def probe_14_beta_with_digits_no_underscore():
    """O03 [B vs C vs D]: How different regex patterns handle beta followed by digits without underscore"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('beta0', False)
    return result

def probe_15_alpha_with_digits_no_underscore():
    """O05 [B vs C vs D]: How different regex patterns handle alpha followed by digits without underscore"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('alpha0', False)
    return result

def probe_16_omega_subscript_1():
    """O04 [A vs B vs C vs D]: Different implementations may handle omega_1 differently"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('omega_1', False)
    return result

def probe_17_gamma_subscript_2():
    """O03 [A vs B vs C vs D]: Different implementations may handle gamma_2 differently"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('gamma_2', False)
    return result

def probe_18_rho_subscript_3():
    """O03 [A vs B vs C vs D]: Different implementations may handle rho_3 differently"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('rho_3', False)
    return result

def probe_19_phi_subscript_4():
    """O03 [A vs B vs C vs D]: Different implementations may handle phi_4 differently"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('phi_4', False)
    return result

def probe_20_chi_subscript_5():
    """O03 [A vs B vs C vs D]: Different implementations may handle chi_5 differently"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    result = pretty_symbol('chi_5', False)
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
