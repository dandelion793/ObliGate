def probe_01_cds_unit_parsing_basic():
    """PRESERVE: Basic CDS unit parsing with simple units works correctly"""
    from astropy.table import Table
    from io import StringIO
    
    # Minimal CDS table with simple unit
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  m               		LENGTH     Length in meters
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['LENGTH'].unit)

def probe_02_cds_unit_parsing_power():
    """PRESERVE: CDS unit parsing with powers (e.g., kpc2) works correctly"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  kpc2           		AREA       Area in square kpc
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['AREA'].unit)

def probe_03_cds_unit_parsing_exponent():
    """PRESERVE: CDS unit parsing with exponents (e.g., 10+3) works correctly"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  10+3J           		ENERGY     Energy in 10^3 J
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['ENERGY'].unit)

def probe_04_cds_unit_parsing_division_order():
    """O03: Composite unit with multiple divisions preserves correct order: 10+3J/m/s/kpc2"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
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
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['SBCONT'].unit)

def probe_05_cds_unit_parsing_division_order_negative():
    """O03: Composite unit with negative exponent and multiple divisions: 10-7J/s/kpc2"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  10-7J/s/kpc2 		SBLINE     Line surface brightness
--------------------------------------------------------------------------------
ID0001     38.51040      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['SBLINE'].unit)

def probe_06_cds_unit_parsing_complex_composite():
    """O03: Complex composite unit with mixed operations: 10+2erg/cm2/s/Hz"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  10+2erg/cm2/s/Hz  	FLUX       Flux density
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['FLUX'].unit)

def probe_07_cds_unit_parsing_mixed_exponents():
    """O03: Mixed positive and negative exponents in same unit: 10+3J/10-2m2"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  10+3J/10-2m2      	QUANTITY   Quantity with mixed exponents
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['QUANTITY'].unit)

def probe_08_cds_unit_parsing_nested_division():
    """O03: Nested division structure: J/(m2*s) should be equivalent to J/m2/s"""
    from astropy.table import Table
    from io import StringIO
    
    # Note: CDS standard doesn't use parentheses, but testing how parser handles them
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  J/(m2*s)         	FLOW       Flow rate
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['FLOW'].unit)

def probe_09_cds_unit_parsing_multiple_slashes():
    """O03: Unit with multiple consecutive slashes: erg//s//cm2 (should normalize to erg/s/cm2)"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  erg//s//cm2      	FLUX2      Flux with double slashes
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['FLUX2'].unit)

def probe_10_cds_unit_parsing_empty_unit():
    """PRESERVE: Empty unit field is handled gracefully"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5                  		NOUNIT     Column with no unit
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['NOUNIT'].unit)

def probe_11_cds_unit_parsing_whitespace_unit():
    """PRESERVE: Unit field with only whitespace is handled gracefully"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5                   		SPACEUNIT  Column with space unit
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['SPACEUNIT'].unit)

def probe_12_cds_unit_parsing_invalid_exponent():
    """O03: Invalid exponent format (no sign) should be handled consistently: 103J/m2"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  103J/m2          	INVALID    Invalid exponent format
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['INVALID'].unit)

def probe_13_cds_unit_parsing_mixed_case_units():
    """O03: Mixed case unit names should be handled consistently: ERG/M2/S"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  ERG/M2/S         	MIXED      Mixed case units
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['MIXED'].unit)

def probe_14_cds_unit_parsing_multiple_columns():
    """O03: Multiple columns with different composite units in same table"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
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
  34- 43 F10.5  erg/cm2/s         	ERGFLUX    Erg flux
--------------------------------------------------------------------------------
ID0001     70.99200   38.51040   1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return [str(t['SBCONT'].unit), str(t['SBLINE'].unit), str(t['ERGFLUX'].unit)]

def probe_15_cds_unit_parsing_no_exponent():
    """O03: Unit without exponent prefix: J/m/s/kpc2"""
    from astropy.table import Table
    from io import StringIO
    
    cds_content = """Title:
Authors:
Table:
================================================================================
Byte-by-byte Description of file: tab.txt
--------------------------------------------------------------------------------
   Bytes Format Units          		Label      Explanations
--------------------------------------------------------------------------------
   1- 10 A10    ---            		ID         ID
  12- 21 F10.5  J/m/s/kpc2       	BASIC      Basic SI composite
--------------------------------------------------------------------------------
ID0001     1.23450      
"""
    t = Table.read(StringIO(cds_content), format='ascii.cds')
    return str(t['BASIC'].unit)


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
