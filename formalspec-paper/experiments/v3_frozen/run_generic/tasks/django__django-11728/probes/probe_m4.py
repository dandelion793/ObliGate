import re
from django.contrib.admindocs.utils import replace_named_groups


def probe_01_trailing_named_group_no_slash():
    """O01: replace_named_groups should replace all named groups including trailing ones when URL pattern ends without trailing '/'"""
    pattern = r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)'
    return replace_named_groups(pattern)


def probe_02_related_field_replacement():
    """O02: replace_named_groups should replace the named group 'related_field' in pattern r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)' with '<related_field>'"""
    pattern = r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)'
    result = replace_named_groups(pattern)
    # Extract what replaced related_field by checking if '<related_field>' appears
    # and that the original group syntax is gone
    return result


def probe_03_trailing_slash_preserved():
    """O03: replace_named_groups should preserve existing behavior for patterns that already end with '/'"""
    pattern = r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)/'
    return replace_named_groups(pattern)


def probe_04_nested_parentheses():
    """O04: replace_named_groups should preserve existing behavior for patterns with nested parentheses"""
    pattern = r'(?P<outer>(?P<inner>\w+))'
    return replace_named_groups(pattern)


def probe_05_unnamed_groups():
    """O05: replace_named_groups should preserve existing behavior for patterns with unnamed groups"""
    pattern = r'entries/([^/.]+)/relationships/(\w+)'
    return replace_named_groups(pattern)


def probe_06_empty_pattern():
    """PRESERVE: replace_named_groups should handle empty string input gracefully"""
    return replace_named_groups('')


def probe_07_only_named_group():
    """PRESERVE: replace_named_groups should handle pattern with single named group correctly"""
    return replace_named_groups(r'(?P<id>\d+)')


def probe_08_no_named_groups():
    """PRESERVE: replace_named_groups should leave patterns without named groups unchanged"""
    return replace_named_groups(r'entries/\d+/relationships/\w+')


def probe_09_mixed_named_unnamed():
    """PRESERVE: replace_named_groups should handle mixed named and unnamed groups correctly"""
    pattern = r'entries/(?P<pk>\d+)/relationships/(\w+)/(?P<format>\w+)'
    return replace_named_groups(pattern)


def probe_10_backslash_escape_in_group():
    """PRESERVE: replace_named_groups should not misinterpret escaped parentheses in character classes"""
    pattern = r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>[a-zA-Z0-9\-\_]+)'
    return replace_named_groups(pattern)


def probe_11_trailing_slash_with_multiple_groups():
    """O03: replace_named_groups should preserve behavior for multi-group pattern ending with '/'"""
    pattern = r'foo/(?P<a>\w+)/bar/(?P<b>\w+)/'
    return replace_named_groups(pattern)


def probe_12_no_trailing_slash_multi_groups():
    """O01: replace_named_groups should replace all named groups in multi-group pattern without trailing '/'"""
    pattern = r'foo/(?P<a>\w+)/bar/(?P<b>\w+)'
    return replace_named_groups(pattern)


def probe_13_complex_regex_syntax():
    """PRESERVE: replace_named_groups should handle complex regex syntax like quantifiers and alternation"""
    pattern = r'(?P<resource>\w+)/(?P<id>\d+)(?:\.(?P<format>\w+))?'
    return replace_named_groups(pattern)


def probe_14_named_group_at_start():
    """PRESERVE: replace_named_groups should handle named group at beginning of pattern"""
    pattern = r'(?P<version>v\d+)/(?P<resource>\w+)'
    return replace_named_groups(pattern)


def probe_15_named_group_at_end_only():
    """O01: replace_named_groups should replace named group when it's the only group at end without trailing '/'"""
    pattern = r'entries/(?P<pk>\d+)'
    return replace_named_groups(pattern)


def probe_16_named_group_with_special_chars():
    """PRESERVE: replace_named_groups should handle named groups with special characters in name"""
    pattern = r'(?P<user-id>\d+)/(?P<action-type>\w+)'
    return replace_named_groups(pattern)


def probe_17_deeply_nested_named_groups():
    """O04: replace_named_groups should preserve behavior for deeply nested named groups"""
    pattern = r'(?P<outer>(?P<middle>(?P<inner>\w+)))'
    return replace_named_groups(pattern)


def probe_18_unicode_named_groups():
    """PRESERVE: replace_named_groups should handle unicode characters in named group names"""
    pattern = r'(?P<café>\w+)/(?P<naïve>\w+)'
    return replace_named_groups(pattern)


def probe_19_edge_case_no_closing_paren():
    """PRESERVE: replace_named_groups should handle malformed pattern (no closing paren) gracefully"""
    pattern = r'(?P<id>\d+'
    try:
        return replace_named_groups(pattern)
    except Exception as e:
        return type(e).__name__


def probe_20_edge_case_malformed_named_group():
    """PRESERVE: replace_named_groups should handle malformed named group syntax"""
    pattern = r'(?Pid>\d+)'
    try:
        return replace_named_groups(pattern)
    except Exception as e:
        return type(e).__name__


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
