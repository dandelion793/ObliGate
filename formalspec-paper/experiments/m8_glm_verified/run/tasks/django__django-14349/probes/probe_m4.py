import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[],
        USE_I18N=True,
        LANGUAGE_CODE='en-us',
    )
    django.setup()


def probe_01_newline_trailing():
    """O01: URLValidator raises ValidationError for URL with trailing \\n"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.example.com/\n')
    return 'no_validation_error'


def probe_02_cr_trailing():
    """O01: URLValidator raises ValidationError for URL with trailing \\r"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.example.com/\r')
    return 'no_validation_error'


def probe_03_tab_trailing():
    """O01: URLValidator raises ValidationError for URL with trailing \\t"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.example.com/\t')
    return 'no_validation_error'


def probe_04_newline_in_path():
    """O01: URLValidator raises ValidationError for URL with \\n embedded in path"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.example.com/foo\nbar')
    return 'no_validation_error'


def probe_05_newline_in_netloc():
    """O02: URLValidator raises ValidationError for URL with \\n in netloc before urlsplit can strip it"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.ex\nample.com/')
    return 'no_validation_error'


def probe_06_crlf_in_url():
    """O01: URLValidator raises ValidationError for URL containing \\r\\n"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.example.com/\r\n')
    return 'no_validation_error'


def probe_07_djangoproject_newline():
    """O03: 'http://www.djangoproject.com/\\n' raises ValidationError"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://www.djangoproject.com/\n')
    return 'no_validation_error'


def probe_08_ipv6_newline():
    """O03: 'http://[::ffff:192.9.5.5]\\n' raises ValidationError"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://[::ffff:192.9.5.5]\n')
    return 'no_validation_error'


def probe_09_valid_http():
    """O04: Valid HTTP URL passes validation without error"""
    from django.core.validators import URLValidator
    v = URLValidator()
    return v('http://www.example.com/')


def probe_10_valid_https():
    """O04: Valid HTTPS URL passes validation without error"""
    from django.core.validators import URLValidator
    v = URLValidator()
    return v('https://www.example.com/')


def probe_11_valid_with_path_and_query():
    """O04: Valid URL with path and query string passes validation"""
    from django.core.validators import URLValidator
    v = URLValidator()
    return v('http://www.example.com/path?query=1')


def probe_12_valid_ftp():
    """O04: Valid FTP URL passes validation"""
    from django.core.validators import URLValidator
    v = URLValidator()
    return v('ftp://ftp.example.com/')


def probe_13_newline_error_attrs():
    """O05: ValidationError for \\n URL has message='Enter a valid URL.' and code='invalid'"""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    v = URLValidator()
    try:
        v('http://www.example.com/\n')
    except ValidationError as e:
        return {'message': str(e.message), 'code': e.code}
    return 'no_validation_error'


def probe_14_cr_error_attrs():
    """O05: ValidationError for \\r URL has message='Enter a valid URL.' and code='invalid'"""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    v = URLValidator()
    try:
        v('http://www.example.com/\r')
    except ValidationError as e:
        return {'message': str(e.message), 'code': e.code}
    return 'no_validation_error'


def probe_15_tab_error_attrs():
    """O05: ValidationError for \\t URL has message='Enter a valid URL.' and code='invalid'"""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    v = URLValidator()
    try:
        v('http://www.example.com/\t')
    except ValidationError as e:
        return {'message': str(e.message), 'code': e.code}
    return 'no_validation_error'


def probe_16_preserve_invalid_scheme():
    """PRESERVE: URL with unsupported scheme still raises ValidationError"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('gopher://example.com/')
    return 'no_validation_error'


def probe_17_preserve_valid_no_control():
    """PRESERVE: Valid URL without control characters still passes validation"""
    from django.core.validators import URLValidator
    v = URLValidator()
    return v('http://www.djangoproject.com/')


def probe_18_preserve_non_string_input():
    """PRESERVE: Non-string input to URLValidator still raises ValidationError"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v(12345)
    return 'no_validation_error'


def probe_19_preserve_valid_localhost():
    """PRESERVE: localhost URL still passes validation"""
    from django.core.validators import URLValidator
    v = URLValidator()
    return v('http://localhost/')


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
