import re
from requests.auth import HTTPDigestAuth

def probe_01_qop_auth_quoted():
    """O01: build_digest_header should quote qop parameter value with double quotes when qop is present (e.g., qop="auth" instead of qop=auth)"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate a challenge with qop=auth
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    # Extract qop value from Authorization header
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        qop_value = qop_match.group(1).strip('"')
        # Check if it's quoted by seeing if the raw match includes quotes
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and qop_value == 'auth'
    return False

def probe_02_qop_auth_int_quoted():
    """O01: build_digest_header should quote qop parameter value with double quotes when qop="auth-int" is present"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate a challenge with qop=auth-int
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and 'auth-int' in raw_qop
    return False

def probe_03_qop_none_omitted():
    """O03: build_digest_header should handle qop=None cases correctly by omitting qop-related parameters"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate a challenge without qop (qop=None)
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'algorithm': 'MD5'
    }
    # Ensure qop is explicitly None
    auth.chal['qop'] = None
    header = auth.build_digest_header('GET', 'http://example.com/')
    # Check that qop, nc, and cnonce are not present
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_04_qop_empty_string_omitted():
    """O03 [A vs C]: build_digest_header should handle qop="" cases correctly by omitting qop-related parameters"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate a challenge with empty string qop
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': '',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_05_qop_whitespace_omitted():
    """O03 [B vs D]: build_digest_header should handle qop with only whitespace correctly by omitting qop-related parameters"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate a challenge with whitespace-only qop
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': '   ',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_06_qop_comma_separated_values():
    """O04: build_digest_header should work with comma-separated qop values from WWW-Authenticate header"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate server sending qop="auth,auth-int"
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth,auth-int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and 'auth,auth-int' in raw_qop
    return False

def probe_07_qop_mixed_case():
    """O04 [A vs B]: build_digest_header should preserve case of qop value provided in WWW-Authenticate header"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate server sending qop="AUTH" (uppercase)
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'AUTH',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and raw_qop.strip('"') == 'AUTH'
    return False

def probe_08_other_params_quoted():
    """PRESERVE: build_digest_header should preserve existing behavior for other parameters (username, realm, nonce, uri, opaque, algorithm, cnonce, nc, response) which are already properly quoted"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5',
        'opaque': 'opaque-value'
    }
    header = auth.build_digest_header('GET', 'http://example.com/path?query=value')
    # Check that username, realm, nonce, uri, opaque, algorithm are all quoted
    parts = []
    for param in ['username', 'realm', 'nonce', 'uri', 'opaque', 'algorithm']:
        match = re.search(r'%s=([^,]+)' % param, header)
        if match:
            value = match.group(1)
            parts.append(value.startswith('"') and value.endswith('"'))
    return all(parts)

def probe_09_response_param_quoted():
    """PRESERVE: build_digest_header should preserve existing behavior for response parameter which is already properly quoted"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    response_match = re.search(r'response=([^,]+)', header)
    if response_match:
        value = response_match.group(1)
        return value.startswith('"') and value.endswith('"')
    return False

def probe_10_nc_param_not_quoted():
    """PRESERVE: build_digest_header should preserve existing behavior for nc parameter which should NOT be quoted (it's a hex number)"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    nc_match = re.search(r'nc=([^,]+)', header)
    if nc_match:
        value = nc_match.group(1)
        # nc should NOT be quoted - it's a hex string like '00000001'
        return not (value.startswith('"') and value.endswith('"'))
    return False

def probe_11_cnonce_param_quoted():
    """PRESERVE: build_digest_header should preserve existing behavior for cnonce parameter which is already properly quoted"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    cnonce_match = re.search(r'cnonce=([^,]+)', header)
    if cnonce_match:
        value = cnonce_match.group(1)
        return value.startswith('"') and value.endswith('"')
    return False

def probe_12_qop_multiple_spaces():
    """O01 [C vs D]: build_digest_header should quote qop value even when it contains multiple internal spaces"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate server sending qop with internal spaces (though unusual, should be handled)
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth  int',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and raw_qop.strip('"') == 'auth  int'
    return False

def probe_13_qop_special_chars():
    """O01 [A vs D]: build_digest_header should quote qop value containing special characters"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate server sending qop with special characters
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-int@2023',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and raw_qop.strip('"') == 'auth-int@2023'
    return False

def probe_14_qop_unicode():
    """O01 [B vs C]: build_digest_header should quote qop value containing unicode characters"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate server sending qop with unicode (though unlikely per RFC, but should be handled)
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 'auth-αβγ',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and raw_qop.strip('"') == 'auth-αβγ'
    return False

def probe_15_qop_none_vs_false():
    """O03 [A vs B]: build_digest_header should treat qop=False as falsy and omit qop-related parameters"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': False,
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_16_qop_zero():
    """O03 [C vs D]: build_digest_header should treat qop=0 as falsy and omit qop-related parameters"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': 0,
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_17_qop_list():
    """O04 [A vs C]: build_digest_header should work with list-like qop values (though RFC says token, should handle gracefully)"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate server sending qop as a list-like string
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': '["auth", "auth-int"]',
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        return raw_qop.startswith('"') and raw_qop.endswith('"') and raw_qop.strip('"') == '["auth", "auth-int"]'
    return False

def probe_18_qop_none_in_dict():
    """O03 [B vs D]: build_digest_header should handle qop=None in dict context correctly"""
    auth = HTTPDigestAuth('user', 'pass')
    # Simulate challenge where qop key exists but value is None
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': None,
        'algorithm': 'MD5'
    }
    # Force qop to be accessed via get() method like original code
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_19_qop_empty_list():
    """O03 [A vs C]: build_digest_header should handle qop=[] as falsy and omit qop-related parameters"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': [],
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    return 'qop=' not in header and 'nc=' not in header and 'cnonce=' not in header

def probe_20_qop_dict():
    """O04 [B vs D]: build_digest_header should work with qop as dict (though unusual, should be quoted as string representation)"""
    auth = HTTPDigestAuth('user', 'pass')
    auth.chal = {
        'realm': 'testrealm',
        'nonce': 'dcd98b7102dd2f0e8b11d0f600bfb0c093',
        'qop': {'type': 'auth'},
        'algorithm': 'MD5'
    }
    header = auth.build_digest_header('GET', 'http://example.com/')
    qop_match = re.search(r'qop=([^,]+)', header)
    if qop_match:
        raw_qop = qop_match.group(1)
        # Should be quoted, and contain the string representation
        return raw_qop.startswith('"') and raw_qop.endswith('"')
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
