import tempfile
import os
from sympy import symbols, Matrix, pprint
from sympy.printing.pretty import pretty
from sympy.printing.pretty.pretty_symbology import pretty_use_unicode, pretty_try_use_unicode


def probe_01_omega_subscript():
    """
    O01: `pretty_symbol` should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when `_use_unicode` is True
    O04: `pretty_symbol` should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')
    """
    # Set up unicode printing
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create symbols as in the change request example
        t0, t1, t2 = symbols('t_0 t_1 t_2')
        w0 = symbols('omega_0')  # This should become ω₀
        
        # Build the matrix from the example
        matrix = Matrix([[-t0*w0, -t1*w0, -t2*w0]])
        
        # Get the pretty string representation
        result = pretty(matrix)
        return result
    finally:
        # Restore original setting
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_02_latin_subscript():
    """
    O02: `pretty_symbol` should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)
    PRESERVE: Latin letter subscripts should continue to work (as shown in the 'Good' example)
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create symbols with Latin letters and subscripts
        t0, t1, t2 = symbols('t_0 t_1 t_2')
        w0 = symbols('w_0')
        
        # Build the matrix from the 'Good' example
        matrix = Matrix([[-t0*w0, -t1*w0, -t2*w0]])
        
        result = pretty(matrix)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_03_beta_subscript():
    """
    O03: `pretty_symbol` should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts
    PRESERVE: Beta with subscript should continue to work as before
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create beta with subscript
        b0 = symbols('beta_0')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * b0
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_04_gamma_subscript():
    """
    O03: `pretty_symbol` should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts
    PRESERVE: Gamma with subscript should continue to work as before
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create gamma with subscript
        g0 = symbols('gamma_0')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * g0
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_05_rho_subscript():
    """
    O03: `pretty_symbol` should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts
    PRESERVE: Rho with subscript should continue to work as before
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create rho with subscript
        r0 = symbols('rho_0')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * r0
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_06_phi_subscript():
    """
    O03: `pretty_symbol` should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts
    PRESERVE: Phi with subscript should continue to work as before
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create phi with subscript
        p0 = symbols('phi_0')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * p0
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_07_chi_subscript():
    """
    O03: `pretty_symbol` should preserve existing behavior for Greek letters that are already supported (beta, gamma, rho, phi, chi) with subscripts
    PRESERVE: Chi with subscript should continue to work as before
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create chi with subscript
        c0 = symbols('chi_0')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * c0
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_08_omega_no_subscript():
    """
    O06: The change should not break existing Unicode subscript functionality for Latin letters, digits, and symbols
    PRESERVE: Omega without subscript should still work
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create omega without subscript
        omega = symbols('omega')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * omega
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_09_omega_multiple_subscripts():
    """
    O01: `pretty_symbol` should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when `_use_unicode` is True
    O04: `pretty_symbol` should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create omega with multiple subscripts
        w0, w1, w2 = symbols('omega_0 omega_1 omega_2')
        t0 = symbols('t_0')
        
        # Simple expression to test formatting
        expr = -t0 * w0 + w1 * w2
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_10_latin_and_greek_mixed():
    """
    O02: `pretty_symbol` should preserve existing behavior for Latin letters with subscripts
    O04: `pretty_symbol` should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters
    O06: The change should not break existing Unicode subscript functionality for Latin letters, digits, and symbols
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create mixed Latin and Greek with subscripts
        t0, t1 = symbols('t_0 t_1')
        w0, w1 = symbols('omega_0 omega_1')
        
        # Expression with both types
        expr = Matrix([[-t0*w0, -t1*w1]])
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_11_omega_with_digit_only():
    """
    O04: `pretty_symbol` should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Test omega with subscript digit only (no underscore needed in symbol name)
        w0 = symbols('omega0')  # This should be interpreted as omega with subscript 0
        t0 = symbols('t_0')
        
        expr = -t0 * w0
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


def probe_12_omega_with_double_digit():
    """
    O01: `pretty_symbol` should format Greek letters with subscript digits using Unicode subscript characters (e.g., 'ω₀') when `_use_unicode` is True
    O04: `pretty_symbol` should handle the Greek letter 'omega' (ω) with subscript digits using Unicode subscript characters (e.g., 'ω₀' instead of 'ω0')
    """
    old_setting = pretty_use_unicode()
    try:
        pretty_try_use_unicode(True)
        
        # Create omega with double digit subscript
        w10 = symbols('omega_10')
        t0 = symbols('t_0')
        
        expr = -t0 * w10
        
        result = pretty(expr)
        return result
    finally:
        if old_setting:
            pretty_try_use_unicode(True)
        else:
            pretty_try_use_unicode(False)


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
