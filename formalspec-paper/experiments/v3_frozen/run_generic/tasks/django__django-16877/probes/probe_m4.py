def probe_01_safeseq_preserves_behavior():
    """PRESERVE: safeseq in django/template/defaultfilters.py should continue to work as before, returning a list with each element marked safe via mark_safe(obj)."""
    from django.template.defaultfilters import safeseq
    from django.utils.safestring import SafeData
    result = safeseq(["<b>hello</b>", "world"])
    return [isinstance(x, SafeData) for x in result]


def probe_02_escape_preserves_behavior():
    """PRESERVE: escape in django/utils/html.py should continue to work as before, always escaping input even if already escaped."""
    from django.utils.html import escape
    original = "<b>hello</b>"
    escaped_once = escape(original)
    escaped_twice = escape(escaped_once)
    return [escaped_once, escaped_twice]


def probe_03_escapeseq_registered_is_safe():
    """O03: escapeseq filter in django/template/defaultfilters.py should be registered with @register.filter(is_safe=True)."""
    from django.template.defaultfilters import register
    # Check if escapeseq exists and has is_safe=True
    try:
        filter_func = register.filters['escapeseq']
        # We can't directly access the decorator metadata, but we can check the function's attributes
        # Django sets is_safe on the function object when @register.filter(is_safe=True) is used
        return getattr(filter_func, 'is_safe', False)
    except KeyError:
        return False


def probe_04_escapeseq_returns_escaped_list():
    """O04: escapeseq in django/template/defaultfilters.py should take a sequence (iterable) and return a list where each element is escaped using escape(obj)."""
    from django.template.defaultfilters import escapeseq
    from django.utils.html import escape
    input_seq = ["<b>hello</b>", "world", "foo&bar"]
    result = escapeseq(input_seq)
    expected = [escape(x) for x in input_seq]
    return [str(x) for x in result] == [str(x) for x in expected]


def probe_05_escapeseq_analogous_to_safeseq():
    """O05: escapeseq in django/template/defaultfilters.py should behave analogously to safeseq: just as safeseq applies mark_safe to each element, escapeseq should apply escape to each element."""
    from django.template.defaultfilters import safeseq, escapeseq
    from django.utils.html import escape
    from django.utils.safestring import mark_safe
    test_items = ["<b>a</b>", "<i>b</i>"]
    
    # Get safeseq result
    safeseq_result = safeseq(test_items)
    
    # Get escapeseq result
    escapeseq_result = escapeseq(test_items)
    
    # Compare behavior patterns: safeseq marks safe, escapeseq escapes
    safeseq_safe_flags = [hasattr(x, '__html__') for x in safeseq_result]
    escapeseq_escaped_flags = [str(x) != x for x in escapeseq_result]  # if it's SafeString, str() may not change it, so check content
    
    # Instead, check that escapeseq output contains escaped characters
    escaped_contents = [str(x) for x in escapeseq_result]
    has_escaped_chars = ['&lt;' in s or '&amp;' in s for s in escaped_contents]
    
    return {
        'safeseq_marks_safe': all(safeseq_safe_flags),
        'escapeseq_escapes': all(has_escaped_chars),
        'escapeseq_result_types': [type(x).__name__ for x in escapeseq_result]
    }


def probe_06_escapeseq_works_with_different_iterables():
    """O06: escapeseq in django/template/defaultfilters.py should work with any iterable sequence (list, tuple, etc.) and return a list of escaped elements."""
    from django.template.defaultfilters import escapeseq
    from django.utils.html import escape
    
    # Test with list
    list_result = escapeseq(["<a>", "<b>"])
    
    # Test with tuple
    tuple_result = escapeseq(("<a>", "<b>"))
    
    # Test with set (order not guaranteed, but should work)
    set_result = escapeseq({"<a>", "<b>"})
    
    return {
        'list_type': type(list_result).__name__,
        'tuple_type': type(tuple_result).__name__,
        'set_type': type(set_result).__name__,
        'list_content': [str(x) for x in sorted(list_result)],
        'tuple_content': [str(x) for x in sorted(tuple_result)],
        'set_content_count': len(set_result)
    }


def probe_07_escapeseq_available_in_templates():
    """O07: The escapeseq filter should be available for use in Django templates as {{ some_list|escapeseq }}."""
    from django.template import Template, Context
    try:
        t = Template("{{ items|escapeseq|join:',' }}")
        c = Context({'items': ['<b>hello</b>', 'world']})
        result = t.render(c)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_08_escapeseq_composable_with_join():
    """O08: The escapeseq filter should be composable with other filters like join, as shown in the example {{ some_list|escapeseq|join:',' }}."""
    from django.template import Template, Context
    try:
        t = Template("{{ items|escapeseq|join:',' }}")
        c = Context({'items': ['<b>hello</b>', 'world', 'foo&bar']})
        result = t.render(c)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_09_escapeseq_autoescape_off_behavior():
    """O09: The escapeseq filter should preserve the behavior that when autoescape is off, it provides manual escaping of sequence elements before further template processing."""
    from django.template import Template, Context
    from django.template.engine import Engine
    try:
        # Create engine with autoescape=False
        engine = Engine(autoescape=False)
        t = engine.from_string("{{ items|escapeseq|join:',' }}")
        c = Context({'items': ['<b>hello</b>', 'world']})
        result = t.render(c)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_10_escapeseq_does_not_modify_original():
    """O10: The escapeseq filter should not modify the original sequence but return a new list with escaped elements."""
    from django.template.defaultfilters import escapeseq
    original = ["<b>hello</b>", "world"]
    original_id = id(original)
    result = escapeseq(original)
    return {
        'original_unchanged': original == ["<b>hello</b>", "world"],
        'result_is_list': isinstance(result, list),
        'result_different_object': id(result) != original_id,
        'original_id': original_id,
        'result_id': id(result)
    }


def probe_11_escapeseq_empty_sequence():
    """O04,O06: escapeseq with empty sequence."""
    from django.template.defaultfilters import escapeseq
    result = escapeseq([])
    return {
        'result_type': type(result).__name__,
        'result_length': len(result),
        'result_content': [str(x) for x in result]
    }


def probe_12_escapeseq_none_input():
    """O04: escapeseq with None input."""
    from django.template.defaultfilters import escapeseq
    try:
        result = escapeseq(None)
        return {'result': str(result), 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_13_escapeseq_string_input():
    """O04: escapeseq with string input (should treat as sequence of chars)."""
    from django.template.defaultfilters import escapeseq
    result = escapeseq("ab&c")
    return {
        'result_type': type(result).__name__,
        'result_length': len(result),
        'result_content': [str(x) for x in result]
    }


def probe_14_escapeseq_generator_input():
    """O06: escapeseq with generator input."""
    from django.template.defaultfilters import escapeseq
    def gen():
        yield "<b>a</b>"
        yield "b"
    result = escapeseq(gen())
    return {
        'result_type': type(result).__name__,
        'result_length': len(result),
        'result_content': [str(x) for x in result]
    }


def probe_15_escapeseq_nested_sequences():
    """O04: escapeseq with nested sequences (should only escape top-level elements)."""
    from django.template.defaultfilters import escapeseq
    nested = [["<b>a</b>"], ["<i>b</i>"]]
    result = escapeseq(nested)
    return {
        'result_length': len(result),
        'first_element_type': type(result[0]).__name__,
        'first_element_str': str(result[0])
    }


def probe_16_escapeseq_unicode_input():
    """O04: escapeseq with unicode input containing special chars."""
    from django.template.defaultfilters import escapeseq
    unicode_input = ["café", "naïve", "résumé"]
    result = escapeseq(unicode_input)
    return [str(x) for x in result]


def probe_17_escapeseq_already_escaped_input():
    """O04: escapeseq with already escaped input (should escape again per escape() behavior)."""
    from django.template.defaultfilters import escapeseq
    from django.utils.html import escape
    already_escaped = ["&lt;b&gt;hello&lt;/b&gt;", "&amp;"]
    result = escapeseq(already_escaped)
    # Should be double-escaped
    expected_double_escaped = [escape(x) for x in already_escaped]
    return {
        'result_content': [str(x) for x in result],
        'expected_double_escaped': [str(x) for x in expected_double_escaped],
        'match_expected': [str(x) == str(y) for x, y in zip(result, expected_double_escaped)]
    }


def probe_18_escapeseq_dict_values():
    """O06: escapeseq with dict values (should work with dict_values view)."""
    from django.template.defaultfilters import escapeseq
    d = {'a': '<b>a</b>', 'b': '<i>b</i>'}
    result = escapeseq(d.values())
    return {
        'result_type': type(result).__name__,
        'result_length': len(result),
        'result_content': [str(x) for x in result]
    }


def probe_19_escapeseq_mixed_types():
    """O04: escapeseq with mixed types (strings, numbers, None)."""
    from django.template.defaultfilters import escapeseq
    mixed = ["<b>hello</b>", 42, None, "world"]
    result = escapeseq(mixed)
    return {
        'result_length': len(result),
        'result_types': [type(x).__name__ for x in result],
        'result_content': [str(x) for x in result]
    }


def probe_20_escapeseq_lazy_strings():
    """O04: escapeseq with lazy strings (should handle them properly)."""
    from django.template.defaultfilters import escapeseq
    from django.utils.functional import lazy
    from django.utils.safestring import mark_safe
    
    # Create a lazy string
    def identity(x):
        return x
    lazy_str = lazy(identity, str)("<b>hello</b>")
    
    try:
        result = escapeseq([lazy_str, "world"])
        return {
            'result_length': len(result),
            'result_content': [str(x) for x in result]
        }
    except Exception as e:
        return {'error': type(e).__name__}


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
