import tempfile
import os
import mimetypes
from unittest.mock import patch, MagicMock

def probe_01_compress_z_extension():
    """
    O01: `set_headers` method in `django/http/response.py` should map "compress" encoding to "application/x-compress" content type when `mimetypes.guess_type(filename)` returns `("compress", None)` for files ending in ".Z".
    """
    # Mock mimetypes.guess_type to return ("compress", None) for .Z files
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        # Import FileResponse and try to create one with a .Z filename
        from django.http.response import FileResponse
        # Create a minimal file-like object to avoid actual file I/O
        file_obj = MagicMock()
        file_obj.name = 'test.html.Z'
        response = FileResponse(file_obj)
        # Return the Content-Type header value
        return response.headers.get('Content-Type', '')


def probe_02_br_extension():
    """
    O02: `set_headers` method in `django/http/response.py` should map "br" encoding to "application/octet-stream" content type when `mimetypes.guess_type(filename)` returns `("br", None)` for files ending in ".br".
    """
    # Mock mimetypes.guess_type to return ("br", None) for .br files
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.html.br'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_03_preserve_bzip2_gzip_xz():
    """
    PRESERVE: `set_headers` method in `django/http/response.py` should preserve existing mappings for "bzip2", "gzip", and "xz" encodings to "application/x-bzip", "application/gzip", and "application/x-xz" respectively.
    """
    # Test each of the three preserved encodings
    results = {}
    encodings = [("bzip2", "application/x-bzip"), ("gzip", "application/gzip"), ("xz", "application/x-xz")]
    for encoding, expected_type in encodings:
        with patch('mimetypes.guess_type') as mock_guess:
            mock_guess.return_value = (encoding, None)
            from django.http.response import FileResponse
            file_obj = MagicMock()
            file_obj.name = f'test.{encoding}'
            response = FileResponse(file_obj)
            results[encoding] = response.headers.get('Content-Type', '')
    return results


def probe_04_unknown_extension_fallback():
    """
    O04: Files with unknown extensions or encodings should continue to use "application/octet-stream" as the fallback content type.
    """
    # Mock mimetypes.guess_type to return (None, None) for unknown extension
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.unknown'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_05_not_text_html_for_z_br():
    """
    O05: The `FileResponse` class in `django/http/response.py` should not set content type to "text/html" for files with ".Z" or ".br" extensions.
    """
    # Test both .Z and .br extensions and ensure neither returns text/html
    results = {}
    extensions = ['.Z', '.br']
    for ext in extensions:
        with patch('mimetypes.guess_type') as mock_guess:
            if ext == '.Z':
                mock_guess.return_value = ("compress", None)
            else:
                mock_guess.return_value = ("br", None)
            from django.http.response import FileResponse
            file_obj = MagicMock()
            file_obj.name = f'test.html{ext}'
            response = FileResponse(file_obj)
            content_type = response.headers.get('Content-Type', '')
            results[ext] = content_type != 'text/html'
    return results


def probe_06_compress_z_direct_call():
    """
    O01: Direct test of compress mapping by simulating the scenario with explicit mimetypes setup.
    """
    # Temporarily override mimetypes for .Z extension
    original_guess = mimetypes.guess_type
    def mock_guess_type(filename):
        if filename.endswith('.Z'):
            return ("compress", None)
        return original_guess(filename)
    
    with patch('mimetypes.guess_type', side_effect=mock_guess_type):
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.Z'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_07_br_direct_call():
    """
    O02: Direct test of br mapping by simulating the scenario with explicit mimetypes setup.
    """
    # Temporarily override mimetypes for .br extension
    original_guess = mimetypes.guess_type
    def mock_guess_type(filename):
        if filename.endswith('.br'):
            return ("br", None)
        return original_guess(filename)
    
    with patch('mimetypes.guess_type', side_effect=mock_guess_type):
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.br'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_08_fallback_for_empty_name():
    """
    O04: Files with unknown extensions or encodings should continue to use "application/octet-stream" as the fallback content type - test with empty name.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = (None, None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = ''
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_09_compressed_html_z():
    """
    O05: The `FileResponse` class should not set content type to "text/html" for files with ".Z" extension - test with html.Z pattern.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("compress", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.html.Z'
        response = FileResponse(file_obj)
        content_type = response.headers.get('Content-Type', '')
        return content_type != 'text/html'


def probe_10_compressed_html_br():
    """
    O05: The `FileResponse` class should not set content type to "text/html" for files with ".br" extension - test with html.br pattern.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("br", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.html.br'
        response = FileResponse(file_obj)
        content_type = response.headers.get('Content-Type', '')
        return content_type != 'text/html'


def probe_11_gzip_preserved():
    """
    PRESERVE: Verify gzip mapping is preserved - should be application/gzip.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("gzip", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.gz'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_12_bzip2_preserved():
    """
    PRESERVE: Verify bzip2 mapping is preserved - should be application/x-bzip.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("bzip2", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.bz2'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_13_xz_preserved():
    """
    PRESERVE: Verify xz mapping is preserved - should be application/x-xz.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("xz", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.xz'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


def probe_14_unknown_encoding_fallback():
    """
    O04: Files with unknown encodings should use "application/octet-stream" fallback.
    """
    with patch('mimetypes.guess_type') as mock_guess:
        mock_guess.return_value = ("unknown-encoding", None)
        from django.http.response import FileResponse
        file_obj = MagicMock()
        file_obj.name = 'test.unknown'
        response = FileResponse(file_obj)
        return response.headers.get('Content-Type', '')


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
