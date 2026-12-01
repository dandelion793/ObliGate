import tempfile
import os
from astropy.table import Table

def probe_01_lowercase_read_serr():
    """O01: _line_type should match QDP commands case-insensitively when parsing lines like 'read serr 1 2'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('read serr 1 2\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_02_uppercase_read_serr():
    """PRESERVE: _line_type should preserve existing behavior for uppercase commands (e.g., 'READ SERR 1 2')"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('READ SERR 1 2\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_03_mixed_case_read_serr():
    """O01: _line_type should match QDP commands case-insensitively when parsing lines like 'Read Serr 1 2'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('Read Serr 1 2\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_04_lowercase_no_no():
    """O02: _line_type should match 'NO' commands case-insensitively when parsing lines like 'no no no'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('no no no\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_05_uppercase_no_no():
    """PRESERVE: _line_type should preserve existing behavior for 'NO NO NO'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('NO NO NO\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_06_mixed_case_no_no():
    """O02: _line_type should match 'NO' commands case-insensitively when parsing lines like 'No No No'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('No No No\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_07_unrecognized_line():
    """O03: _line_type should continue to raise ValueError with message 'Unrecognized QDP line: {line}' for truly unrecognized lines"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('some gibberish\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_08_data_line_preserved():
    """PRESERVE: _line_type should preserve existing behavior for data lines"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_09_comment_line_preserved():
    """PRESERVE: _line_type should preserve existing behavior for comments"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('! this is a comment\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_10_lowercase_read_terr():
    """O01: _line_type should match QDP commands case-insensitively when parsing 'read terr'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('read terr 1 2\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)

def probe_11_uppercase_read_terr():
    """PRESERVE: _line_type should preserve existing behavior for 'READ TERR 1 2'"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.qdp', delete=False) as f:
        f.write('READ TERR 1 2\n')
        f.write('1 0.5 1 0.5\n')
        f.flush()
        try:
            return Table.read(f.name, format='ascii.qdp')
        finally:
            os.unlink(f.name)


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
