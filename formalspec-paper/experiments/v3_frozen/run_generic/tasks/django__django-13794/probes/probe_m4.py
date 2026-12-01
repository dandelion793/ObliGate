import sys
from io import StringIO

def probe_01_string_with_lazy():
    """O01: add filter should successfully concatenate a string with a lazy string (e.g., gettext_lazy result) when integer addition fails."""
    # Import inside function to avoid dependency issues in unchanged code
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("world")
    result = add("hello", lazy_val)
    return str(result)

def probe_02_lazy_with_string():
    """O02: add filter should successfully concatenate a lazy string with a string when integer addition fails."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("hello")
    result = add(lazy_val, "world")
    return str(result)

def probe_03_two_lazy_strings():
    """O03: add filter should successfully concatenate two lazy strings when integer addition fails."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy1 = gettext_lazy("hello")
    lazy2 = gettext_lazy("world")
    result = add(lazy1, lazy2)
    return str(result)

def probe_04_two_integers():
    """O04: add filter should preserve existing behavior of returning the sum of integers when both operands can be converted to integers."""
    from django.template.defaultfilters import add
    
    result = add("5", "10")
    return result

def probe_05_two_regular_strings():
    """O05: add filter should preserve existing behavior of returning the concatenation of two regular strings when integer addition fails."""
    from django.template.defaultfilters import add
    
    result = add("hello", "world")
    return result

def probe_06_lazy_concatenation_not_empty():
    """O06: add filter should not return empty string when concatenating strings with lazy strings, but should resolve lazy strings to strings first."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("test")
    result = add("prefix_", lazy_val)
    # Check it's not empty and contains both parts
    return result != "" and "prefix_" in str(result) and "test" in str(result)

def probe_07_empty_string_with_lazy():
    """O01: add filter with empty string and lazy string."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("content")
    result = add("", lazy_val)
    return str(result)

def probe_08_lazy_with_empty_string():
    """O02: add filter with lazy string and empty string."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("content")
    result = add(lazy_val, "")
    return str(result)

def probe_09_integer_string_and_lazy():
    """O04/O01: add filter with integer-string and lazy string - should attempt int conversion first, then fall back to string concat if it fails."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("abc")
    # "123" can be converted to int, but "abc" cannot, so this should fail int addition and do string concat
    result = add("123", lazy_val)
    return str(result)

def probe_10_lazy_and_integer_string():
    """O02/O04: add filter with lazy string and integer-string."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("def")
    result = add(lazy_val, "456")
    return str(result)

def probe_11_none_input_handling():
    """PRESERVE: add filter behavior with None inputs - should not crash and should follow existing pattern."""
    from django.template.defaultfilters import add
    
    # This tests that None handling is preserved (likely raises exception or returns something consistent)
    try:
        result = add(None, "test")
        return f"None+test={result}"
    except Exception as e:
        return f"None+test=exception:{type(e).__name__}"

def probe_12_zero_integers():
    """PRESERVE: add filter with zero integers."""
    from django.template.defaultfilters import add
    
    result = add("0", "0")
    return result

def probe_13_negative_integers():
    """PRESERVE: add filter with negative integers."""
    from django.template.defaultfilters import add
    
    result = add("-5", "3")
    return result

def probe_14_whitespace_strings():
    """PRESERVE: add filter with whitespace-only strings."""
    from django.template.defaultfilters import add
    
    result = add("  ", "  ")
    return result

def probe_15_mixed_types_int_first():
    """PRESERVE: add filter with mixed types where int conversion succeeds on first operand only."""
    from django.template.defaultfilters import add
    
    # "42" can be int, "hello" cannot, so should fall back to string concat
    result = add("42", "hello")
    return result

def probe_16_mixed_types_int_second():
    """PRESERVE: add filter with mixed types where int conversion succeeds on second operand only."""
    from django.template.defaultfilters import add
    
    # "world" cannot be int, "24" can, so should fall back to string concat
    result = add("world", "24")
    return result

def probe_17_unicode_strings():
    """PRESERVE: add filter with unicode strings."""
    from django.template.defaultfilters import add
    
    result = add("café", "naïve")
    return result

def probe_18_lazy_with_number_string():
    """O03: add filter with lazy string and number string that should not convert to int (non-numeric)."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("price")
    result = add(lazy_val, "$100")
    return str(result)

def probe_19_lazy_in_different_positions():
    """O01/O02/O03: comprehensive test of lazy string positions including edge cases."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    results = []
    lazy1 = gettext_lazy("a")
    lazy2 = gettext_lazy("b")
    
    # string + lazy
    try:
        results.append(str(add("x", lazy1)))
    except Exception as e:
        results.append(f"x+lazy1=exception:{type(e).__name__}")
    
    # lazy + string
    try:
        results.append(str(add(lazy1, "y")))
    except Exception as e:
        results.append(f"lazy1+y=exception:{type(e).__name__}")
    
    # lazy + lazy
    try:
        results.append(str(add(lazy1, lazy2)))
    except Exception as e:
        results.append(f"lazy1+lazy2=exception:{type(e).__name__}")
    
    return results

def probe_20_empty_lazy_string():
    """O06: add filter with empty lazy string."""
    from django.template.defaultfilters import add
    from django.utils.translation import gettext_lazy
    
    lazy_val = gettext_lazy("")
    result = add("prefix", lazy_val)
    return str(result)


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
