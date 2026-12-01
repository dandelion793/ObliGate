def probe_b1g0_01_merge_session_none_removes_key():
    """O01: merge_setting should remove keys from merged dict when session_setting has None value for that key.
    Test case: session headers has Accept-Encoding=None, request headers is empty -> Accept-Encoding should be absent.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Simulate session.headers = {'Accept-Encoding': None} and request.headers = {}
    session_headers = {'Accept-Encoding': None}
    request_headers = {}
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Observe whether 'Accept-Encoding' is present and what its value is
    return {
        'has_accept_encoding': 'Accept-Encoding' in result,
        'accept_encoding_value': result.get('Accept-Encoding', None)
    }


def probe_b1g0_02_merge_request_none_returns_request():
    """O02: merge_setting should preserve existing behavior where request_setting being None returns request_setting.
    O02 [A vs B vs C vs D]: All patches preserve this, but we verify unchanged behavior.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # request_setting is None, session_setting is non-None dict
    session_headers = {'User-Agent': 'test'}
    
    result = merge_setting(None, session_headers, dict_class=CaseInsensitiveDict)
    
    return result is None


def probe_b1g0_03_merge_request_dict_none_values_removed():
    """O03: merge_setting should preserve existing behavior where request_setting having None values removes those keys.
    O03 [A vs C]: Patch A iterates over request_setting.items() (original), Patch C iterates over merged_setting.items()
    but filters during construction - different behavior when session has conflicting keys.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session has 'Accept-Encoding': 'gzip', request has 'Accept-Encoding': None
    session_headers = {'Accept-Encoding': 'gzip'}
    request_headers = {'Accept-Encoding': None}
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'has_accept_encoding': 'Accept-Encoding' in result,
        'accept_encoding_value': result.get('Accept-Encoding', None)
    }


def probe_b1g0_04_session_headers_set_none_removes():
    """O04: Session.headers should allow setting a header value to None to remove that header.
    O04 [C]: Patch C changes PreparedRequest.prepare_headers to filter None during dict construction,
    which affects whether None set on session.headers propagates.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Prepare a request to observe headers before sending
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    return {
        'has_accept_encoding': 'Accept-Encoding' in prep.headers,
        'accept_encoding_value': prep.headers.get('Accept-Encoding', None)
    }


def probe_b1g0_05_accept_encoding_none_not_sent():
    """O05: Setting session.headers['Accept-Encoding'] = None should prevent it from being sent, not send 'None'.
    O05 [A vs B vs C vs D]: All patches attempt to fix this, but their approaches differ on edge cases.
    """
    import requests
    from unittest.mock import patch, MagicMock
    
    # Capture the actual headers sent by mocking PreparedRequest.prepare_headers
    # But since we can't patch in probe, we inspect the prepared request headers directly
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    # Check if Accept-Encoding is present and whether its value is the string 'None'
    has_header = 'Accept-Encoding' in prep.headers
    value = prep.headers.get('Accept-Encoding', None)
    is_string_none = value == 'None'
    
    return {
        'has_header': has_header,
        'value': value,
        'is_string_none': is_string_none
    }


def probe_b1g0_06_merge_session_none_with_non_none_request():
    """O01 [C]: Patch C filters None from session_setting during construction, then handles request_setting separately.
    This differs from A/B/D which filter None from merged_setting after both are merged.
    Test: session has {'A': None, 'B': '1'}, request has {'A': '2'} -> result should have A='2', B='1'.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = {'A': None, 'B': '1'}
    request_headers = {'A': '2'}
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'a_value': result.get('A'),
        'b_value': result.get('B'),
        'keys': sorted(result.keys())
    }


def probe_b1g0_07_merge_session_none_with_request_none():
    """O01 [C]: When both session and request have None for same key, behavior differs.
    Patch C: session None is filtered out during construction, then request None triggers pop -> key absent.
    Patches A/B/D: both None values end up in merged_setting, then filtered once -> key absent.
    But test with overlapping None to verify consistency.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = {'A': None, 'B': '1'}
    request_headers = {'A': None, 'C': '2'}
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'a_in_result': 'A' in result,
        'b_in_result': 'B' in result,
        'c_in_result': 'C' in result,
        'keys': sorted(result.keys())
    }


def probe_b1g0_08_merge_non_dict_session_setting():
    """PRESERVE: merge_setting should bypass dict merging when session_setting is not a Mapping.
    All patches preserve the early return for non-Mapping, but verify unchanged behavior.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session_setting is a string, not a Mapping
    result = merge_setting({'key': 'val'}, 'not-a-dict', dict_class=CaseInsensitiveDict)
    
    return result


def probe_b1g0_09_merge_non_dict_request_setting():
    """PRESERVE: merge_setting should bypass dict merging when request_setting is not a Mapping.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # request_setting is a string, not a Mapping
    result = merge_setting('not-a-dict', {'key': 'val'}, dict_class=CaseInsensitiveDict)
    
    return result


def probe_b1g0_10_merge_none_session_none_request():
    """PRESERVE: merge_setting should return request_setting when session_setting is None.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    result = merge_setting({'key': 'val'}, None, dict_class=CaseInsensitiveDict)
    
    return result


def probe_b1g0_11_merge_none_request_none_session():
    """PRESERVE: merge_setting should return session_setting when request_setting is None.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    result = merge_setting(None, {'key': 'val'}, dict_class=CaseInsensitiveDict)
    
    return result


def probe_b1g0_12_session_headers_case_insensitive_set_none():
    """O04 [C]: CaseInsensitiveDict.__setitem__ behavior with None - does it store None or filter?
    Test case-insensitive setting: set 'accept-encoding' = None, then check 'Accept-Encoding'.
    """
    import requests
    
    session = requests.Session()
    session.headers['accept-encoding'] = None
    
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    # Check both case variants
    has_upper = 'Accept-Encoding' in prep.headers
    has_lower = 'accept-encoding' in prep.headers
    value_upper = prep.headers.get('Accept-Encoding', None)
    value_lower = prep.headers.get('accept-encoding', None)
    
    return {
        'has_upper': has_upper,
        'has_lower': has_lower,
        'value_upper': value_upper,
        'value_lower': value_lower
    }


def probe_b1g0_13_merge_empty_dicts():
    """O01 [A vs C]: Empty dicts with None handling - session {} and request {} should yield {}.
    Patch C's filtering during construction vs A's post-merge filtering should be identical here.
    But verify baseline.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    result = merge_setting({}, {}, dict_class=CaseInsensitiveDict)
    
    return len(result)


def probe_b1g0_14_session_headers_set_none_then_override():
    """O04 [A vs C]: Set session header to None, then override with non-None in request.
    Should send the request's value, not omit.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    req = requests.Request('GET', 'http://example.com', headers={'Accept-Encoding': 'gzip'})
    prep = session.prepare_request(req)
    
    return {
        'accept_encoding_value': prep.headers.get('Accept-Encoding'),
        'has_header': 'Accept-Encoding' in prep.headers
    }


def probe_b1g0_15_merge_session_none_request_non_none_same_key():
    """O01 [C]: Critical difference - session has None, request has non-None for same key.
    Patch C: session None is filtered out during construction, then request value is added -> key present.
    Patches A/B/D: session None goes into merged, then request update overwrites it -> key present.
    So they agree, but test to confirm.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = {'Accept-Encoding': None}
    request_headers = {'Accept-Encoding': 'gzip'}
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'accept_encoding_value': result.get('Accept-Encoding'),
        'has_header': 'Accept-Encoding' in result
    }


def probe_b1g0_16_session_headers_del_vs_none():
    """PRESERVE: del session.headers[key] should still work identically across all patches.
    """
    import requests
    
    session = requests.Session()
    del session.headers['Accept-Encoding']
    
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    return 'Accept-Encoding' in prep.headers


def probe_b1g0_17_merge_setting_none_in_nested_dict():
    """O03 [A vs C]: The original code only checks request_setting.items(), not nested structures.
    But the requirement is about request_setting having None values, and the current code only handles top-level.
    Since no nested structure is mentioned in requirements, test flat dict only.
    However, verify that non-dict values like None are handled as before.
    """
    import requests
    from requests.sessions import merge_setting
    
    # request_setting is None (not a dict) -> should return session_setting per O02
    result = merge_setting(None, {'key': 'val'})
    
    return result


def probe_b1g0_18_session_headers_none_in_default():
    """O05 [C]: default_headers() contains 'Accept-Encoding': 'gzip', so setting to None should remove it.
    Verify that the default header is indeed present before setting None.
    """
    import requests
    from requests.utils import default_headers
    
    defaults = default_headers()
    has_accept = 'Accept-Encoding' in defaults
    value = defaults.get('Accept-Encoding')
    
    return {
        'has_accept_encoding_in_defaults': has_accept,
        'default_value': value
    }


def probe_b1g0_19_merge_session_none_request_empty():
    """O01 [A vs C]: session has None, request is empty dict -> key should be absent.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = {'Accept-Encoding': None}
    request_headers = {}
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return 'Accept-Encoding' in result


def probe_b1g0_20_session_headers_multiple_none():
    """O04 [C]: Set multiple headers to None and verify all are removed.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    session.headers['User-Agent'] = None
    
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    return {
        'accept_encoding_present': 'Accept-Encoding' in prep.headers,
        'user_agent_present': 'User-Agent' in prep.headers,
        'total_headers': len(prep.headers)
    }




def probe_b1g1_01_merge_session_none_removes_key():
    """O01: merge_setting should remove keys from merged dict when session_setting has None value for that key.
    Test that session headers set to None are removed from final merged headers, not sent as 'None'.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Simulate session headers with Accept-Encoding=None
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Content-Type': 'application/json'})
    
    # Merge: session headers should have Accept-Encoding removed
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Observe whether Accept-Encoding is present and what its value is
    accept_encoding = merged.get('Accept-Encoding', 'MISSING')
    return {'accept_encoding': accept_encoding, 'keys': list(merged.keys())}


def probe_b1g1_02_merge_request_none_returns_request():
    """O02: merge_setting should preserve existing behavior where request_setting being None returns request_setting.
    O02 [A vs B vs C vs D]: All patches preserve this, but we verify unchanged behavior.
    """
    import requests
    from requests.sessions import merge_setting
    
    # request_setting is None -> should return None
    result = merge_setting(None, {'some': 'value'})
    return {'result': result}


def probe_b1g1_03_merge_request_none_dict_removes_keys():
    """O03: merge_setting should preserve existing behavior where request_setting having None values removes those keys.
    O03 [C vs others]: Patch C changes the logic to iterate over merged_setting.items() instead of request_setting.items(),
    which could behave differently when session_setting already contains None values (but original only checks request_setting).
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Original behavior: only request_setting None values remove keys
    session_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Should have removed Accept-Encoding due to request_setting having None
    accept_encoding = merged.get('Accept-Encoding', 'MISSING')
    return {'accept_encoding': accept_encoding, 'keys': list(merged.keys())}


def probe_b1g1_04_session_headers_set_none_removes():
    """O04: Session.headers should allow setting a header value to None to remove that header.
    O04 [C vs others]: Patch C modifies both merge_setting AND PreparedRequest.prepare_headers,
    which may cause double-filtering or different timing of None removal.
    """
    import requests
    
    session = requests.Session()
    # Set Accept-Encoding to None on session
    session.headers['Accept-Encoding'] = None
    # Also set another header to verify it's preserved
    session.headers['User-Agent'] = 'test-agent'
    
    # Prepare a request to observe final headers
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    # Observe prepared headers
    headers_dict = dict(prep.headers) if prep.headers else {}
    return {
        'accept_encoding': headers_dict.get('Accept-Encoding', 'MISSING'),
        'user_agent': headers_dict.get('User-Agent', 'MISSING'),
        'all_keys': list(headers_dict.keys())
    }


def probe_b1g1_05_accept_encoding_none_not_sent():
    """O05: Setting session.headers['Accept-Encoding'] = None should prevent it from being sent, not send 'None'.
    O05 [A vs C vs D]: Patch C filters in PreparedRequest.prepare_headers too, which may conflict with merge_setting behavior.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Prepare minimal request
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    # Check if Accept-Encoding appears in final headers at all
    has_accept_encoding = 'Accept-Encoding' in prep.headers
    if has_accept_encoding:
        value = prep.headers['Accept-Encoding']
    else:
        value = 'ABSENT'
    
    return {'has_accept_encoding': has_accept_encoding, 'value': value}


def probe_b1g1_06_merge_session_none_with_request_override():
    """O01 + O03: When session has None and request overrides with non-None, ensure request wins.
    Tests interaction: session sets Accept-Encoding=None, request sets Accept-Encoding=gzip.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'session-agent'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'Content-Type': 'text/plain'})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'accept_encoding': merged.get('Accept-Encoding', 'MISSING'),
        'user_agent': merged.get('User-Agent', 'MISSING'),
        'content_type': merged.get('Content-Type', 'MISSING')
    }


def probe_b1g1_07_merge_both_none_conflict():
    """O01 + O03: When both session and request have None for same key, should be absent.
    Tests edge case where both specify None for same header.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'accept_encoding_present': 'Accept-Encoding' in merged}


def probe_b1g1_08_merge_session_none_request_non_none():
    """O01: session None should remove, request non-None should override.
    Critical test for O01 requirement: session None must take effect during merge.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Session says "remove Accept-Encoding", request says "use identity"
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'session'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'identity', 'Host': 'example.com'})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'accept_encoding': merged.get('Accept-Encoding', 'MISSING'),
        'user_agent': merged.get('User-Agent', 'MISSING'),
        'host': merged.get('Host', 'MISSING')
    }


def probe_b1g1_09_preserve_merge_none_returns_none():
    """PRESERVE: merge_setting(None, anything) returns None - unchanged behavior.
    Verifies baseline behavior is preserved across all patches.
    """
    import requests
    from requests.sessions import merge_setting
    
    result = merge_setting(None, {'a': 1})
    return {'result': result}


def probe_b1g1_10_preserve_merge_anything_none_returns_anything():
    """PRESERVE: merge_setting(anything, None) returns anything - unchanged behavior.
    """
    import requests
    from requests.sessions import merge_setting
    
    result = merge_setting({'a': 1}, None)
    return {'result': result}


def probe_b1g1_11_preserve_merge_non_dict_passthrough():
    """PRESERVE: Non-dict settings are passed through unchanged (bypass merge logic).
    """
    import requests
    from requests.sessions import merge_setting
    
    # Non-mapping values should be returned as-is
    result1 = merge_setting('verify-value', True)
    result2 = merge_setting([1, 2], {'a': 1})
    
    return {'result1': result1, 'result2': result2}


def probe_b1g1_12_merge_session_none_case_insensitive():
    """O01: Case-insensitive behavior - setting 'accept-encoding' to None should remove 'Accept-Encoding'.
    Tests CaseInsensitiveDict integration.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'accept-encoding': None, 'USER-AGENT': 'test'})
    request_headers = CaseInsensitiveDict({'Content-Type': 'application/json'})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Check both casings
    lower_key = merged.get('accept-encoding', 'MISSING')
    upper_key = merged.get('ACCEPT-ENCODING', 'MISSING')
    canonical = merged.get('Accept-Encoding', 'MISSING')
    
    return {
        'lower_key': lower_key,
        'upper_key': upper_key,
        'canonical': canonical,
        'keys': list(merged.keys())
    }


def probe_b1g1_13_session_headers_del_vs_none():
    """O04 + O05: Compare del vs None behavior - both should result in header absence.
    Ensures None assignment is equivalent to del for user experience.
    """
    import requests
    
    # Test del behavior first
    session1 = requests.Session()
    del session1.headers['Accept-Encoding']
    req1 = requests.Request('GET', 'http://example.com')
    prep1 = session1.prepare_request(req1)
    del_absent = 'Accept-Encoding' not in prep1.headers
    
    # Test None behavior
    session2 = requests.Session()
    session2.headers['Accept-Encoding'] = None
    req2 = requests.Request('GET', 'http://example.com')
    prep2 = session2.prepare_request(req2)
    none_absent = 'Accept-Encoding' not in prep2.headers
    
    return {'del_absent': del_absent, 'none_absent': none_absent}


def probe_b1g1_14_merge_empty_dicts():
    """PRESERVE: Edge case with empty dicts - should handle gracefully.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    result = merge_setting(CaseInsensitiveDict(), CaseInsensitiveDict(), dict_class=CaseInsensitiveDict)
    return {'keys': list(result.keys()), 'len': len(result)}


def probe_b1g1_15_merge_session_none_request_empty():
    """O01: session None with empty request headers should still remove the header.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    request_headers = CaseInsensitiveDict({})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'accept_encoding_present': 'Accept-Encoding' in merged}


def probe_b1g1_16_prepare_request_headers_none_filtering():
    """O05 [C vs others]: Patch C adds None filtering in PreparedRequest.prepare_headers.
    This probe detects if None filtering happens twice (in merge_setting AND prepare_headers).
    We test with session header None, then request header non-None - should appear.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Request explicitly sets it back
    req = requests.Request('GET', 'http://example.com', headers={'Accept-Encoding': 'gzip'})
    prep = session.prepare_request(req)
    
    return {
        'accept_encoding': prep.headers.get('Accept-Encoding', 'MISSING'),
        'headers_count': len(prep.headers)
    }


def probe_b1g1_17_merge_nested_none_in_session():
    """O01: Complex case - session headers contain None among other values.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({
        'Accept-Encoding': None,
        'User-Agent': 'test',
        'Cache-Control': None,
        'Connection': 'keep-alive'
    })
    request_headers = CaseInsensitiveDict({'Content-Type': 'application/json'})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'accept_encoding': merged.get('Accept-Encoding', 'MISSING'),
        'cache_control': merged.get('Cache-Control', 'MISSING'),
        'connection': merged.get('Connection', 'MISSING'),
        'keys': list(merged.keys())
    }


def probe_b1g1_18_session_headers_iterate_after_none_set():
    """O04: After setting header to None, iteration should not include it.
    Tests Session.headers.__iter__ behavior after None assignment.
    """
    import requests
    
    session = requests.Session()
    # Set to None
    session.headers['Accept-Encoding'] = None
    # Set another one
    session.headers['User-Agent'] = 'test'
    
    # Get keys via iteration
    keys_list = list(session.headers.keys())
    
    return {
        'keys': keys_list,
        'accept_encoding_in_keys': 'Accept-Encoding' in keys_list,
        'user_agent_in_keys': 'User-Agent' in keys_list
    }


def probe_b1g1_19_merge_setting_none_in_request_only():
    """O03: Confirm original behavior: only request_setting None values trigger removal (not session_setting).
    This is the baseline that O01 changes, so we need to detect if patches break this.
    """
    import requests
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session has None, request has non-None for same key - original behavior would keep session's None
    # But O01 requires removing it, so this tests whether patches implement O01 correctly
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip'})
    
    merged = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'accept_encoding': merged.get('Accept-Encoding', 'MISSING')}


def probe_b1g1_20_session_headers_get_none_returns_none():
    """O04: After setting header to None, getting it should return None (not raise KeyError).
    Tests __getitem__ behavior.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Get the value
    try:
        value = session.headers['Accept-Encoding']
    except KeyError:
        value = 'KEYERROR'
    
    return {'get_value': value}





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
