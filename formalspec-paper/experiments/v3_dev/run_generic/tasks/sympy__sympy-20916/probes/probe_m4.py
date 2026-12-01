def probe_01_omega_subscript_unicode():
    """O01: pretty_symbol should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when _use_unicode is True"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty import PrettyPrinter
    # Test omega with subscript 0
    result = pretty_symbol('omega_0', use_unicode=True)
    return result

def probe_02_latin_subscript_preserve():
    """PRESERVE: pretty_symbol should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('t_0', use_unicode=True)
    return result

def probe_03_beta_subscript_preserve():
    """PRESERVE: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('beta_0', use_unicode=True)
    return result

def probe_04_gamma_subscript_preserve():
    """PRESERVE: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('gamma_1', use_unicode=True)
    return result

def probe_05_rho_subscript_preserve():
    """PRESERVE: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('rho_2', use_unicode=True)
    return result

def probe_06_phi_subscript_preserve():
    """PRESERVE: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('phi_3', use_unicode=True)
    return result

def probe_07_chi_subscript_preserve():
    """PRESERVE: pretty_symbol should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('chi_4', use_unicode=True)
    return result

def probe_08_omega_subscript_digit():
    """O04: pretty_symbol should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('omega_5', use_unicode=True)
    return result

def probe_09_omega_subscript_multiple_digits():
    """O04: pretty_symbol should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('omega_10', use_unicode=True)
    return result

def probe_10_alpha_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('alpha_0', use_unicode=True)
    return result

def probe_11_delta_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('delta_0', use_unicode=True)
    return result

def probe_12_epsilon_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('epsilon_0', use_unicode=True)
    return result

def probe_13_eta_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('eta_0', use_unicode=True)
    return result

def probe_14_theta_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('theta_0', use_unicode=True)
    return result

def probe_15_kappa_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('kappa_0', use_unicode=True)
    return result

def probe_16_lambda_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('lambda_0', use_unicode=True)
    return result

def probe_17_mu_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('mu_0', use_unicode=True)
    return result

def probe_18_nu_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('nu_0', use_unicode=True)
    return result

def probe_19_xi_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('xi_0', use_unicode=True)
    return result

def probe_20_pi_subscript():
    """O05: sub dictionary should include Unicode subscript mappings for all Greek letters that have Unicode subscript equivalents"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    result = pretty_symbol('pi_0', use_unicode=True)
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
