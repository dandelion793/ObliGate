def probe_01_rst_init_accepts_header_rows():
    """O01: RST class in astropy/io/ascii/rst.py should accept a header_rows parameter in its __init__ method when instantiated"""
    from astropy.io.ascii.rst import RST
    # Try to instantiate RST with header_rows parameter
    writer = RST(header_rows=["name", "unit"])
    return hasattr(writer, 'header_rows') and writer.header_rows == ["name", "unit"]


def probe_02_rst_init_passes_header_rows_to_parent():
    """O02: RST class in astropy/io/ascii/rst.py should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    from astropy.io.ascii.fixedwidth import FixedWidth
    # Check that RST inherits from FixedWidth and that header_rows is stored
    writer = RST(header_rows=["name", "unit"])
    # Since FixedWidth doesn't expose header_rows directly in its interface,
    # we check that the attribute exists on the instance (which would come from FixedWidth.__init__)
    return hasattr(writer, 'header_rows') and writer.header_rows == ["name", "unit"]


def probe_03_simplerstheader_uses_header_rows():
    """O03: SimpleRSTHeader class in astropy/io/ascii/rst.py should inherit the header_rows attribute from FixedWidthHeader and use it for header generation"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    from astropy.io.ascii.fixedwidth import FixedWidthHeader
    # Check inheritance and attribute access
    header = SimpleRSTHeader()
    # The attribute should exist even if not set explicitly (due to inheritance from FixedWidthHeader)
    # We'll check that it has the attribute and that it's accessible
    return hasattr(header, 'header_rows')


def probe_04_rst_init_defaults_header_rows_to_name():
    """O04: RST class in astropy/io/ascii/rst.py should maintain backward compatibility by defaulting header_rows to ["name"] when not specified"""
    from astropy.io.ascii.rst import RST
    writer = RST()
    return writer.header_rows == ["name"]


def probe_05_rst_writer_with_name_unit_header():
    """O05: The RST writer should generate appropriate reStructuredText table headers when header_rows=["name", "unit"] is specified, similar to how ascii.fixed_width does it"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    # Create test table
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Capture output
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst", header_rows=["name", "unit"])
        result = output.getvalue()
        output.close()
        return result
    except Exception as e:
        output.close()
        raise e


def probe_06_rst_writer_preserves_existing_behavior():
    """O06: The RST writer should preserve existing behavior when header_rows is not specified (i.e., only show column names in the header)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    # Create test table
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Capture output without header_rows
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst")
        result = output.getvalue()
        output.close()
        return result
    except Exception as e:
        output.close()
        raise e


def probe_07_rst_init_accepts_empty_header_rows():
    """PRESERVE: RST initialization should handle empty header_rows list gracefully"""
    from astropy.io.ascii.rst import RST
    writer = RST(header_rows=[])
    return writer.header_rows == []


def probe_08_rst_init_accepts_single_header_row():
    """PRESERVE: RST initialization should handle single-item header_rows list"""
    from astropy.io.ascii.rst import RST
    writer = RST(header_rows=["unit"])
    return writer.header_rows == ["unit"]


def probe_09_rst_init_accepts_none_header_rows():
    """PRESERVE: RST initialization should handle None header_rows gracefully (if supported)"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=None)
        return writer.header_rows is None
    except TypeError:
        # If None is not accepted, that's also an observation
        return "TypeError_raised"


def probe_10_rst_init_with_mixed_header_rows():
    """PRESERVE: RST initialization should handle mixed header rows like ["name", "description"]"""
    from astropy.io.ascii.rst import RST
    writer = RST(header_rows=["name", "description"])
    return writer.header_rows == ["name", "description"]


def probe_11_rst_writer_error_on_unknown_header_rows():
    """PRESERVE: RST writer should raise appropriate error when given unsupported header_rows values"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Try with invalid header_rows value
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst", header_rows=["invalid"])
        result = output.getvalue()
        output.close()
        return result
    except Exception as e:
        output.close()
        return type(e).__name__


def probe_12_rst_writer_with_no_units():
    """PRESERVE: RST writer should work correctly with tables that have no units"""
    from astropy.table import Table
    from io import StringIO
    
    tbl = Table({'col1': [1, 2], 'col2': [3.0, 4.0]})
    
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst", header_rows=["name"])
        result = output.getvalue()
        output.close()
        return result
    except Exception as e:
        output.close()
        raise e


def probe_13_rst_init_signature_inspection():
    """O01: Verify RST.__init__ signature accepts header_rows parameter"""
    import inspect
    from astropy.io.ascii.rst import RST
    sig = inspect.signature(RST.__init__)
    return "header_rows" in sig.parameters


def probe_14_rst_header_class_has_header_rows_attr():
    """O03: Verify SimpleRSTHeader instance has header_rows attribute after RST instantiation"""
    from astropy.io.ascii.rst import RST
    writer = RST(header_rows=["name", "unit"])
    return hasattr(writer.header_class(), 'header_rows')


def probe_15_rst_writer_with_three_header_rows():
    """O05: Test RST writer with three header rows to verify extensibility"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst", header_rows=["name", "unit", "description"])
        result = output.getvalue()
        output.close()
        return result
    except Exception as e:
        output.close()
        raise e


def probe_16_rst_init_with_custom_delimiter_pad():
    """PRESERVE: RST initialization should still accept delimiter_pad parameter alongside header_rows"""
    from astropy.io.ascii.rst import RST
    # Original RST constructor had delimiter_pad=None, bookend=False
    # Check that both can be used together
    try:
        writer = RST(delimiter_pad=" ", bookend=True, header_rows=["name"])
        return {"delimiter_pad": writer.delimiter_pad, "bookend": writer.bookend, "header_rows": writer.header_rows}
    except Exception as e:
        return type(e).__name__


def probe_17_rst_writer_output_structure():
    """O05: Verify RST output structure when using header_rows=["name", "unit"] contains expected separator lines"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst", header_rows=["name", "unit"])
        result = output.getvalue()
        output.close()
        
        # Check for expected RST structure: header separator line, then content separator line
        lines = result.strip().split('\n')
        if len(lines) >= 4:
            # Should have at least: header line, separator line, second header line, separator line, data
            return {
                "line_count": len(lines),
                "first_separator": lines[1].strip() == "=" * len(lines[0].strip()),
                "second_separator": lines[3].strip() == "=" * len(lines[2].strip())
            }
        return {"line_count": len(lines)}
    except Exception as e:
        output.close()
        raise e


def probe_18_rst_init_backward_compatibility_check():
    """O04: Verify RST can be instantiated without any parameters and has correct defaults"""
    from astropy.io.ascii.rst import RST
    writer = RST()
    # Check all expected attributes are present and have correct defaults
    return {
        "header_rows": writer.header_rows,
        "delimiter_pad": writer.delimiter_pad,
        "bookend": writer.bookend
    }


def probe_19_rst_writer_with_empty_table():
    """PRESERVE: RST writer should handle empty tables correctly"""
    from astropy.table import Table
    from io import StringIO
    
    tbl = Table()
    
    output = StringIO()
    try:
        tbl.write(output, format="ascii.rst")
        result = output.getvalue()
        output.close()
        return result
    except Exception as e:
        output.close()
        raise e


def probe_20_rst_init_with_header_rows_and_other_kwargs():
    """O02: Verify RST passes header_rows to parent while preserving other kwargs"""
    from astropy.io.ascii.rst import RST
    # Check that multiple parameters can be passed simultaneously
    try:
        writer = RST(delimiter_pad=None, bookend=False, header_rows=["name", "unit"])
        return {
            "header_rows": writer.header_rows,
            "delimiter_pad": writer.delimiter_pad,
            "bookend": writer.bookend
        }
    except Exception as e:
        return type(e).__name__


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
