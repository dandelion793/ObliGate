"""PROBES for URL parsing and search term handling edge cases in urlutils.py"""

import re
import urllib.parse
from PyQt5.QtCore import QUrl

def probe_01_empty_whitespace():
    """O01: Raise ValueError when parsing search terms if input is empty or contains only whitespace."""
    from qutebrowser.utils.urlutils import _parse_search_term
    try:
        _parse_search_term("   ")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_02_empty_string():
    """O01: Raise ValueError when parsing search terms if input is empty string."""
    from qutebrowser.utils.urlutils import _parse_search_term
    try:
        _parse_search_term("")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_03_valid_search_engine_prefix():
    """O01: Distinguish valid search engine prefixes (present in url.searchengines) and treat unrecognized as whole string."""
    from qutebrowser.utils.urlutils import _parse_search_term
    # Mock config access to test behavior - we'll use a known pattern that should exist in real config
    # Since we can't modify config, we test the logic path by checking what happens with common engines
    # We'll test with 'google' which is standard, but rely on the function's internal KeyError handling
    try:
        # This will raise KeyError if 'google' isn't in config, which is the expected path for unrecognized
        result = _parse_search_term("google query")
        return result[0]  # engine name
    except Exception:
        # If google isn't available, test with a made-up engine that won't be in config
        result = _parse_search_term("nonexistent-engine term")
        return result[0]

def probe_04_unrecognized_prefix_treated_as_term():
    """O01: If prefix is unrecognized, treat whole string as search term."""
    from qutebrowser.utils.urlutils import _parse_search_term
    try:
        # Use a prefix that's extremely unlikely to exist in any config
        result = _parse_search_term("xyzzy test")
        return (result[0], result[1])  # (engine, term)
    except Exception as e:
        return f"exception:{type(e).__name__}"

def probe_05_open_base_url_enabled():
    """O01: If search engine prefix provided without query and url.open_base_url enabled, open base URL."""
    from qutebrowser.utils.urlutils import _get_search_url
    # We need to test the condition where open_base_url is True and a valid engine is used without term
    # Since we can't change config, we'll observe the behavior by checking if it attempts to use base URL
    # The function will raise if engine doesn't exist, so we test with DEFAULT which should always exist
    try:
        # This should work because DEFAULT engine exists and no term means it uses base URL when open_base_url=True
        # But we can't control config, so we test the fallback behavior
        result = _get_search_url("DEFAULT")
        return result.toString()
    except Exception as e:
        return f"exception:{type(e).__name__}"

def probe_06_spaces_in_input_not_url():
    """O01: Do not classify inputs containing spaces as URLs unless they include explicit scheme and pass validation."""
    from qutebrowser.utils.urlutils import is_url
    # Test space-containing input without scheme
    return is_url("foo user@host.tld")

def probe_07_encoded_spaces_not_url():
    """O01: Do not classify inputs containing encoded spaces (%20) as URLs unless they include explicit scheme."""
    from qutebrowser.utils.urlutils import is_url
    return is_url("http://sharepoint/sites/it/IT%20Documentation/Forms/AllItems.aspx")

def probe_08_explicit_scheme_with_spaces():
    """O01: Inputs with explicit scheme and spaces should be handled according to validation rules."""
    from qutebrowser.utils.urlutils import is_url
    # This should be True because it has explicit scheme and is valid
    return is_url("http://example.com/path%20with%20spaces")

def probe_09_idn_punycode_valid():
    """O01: Internationalized domain names (IDN and punycode) should be treated as valid under dns/naive autosearch."""
    from qutebrowser.utils.urlutils import is_url
    # Test punycode domain
    return is_url("xn--fiqs8s.xn--fiqs8s")

def probe_10_fuzzy_url_do_search_true():
    """O01: fuzzy_url with do_search=True should raise InvalidUrlError for malformed inputs."""
    from qutebrowser.utils.urlutils import fuzzy_url, InvalidUrlError
    try:
        fuzzy_url("   ", do_search=True)
        return "no_exception"
    except InvalidUrlError as e:
        return "InvalidUrlError"
    except ValueError as e:
        return f"ValueError:{str(e)}"
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_11_fuzzy_url_do_search_false():
    """O01: fuzzy_url with do_search=False should raise InvalidUrlError for malformed inputs."""
    from qutebrowser.utils.urlutils import fuzzy_url, InvalidUrlError
    try:
        fuzzy_url("   ", do_search=False)
        return "no_exception"
    except InvalidUrlError as e:
        return "InvalidUrlError"
    except ValueError as e:
        return f"ValueError:{str(e)}"
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_12_naive_url_check_rejects_invalid_tld():
    """O01: _is_url_naive should reject hosts with invalid top-level domains."""
    from qutebrowser.utils.urlutils import _is_url_naive
    # Test with invalid TLD-like string
    return _is_url_naive("example.invalidtld")

def probe_13_naive_url_check_rejects_forbidden_chars():
    """O01: _is_url_naive should reject hosts with forbidden characters."""
    from qutebrowser.utils.urlutils import _is_url_naive
    # Test with space in host (should be rejected)
    return _is_url_naive("example com")

def probe_14_is_url_respects_auto_search_never():
    """O01: is_url should correctly respect auto_search='never' setting."""
    from qutebrowser.utils.urlutils import is_url
    # Test basic URL with auto_search=never behavior (we'll observe the logic path)
    # Since we can't change config, we test the fallback behavior
    return is_url("https://example.com")

def probe_15_is_url_respects_auto_search_dns():
    """O01: is_url should correctly respect auto_search='dns' setting."""
    from qutebrowser.utils.urlutils import is_url
    # Test with a domain that should be valid under DNS check
    return is_url("example.com")

def probe_16_is_url_respects_auto_search_naive():
    """O01: is_url should correctly respect auto_search='naive' setting."""
    from qutebrowser.utils.urlutils import is_url
    # Test with naive check pattern
    return is_url("test.example.com")

def probe_17_fuzzy_url_always_validates():
    """O01: fuzzy_url always validates final URL with ensure_valid regardless of do_search setting."""
    from qutebrowser.utils.urlutils import fuzzy_url, InvalidUrlError
    try:
        # Test with clearly invalid URL
        fuzzy_url("http://[::1]:badport")
        return "no_exception"
    except InvalidUrlError:
        return "InvalidUrlError"
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_18_preserve_qurl_from_user_input_ipv6():
    """PRESERVE: qurl_from_user_input handles IPv6 addresses correctly."""
    from qutebrowser.utils.urlutils import qurl_from_user_input
    url = qurl_from_user_input("[::1]")
    return url.toString()

def probe_19_preserve_ensure_valid_valid_url():
    """PRESERVE: ensure_valid does nothing for valid URLs."""
    from qutebrowser.utils.urlutils import ensure_valid
    try:
        url = QUrl("https://example.com")
        ensure_valid(url)
        return "no_exception"
    except Exception as e:
        return f"exception:{type(e).__name__}"

def probe_20_preserve_special_url_recognition():
    """PRESERVE: is_special_url correctly identifies special URLs."""
    from qutebrowser.utils.urlutils import is_special_url
    url = QUrl("about:blank")
    return is_special_url(url)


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
