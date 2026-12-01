def probe_01_class_defaults():
    """O04, O05: SimpleRSTHeader.position_line and SimpleRSTData.start_line class-level defaults remain 0 and 3."""
    from astropy.io.ascii.rst import SimpleRSTHeader, SimpleRSTData
    return {
        "SimpleRSTHeader_position_line": SimpleRSTHeader.position_line,
        "SimpleRSTData_start_line": SimpleRSTData.start_line,
    }


def probe_02_rst_init_default_header_rows():
    """O01: RST() with no args should pass default header_rows=['name'] to parent FixedWidth."""
    from astropy.io.ascii.rst import RST
    r = RST()
    return {
        "header_header_rows": list(r.header.header_rows),
        "data_header_rows": list(r.data.header_rows),
    }


def probe_03_rst_init_accepts_header_rows():
    """O01: RST.__init__ should accept header_rows keyword argument and pass it through."""
    from astropy.io.ascii.rst import RST
    r = RST(header_rows=["name", "unit"])
    return {
        "header_header_rows": list(r.header.header_rows),
        "data_header_rows": list(r.data.header_rows),
    }


def probe_04_rst_position_line_default():
    """O02: RST() should set header.position_line to len(['name'])=1."""
    from astropy.io.ascii.rst import RST
    r = RST()
    return {"header_position_line": r.header.position_line}


def probe_05_rst_position_line_two_rows():
    """O02: RST(header_rows=['name','unit']) should set header.position_line=2."""
    from astropy.io.ascii.rst import RST
    r = RST(header_rows=["name", "unit"])
    return {"header_position_line": r.header.position_line}


def probe_06_rst_data_start_line_default():
    """O03: RST() should set data.start_line to len(['name'])+1=2."""
    from astropy.io.ascii.rst import RST
    r = RST()
    return {"data_start_line": r.data.start_line}


def probe_07_rst_data_start_line_two_rows():
    """O03: RST(header_rows=['name','unit']) should set data.start_line=3."""
    from astropy.io.ascii.rst import RST
    r = RST(header_rows=["name", "unit"])
    return {"data_start_line": r.data.start_line}


def probe_08_write_default_rst():
    """O09: Writing Table with format='ascii.rst' without header_rows produces standard RST output."""
    from io import StringIO
    from astropy.table import Table
    tbl = Table({"wave": [350, 950], "response": [0.7, 1.2]})
    buf = StringIO()
    tbl.write(buf, format="ascii.rst")
    return buf.getvalue()


def probe_09_write_qtable_header_rows():
    """O07: Writing QTable with format='ascii.rst' and header_rows=['name','unit'] should succeed without TypeError."""
    from io import StringIO
    from astropy.table import QTable
    import astropy.units as u
    tbl = QTable({"wave": [350, 950] * u.nm, "response": [0.7, 1.2] * u.count})
    buf = StringIO()
    tbl.write(buf, format="ascii.rst", header_rows=["name", "unit"])
    return buf.getvalue()


def probe_10_write_separator_structure():
    """O06: RST write with header_rows should have separator, header rows, separator, data, separator."""
    from io import StringIO
    from astropy.table import QTable
    import astropy.units as u
    tbl = QTable({"wave": [350, 950] * u.nm, "response": [0.7, 1.2] * u.count})
    buf = StringIO()
    tbl.write(buf, format="ascii.rst", header_rows=["name", "unit"])
    lines = buf.getvalue().strip().split("\n")
    is_sep = [all(c in "= " for c in line) and "=" in line for line in lines]
    return {"separator_pattern": is_sep, "total_lines": len(lines)}


def probe_11_write_unit_row_content():
    """O08: Unit row should contain 'nm' and 'ct' between name row and second separator."""
    from io import StringIO
    from astropy.table import QTable
    import astropy.units as u
    tbl = QTable({"wave": [350, 950] * u.nm, "response": [0.7, 1.2] * u.count})
    buf = StringIO()
    tbl.write(buf, format="ascii.rst", header_rows=["name", "unit"])
    lines = buf.getvalue().strip().split("\n")
    nm_lines = [i for i, line in enumerate(lines) if "nm" in line]
    ct_lines = [i for i, line in enumerate(lines) if "ct" in line]
    return {
        "nm_line_indices": nm_lines,
        "ct_line_indices": ct_lines,
        "total_lines": len(lines),
    }


def probe_12_read_with_header_rows():
    """O10: Reading RST table with header_rows=['name','unit'] should parse column names and units."""
    from astropy.io.ascii import read
    rst_text = (
        "===== ========\n"
        " wave response\n"
        "   nm       ct\n"
        "===== ========\n"
        "  350      0.7\n"
        "  950      1.2\n"
        "===== ========"
    )
    tbl = read(rst_text, format="ascii.rst", header_rows=["name", "unit"])
    wave_unit = getattr(tbl["wave"].info, "unit", None)
    response_unit = getattr(tbl["response"].info, "unit", None)
    return {
        "colnames": list(tbl.colnames),
        "wave_info_unit": str(wave_unit) if wave_unit is not None else None,
        "response_info_unit": str(response_unit) if response_unit is not None else None,
    }


def probe_13_read_default_rst():
    """PRESERVE: Reading RST table without header_rows should work as before."""
    from astropy.io.ascii import read
    rst_text = (
        "===== ========\n"
        " wave response\n"
        "===== ========\n"
        "  350      0.7\n"
        "  950      1.2\n"
        "===== ========"
    )
    tbl = read(rst_text, format="ascii.rst")
    return {
        "colnames": list(tbl.colnames),
        "wave_values": [float(v) for v in tbl["wave"]],
        "response_values": [float(v) for v in tbl["response"]],
    }


def probe_14_write_explicit_name_header_rows():
    """O09: Writing with explicit header_rows=['name'] should produce same output as default."""
    from io import StringIO
    from astropy.table import Table
    tbl = Table({"wave": [350, 950], "response": [0.7, 1.2]})
    buf1 = StringIO()
    tbl.write(buf1, format="ascii.rst")
    buf2 = StringIO()
    tbl.write(buf2, format="ascii.rst", header_rows=["name"])
    return {"outputs_match": buf1.getvalue() == buf2.getvalue()}


def probe_15_rst_three_header_rows():
    """O01, O02, O03: RST with three header_rows should set position_line=3 and start_line=4."""
    from astropy.io.ascii.rst import RST
    r = RST(header_rows=["name", "unit", "dtype"])
    return {
        "header_position_line": r.header.position_line,
        "data_start_line": r.data.start_line,
        "header_header_rows": list(r.header.header_rows),
    }


def probe_16_rst_instance_classes():
    """PRESERVE: RST instance should use SimpleRSTHeader and SimpleRSTData classes."""
    from astropy.io.ascii.rst import RST, SimpleRSTHeader, SimpleRSTData
    r = RST()
    return {
        "header_class_name": type(r.header).__name__,
        "data_class_name": type(r.data).__name__,
    }


def probe_17_write_default_separator_count():
    """PRESERVE: Default RST write should produce exactly 3 separator lines in output."""
    from io import StringIO
    from astropy.table import Table
    tbl = Table({"a": [1, 2], "b": [3, 4]})
    buf = StringIO()
    tbl.write(buf, format="ascii.rst")
    lines = buf.getvalue().strip().split("\n")
    sep_count = sum(1 for line in lines if all(c in "= " for c in line) and "=" in line)
    return {"separator_count": sep_count, "total_lines": len(lines)}


def probe_18_rst_delimiter_bookend():
    """PRESERVE: RST should use delimiter_pad=None and bookend=False."""
    from astropy.io.ascii.rst import RST
    r = RST()
    return {
        "delimiter_pad": r.data.splitter.delimiter_pad,
        "bookend": r.data.splitter.bookend,
    }


def probe_19_rst_format_name():
    """PRESERVE: RST format name and description should remain unchanged."""
    from astropy.io.ascii.rst import RST
    return {
        "format_name": RST._format_name,
        "description": RST._description,
    }


def probe_20_write_table_no_units_with_header_rows():
    """Edge case: Writing a plain Table (no units) with header_rows=['name','unit'] should handle missing unit attributes."""
    from io import StringIO
    from astropy.table import Table
    tbl = Table({"wave": [350, 950], "response": [0.7, 1.2]})
    buf = StringIO()
    tbl.write(buf, format="ascii.rst", header_rows=["name", "unit"])
    lines = buf.getvalue().strip().split("\n")
    return {"line_count": len(lines), "lines": lines}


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
