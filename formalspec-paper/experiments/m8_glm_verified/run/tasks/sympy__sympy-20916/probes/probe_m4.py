"""Behaviour probes for the pprint unicode Greek subscript fix."""


def probe_01_omega_digit_subscript():
    """O01: pretty_symbol renders subscript digit 0 on omega as Unicode subscript ₀"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('omega0')


def probe_02_alpha_digit_subscript():
    """O02: pretty_symbol renders subscript digit on alpha as Unicode subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('alpha0')


def probe_03_psi_digit_subscript():
    """O02: pretty_symbol renders subscript digit on psi as Unicode subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('psi0')


def probe_04_lamda_digit_subscript():
    """O02: pretty_symbol renders subscript digit on lamda (Unicode spelling) as Unicode subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('lamda0')


def probe_05_lambda_digit_subscript():
    """O02: pretty_symbol renders subscript digit on lambda (Python spelling) as Unicode subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('lambda0')


def probe_06_symbol_pipeline_omega0():
    """O01: Symbol omega0 pretty-prints with Unicode subscript digit through full pipeline"""
    from sympy import Symbol
    from sympy.printing.pretty import pretty
    from sympy.printing.pretty.pretty_symbology import pretty_use_unicode
    pretty_use_unicode(True)
    s = Symbol('omega0')
    return pretty(s, use_unicode=True)


def probe_07_greek_subscript_beta():
    """O03: Greek letter name beta as subscript should be found in sub dict and rendered as Greek subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('alpha_beta')


def probe_08_greek_subscript_rho():
    """O03: Greek letter name rho as subscript should be found in sub dict and rendered as Greek subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('x_rho')


def probe_09_latin_digit_subscript():
    """O04: Latin letter with digit subscript must continue to render correctly as Unicode subscript"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('t0')


def probe_10_latin_letter_subscript():
    """O04: Latin letter with Latin subscript must continue to render correctly"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('w_i')


def probe_11_greek_no_subscript():
    """O05: Greek letter omega without subscript must render as Unicode Greek character ω"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('omega')


def probe_12_greek_subscript_phi():
    """O06: Greek subscript letter phi must produce Unicode Greek subscript form"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('x_phi')


def probe_13_greek_subscript_chi():
    """O06: Greek subscript letter chi must produce Unicode Greek subscript form"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('x_chi')


def probe_14_greek_subscript_not_in_sub_dict():
    """O07: Greek letter name as subscript not in sub dict should be translated via translate"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('omega_alpha')


def probe_15_omega_underscore_zero():
    """O07: pretty_list translates and looks up digit subscript on Greek base via underscore syntax"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('omega_0')


def probe_16_latin_no_subscript():
    """PRESERVE: Latin letter without subscript renders as-is"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('x')


def probe_17_greek_superscript():
    """PRESERVE: Greek letter with digit superscript renders correctly"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('omega__2')


def probe_18_capital_greek():
    """PRESERVE: Capital Greek letter renders correctly as Unicode capital"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol, pretty_use_unicode
    pretty_use_unicode(True)
    return pretty_symbol('Omega')


def probe_19_change_request_example():
    """O01: Reproduce the exact example from the change request - t0, w0, omega0"""
    from sympy import Symbol
    from sympy.printing.pretty import pretty
    from sympy.printing.pretty.pretty_symbology import pretty_use_unicode
    pretty_use_unicode(True)
    t0 = Symbol('t0')
    w0 = Symbol('w0')
    omega0 = Symbol('omega0')
    return {
        't0': pretty(t0, use_unicode=True),
        'w0': pretty(w0, use_unicode=True),
        'omega0': pretty(omega0, use_unicode=True),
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
