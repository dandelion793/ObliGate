def probe_01_sbcnt_composite():
    """O01: Parse '10+3J/m/s/kpc2' correctly as 1e3 * J / (m * s * kpc**2)"""
    from astropy.units import Unit
    u = Unit('10+3J/m/s/kpc2', format='cds')
    # Observe the string representation which shows the structure
    return str(u)


def probe_02_sblne_composite():
    """O02: Parse '10-7J/s/kpc2' correctly as 1e-7 * J / (s * kpc**2)"""
    from astropy.units import Unit
    u = Unit('10-7J/s/kpc2', format='cds')
    return str(u)


def probe_03_left_to_right_division():
    """O03: 'a/b/c' should parse as a/(b*c), not (a/b)/c [A vs C vs D]: test with simple units"""
    from astropy.units import Unit
    # Test with simple units to isolate division order logic
    u = Unit('m/s/kpc', format='cds')
    return str(u)


def probe_04_simple_units_preserve():
    """PRESERVE: Simple units like 'J', 'm', 's', 'kpc' must continue to work"""
    from astropy.units import Unit
    units = ['J', 'm', 's', 'kpc']
    results = {}
    for u_str in units:
        u = Unit(u_str, format='cds')
        results[u_str] = str(u)
    return results


def probe_05_prefixed_units_preserve():
    """PRESERVE: Prefixed units like '10+3J', '10-7J' must continue to work"""
    from astropy.units import Unit
    units = ['10+3J', '10-7J', '10+0m']
    results = {}
    for u_str in units:
        u = Unit(u_str, format='cds')
        results[u_str] = str(u)
    return results


def probe_06_cds_header_usage():
    """O06: CdsHeader should continue to use Unit(unit, format='cds', parse_strict='warn') without modification"""
    # This tests that the public API remains callable - we can't test internal usage directly,
    # but we can verify the Unit constructor with these args works as expected
    from astropy.units import Unit
    # Try the exact signature mentioned
    u = Unit('10+3J/m/s/kpc2', format='cds', parse_strict='warn')
    return str(u)


def probe_07_nested_parentheses():
    """O03 [A vs B vs C vs D]: Test division order with parentheses: '(m/s)/kpc' vs 'm/(s/kpc)'"""
    from astropy.units import Unit
    # CDS standard uses parentheses for grouping, so test both forms
    try:
        u1 = Unit('(m/s)/kpc', format='cds')
        u2 = Unit('m/(s/kpc)', format='cds')
        return {'(m/s)/kpc': str(u1), 'm/(s/kpc)': str(u2)}
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_08_multiple_divisions():
    """O03 [A vs B vs C vs D]: Test 'a/b/c/d' to see if it's parsed as a/(b*c*d) or ((a/b)/c)/d"""
    from astropy.units import Unit
    u = Unit('J/m/s/kpc2', format='cds')
    return str(u)


def probe_09_power_in_divisor():
    """O03 [A vs B vs C vs D]: Test 'J/s/kpc2' where kpc2 has implicit power"""
    from astropy.units import Unit
    u = Unit('J/s/kpc2', format='cds')
    return str(u)


def probe_10_mixed_prefix_and_division():
    """O01 and O02 [A vs B vs C vs D]: Test '10+3J/m/s/kpc2' vs '10-7J/s/kpc2' together"""
    from astropy.units import Unit
    u1 = Unit('10+3J/m/s/kpc2', format='cds')
    u2 = Unit('10-7J/s/kpc2', format='cds')
    return {'sbcnt': str(u1), 'sbline': str(u2)}


def probe_11_dimensionless():
    """PRESERVE: DIMENSIONLESS unit must continue to work"""
    from astropy.units import Unit
    u = Unit('---', format='cds')
    return str(u)


def probe_12_complex_composite():
    """O03 [A vs B vs C vs D]: Test complex case '10+3J/m/s/kpc2/Hz'"""
    from astropy.units import Unit
    u = Unit('10+3J/m/s/kpc2/Hz', format='cds')
    return str(u)


def probe_13_product_vs_division():
    """O03 [A vs B vs C vs D]: Test interaction of product and division: 'm*s/kg'"""
    from astropy.units import Unit
    u = Unit('m*s/kg', format='cds')
    return str(u)


def probe_14_division_with_prefix_first():
    """O01 [A vs B vs C vs D]: Test prefix before division: '10+3J/m'"""
    from astropy.units import Unit
    u = Unit('10+3J/m', format='cds')
    return str(u)


def probe_15_division_with_prefix_middle():
    """O01 [A vs B vs C vs D]: Test prefix in middle: 'J/10+3m' (should be invalid per CDS but test behavior)"""
    from astropy.units import Unit
    try:
        u = Unit('J/10+3m', format='cds')
        return str(u)
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_16_empty_string():
    """PRESERVE: Edge case - empty string handling"""
    from astropy.units import Unit
    try:
        u = Unit('', format='cds')
        return str(u)
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_17_only_prefix():
    """O05 [A vs B vs C vs D]: Test prefix without unit: '10+3'"""
    from astropy.units import Unit
    try:
        u = Unit('10+3', format='cds')
        return str(u)
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_18_mrt_example_sbcnt():
    """O01: Reproduce the exact MRT example SBCONT unit"""
    from astropy.units import Unit
    u = Unit('10+3J/m/s/kpc2', format='cds')
    # Check if it matches expected: 1e3 * J / (m * s * kpc**2)
    return str(u)


def probe_19_mrt_example_sbline():
    """O02: Reproduce the exact MRT example SBLINE unit"""
    from astropy.units import Unit
    u = Unit('10-7J/s/kpc2', format='cds')
    return str(u)


def probe_20_division_associativity():
    """O03 [A vs B vs C vs D]: Critical test for left-to-right vs right-to-left: 'a/b/c' should equal 'a/(b*c)'"""
    from astropy.units import Unit
    # Parse 'a/b/c' and compare with explicit 'a/(b*c)'
    try:
        u1 = Unit('J/m/s', format='cds')
        u2 = Unit('J/(m*s)', format='cds')
        return {'a_b_c': str(u1), 'a_b_c_explicit': str(u2), 'equal': str(u1) == str(u2)}
    except Exception as e:
        return f"error: {type(e).__name__}"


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
