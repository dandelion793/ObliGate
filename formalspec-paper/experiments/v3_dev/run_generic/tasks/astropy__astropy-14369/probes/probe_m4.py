import re

def probe_01_cds_composite_division_order():
    """O03: Verify left-to-right division order for composite units (a/b/c -> a/(b*c))"""
    try:
        from astropy.units import Unit
        # Parse 'J/m/s/kpc2' - should be J/(m*s*kpc**2), not ((J/m)/s)/kpc2
        unit = Unit('J/m/s/kpc2', format='cds', parse_strict='warn')
        # Check the structure by converting to string and examining division grouping
        # We'll look at the canonical representation to see if denominators are grouped
        str_rep = str(unit)
        # In correct parsing, kpc2 should be in denominator with m and s
        # We'll check if it contains '/ (m s kpc2)' pattern or similar grouping
        return str_rep
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_cds_prefixed_power_positive():
    """O01: Verify parsing of positive prefixed power '10+3J/m/s/kpc2'"""
    try:
        from astropy.units import Unit
        unit = Unit('10+3J/m/s/kpc2', format='cds', parse_strict='warn')
        return str(unit)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_cds_prefixed_power_negative():
    """O02: Verify parsing of negative prefixed power '10-7J/s/kpc2'"""
    try:
        from astropy.units import Unit
        unit = Unit('10-7J/s/kpc2', format='cds', parse_strict='warn')
        return str(unit)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_cds_simple_units():
    """O04: Verify parsing of simple units like 'J', 'm', 's', 'kpc'"""
    try:
        from astropy.units import Unit
        results = {}
        for unit_str in ['J', 'm', 's', 'kpc']:
            u = Unit(unit_str, format='cds', parse_strict='warn')
            results[unit_str] = str(u)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_cds_prefixed_simple_units():
    """O05: Verify parsing of prefixed simple units like '10+3J', '10-7J'"""
    try:
        from astropy.units import Unit
        results = {}
        for unit_str in ['10+3J', '10-7J', '10+0m', '10-1s']:
            u = Unit(unit_str, format='cds', parse_strict='warn')
            results[unit_str] = str(u)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_cds_mixed_prefix_and_composite():
    """O01,O02,O03: Verify mixed case '10+3J/m/s/kpc2' vs '10-7J/s/kpc2'"""
    try:
        from astropy.units import Unit
        results = {}
        for unit_str in ['10+3J/m/s/kpc2', '10-7J/s/kpc2']:
            u = Unit(unit_str, format='cds', parse_strict='warn')
            results[unit_str] = str(u)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_cds_division_associativity():
    """O03: Test associativity with explicit parentheses vs implicit: 'J/(m*s*kpc2)' vs 'J/m/s/kpc2'"""
    try:
        from astropy.units import Unit
        results = {}
        # These should be equivalent in correct implementation
        u1 = Unit('J/(m*s*kpc2)', format='cds', parse_strict='warn')
        u2 = Unit('J/m/s/kpc2', format='cds', parse_strict='warn')
        results['parenthesized'] = str(u1)
        results['implicit'] = str(u2)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_cds_power_notation():
    """O01,O02: Verify power notation handling in 'kpc2' vs 'kpc^2'"""
    try:
        from astropy.units import Unit
        results = {}
        # CDS uses kpc2, not kpc^2
        u1 = Unit('kpc2', format='cds', parse_strict='warn')
        u2 = Unit('kpc^2', format='cds', parse_strict='warn')
        results['kpc2'] = str(u1)
        results['kpc^2'] = str(u2)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_cds_complex_composite():
    """O01,O02,O03: Complex composite '10+6erg/cm2/s/Hz'"""
    try:
        from astropy.units import Unit
        unit = Unit('10+6erg/cm2/s/Hz', format='cds', parse_strict='warn')
        return str(unit)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_cds_empty_string():
    """PRESERVE: Empty string input should fail gracefully"""
    try:
        from astropy.units import Unit
        unit = Unit('', format='cds', parse_strict='warn')
        return str(unit)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_cds_whitespace_handling():
    """PRESERVE: Whitespace handling in CDS units (should be stripped)"""
    try:
        from astropy.units import Unit
        results = {}
        for unit_str in [' J ', '10+3J / m / s', 'J/m/s/kpc2 ']:
            u = Unit(unit_str, format='cds', parse_strict='warn')
            results[unit_str] = str(u)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_cds_unknown_unit():
    """PRESERVE: Unknown unit should raise appropriate error"""
    try:
        from astropy.units import Unit
        unit = Unit('unknown_unit', format='cds', parse_strict='warn')
        return str(unit)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_cds_case_insensitivity():
    """PRESERVE: Case insensitivity for unit names"""
    try:
        from astropy.units import Unit
        results = {}
        for unit_str in ['J', 'j', 'KPC2', 'kpc2', 'ERG', 'erg']:
            u = Unit(unit_str, format='cds', parse_strict='warn')
            results[unit_str] = str(u)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_cds_no_prefix():
    """PRESERVE: Units without prefix should work"""
    try:
        from astropy.units import Unit
        results = {}
        for unit_str in ['m/s', 'J/kpc2', 'erg/s/Hz']:
            u = Unit(unit_str, format='cds', parse_strict='warn')
            results[unit_str] = str(u)
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_cds_multiple_prefixes():
    """O01,O02: Multiple prefixes in one unit string"""
    try:
        from astropy.units import Unit
        # This is unusual but should be handled
        unit = Unit('10+3J/10-2m', format='cds', parse_strict='warn')
        return str(unit)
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
