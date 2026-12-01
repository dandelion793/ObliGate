def probe_01_empty_search_term():
    """O01: Raise a ValueError when parsing search terms if the input string is empty or contains only whitespace.
    
    This tests the _parse_search_term function directly with empty/whitespace input.
    """
    from qutebrowser.utils import urlutils
    try:
        urlutils._parse_search_term("")
        return "no_exception"
    except ValueError as e:
        return f"ValueError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"

def probe_02_whitespace_search_term():
    """O01: Raise a ValueError when parsing search terms if the input string is empty or contains only whitespace.
    
    This tests the _parse_search_term function directly with whitespace-only input.
    """
    from qutebrowser.utils import urlutils
    try:
        urlutils._parse_search_term("   ")
        return "no_exception"
    except ValueError as e:
        return f"ValueError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"

def probe_03_valid_search_engine_prefix():
    """O01: Distinguish between valid search engine prefixes and regular input; if unrecognized, treat as search term.
    
    Tests behavior with a known search engine prefix (like 'google') and a term.
    """
    from qutebrowser.utils import urlutils
    try:
        # This should return (engine, term) where engine is 'google' if it exists in config
        # We'll use a simple test that doesn't depend on actual config values
        # Since we can't access config in probes, we test the parsing logic structure
        # by checking what happens with a two-part string where first part is likely valid
        result = urlutils._parse_search_term("google query")
        return f"engine={result[0]}, term={result[1]}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_04_unrecognized_search_engine_prefix():
    """O01: Distinguish between valid search engine prefixes and regular input; if unrecognized, treat as search term.
    
    Tests behavior with an unrecognized prefix followed by a term.
    """
    from qutebrowser.utils import urlutils
    try:
        # Should return (None, "unknown query") since 'unknown' is not a real search engine
        result = urlutils._parse_search_term("unknown query")
        return f"engine={result[0]}, term={result[1]}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_05_open_base_url_enabled():
    """O01: If a search engine prefix is provided without a query term and url.open_base_url is enabled, interpret as base URL request.
    
    This tests the interaction between open_base_url setting and search engine prefix without term.
    Since we can't modify config in probes, we test the _get_search_url function's behavior
    with different inputs to see how it handles the base URL logic.
    """
    from qutebrowser.utils import urlutils
    try:
        # Test with just a search engine name - this should trigger base URL logic if implemented
        # We'll catch what happens when _get_search_url is called with a single engine name
        # This may raise exceptions in unchanged code, which is an observation
        result = urlutils._get_search_url("google")
        return f"success: {result.isValid()}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_06_space_in_input():
    """O01: Do not classify inputs containing spaces as URLs unless they include an explicit scheme and pass validation.
    
    Tests is_url with input containing spaces but no scheme.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.is_url("foo user@host.tld")
        return f"is_url_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_07_encoded_space_in_input():
    """O01: Do not classify inputs containing spaces as URLs unless they include an explicit scheme and pass validation.
    
    Tests is_url with input containing encoded space (%20).
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.is_url("http://sharepoint/sites/it/IT%20Documentation/Forms/AllItems.aspx")
        return f"is_url_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_08_punycode_domain():
    """O01: Ensure that is_url correctly respects the auto_search setting and handles internationalized domain names.
    
    Tests is_url with punycode domain (IDN).
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.is_url("xn--fiqs8s.xn--fiqs8s")
        return f"is_url_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_09_fuzzy_url_do_search_false():
    """O01: Always validate the final URL in fuzzy_url with ensure_valid, regardless of do_search setting.
    
    Tests fuzzy_url with do_search=False on invalid input.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.fuzzy_url("", do_search=False)
        return f"success: {result.isValid()}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_fuzzy_url_do_search_true():
    """O01: Always validate the final URL in fuzzy_url with ensure_valid, regardless of do_search setting.
    
    Tests fuzzy_url with do_search=True on invalid input.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.fuzzy_url("", do_search=True)
        return f"success: {result.isValid()}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_11_is_url_naive_spaces():
    """O01: In _is_url_naive, reject hosts with invalid top-level domains or forbidden characters.
    
    Tests _is_url_naive with input containing spaces in host.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils._is_url_naive("user@host with space.tld")
        return f"_is_url_naive_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_12_is_url_dns_spaces():
    """O01: Ensure that is_url correctly respects the auto_search setting and handles ambiguous inputs consistently.
    
    Tests _is_url_dns with input containing spaces.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils._is_url_dns("user@host with space.tld")
        return f"_is_url_dns_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_13_has_explicit_scheme_spaces():
    """O01: In _has_explicit_scheme, reject URLs with spaces in username or path.
    
    Tests _has_explicit_scheme with URL containing spaces in various components.
    """
    from qutebrowser.utils import urlutils
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://user name@host.tld/path with spaces")
        result = urlutils._has_explicit_scheme(url)
        return f"_has_explicit_scheme_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_14_fuzzy_url_validation_consistency():
    """O01: Always validate the final URL in fuzzy_url with ensure_valid, regardless of do_search setting.
    
    Tests whether fuzzy_url raises InvalidUrlError consistently for malformed inputs.
    """
    from qutebrowser.utils import urlutils
    try:
        # Try with clearly invalid URL
        result = urlutils.fuzzy_url("invalid url with spaces")
        return f"success: {result.isValid()}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_15_preserve_special_url_handling():
    """PRESERVE: is_special_url should continue to work for special schemes like 'about:'.
    
    Tests that special URL handling remains unchanged.
    """
    from qutebrowser.utils import urlutils
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("about:blank")
        result = urlutils.is_special_url(url)
        return f"is_special_url_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_16_preserve_qurl_from_user_input():
    """PRESERVE: qurl_from_user_input should continue to handle IPv6 addresses correctly.
    
    Tests that IPv6 handling remains unchanged.
    """
    from qutebrowser.utils import urlutils
    try:
        url = urlutils.qurl_from_user_input("[::1]")
        return f"ipv6_valid: {url.isValid()}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_17_preserve_get_path_if_valid():
    """PRESERVE: get_path_if_valid should continue to handle file paths correctly.
    
    Tests that path validation remains unchanged.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.get_path_if_valid("/tmp")
        return f"path_result: {result is not None}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_18_preserve_invalid_url_error():
    """PRESERVE: InvalidUrlError should continue to be raised for invalid URLs.
    
    Tests that InvalidUrlError is still available and works.
    """
    from qutebrowser.utils import urlutils
    from PyQt5.QtCore import QUrl
    try:
        # Create an invalid URL
        invalid_url = QUrl("invalid://url")
        urlutils.ensure_valid(invalid_url)
        return "no_exception"
    except urlutils.InvalidUrlError:
        return "InvalidUrlError_raised"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"

def probe_19_preserve_url_parsing_basic():
    """PRESERVE: Basic URL parsing should continue to work for valid URLs.
    
    Tests that valid URLs are still parsed correctly.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.is_url("https://example.com")
        return f"valid_url_result: {result}"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_20_fuzzy_url_empty_string():
    """O01: Always validate the final URL in fuzzy_url with ensure_valid, regardless of do_search setting.
    
    Tests fuzzy_url with empty string input to see validation behavior.
    """
    from qutebrowser.utils import urlutils
    try:
        result = urlutils.fuzzy_url("")
        return f"empty_string_result: {result.isValid()}"
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
