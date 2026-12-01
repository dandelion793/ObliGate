def probe_01_lowercase_command():
    """O01: _line_type should match QDP commands case-insensitively like 'read serr 1 2'
    Returns the line type returned by _line_type for a lowercase command.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("read serr 1 2")


def probe_02_mixed_case_command():
    """O01: _line_type should match QDP commands case-insensitively like 'Read Serr 1 2'
    Returns the line type returned by _line_type for a mixed-case command.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("Read Serr 1 2")


def probe_03_uppercase_command():
    """O04: _line_type should preserve existing behavior for uppercase commands like 'READ SERR 1 2'
    Returns the line type returned by _line_type for an uppercase command.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("READ SERR 1 2")


def probe_04_lowercase_no_sequence():
    """O02: _line_type should match 'NO' commands case-insensitively like 'no no no'
    Returns the line type returned by _line_type for a lowercase NO sequence.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("no no no")


def probe_05_mixed_case_no_sequence():
    """O02: _line_type should match 'NO' commands case-insensitively like 'No No No'
    Returns the line type returned by _line_type for a mixed-case NO sequence.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("No No No")


def probe_06_uppercase_no_sequence():
    """O04: _line_type should preserve existing behavior for uppercase NO sequences like 'NO NO NO'
    Returns the line type returned by _line_type for an uppercase NO sequence.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO NO NO")


def probe_07_unrecognized_line():
    """O03: _line_type should continue to raise ValueError with message 'Unrecognized QDP line: {line}' for unrecognized lines
    Returns the exception type and message if raised, or None if not raised.
    """
    from astropy.io.ascii.qdp import _line_type
    try:
        _line_type("some gibberish")
        return None
    except ValueError as e:
        return f"{type(e).__name__}: {str(e)}"


def probe_08_data_line_with_lowercase_no():
    """PRESERVE: _line_type should preserve existing behavior for data lines containing 'NO'
    Returns the line type returned by _line_type for a data line with 'NO'.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("1.0 2.0 NO 4.0")


def probe_09_comment_line():
    """PRESERVE: _line_type should preserve existing behavior for comments
    Returns the line type returned by _line_type for a comment line.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("! this is a comment")


def probe_10_empty_line():
    """PRESERVE: _line_type should preserve existing behavior for empty lines
    Returns the line type returned by _line_type for an empty line.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("")


def probe_11_whitespace_only_line():
    """PRESERVE: _line_type should preserve existing behavior for whitespace-only lines
    Returns the line type returned by _line_type for a whitespace-only line.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("   \t\n  ")


def probe_12_comma_delimited_no_sequence():
    """O02: _line_type should match 'NO' commands case-insensitively in comma-delimited context like 'no,no,no'
    Returns the line type returned by _line_type for a comma-delimited lowercase NO sequence.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("no,no,no", delimiter=",")


def probe_13_comma_delimited_uppercase_no_sequence():
    """O04: _line_type should preserve existing behavior for comma-delimited uppercase NO sequences like 'NO,NO,NO'
    Returns the line type returned by _line_type for a comma-delimited uppercase NO sequence.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("NO,NO,NO", delimiter=",")


def probe_14_command_with_comma_delimiter():
    """O01: _line_type should match QDP commands case-insensitively in comma-delimited context like 'read,serr,1,2'
    Returns the line type returned by _line_type for a comma-delimited lowercase command.
    Note: The current regex doesn't support comma-delimited commands (only spaces), so this should fail.
    But we test to see if patches change behavior unexpectedly.
    """
    from astropy.io.ascii.qdp import _line_type
    try:
        return _line_type("read,serr,1,2", delimiter=",")
    except ValueError as e:
        return f"{type(e).__name__}: {str(e)}"


def probe_15_data_line_with_mixed_case_no():
    """O02: _line_type should preserve data line recognition when 'NO' appears in mixed case
    Returns the line type returned by _line_type for a data line with mixed-case 'NO'.
    """
    from astropy.io.ascii.qdp import _line_type
    return _line_type("1.0 2.0 No 4.0")


def probe_16_table_read_lowercase_command():
    """O01 [A vs B vs C vs D]: Table.read with lowercase command should succeed instead of raising ValueError
    Returns the number of rows in the table if successful, or exception info if failed.
    """
    from astropy.table import Table
    import tempfile
    import os
    # Create a temporary QDP file with lowercase command
    content = "read serr 1 2\n1 0.5 1 0.5"
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write(content)
        fname = f.name
    try:
        t = Table.read(fname, format='ascii.qdp')
        return len(t)
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"
    finally:
        os.unlink(fname)


def probe_17_table_read_mixed_case_command():
    """O01 [A vs B vs C vs D]: Table.read with mixed-case command should succeed
    Returns the number of rows in the table if successful, or exception info if failed.
    """
    from astropy.table import Table
    import tempfile
    import os
    # Create a temporary QDP file with mixed-case command
    content = "Read Serr 1 2\n1 0.5 1 0.5"
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write(content)
        fname = f.name
    try:
        t = Table.read(fname, format='ascii.qdp')
        return len(t)
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"
    finally:
        os.unlink(fname)


def probe_18_table_read_lowercase_no_sequence():
    """O02 [A vs B vs C vs D]: Table.read with lowercase NO sequence should work
    Returns the number of tables if successful, or exception info if failed.
    """
    from astropy.table import Table
    import tempfile
    import os
    # Create a temporary QDP file with lowercase NO sequence
    content = "NO NO NO\n1 2 3"
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write(content)
        fname = f.name
    try:
        tables = Table.read(fname, format='ascii.qdp')
        return len(tables) if isinstance(tables, list) else 1
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"
    finally:
        os.unlink(fname)


def probe_19_command_regex_case_sensitivity():
    """O01 [A vs B vs C vs D]: Test whether command regex is case-insensitive by checking internal behavior
    Since we can't access private regex, we test with variations that would only work with case-insensitive matching.
    This probes the fundamental difference: whether 'read serr 3' matches the command pattern.
    """
    from astropy.io.ascii.qdp import _line_type
    # This should be 'command' with case-insensitive matching, 'unrecognized' otherwise
    try:
        result = _line_type("read serr 3")
        return result
    except ValueError as e:
        return f"ValueError: {str(e)}"


def probe_20_new_regex_case_sensitivity():
    """O02 [A vs B vs C vs D]: Test whether new regex is case-insensitive by checking 'no no no'
    This probes whether the 'NO' sequence matching is case-insensitive.
    """
    from astropy.io.ascii.qdp import _line_type
    try:
        result = _line_type("no no no")
        return result
    except ValueError as e:
        return f"ValueError: {str(e)}"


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
