import re
from requests.auth import HTTPDigestAuth


def probe_01_qop_auth_quoted():
    """O01: build_digest_header should quote qop parameter value with double quotes when qop is present"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate a challenge with qop=auth
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    # Build header for GET request
    header = auth.build_digest_header('GET', 'http://example.com/')
    # Extract qop value from Authorization header
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        # Check if it's quoted
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth"'
    return False


def probe_02_qop_auth_int_quoted():
    """O01: build_digest_header should quote qop parameter value with double quotes for auth-int"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth-int"'
    return False


def probe_03_qop_none_omitted():
    """O03: build_digest_header should omit qop-related parameters when qop=None"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': None,
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    # Should not contain qop, nc, or cnonce
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header


def probe_04_qop_empty_string_omitted():
    """O03: build_digest_header should omit qop-related parameters when qop=''"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': '',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header


def probe_05_qop_whitespace_omitted():
    """O03: build_digest_header should omit qop-related parameters when qop contains only whitespace"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': '   ',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header


def probe_06_username_quoted():
    """PRESERVE: username parameter should remain quoted with double quotes"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'username=([^,]+)', header)
    if match:
        username_value = match.group(1).strip()
        return username_value.startswith('"') and username_value.endswith('"') and username_value == '"user"'
    return False


def probe_07_realm_quoted():
    """PRESERVE: realm parameter should remain quoted with double quotes"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'realm=([^,]+)', header)
    if match:
        realm_value = match.group(1).strip()
        return realm_value.startswith('"') and realm_value.endswith('"') and realm_value == '"testrealm"'
    return False


def probe_08_nonce_quoted():
    """PRESERVE: nonce parameter should remain quoted with double quotes"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'nonce=([^,]+)', header)
    if match:
        nonce_value = match.group(1).strip()
        return nonce_value.startswith('"') and nonce_value.endswith('"') and nonce_value == '"dcd98b7102dd2f0e8b11d0f600bfb0c093"'
    return False


def probe_09_uri_quoted():
    """PRESERVE: uri parameter should remain quoted with double quotes"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/path?query=value')
    match = re.search(r'uri=([^,]+)', header)
    if match:
        uri_value = match.group(1).strip()
        # Should be quoted and contain the full path with query
        return uri_value.startswith('"') and uri_value.endswith('"') and 'path?query=value' in uri_value
    return False


def probe_10_response_quoted():
    """PRESERVE: response parameter should remain quoted with double quotes"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'response=([^,]+)', header)
    if match:
        response_value = match.group(1).strip()
        return response_value.startswith('"') and response_value.endswith('"')
    return False


def probe_11_opaque_quoted():
    """PRESERVE: opaque parameter should remain quoted with double quotes when present"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'opaque': 'someopaque',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'opaque=([^,]+)', header)
    if match:
        opaque_value = match.group(1).strip()
        return opaque_value.startswith('"') and opaque_value.endswith('"') and opaque_value == '"someopaque"'
    return False


def probe_12_algorithm_quoted():
    """PRESERVE: algorithm parameter should remain quoted with double quotes when present"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'SHA',
        'opaque': 'someopaque'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'algorithm=([^,]+)', header)
    if match:
        algorithm_value = match.group(1).strip()
        return algorithm_value.startswith('"') and algorithm_value.endswith('"') and algorithm_value == '"SHA"'
    return False


def probe_13_cnonce_quoted():
    """PRESERVE: cnonce parameter should remain quoted with double quotes"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'cnonce=([^,]+)', header)
    if match:
        cnonce_value = match.group(1).strip()
        return cnonce_value.startswith('"') and cnonce_value.endswith('"')
    return False


def probe_14_nc_quoted():
    """PRESERVE: nc parameter should remain unquoted (it's numeric) but properly formatted"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'nc=([^,]+)', header)
    if match:
        nc_value = match.group(1).strip()
        # nc should be 8-digit hex without quotes
        return len(nc_value) == 8 and all(c in '0123456789abcdef' for c in nc_value)
    return False


def probe_15_qop_comma_separated():
    """O04: build_digest_header should handle comma-separated qop values by quoting the first one used"""
    auth = HTTPDigestAuth('user', 'pass')
    # Server sends qop="auth,auth-int" but we use 'auth' as per RFC
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth,auth-int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth"'
    return False


def probe_16_qop_auth_int_only():
    """O04: build_digest_header should quote qop="auth-int" when that's the only option"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth-int"'
    return False


def probe_17_qop_mixed_case():
    """O04: build_digest_header should quote qop value as provided (case preserved)"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'AUTH',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"AUTH"'
    return False


def probe_18_qop_with_spaces():
    """O01: build_digest_header should quote qop value containing spaces"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth int"'
    return False


def probe_19_qop_special_chars():
    """O01: build_digest_header should quote qop value with special characters"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-int@2023',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth-int@2023"'
    return False


def probe_20_qop_unicode():
    """O01: build_digest_header should quote qop value with unicode characters"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-αβγ',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    match = re.search(r'qop=([^,]+)', header)
    if match:
        qop_value = match.group(1).strip()
        return qop_value.startswith('"') and qop_value.endswith('"') and qop_value == '"auth-αβγ"'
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
