def probe_01_read_serr_lowercase():
    """O01: _line_type should match 'read serr 1 2' as 'command'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read serr 1 2")


def probe_02_read_serr_mixed_case():
    """O01: _line_type should match 'Read Serr 1 2' as 'command'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("Read Serr 1 2")


def probe_03_read_terr_lowercase():
    """O01: _line_type should match 'read terr 1 2' as 'command'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read terr 1 2")


def probe_04_read_terr_mixed_case():
    """O01: _line_type should match 'Read Terr 1 2' as 'command'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("Read Terr 1 2")


def probe_05_no_no_lowercase():
    """O02: _line_type should match 'no no no' as 'new'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("no no no")


def probe_06_no_no_mixed_case():
    """O02: _line_type should match 'NO no No' as 'new'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO no No")


def probe_07_no_comma_delimited_lowercase():
    """O02: _line_type should match 'no,no,no' as 'new' with comma delimiter"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("no,no,no", delimiter=",")


def probe_08_unrecognized_line():
    """O03: _line_type should raise ValueError with message 'Unrecognized QDP line: {line}' for unrecognized input"""
    from astropy.io.ascii.qdp import _line_type
    try:
        _line_type("some gibberish")
        return None
    except ValueError as e:
        return str(e)


def probe_09_unrecognized_line_with_spaces():
    """O03: _line_type should raise ValueError with message 'Unrecognized QDP line: {line}' for whitespace-only unrecognized input"""
    from astropy.io.ascii.qdp import _line_type
    try:
        _line_type("  xyz  ")
        return None
    except ValueError as e:
        return str(e)


def probe_10_read_serr_uppercase_preserve():
    """PRESERVE: _line_type should still recognize 'READ SERR 1 2' as 'command'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("READ SERR 1 2")


def probe_11_data_line_preserve():
    """PRESERVE: _line_type should still recognize data lines like '1 0.5 1 0.5' as 'data,4'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("1 0.5 1 0.5")


def probe_12_comment_line_preserve():
    """PRESERVE: _line_type should still recognize comment lines like '! comment' as 'comment'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("! comment")


def probe_13_empty_line_preserve():
    """PRESERVE: _line_type should still recognize empty/whitespace-only lines as 'comment'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("   ")


def probe_14_no_no_uppercase_preserve():
    """PRESERVE: _line_type should still recognize 'NO NO NO' as 'new'"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO NO NO")


def probe_15_command_with_trailing_comment():
    """O01: _line_type should match 'read serr 1 2 ! comment' as 'command' (trailing comment)"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read serr 1 2 ! comment")


def probe_16_command_with_leading_whitespace():
    """O01: _line_type should match '  read serr 1 2' as 'command' (leading whitespace)"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("  read serr 1 2")


def probe_17_no_no_with_leading_whitespace():
    """O02: _line_type should match '  no no no' as 'new' (leading whitespace)"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("  no no no")


def probe_18_invalid_no_sequence():
    """O03: _line_type should raise ValueError for invalid 'no' sequence like 'no yes no'"""
    from astropy.io.ascii.qdp import _line_type
    try:
        _line_type("no yes no")
        return None
    except ValueError as e:
        return str(e)


def probe_19_command_with_extra_spaces():
    """O01: _line_type should match 'read   serr   1   2' as 'command' (extra internal spaces)"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read   serr   1   2")


def probe_20_no_with_comma_delimiter_mixed_case():
    """O02: _line_type should match 'NO,no,NO' as 'new' with comma delimiter"""
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO,no,NO", delimiter=",")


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
