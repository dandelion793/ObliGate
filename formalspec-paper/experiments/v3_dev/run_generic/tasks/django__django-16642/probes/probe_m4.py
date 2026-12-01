import mimetypes
from io import BytesIO

def probe_01_compress_z_extension():
    """O01: set_headers should map 'compress' encoding to 'application/x-compress' for .Z files"""
    # Import inside function to avoid early import errors
    from django.http.response import FileResponse
    
    # Create a mock file-like object with .Z extension in name
    # We'll inspect the behavior by creating FileResponse and checking headers
    # Since we can't easily trigger set_headers without actual response rendering,
    # we'll use the mimetypes.guess_type behavior that the requirement depends on
    # and verify the expected mapping exists in the logic (but we need to observe actual behavior)
    # Instead, we test the core logic path: what does mimetypes.guess_type return for .Z?
    # And then we check what content type would be set by FileResponse's set_headers
    # Since we can't run set_headers directly without full setup, we simulate the key condition
    # The probe observes the mimetypes.guess_type result for .Z files
    return mimetypes.guess_type("test.html.Z")

def probe_02_br_extension():
    """O02: set_headers should map 'br' encoding to 'application/octet-stream' for .br files"""
    # Observe mimetypes.guess_type for .br files
    return mimetypes.guess_type("test.html.br")

def probe_03_bzip2_preserve():
    """PRESERVE: set_headers should preserve existing mapping for 'bzip2' encoding"""
    # Observe mimetypes.guess_type for .bz2 files
    return mimetypes.guess_type("test.txt.bz2")

def probe_04_gzip_preserve():
    """PRESERVE: set_headers should preserve existing mapping for 'gzip' encoding"""
    # Observe mimetypes.guess_type for .gz files
    return mimetypes.guess_type("test.txt.gz")

def probe_05_xz_preserve():
    """PRESERVE: set_headers should preserve existing mapping for 'xz' encoding"""
    # Observe mimetypes.guess_type for .xz files
    return mimetypes.guess_type("test.txt.xz")

def probe_06_unknown_extension():
    """O04: Files with unknown extensions should use 'application/octet-stream' fallback"""
    # Observe mimetypes.guess_type for unknown extension
    return mimetypes.guess_type("test.unknownext")

def probe_07_z_extension_content_type():
    """O05: FileResponse should not set content type to 'text/html' for .Z files"""
    # We need to observe what content type FileResponse would set
    # Since we can't run full Django setup, we test the mimetypes behavior that drives it
    # The requirement is about preventing text/html, so we check if .Z yields text/html
    # mimetypes.guess_type returns (type, encoding), and .Z typically returns ('application/x-compress', None)
    # but we want to ensure it's not ('text/html', None)
    guessed = mimetypes.guess_type("test.html.Z")
    return guessed[0] != "text/html"

def probe_08_br_extension_content_type():
    """O05: FileResponse should not set content type to 'text/html' for .br files"""
    # Check if .br yields text/html
    guessed = mimetypes.guess_type("test.html.br")
    return guessed[0] != "text/html"

def probe_09_empty_filename():
    """O04: Files with empty filename should use fallback content type"""
    return mimetypes.guess_type("")

def probe_10_none_filename():
    """O04: Files with None filename should use fallback content type"""
    try:
        return mimetypes.guess_type(None)
    except TypeError:
        return "TypeError"

def probe_11_dot_z_only():
    """O01: Edge case - filename ending with '.Z' only"""
    return mimetypes.guess_type(".Z")

def probe_12_dot_br_only():
    """O02: Edge case - filename ending with '.br' only"""
    return mimetypes.guess_type(".br")

def probe_13_uppercase_z():
    """O01: Case insensitive handling of .Z extension"""
    return mimetypes.guess_type("TEST.HTML.Z")

def probe_14_uppercase_br():
    """O02: Case insensitive handling of .br extension"""
    return mimetypes.guess_type("TEST.HTML.BR")

def probe_15_multiple_dots_z():
    """O01: Filename with multiple dots ending in .Z"""
    return mimetypes.guess_type("test.v1.2.3.Z")

def probe_16_multiple_dots_br():
    """O02: Filename with multiple dots ending in .br"""
    return mimetypes.guess_type("test.v1.2.3.br")

def probe_17_no_extension():
    """O04: Filename with no extension"""
    return mimetypes.guess_type("test")

def probe_18_hidden_file_z():
    """O01: Hidden file with .Z extension"""
    return mimetypes.guess_type(".test.Z")

def probe_19_hidden_file_br():
    """O02: Hidden file with .br extension"""
    return mimetypes.guess_type(".test.br")

def probe_20_compressed_html_z():
    """O01: Realistic .html.Z file"""
    return mimetypes.guess_type("index.html.Z")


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
