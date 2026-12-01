import tempfile
import os
from io import StringIO

def probe_01_lowercase_read_serr():
    """O01: ascii.qdp handles 'read serr' command in lowercase without crashing"""
    # Create minimal QDP content with lowercase command
    qdp_content = "read serr 1 2\n1 0.5 1 0.5"
    
    # Try to read it - should not raise ValueError about unrecognized line
    try:
        from astropy.table import Table
        # We'll capture whether it succeeds or fails by attempting the read
        # and returning a simple indicator since we can't assert
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read serr" in str(e):
            return {"success": False, "error_contains_read_serr": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_02_mixed_case_read_serr():
    """O01: ascii.qdp handles mixed-case 'Read SERR' command"""
    qdp_content = "Read SERR 1 2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and ("Read SERR" in str(e) or "read serr" in str(e).lower()):
            return {"success": False, "error_contains_command": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_03_lowercase_read_terr():
    """O01: ascii.qdp handles 'read terr' command in lowercase"""
    qdp_content = "read terr 1 2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read terr" in str(e).lower():
            return {"success": False, "error_contains_read_terr": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_04_uppercase_still_works():
    """PRESERVE: ascii.qdp continues to handle uppercase commands correctly"""
    qdp_content = "READ SERR 1 2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def probe_05_empty_file():
    """PRESERVE: ascii.qdp handles empty file gracefully"""
    qdp_content = ""
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "result": "empty_table", "nrows": len(table)}
    except Exception as e:
        return {"success": False, "error": str(e)}

def probe_06_only_comments():
    """PRESERVE: ascii.qdp handles file with only comments"""
    qdp_content = "! comment line 1\n! comment line 2"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "result": "no_data_tables", "nrows": len(table) if hasattr(table, '__len__') else 0}
    except Exception as e:
        return {"success": False, "error": str(e)}

def probe_07_command_without_data():
    """PRESERVE: ascii.qdp handles command without following data lines"""
    qdp_content = "READ SERR 1 2"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table) if hasattr(table, '__len__') else 0}
    except Exception as e:
        return {"success": False, "error": str(e)}

def probe_08_line_type_function_lowercase():
    """O01: _line_type function recognizes lowercase 'read serr' as command"""
    try:
        from astropy.io.ascii.qdp import _line_type
        result = _line_type("read serr 1 2")
        return {"line_type": result}
    except Exception as e:
        return {"error": str(e)}

def probe_09_line_type_function_mixed_case():
    """O01: _line_type function recognizes mixed-case 'Read SERR' as command"""
    try:
        from astropy.io.ascii.qdp import _line_type
        result = _line_type("Read SERR 1 2")
        return {"line_type": result}
    except Exception as e:
        return {"error": str(e)}

def probe_10_line_type_function_uppercase():
    """PRESERVE: _line_type function still recognizes uppercase 'READ SERR' as command"""
    try:
        from astropy.io.ascii.qdp import _line_type
        result = _line_type("READ SERR 1 2")
        return {"line_type": result}
    except Exception as e:
        return {"error": str(e)}

def probe_11_line_type_function_invalid_command():
    """PRESERVE: _line_type function still raises error for truly invalid commands"""
    try:
        from astropy.io.ascii.qdp import _line_type
        result = _line_type("invalid command")
        return {"line_type": result}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e):
            return {"error_type": "unrecognized_line", "message": str(e)}
        else:
            return {"error": str(e)}
    except Exception as e:
        return {"error": str(e)}

def probe_12_multiple_commands_case_variants():
    """O01: ascii.qdp handles multiple commands with different cases in same file"""
    qdp_content = "READ SERR 1 2\nread terr 3 4\nRead SERR 5 6\n1 0.5 1 0.5 1.0 0.1"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e):
            return {"success": False, "unrecognized": True}
        else:
            return {"success": False, "other_value_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_13_command_with_trailing_spaces():
    """O01: ascii.qdp handles lowercase command with trailing spaces"""
    qdp_content = "read serr 1 2   \n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read serr" in str(e).lower():
            return {"success": False, "trailing_spaces_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_14_command_with_leading_spaces():
    """O01: ascii.qdp handles lowercase command with leading spaces"""
    qdp_content = "   read serr 1 2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read serr" in str(e).lower():
            return {"success": False, "leading_spaces_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_15_command_with_comment():
    """O01: ascii.qdp handles lowercase command followed by comment"""
    qdp_content = "read serr 1 2 ! this is a comment\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read serr" in str(e).lower():
            return {"success": False, "comment_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_16_command_with_extra_whitespace():
    """O01: ascii.qdp handles lowercase command with extra internal whitespace"""
    qdp_content = "read    serr    1    2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read" in str(e).lower():
            return {"success": False, "extra_whitespace_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_17_command_with_tab_delimiter():
    """O01: ascii.qdp handles lowercase command with tab delimiter"""
    qdp_content = "read\tserr\t1\t2\n1\t0.5\t1\t0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp', delimiter='\t')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read" in str(e).lower():
            return {"success": False, "tab_delimiter_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_18_command_with_comma_delimiter():
    """O01: ascii.qdp handles lowercase command with comma delimiter"""
    qdp_content = "read,serr,1,2\n1,0.5,1,0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp', delimiter=',')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read" in str(e).lower():
            return {"success": False, "comma_delimiter_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_19_command_with_mixed_whitespace():
    """O01: ascii.qdp handles lowercase command with mixed spaces and tabs"""
    qdp_content = "read\t  serr  \t1  2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "read" in str(e).lower():
            return {"success": False, "mixed_whitespace_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}

def probe_20_command_with_numeric_prefix():
    """O01: ascii.qdp handles lowercase command with numeric prefix (edge case)"""
    qdp_content = "123 read serr 1 2\n1 0.5 1 0.5"
    try:
        from astropy.table import Table
        table = Table.read(StringIO(qdp_content), format='ascii.qdp')
        return {"success": True, "nrows": len(table), "ncols": len(table.colnames)}
    except ValueError as e:
        if "Unrecognized QDP line" in str(e) and "123 read" in str(e):
            return {"success": False, "numeric_prefix_issue": True}
        else:
            return {"success": False, "other_error": str(e)}
    except Exception as e:
        return {"success": False, "unexpected_error": str(e)}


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
