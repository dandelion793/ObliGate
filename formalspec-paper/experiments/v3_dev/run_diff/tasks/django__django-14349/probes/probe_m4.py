def probe_01_control_chars_newline():
    """O01: URLValidator should raise ValidationError for '\n'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\n')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_02_control_chars_carriage_return():
    """O01: URLValidator should raise ValidationError for '\r'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\r')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_03_control_chars_tab():
    """O01: URLValidator should raise ValidationError for '\t'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\t')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_04_control_chars_mixed():
    """O01: URLValidator should raise ValidationError for mixed control chars"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://\nexample\r.com\t')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_05_no_control_chars_unchanged():
    """O03: Preserve behavior for strings without control chars"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/')
        return True
    except Exception:
        return False


def probe_06_valid_ipv6_with_control_char():
    """O04: Test case http://[::ffff:192.9.5.5]\n should raise ValidationError"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://[::ffff:192.9.5.5]\n')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_07_valid_url_with_trailing_space():
    """PRESERVE: URLs with spaces (not control chars) should behave as before"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/ ')
        return False  # Should fail due to regex, not control char check
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_08_non_string_input():
    """PRESERVE: Non-string inputs should still raise ValidationError"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator(123)
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_09_empty_string():
    """PRESERVE: Empty string should still raise ValidationError"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_10_valid_https_url():
    """PRESERVE: Valid HTTPS URL should succeed"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('https://example.com/')
        return True
    except Exception:
        return False


def probe_11_urlsplit_equivalence_check():
    """O02 [D vs others]: Patch D uses urlunsplit(urlsplit(value)) != value comparison"""
    from django.core.validators import URLValidator
    from urllib.parse import urlsplit, urlunsplit
    # This probes the fundamental difference in Patch D's approach
    # For a clean URL, urlunsplit(urlsplit(x)) == x should be True
    # For URLs with control chars, Python versions with bpo-43882 fix will strip them
    # so urlunsplit(urlsplit(x)) != x, but unchanged code and patches A-C won't trigger this
    test_url = 'http://example.com/\n'
    try:
        # Try to create validator instance - if Patch D is applied, this may fail during __call__
        # But we can observe the behavior by checking what urlsplit/urlunsplit does
        # However, since we must use only public API, we'll test validator behavior on this input
        validator = URLValidator()
        try:
            validator(test_url)
            return 'no_exception'
        except Exception as e:
            if type(e).__name__ == 'ValidationError':
                return 'validation_error'
            else:
                return f'other_exception_{type(e).__name__}'
    except Exception:
        return 'validator_creation_failed'


def probe_12_control_char_in_scheme():
    """O02 [A vs D]: Control char in scheme part - patches handle ordering differently"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        # This has \n in the scheme part, before '://'
        validator('http\n://example.com/')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_13_control_char_in_netloc():
    """O02 [A vs D]: Control char in netloc part"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://exa\nmple.com/')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_14_control_char_in_path():
    """O02 [A vs D]: Control char in path part"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/path\n/')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_15_control_char_only():
    """O01: URL with only control characters"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('\n\r\t')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_16_valid_ftp_url():
    """PRESERVE: Valid FTP URL should succeed"""
    from django.core.validators import URLValidator
    validator = URLValidator(schemes=['ftp'])
    try:
        validator('ftp://example.com/')
        return True
    except Exception:
        return False


def probe_17_invalid_scheme():
    """PRESERVE: Invalid scheme should raise ValidationError"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('invalid://example.com/')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_18_control_char_after_scheme():
    """O02 [A vs D]: Control char immediately after '://'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://\nexample.com/')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_19_url_with_cr_lf():
    """O01: URL with both \r and \n"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\r\n')
        return False
    except Exception as e:
        return type(e).__name__ == 'ValidationError'


def probe_20_valid_url_with_fragment():
    """PRESERVE: Valid URL with fragment should succeed"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/path#fragment')
        return True
    except Exception:
        return False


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
