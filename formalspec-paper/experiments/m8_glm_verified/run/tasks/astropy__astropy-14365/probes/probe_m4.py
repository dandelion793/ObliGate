"""
Behaviour probes for the QDP case-insensitive command parsing change.
Each probe observes; it never asserts.
"""


def probe_01_uppercase_serr():
    """O03: _line_type('READ SERR 3') should still return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("READ SERR 3")


def probe_02_lowercase_serr():
    """O04: _line_type('read serr 3') should return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read serr 3")


def probe_03_mixed_case_terr():
    """O05: _line_type('Read Terr 1 2') should return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("Read Terr 1 2")


def probe_04_all_lowercase_terr():
    """O01: _line_type('read terr 3') should return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read terr 3")


def probe_05_uppercase_terr():
    """PRESERVE: _line_type('READ TERR 3') should still return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("READ TERR 3")


def probe_06_comment_line():
    """O08/PRESERVE: Comment lines should still be recognized as 'comment'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("! some comment")


def probe_07_data_line():
    """O08/PRESERVE: Data lines should still be recognized with column count."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("21345.45 1.53e-3")


def probe_08_new_line():
    """O08/PRESERVE: NO NO NO lines should still be recognized as 'new'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO NO NO NO NO")


def probe_09_unrecognized_line():
    """O08/PRESERVE: Unrecognized lines should still raise ValueError."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("some non-comment gibberish")


def probe_10_read_qdp_lowercase_serr():
    """O06: Reading QDP content with lowercase 'read serr 1 2' should succeed."""
    from astropy.io.ascii.qdp import _get_tables_from_qdp_file
    qdp_content = "read serr 1 2\n1 0.5 1 0.5\n"
    tables = _get_tables_from_qdp_file(qdp_content)
    if len(tables) > 0:
        t = tables[0]
        return {"ncols": len(t.colnames), "colnames": list(t.colnames), "nrows": len(t)}
    return None


def probe_11_read_qdp_uppercase_serr():
    """PRESERVE: Reading QDP content with uppercase 'READ SERR 1 2' should still work."""
    from astropy.io.ascii.qdp import _get_tables_from_qdp_file
    qdp_content = "READ SERR 1 2\n1 0.5 1 0.5\n"
    tables = _get_tables_from_qdp_file(qdp_content)
    if len(tables) > 0:
        t = tables[0]
        return {"ncols": len(t.colnames), "colnames": list(t.colnames), "nrows": len(t)}
    return None


def probe_12_err_specs_lowercase():
    """O07: err_specs built from lowercase commands should produce correct column names."""
    from astropy.io.ascii.qdp import _get_tables_from_qdp_file
    qdp_content = "read serr 1\nread terr 2\n1 0.5 1 0.5 1 0.5\n"
    tables = _get_tables_from_qdp_file(qdp_content)
    if len(tables) > 0:
        t = tables[0]
        return {"colnames": list(t.colnames), "ncols": len(t.colnames)}
    return None


def probe_13_mixed_case_multiple_cols():
    """O01/O02: Mixed case 'ReAd SeRr 1 2 3' should return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("ReAd SeRr 1 2 3")


def probe_14_data_with_delimiter():
    """PRESERVE: Data lines with comma delimiter should still be recognized."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("21345.45,1.53e-3,1e-3", delimiter=",")


def probe_15_empty_line():
    """PRESERVE: Whitespace-only line should return 'comment'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("   ")


def probe_16_read_qdp_mixed_case_terr():
    """O06: Reading QDP content with mixed case 'Read Terr 1' should succeed."""
    from astropy.io.ascii.qdp import _get_tables_from_qdp_file
    qdp_content = "Read Terr 1\n1 0.5 0.5\n"
    tables = _get_tables_from_qdp_file(qdp_content)
    if len(tables) > 0:
        t = tables[0]
        return {"colnames": list(t.colnames), "ncols": len(t.colnames), "nrows": len(t)}
    return None


def probe_17_weird_case():
    """O01/O02: Weird mixed case 'rEAD sERR 3' should return 'command'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("rEAD sERR 3")


def probe_18_data_with_inline_comment():
    """PRESERVE: Data line with inline comment should still be recognized."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("21345.45 ! a comment to disturb")


def probe_19_new_with_delimiter():
    """PRESERVE: NO NO NO with comma delimiter should still return 'new'."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO,NO,NO,NO,NO", delimiter=",")


def probe_20_lowercase_invalid_command():
    """O01: Lowercase invalid command 'read foo 1 2' should still raise ValueError."""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read foo 1 2")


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
