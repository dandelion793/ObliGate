"""PROBES for the add filter lazy string concatenation change request."""

def probe_01_string_plus_lazy():
    """O01: String + lazy string concatenation should succeed.
    Tests basic case: regular string on left, lazy string on right.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    # Create lazy string equivalent to gettext_lazy result
    lazy_world = lazy(lambda: "world", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello ", "b": lazy_world})
    return template.render(context)


def probe_02_lazy_plus_string():
    """O02: Lazy string + string concatenation should succeed.
    Tests basic case: lazy string on left, regular string on right.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_hello = lazy(lambda: "hello ", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": lazy_hello, "b": "world"})
    return template.render(context)


def probe_03_two_lazy_strings():
    """O03: Two lazy strings concatenation should succeed.
    Tests lazy string on both sides.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_hello = lazy(lambda: "hello ", str)()
    lazy_world = lazy(lambda: "world", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": lazy_hello, "b": lazy_world})
    return template.render(context)


def probe_04_integer_addition_preserved():
    """PRESERVE: Integer addition behavior should be unchanged.
    Tests that two integers still sum correctly.
    """
    from django.template import Template, Context
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": 5, "b": 3})
    return template.render(context)


def probe_05_string_concatenation_preserved():
    """PRESERVE: Regular string concatenation should be unchanged.
    Tests that two regular strings still concatenate correctly.
    """
    from django.template import Template, Context
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello", "b": "world"})
    return template.render(context)


def probe_06_empty_string_with_lazy():
    """O06: Should not return empty string when concatenating with lazy strings.
    Tests empty string + lazy string (should be lazy string value, not empty).
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_world = lazy(lambda: "world", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "", "b": lazy_world})
    return template.render(context)


def probe_07_lazy_with_empty_string():
    """O06: Should not return empty string when concatenating with lazy strings.
    Tests lazy string + empty string (should be lazy string value, not empty).
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_hello = lazy(lambda: "hello", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": lazy_hello, "b": ""})
    return template.render(context)


def probe_08_non_convertible_integers():
    """PRESERVE: Non-integer string addition should fall back to concatenation.
    Tests string that can't be converted to int + string (should concatenate).
    """
    from django.template import Template, Context
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello", "b": "world"})
    return template.render(context)


def probe_09_mixed_type_failure_case():
    """O01 [A vs C vs D]: Different handling of mixed type failures.
    Tests string + integer (should fail and return empty string, preserving old behavior).
    """
    from django.template import Template, Context
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello", "b": 42})
    return template.render(context)


def probe_10_lazy_string_with_none():
    """O01 [B vs C vs D]: Different error handling when lazy string conversion fails.
    Tests lazy string + None (edge case where str() might raise).
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    # Create lazy string that returns None when str() called
    # Using lambda that returns None - str(None) is "None", so this is safe
    lazy_none = lazy(lambda: None, str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "test", "b": lazy_none})
    return template.render(context)


def probe_11_integer_string_conversion():
    """PRESERVE: String integers should still be converted to integers for addition.
    Tests string "5" + string "3" should yield "8", not "53".
    """
    from django.template import Template, Context
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "5", "b": "3"})
    return template.render(context)


def probe_12_safe_string_with_lazy():
    """O01 [A vs B vs C vs D]: Different handling of SafeString + lazy string.
    Tests SafeString + lazy string (should preserve safety if applicable, but at minimum work).
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    from django.utils.safestring import SafeString
    
    lazy_world = lazy(lambda: "world", str)()
    safe_hello = SafeString("hello ")
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": safe_hello, "b": lazy_world})
    return template.render(context)


def probe_13_lazy_string_error_path():
    """O06 [B vs C vs D]: Different error handling in lazy string conversion path.
    Tests lazy string that raises exception when str() is called.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    # Create lazy string that raises when str() is called
    # We'll use a custom class that mimics Promise but raises on str()
    class RaisingLazy:
        def __str__(self):
            raise TypeError("Cannot convert to string")
    
    # Since we can't easily create a real Promise that raises, test with direct str() call observation
    # Instead, test the fallback behavior by using a non-Promise object that would trigger different paths
    # Use a simple object that has __str__ but causes issues
    class ProblematicObject:
        def __str__(self):
            return "problematic"
    
    problem = ProblematicObject()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "test", "b": problem})
    try:
        return template.render(context)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_14_two_integers_string_result():
    """PRESERVE: Two integers should produce string result of their sum.
    Tests that 10 + 20 yields "30", not 30 (template filters return strings).
    """
    from django.template import Template, Context
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": 10, "b": 20})
    result = template.render(context)
    # Check if it's a string representation
    return result


def probe_15_lazy_string_unicode():
    """O03 [A vs C vs D]: Different handling of unicode lazy strings.
    Tests lazy string with unicode characters.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_unicode = lazy(lambda: "café", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello ", "b": lazy_unicode})
    return template.render(context)


def probe_16_nested_lazy_string():
    """O01 [B vs C]: Different import timing and Promise detection.
    Tests nested scenario - lazy string containing another lazy operation.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    # Create lazy string that itself contains lazy evaluation
    lazy_nested = lazy(lambda: lazy(lambda: "world", str)(), str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello ", "b": lazy_nested})
    return template.render(context)


def probe_17_empty_lazy_string():
    """O06 [A vs C vs D]: Different handling of empty lazy strings.
    Tests lazy string that evaluates to empty string.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_empty = lazy(lambda: "", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "hello", "b": lazy_empty})
    return template.render(context)


def probe_18_lazy_string_with_numbers():
    """O01 [A vs C vs D]: Different handling of lazy strings containing numbers.
    Tests lazy string "123" + regular string "abc" (should be "123abc", not 123+abc error).
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    lazy_numbers = lazy(lambda: "123", str)()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": lazy_numbers, "b": "abc"})
    return template.render(context)


def probe_19_malformed_lazy_string():
    """O06 [B vs D]: Different error recovery strategies.
    Tests lazy string that fails during str() conversion with different exceptions.
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    
    # Create lazy string that raises ValueError on str()
    class ValueErrorLazy:
        def __str__(self):
            raise ValueError("intentional ValueError")
    
    bad_lazy = ValueErrorLazy()
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": "test", "b": bad_lazy})
    try:
        return template.render(context)
    except Exception as e:
        return f"{type(e).__name__}: {str(e)[:50]}"


def probe_20_safe_string_preservation():
    """O01 [A vs B vs C vs D]: Different SafeString handling.
    Tests whether SafeString + lazy string preserves safety (though requirement doesn't specify, behavior may differ).
    """
    from django.template import Template, Context
    from django.utils.functional import lazy
    from django.utils.safestring import SafeString
    
    lazy_world = lazy(lambda: "world", str)()
    safe_hello = SafeString("hello ")
    
    template = Template("{{ a|add:b }}")
    context = Context({"a": safe_hello, "b": lazy_world})
    result = template.render(context)
    # Check if result is SafeString (implementation dependent)
    from django.utils.safestring import SafeData
    is_safe = isinstance(result, SafeData)
    return {"result": result, "is_safe": is_safe}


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
