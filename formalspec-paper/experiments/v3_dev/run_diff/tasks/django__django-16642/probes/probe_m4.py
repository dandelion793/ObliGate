import io
import mimetypes
from unittest.mock import patch, MagicMock

def probe_01_compress_z_extension():
    """
    O01: set_headers should map "compress" encoding to "application/x-compress" for ".Z" files.
    Uses FileResponse with a mock file having ".Z" extension and mimetypes.guess_type returning ("compress", None).
    """
    # Mock mimetypes.guess_type to return ("compress", None) for .Z files
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        # Import FileResponse inside the function to avoid issues with missing class in unchanged code
        from django.http.response import FileResponse
        # Create a mock file-like object with name attribute
        mock_file = MagicMock()
        mock_file.name = "test.html.Z"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        # Try to create FileResponse - this will trigger set_headers logic
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_02_br_extension():
    """
    O02: set_headers should map "br" encoding to "application/octet-stream" for ".br" files.
    Uses FileResponse with a mock file having ".br" extension and mimetypes.guess_type returning ("br", None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.html.br"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_03_bzip2_preserved():
    """
    O03: Preserve existing mapping for "bzip2" encoding to "application/x-bzip".
    Uses FileResponse with a mock file having ".bz2" extension and mimetypes.guess_type returning ("bzip2", None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("bzip2", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.bz2"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_04_gzip_preserved():
    """
    O03: Preserve existing mapping for "gzip" encoding to "application/gzip".
    Uses FileResponse with a mock file having ".gz" extension and mimetypes.guess_type returning ("gzip", None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("gzip", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.gz"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_05_xz_preserved():
    """
    O03: Preserve existing mapping for "xz" encoding to "application/x-xz".
    Uses FileResponse with a mock file having ".xz" extension and mimetypes.guess_type returning ("xz", None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("xz", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.xz"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_06_unknown_extension_fallback():
    """
    O04: Files with unknown extensions should use "application/octet-stream" fallback.
    Uses FileResponse with a mock file having ".unknown" extension and mimetypes.guess_type returning (None, None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.unknown"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_07_empty_filename():
    """
    PRESERVE: Behavior with empty filename should not change (fallback to application/octet-stream).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = ""
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_08_none_filename():
    """
    PRESERVE: Behavior with None filename should not change (fallback to application/octet-stream).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = None
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_09_text_html_not_set_for_z():
    """
    O05: FileResponse should not set content type to "text/html" for files with ".Z" extension.
    Uses FileResponse with a mock file having ".Z" extension and mimetypes.guess_type returning ("compress", None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.html.Z"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            content_type = response.headers.get("Content-Type", "")
            return content_type != "text/html"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_10_text_html_not_set_for_br():
    """
    O05: FileResponse should not set content type to "text/html" for files with ".br" extension.
    Uses FileResponse with a mock file having ".br" extension and mimetypes.guess_type returning ("br", None).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.html.br"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            content_type = response.headers.get("Content-Type", "")
            return content_type != "text/html"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_11_compress_encoding_mapping():
    """
    O01 [A vs B vs C vs D]: Different patches map "compress" to different content types.
    A,B,D use "application/x-compress", C uses same but we check consistency.
    This probe checks the actual value used for compress encoding.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.Z"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_12_br_encoding_mapping():
    """
    O02 [A vs B vs C vs D]: Different patches map "br" to different content types.
    A,B,D use "application/x-brotli", C uses "application/brotli", but requirement says "application/octet-stream".
    This probe checks what content type is actually set for br encoding.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.br"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_13_br_fallback_behavior():
    """
    O04 [A vs B vs C vs D]: When br encoding is not explicitly handled, fallback behavior may differ.
    This tests with a file that has no known mime type but ends in .br.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.br"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_14_compressed_html_z():
    """
    O05 [A vs B vs C vs D]: Test with actual compressed HTML file (.Z extension) to ensure not text/html.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "index.html.Z"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            content_type = response.headers.get("Content-Type", "")
            return {"content_type": content_type, "not_text_html": content_type != "text/html"}
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_15_brotli_html_br():
    """
    O05 [A vs B vs C vs D]: Test with actual brotli HTML file (.br extension) to ensure not text/html.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "index.html.br"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            content_type = response.headers.get("Content-Type", "")
            return {"content_type": content_type, "not_text_html": content_type != "text/html"}
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_16_unknown_encoding_fallback():
    """
    O04 [A vs B vs C vs D]: Test with unknown encoding to verify fallback behavior.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("unknown-encoding", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.unknown"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_17_case_insensitive_extension():
    """
    PRESERVE: Test case-insensitive behavior of extension handling (e.g., ".Z" vs ".z").
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.z"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_18_multiple_dots_in_name():
    """
    PRESERVE: Test behavior with multiple dots in filename (e.g., "file.tar.Z").
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "archive.tar.Z"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_19_no_extension():
    """
    O04: Test behavior with no extension at all (fallback to application/octet-stream).
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"

def probe_20_br_with_different_mime_guess():
    """
    O02 [A vs B vs C vs D]: Test when mimetypes.guess_type returns ("br", "charset=utf-8") 
    to see if charset affects content type selection.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", "charset=utf-8")
        from django.http.response import FileResponse
        mock_file = MagicMock()
        mock_file.name = "test.br"
        mock_file.__enter__.return_value = mock_file
        mock_file.__exit__.return_value = None
        try:
            response = FileResponse(mock_file)
            return response.headers.get("Content-Type", "")
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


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
