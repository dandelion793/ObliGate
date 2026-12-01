import sys
from io import StringIO

def probe_01_accepts_header_rows_param():
    """O01: RST class should accept a header_rows parameter in its __init__ method when instantiated"""
    from astropy.io.ascii.rst import RST
    # Try to instantiate RST with header_rows parameter - should not raise TypeError
    try:
        writer = RST(header_rows=["name"])
        return type(writer).__name__
    except TypeError as e:
        if "unexpected keyword argument" in str(e) and "header_rows" in str(e):
            return "rejects_header_rows"
        raise

def probe_02_passes_header_rows_to_parent():
    """O02: RST class should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    # This is observable through the header_rows attribute being available on the instance
    try:
        writer = RST(header_rows=["name", "unit"])
        # Check if header_rows is accessible via the header object
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "no_header_rows_attr"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_03_simple_rst_header_uses_header_rows():
    """O03: SimpleRSTHeader class should inherit the header_rows attribute from FixedWidthHeader and use it for header generation"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    from astropy.io.ascii.fixedwidth import FixedWidthHeader
    # Check inheritance relationship and attribute availability
    if issubclass(SimpleRSTHeader, FixedWidthHeader):
        # Try to instantiate and check if header_rows is accessible
        try:
            header = SimpleRSTHeader()
            if hasattr(header, 'header_rows'):
                return "has_header_rows_attr"
            else:
                return "missing_header_rows_attr"
        except Exception as e:
            return f"init_error: {type(e).__name__}"
    else:
        return "not_subclass"

def probe_04_defaults_to_name_when_not_specified():
    """O04: RST class should maintain backward compatibility by defaulting header_rows to ["name"] when not specified"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST()
        # Check what header_rows defaults to
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "no_default_set"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_05_generates_two_row_headers_with_name_unit():
    """O05: The RST writer should generate appropriate reStructuredText table headers when header_rows=["name", "unit"] is specified"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture output
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_06_preserves_existing_behavior_no_header_rows():
    """PRESERVE: The RST writer should preserve existing behavior when header_rows is not specified (i.e., only show column names in the header)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture output
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_07_header_rows_none_behaves_like_default():
    """O04 [A vs B vs C vs D]: RST should handle header_rows=None the same as not specifying it"""
    from astropy.io.ascii.rst import RST
    try:
        writer1 = RST()
        writer2 = RST(header_rows=None)
        
        # Check if both have same header_rows value
        val1 = getattr(writer1.header, 'header_rows', None) or getattr(writer1.data, 'header_rows', None)
        val2 = getattr(writer2.header, 'header_rows', None) or getattr(writer2.data, 'header_rows', None)
        
        return (val1, val2)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_write_with_header_rows_unit_only():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=["unit"] should produce valid output"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_09_write_with_empty_header_rows():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=[] should produce minimal header"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=[])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_10_write_with_three_header_rows():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=["name", "unit", "format"] should handle multiple rows"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit", "format"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_11_data_start_line_calculation():
    """O02 [A vs B vs C vs D]: Check how data.start_line is set when header_rows is specified"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name", "unit"])
        if hasattr(writer, 'data') and hasattr(writer.data, 'start_line'):
            return writer.data.start_line
        else:
            return "no_start_line_attr"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_separator_line_position():
    """O05 [A vs B vs C vs D]: Check where the separator line appears in the output"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        
        lines = output.strip().split('\n')
        # Look for separator lines (lines of = characters)
        separator_lines = [i for i, line in enumerate(lines) if line.strip() and all(c == '=' for c in line.strip())]
        return separator_lines
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_13_backward_compatibility_with_fixed_width():
    """PRESERVE: ascii.fixed_width with header_rows=["name", "unit"] should still work (baseline for comparison)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.fixed_width", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return len(output.strip().split('\n'))
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_14_rst_without_header_rows_has_two_separators():
    """PRESERVE: RST without header_rows should have exactly two separator lines (top and bottom)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured.getvalue()
        sys.stdout = old_stdout
        
        lines = output.strip().split('\n')
        separator_lines = [i for i, line in enumerate(lines) if line.strip() and all(c == '=' for c in line.strip())]
        return len(separator_lines)
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_15_rst_with_header_rows_has_three_separators():
    """O05 [A vs B vs C vs D]: RST with header_rows=["name", "unit"] should have three separator lines (top, middle, bottom)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        
        lines = output.strip().split('\n')
        separator_lines = [i for i, line in enumerate(lines) if line.strip() and all(c == '=' for c in line.strip())]
        return len(separator_lines)
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_16_header_rows_attribute_on_writer_instance():
    """O02 [A vs B vs C vs D]: Check if header_rows attribute is directly available on RST instance"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name", "unit"])
        attrs = []
        if hasattr(writer, 'header_rows'):
            attrs.append('writer_header_rows')
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            attrs.append('header_header_rows')
        if hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            attrs.append('data_header_rows')
        return attrs
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_17_write_method_returns_lines_list():
    """O05 [A vs B vs C vs D]: Check what write() method returns (should be list of strings)"""
    from astropy.table import QTable
    import astropy.units as u
    from astropy.io.ascii.rst import RST
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        writer = RST(header_rows=["name"])
        # Call write method directly
        lines = writer.write([])
        return type(lines).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_rst_class_inheritance():
    """O02: Verify RST inherits from FixedWidth"""
    from astropy.io.ascii.rst import RST
    from astropy.io.ascii.fixedwidth import FixedWidth
    return issubclass(RST, FixedWidth)

def probe_19_simple_rst_header_position_line():
    """O03: Check SimpleRSTHeader.position_line value"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    header = SimpleRSTHeader()
    return getattr(header, 'position_line', None)

def probe_20_rst_write_with_header_rows_and_custom_delimiter():
    """O05 [A vs B vs C vs D]: RST with header_rows and custom delimiter_pad should work"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name"], delimiter_pad=" ")
        # Check if instantiation succeeds
        return "success"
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
