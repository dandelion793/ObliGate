import tempfile
import os
from astropy.table import Table
from astropy.units import Unit


def probe_01_sbcont_composite_unit():
    """O01: Unit class should correctly parse CDS format composite units like '10+3J/m/s/kpc2' to produce equivalent of 1e3 * J / (m * s * kpc**2)"""
    # Create minimal MRT content with SBCONT unit as in the report
    mrt_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  10+3J/m/s/kpc2    	SBCONT     Cont surface brightness
--------------------------------------------------------------------------------
ID0001     70.99200      
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(mrt_content)
        f.flush()
        try:
            dat = Table.read(f.name, format='ascii.cds')
            # Extract the unit for SBCONT column
            sbcont_unit = dat['SBCONT'].unit
            # Return string representation that reveals structure (avoiding potential formatting variations)
            return str(sbcont_unit)
        finally:
            os.unlink(f.name)


def probe_02_sbline_composite_unit():
    """O02: Unit class should correctly parse CDS format composite units like '10-7J/s/kpc2' to produce equivalent of 1e-7 * J / (s * kpc**2)"""
    # Create minimal MRT content with SBLINE unit as in the report
    mrt_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  23- 32 F10.5  10-7J/s/kpc2 		SBLINE     Line surface brightness
--------------------------------------------------------------------------------
ID0001                38.51040      
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(mrt_content)
        f.flush()
        try:
            dat = Table.read(f.name, format='ascii.cds')
            # Extract the unit for SBLINE column
            sbline_unit = dat['SBLINE'].unit
            return str(sbline_unit)
        finally:
            os.unlink(f.name)


def probe_03_division_order():
    """O03: The CDS unit parser should maintain left-to-right division order (a/b/c → a/(b*c))"""
    # Test parsing of composite division directly via Unit constructor with format='cds'
    # This isolates the unit parsing logic from table reading
    u = Unit('J/m/s/kpc2', format='cds')
    # Return string form that shows grouping; we expect it to be equivalent to J/(m*s*kpc**2)
    # Rather than (J/m)/s/kpc2 which would be same as J/(m*s*kpc2) but we want to verify structure
    # Use repr to see internal structure if possible, but fallback to str
    return str(u)


def probe_04_simple_units():
    """PRESERVE: Existing CDS unit parsing for simple units (like 'J', 'm', 's', 'kpc') must continue to work correctly"""
    # Parse simple units with cds format
    u_j = Unit('J', format='cds')
    u_m = Unit('m', format='cds')
    u_s = Unit('s', format='cds')
    u_kpc = Unit('kpc', format='cds')
    return [str(u_j), str(u_m), str(u_s), str(u_kpc)]


def probe_05_prefixed_units():
    """PRESERVE: Existing CDS unit parsing for prefixed units (like '10+3J', '10-7J') must continue to work correctly"""
    # Parse prefixed units with cds format
    u_10p3j = Unit('10+3J', format='cds')
    u_10m7j = Unit('10-7J', format='cds')
    return [str(u_10p3j), str(u_10m7j)]


def probe_06_full_table_roundtrip():
    """O01, O02, O03: Full MRT table with both composite units as in the report"""
    # Reproduce exact MRT content from the report
    mrt_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  10+3J/m/s/kpc2    	SBCONT     Cont surface brightness
  23- 32 F10.5  10-7J/s/kpc2 		SBLINE     Line surface brightness
--------------------------------------------------------------------------------
ID0001     70.99200   38.51040      
ID0001     13.05120   28.19240      
ID0001     3.83610    10.98370      
ID0001     1.99101    6.78822       
ID0001     1.31142    5.01932      
"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(mrt_content)
        f.flush()
        try:
            dat = Table.read(f.name, format='ascii.cds')
            # Return units for both columns as strings
            return [str(dat['SBCONT'].unit), str(dat['SBLINE'].unit)]
        finally:
            os.unlink(f.name)


def probe_07_sbcont_expected_equivalence():
    """O01: Verify parsed SBCONT unit is equivalent to expected 1e3 * J / (m * s * kpc**2)"""
    # Parse the problematic unit and compare to expected construction
    parsed = Unit('10+3J/m/s/kpc2', format='cds')
    expected = Unit('1e3 * J / (m * s * kpc**2)')
    # Return boolean equivalence (astropy units support == for equivalence)
    return parsed == expected


def probe_08_sbline_expected_equivalence():
    """O02: Verify parsed SBLINE unit is equivalent to expected 1e-7 * J / (s * kpc**2)"""
    # Parse the problematic unit and compare to expected construction
    parsed = Unit('10-7J/s/kpc2', format='cds')
    expected = Unit('1e-7 * J / (s * kpc**2)')
    return parsed == expected


def probe_09_division_associativity_check():
    """O03: Check that J/m/s/kpc2 parses as J/(m*s*kpc2) not (J/m)/s/kpc2"""
    # In CDS standard, a/b/c means a/(b*c), so J/m/s/kpc2 should equal J/(m*s*kpc2)
    # Parse the chain and compare to explicit grouping
    chained = Unit('J/m/s/kpc2', format='cds')
    grouped = Unit('J/(m*s*kpc2)', format='cds')
    return chained == grouped


def probe_10_cds_format_required():
    """PRESERVE: Confirm that without format='cds', parsing behaves differently (to show cds format is necessary)"""
    # Parse same string without cds format to show difference
    # This preserves existing behavior — non-cds parsing should remain unchanged
    try:
        u_cds = Unit('10+3J/m/s/kpc2', format='cds')
        u_default = Unit('10+3J/m/s/kpc2')
        return [str(u_cds), str(u_default)]
    except Exception as e:
        return [str(e), "default_parse_failed"]


def probe_11_power_notation():
    """PRESERVE: CDS format should handle kpc2 (not kpc^2) correctly as per standard"""
    # Test kpc2 notation specifically mentioned in standard
    u = Unit('kpc2', format='cds')
    # Should be equivalent to kpc**2
    return str(u)


def probe_12_negative_exponent():
    """O02: Test negative exponent with different base (10-7 vs 10+3)"""
    # Parse 10-7J/s/kpc2 and check structure
    u = Unit('10-7J/s/kpc2', format='cds')
    return str(u)


def probe_13_mixed_prefix_and_division():
    """O01, O02: Test mixed case with prefix and multiple divisions"""
    # Parse unit like '10+2erg/cm2/s' which follows same pattern
    u = Unit('10+2erg/cm2/s', format='cds')
    return str(u)


def probe_14_cds_header_integration():
    """O06: Confirm CdsHeader uses Unit(unit, format='cds', parse_strict='warn') — test that this call path works"""
    # Since we cannot import CdsHeader directly without knowing its location,
    # and requirement says it should continue to use that call, we test that
    # the Unit constructor with those exact arguments works on a CDS unit
    try:
        u = Unit('10+3J/m/s/kpc2', format='cds', parse_strict='warn')
        return str(u)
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
