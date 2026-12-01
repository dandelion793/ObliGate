import re

def probe_01_trailing_group_no_slash():
    """O01: replace_named_groups should replace all named groups including trailing ones when URL pattern ends without trailing '/'"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_related_field_replacement():
    """O02: replace_named_groups should replace 'related_field' in r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)' with '<related_field>'"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'entries/(?P<pk>[^/.]+)/relationships/(?P<related_field>\w+)')
        return '<related_field>' in result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_trailing_slash_preserved():
    """O03: replace_named_groups should preserve existing behavior for patterns that already end with '/'"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<id>\d+)/')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_nested_parentheses_preserved():
    """O04: replace_named_groups should preserve existing behavior for patterns with nested parentheses"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'^(?P<a>(x|y))/b$')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_unnamed_groups_preserved():
    """O05: replace_named_groups should preserve existing behavior for patterns with unnamed groups"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'entries/(\d+)/relationships/(\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_single_trailing_group():
    """O01 [B vs D]: Single trailing named group without trailing slash"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<id>\d+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_complex_trailing_group():
    """O01 [C vs D]: Complex trailing group with quantifiers and no trailing slash"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(?P<slug>[^/]+)$')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_empty_pattern():
    """PRESERVE: Empty pattern handling"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups('')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_only_named_group():
    """O01 [A vs B vs C vs D]: Pattern with only one named group at the end"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<name>\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_backslash_escaped_paren():
    """PRESERVE: Pattern with escaped parentheses"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<id>\d+)\.html')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_multiple_trailing_groups():
    """O01 [B vs C]: Multiple consecutive named groups at end without trailing slash"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(?P<a>\w+)/(?P<b>\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_trailing_group_with_quantifier():
    """O01 [C vs D]: Trailing group ending with quantifier but no trailing slash"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'entries/(?P<pk>[^/.]+)+')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_nested_in_trailing_group():
    """O04 [B vs C vs D]: Nested parentheses in trailing group"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(?P<expr>(a|b|c)+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_mixed_named_unnamed():
    """O05 [A vs B vs C vs D]: Mixed named and unnamed groups, trailing named group"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(\d+)/(?P<slug>\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_starting_with_named_group():
    """O01 [B vs D]: Named group at very beginning without trailing slash"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<id>\d+)-(?P<name>\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_trailing_slash_with_dollar():
    """O03 [A vs C]: Pattern ending with '/$'"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<id>\d+)/$')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_unicode_named_group():
    """PRESERVE: Unicode characters in named group name"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'(?P<café>\w+)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_backslash_in_pattern():
    """PRESERVE: Backslash in pattern before trailing group"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(?P<name>\w+)\\')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_empty_named_group():
    """O04 [B vs C]: Empty named group at end"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(?P<empty>)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_trailing_group_with_lookahead():
    """O01 [C vs D]: Trailing group with lookahead assertion"""
    try:
        from django.contrib.admindocs.utils import replace_named_groups
        result = replace_named_groups(r'foo/(?P<id>\d+)(?=/)')
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
