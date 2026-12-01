import sys
import tempfile
import os
from io import StringIO

def probe_01_rst_init_accepts_header_rows():
    """O01: RST class in astropy/io/ascii/rst.py should accept a header_rows parameter in its __init__ method when instantiated"""
    from astropy.io.ascii.rst import RST
    # Try to instantiate RST with header_rows parameter
    writer = RST(header_rows=["name", "unit"])
    return type(writer).__name__

def probe_02_rst_passes_header_rows_to_parent():
    """O02: RST class in astropy/io/ascii/rst.py should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    # This probe tests that instantiation doesn't fail due to unexpected argument
    # The fact that it succeeds implies the parameter is passed correctly to parent
    writer = RST(header_rows=["name", "unit"])
    # Check if header_rows attribute exists and was set
    return getattr(writer, 'header_rows', None)

def probe_03_simplerstheader_uses_header_rows():
    """O03: SimpleRSTHeader class in astropy/io/ascii/rst.py should inherit the header_rows attribute from FixedWidthHeader and use it for header generation"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    # Create a SimpleRSTHeader instance and check if it has header_rows attribute
    # Since SimpleRSTHeader inherits from FixedWidthHeader, this tests inheritance
    header = SimpleRSTHeader()
    return hasattr(header, 'header_rows')

def probe_04_rst_defaults_to_name():
    """O04: RST class in astropy/io/ascii/rst.py should maintain backward compatibility by defaulting header_rows to ["name"] when not specified"""
    from astropy.io.ascii.rst import RST
    writer = RST()
    return getattr(writer, 'header_rows', None)

def probe_05_rst_with_name_unit_header():
    """O05: The RST writer should generate appropriate reStructuredText table headers when header_rows=["name", "unit"] is specified, similar to how ascii.fixed_width does it"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    # Capture stdout
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured_output.getvalue()
        return output
    finally:
        sys.stdout = old_stdout

def probe_06_rst_preserves_existing_behavior():
    """PRESERVE: The RST writer should preserve existing behavior when header_rows is not specified (i.e., only show column names in the header)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    # Capture stdout
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured_output.getvalue()
        return output
    finally:
        sys.stdout = old_stdout

def probe_07_fixed_width_works_with_name_unit():
    """PRESERVE: ascii.fixed_width with header_rows=["name", "unit"] already works (as shown in the change request)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    # Capture stdout
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.fixed_width", header_rows=["name", "unit"])
        output = captured_output.getvalue()
        return output
    finally:
        sys.stdout = old_stdout

def probe_08_rst_without_header_rows_parameter():
    """PRESERVE: RST without header_rows parameter should work (existing behavior)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    # Capture stdout
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured_output.getvalue()
        return output
    finally:
        sys.stdout = old_stdout

def probe_09_rst_init_no_header_rows():
    """O04: RST class should work without header_rows parameter (backward compatibility)"""
    from astropy.io.ascii.rst import RST
    # Test that RST can be instantiated without header_rows
    writer = RST()
    return isinstance(writer, RST)

def probe_10_rst_header_rows_attribute_exists():
    """O02: RST instance should have header_rows attribute after initialization"""
    from astropy.io.ascii.rst import RST
    writer = RST(header_rows=["name", "unit"])
    return hasattr(writer, 'header_rows')

def probe_11_rst_header_rows_value():
    """O04: RST header_rows defaults to ["name"] when not specified"""
    from astropy.io.ascii.rst import RST
    writer = RST()
    return getattr(writer, 'header_rows', None)

def probe_12_rst_header_rows_custom_value():
    """O01: RST accepts custom header_rows value"""
    from astropy.io.ascii.rst import RST
    writer = RST(header_rows=["name", "unit"])
    return writer.header_rows

def probe_13_rst_write_with_header_rows():
    """O05: RST write method should accept header_rows parameter"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    output = StringIO()
    tbl.write(output, format="ascii.rst", header_rows=["name", "unit"])
    return output.getvalue()

def probe_14_rst_write_without_header_rows():
    """PRESERVE: RST write method should work without header_rows parameter"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    output = StringIO()
    tbl.write(output, format="ascii.rst")
    return output.getvalue()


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
