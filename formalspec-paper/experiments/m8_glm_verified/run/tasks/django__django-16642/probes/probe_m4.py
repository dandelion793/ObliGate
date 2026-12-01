import io

# Configure Django settings before any Django component usage
import django
from django.conf import settings
if not settings.configured:
    settings.configure(
        DEFAULT_CHARSET='utf-8',
        DEBUG=False,
        SECRET_KEY='probe-secret-key',
    )


def probe_01_z_html_ct():
    """O01: FileResponse with .Z extension on .html file sets Content-Type to application/x-compress"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.Z"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_02_z_no_base_ct():
    """O01: FileResponse with .Z extension and no base MIME type sets Content-Type to application/x-compress"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "data.Z"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_03_br_html_ct():
    """O02: FileResponse with .br extension on .html file sets Content-Type to application/x-brotli"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.br"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_04_br_no_base_ct():
    """O02: FileResponse with .br extension and no base MIME type sets Content-Type to application/x-brotli"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "data.br"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_05_bz2_ct():
    """O03: FileResponse with .bz2 extension sets Content-Type to application/x-bzip"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.bz2"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_06_gz_ct():
    """O03: FileResponse with .gz extension sets Content-Type to application/gzip"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.gz"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_07_xz_ct():
    """O03: FileResponse with .xz extension sets Content-Type to application/x-xz"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.xz"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_08_html_no_encoding():
    """O04: FileResponse with .html file (no encoding) falls back to text/html"""
    from django.http import FileResponse
    buf = io.BytesIO(b"<html></html>")
    buf.name = "test.html"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_09_unknown_ext():
    """O04: FileResponse with unknown extension falls back to application/octet-stream"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.xyz123abc"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_10_no_ext():
    """O04: FileResponse with no extension falls back to application/octet-stream"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "noext"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_11_z_explicit_ct():
    """O05: FileResponse with .Z file and explicit content_type is not overridden by encoding mapping"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.Z"
    response = FileResponse(buf, content_type="text/plain")
    return response.headers.get("Content-Type")


def probe_12_br_explicit_ct():
    """O05: FileResponse with .br file and explicit content_type is not overridden by encoding mapping"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.br"
    response = FileResponse(buf, content_type="text/plain")
    return response.headers.get("Content-Type")


def probe_13_gz_explicit_ct():
    """PRESERVE: FileResponse with .gz file and explicit content_type is not overridden by encoding mapping"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.gz"
    response = FileResponse(buf, content_type="text/plain")
    return response.headers.get("Content-Type")


def probe_14_bz2_explicit_ct():
    """PRESERVE: FileResponse with .bz2 file and explicit content_type is not overridden by encoding mapping"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.bz2"
    response = FileResponse(buf, content_type="text/plain")
    return response.headers.get("Content-Type")


def probe_15_xz_explicit_ct():
    """PRESERVE: FileResponse with .xz file and explicit content_type is not overridden by encoding mapping"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.xz"
    response = FileResponse(buf, content_type="text/plain")
    return response.headers.get("Content-Type")


def probe_16_tar_gz_ct():
    """PRESERVE: FileResponse with .tar.gz double extension uses gzip encoding mapping"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "archive.tar.gz"
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_17_no_name_fallback():
    """PRESERVE: FileResponse with file lacking name attribute falls back to default content type"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    response = FileResponse(buf)
    return response.headers.get("Content-Type")


def probe_18_as_attachment_z():
    """PRESERVE: FileResponse with .Z file and as_attachment=True sets Content-Disposition header"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.Z"
    response = FileResponse(buf, as_attachment=True)
    return response.headers.get("Content-Disposition")


def probe_19_filename_overrides_name():
    """PRESERVE: FileResponse with filename parameter uses it for content type guessing instead of file.name"""
    from django.http import FileResponse
    buf = io.BytesIO(b"data")
    buf.name = "test.html.Z"
    response = FileResponse(buf, filename="report.pdf")
    return response.headers.get("Content-Type")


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
