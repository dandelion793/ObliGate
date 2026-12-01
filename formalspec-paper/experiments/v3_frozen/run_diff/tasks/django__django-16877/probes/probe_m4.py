def probe_01_safeseq_preserves_original():
    """PRESERVE: safeseq in django/template/defaultfilters.py should continue to work as before, returning a list with each element marked safe via mark_safe(obj)."""
    from django.template.defaultfilters import safeseq
    from django.utils.safestring import SafeData
    original = ["<script>", "hello", "world"]
    result = safeseq(original)
    # Observe: all elements are SafeData instances and original list is unmodified
    return {
        "result_type": type(result).__name__,
        "result_length": len(result),
        "all_safe": all(isinstance(x, SafeData) for x in result),
        "first_escaped": hasattr(result[0], '__html__'),
        "original_unchanged": original == ["<script>", "hello", "world"]
    }


def probe_02_escape_preserves_original():
    """PRESERVE: escape in django/utils/html.py should continue to work as before, always escaping input even if already escaped."""
    from django.utils.html import escape
    from django.utils.safestring import mark_safe
    safe_input = mark_safe("<script>alert('xss')</script>")
    unsafe_input = "<script>alert('xss')</script>"
    return {
        "safe_input_result": escape(safe_input),
        "unsafe_input_result": escape(unsafe_input),
        "both_escaped": escape(safe_input) != safe_input and escape(unsafe_input) != unsafe_input,
        "double_escape_safe": escape(escape(safe_input)) == escape(safe_input)
    }


def probe_03_escapeseq_registered_is_safe():
    """O03: escapeseq filter in django/template/defaultfilters.py should be registered with @register.filter(is_safe=True)."""
    from django.template.defaultfilters import register
    # Check if escapeseq is registered and has is_safe=True
    try:
        filter_func = register.filters['escapeseq']
        # We can't directly access the decorator metadata, but we can check the filter's is_safe attribute
        # which is set by the decorator on the function object
        is_safe_attr = getattr(filter_func, 'is_safe', None)
        return {"is_safe_attr": is_safe_attr}
    except KeyError:
        return {"is_safe_attr": None}


def probe_04_escapeseq_basic_list():
    """O04: escapeseq should take a sequence and return a list where each element is escaped using escape(obj)."""
    from django.template.defaultfilters import escapeseq
    from django.utils.html import escape
    test_list = ["<a>", "b", "c&d"]
    result = escapeseq(test_list)
    expected = [escape(x) for x in test_list]
    return {
        "result_type": type(result).__name__,
        "result_length": len(result),
        "elements_match_expected": [str(x) for x in result] == [str(x) for x in expected],
        "all_strings": all(isinstance(x, str) for x in result)
    }


def probe_05_escapeseq_analogous_to_safeseq():
    """O05: escapeseq should behave analogously to safeseq: just as safeseq applies mark_safe to each element, escapeseq should apply escape to each element."""
    from django.template.defaultfilters import safeseq, escapeseq
    from django.utils.html import escape
    from django.utils.safestring import mark_safe
    test_data = ["<script>", "hello", "world"]
    
    safeseq_result = safeseq(test_data)
    escapeseq_result = escapeseq(test_data)
    
    # safeseq returns SafeData objects, escapeseq should return escaped strings
    return {
        "safeseq_first_is_safe": hasattr(safeseq_result[0], '__html__'),
        "escapeseq_first_is_escaped": str(escapeseq_result[0]) == escape("<script>"),
        "safeseq_preserves_html": str(safeseq_result[0]) == "<script>",
        "escapeseq_escapes_html": str(escapeseq_result[0]) != "<script>"
    }


def probe_06_escapeseq_works_with_tuple():
    """O06: escapeseq should work with any iterable sequence (list, tuple, etc.) and return a list of escaped elements."""
    from django.template.defaultfilters import escapeseq
    test_tuple = ("<a>", "b", "c&d")
    result = escapeseq(test_tuple)
    return {
        "input_type": type(test_tuple).__name__,
        "result_type": type(result).__name__,
        "result_length": len(result),
        "result_is_list": isinstance(result, list),
        "first_escaped": str(result[0]).startswith("&lt;")
    }


def probe_07_escapeseq_template_usage():
    """O07: The escapeseq filter should be available for use in Django templates as {{ some_list|escapeseq }}."""
    from django.template import Template, Context
    template = Template("{{ items|escapeseq }}")
    context = Context({"items": ["<script>", "hello"]})
    rendered = template.render(context)
    return {"rendered": rendered}


def probe_08_escapeseq_composable_with_join():
    """O08: escapeseq should be composable with other filters like join, as shown in the example {{ some_list|escapeseq|join:',' }}."""
    from django.template import Template, Context
    template = Template("{{ items|escapeseq|join:',' }}")
    context = Context({"items": ["<a>", "b", "c&d"]})
    rendered = template.render(context)
    return {"rendered": rendered}


def probe_09_escapeseq_autoescape_off():
    """O09: escapeseq should preserve the behavior that when autoescape is off, it provides manual escaping of sequence elements before further template processing."""
    from django.template import Template, Context
    from django.template.engine import Engine
    
    # Create engine with autoescape=False
    engine = Engine(autoescape=False)
    template = engine.from_string("{{ items|escapeseq|join:',' }}")
    context = Context({"items": ["<a>", "b", "c&d"]})
    rendered = template.render(context)
    return {"rendered": rendered, "autoescape_off": True}


def probe_10_escapeseq_does_not_modify_original():
    """O10: escapeseq should not modify the original sequence but return a new list with escaped elements."""
    from django.template.defaultfilters import escapeseq
    original = ["<a>", "b", "c&d"]
    original_id = id(original)
    result = escapeseq(original)
    return {
        "original_unchanged": original == ["<a>", "b", "c&d"],
        "result_is_new_list": isinstance(result, list),
        "original_id_same": id(original) == original_id,
        "result_id_different": id(result) != original_id
    }


def probe_11_escapeseq_empty_sequence():
    """O04 [A vs B vs C vs D]: escapeseq with empty sequence - patches differ in handling of empty iterables."""
    from django.template.defaultfilters import escapeseq
    result = escapeseq([])
    return {
        "result_type": type(result).__name__,
        "result_length": len(result),
        "result_is_list": isinstance(result, list)
    }


def probe_12_escapeseq_none_input():
    """O04 [A vs B vs C vs D]: escapeseq with None input - patches may handle None differently."""
    from django.template.defaultfilters import escapeseq
    try:
        result = escapeseq(None)
        return {"result": str(result), "type": type(result).__name__}
    except Exception as e:
        return {"error": type(e).__name__, "message": str(e)}


def probe_13_escapeseq_string_input():
    """O06 [A vs B vs C vs D]: escapeseq with string input - patches differ in whether they treat string as sequence or convert to string first."""
    from django.template.defaultfilters import escapeseq
    result = escapeseq("ab&c")
    return {
        "input_type": "string",
        "result_type": type(result).__name__,
        "result_length": len(result),
        "result_elements": [str(x) for x in result] if hasattr(result, '__iter__') and not isinstance(result, str) else "not_iterable"
    }


def probe_14_escapeseq_generator_input():
    """O06 [A vs B vs C vs D]: escapeseq with generator input - patches may differ in consuming generators."""
    from django.template.defaultfilters import escapeseq
    def gen():
        yield "<a>"
        yield "b"
        yield "c&d"
    result = escapeseq(gen())
    return {
        "result_type": type(result).__name__,
        "result_length": len(result),
        "first_escaped": str(result[0]).startswith("&lt;")
    }


def probe_15_escapeseq_nested_sequences():
    """O04 [A vs B vs C vs D]: escapeseq with nested sequences - patches may differ in depth of processing."""
    from django.template.defaultfilters import escapeseq
    nested = [["<a>"], ["b"]]
    result = escapeseq(nested)
    return {
        "input_type": "nested_list",
        "result_length": len(result),
        "first_element_type": type(result[0]).__name__,
        "first_element_first": str(result[0][0]) if hasattr(result[0], '__getitem__') else "no_index"
    }


def probe_16_escapeseq_conditional_escape_vs_escape():
    """O04 [A vs B vs C vs D]: escapeseq should use escape() not conditional_escape() - patches A and C use conditional_escape, others may differ."""
    from django.template.defaultfilters import escapeseq
    from django.utils.safestring import mark_safe
    safe_input = mark_safe("<script>")
    result = escapeseq([safe_input])
    return {
        "safe_input_processed": str(result[0]).startswith("&lt;"),
        "result_type": type(result[0]).__name__
    }


def probe_17_escapeseq_non_string_elements():
    """O04 [A vs B vs C vs D]: escapeseq with non-string elements like numbers - patches differ in string conversion."""
    from django.template.defaultfilters import escapeseq
    result = escapeseq([123, "<script>", 45.6])
    return {
        "result_length": len(result),
        "first_is_number": str(result[0]) == "123",
        "second_is_escaped": str(result[1]).startswith("&lt;"),
        "third_is_float": str(result[2]) == "45.6"
    }


def probe_18_escapeseq_unicode_input():
    """O04 [A vs B vs C vs D]: escapeseq with unicode characters including special HTML chars."""
    from django.template.defaultfilters import escapeseq
    unicode_input = ["café", "naïve", "piñata", "<script>"]
    result = escapeseq(unicode_input)
    return {
        "result_length": len(result),
        "cafe_unchanged": str(result[0]) == "café",
        "script_escaped": str(result[3]).startswith("&lt;")
    }


def probe_19_escapeseq_mixed_types():
    """O06 [A vs B vs C vs D]: escapeseq with mixed types including None, int, str, bool."""
    from django.template.defaultfilters import escapeseq
    mixed = [None, 42, "hello", True, "<x>"]
    result = escapeseq(mixed)
    return {
        "result_length": len(result),
        "none_handled": str(result[0]) == "None",
        "int_handled": str(result[1]) == "42",
        "bool_handled": str(result[3]) == "True",
        "html_escaped": str(result[4]).startswith("&lt;")
    }


def probe_20_escapeseq_lazy_string():
    """O04 [A vs B vs C vs D]: escapeseq with lazy strings - patches may differ in handling of lazy evaluation."""
    from django.template.defaultfilters import escapeseq
    from django.utils.functional import lazy
    from django.utils.safestring import mark_safe
    
    # Create a lazy string that would normally be escaped
    def lazy_func():
        return "<script>"
    
    lazy_str = lazy(lazy_func, str)()
    result = escapeseq([lazy_str])
    return {
        "result_length": len(result),
        "lazy_handled": str(result[0]).startswith("&lt;")
    }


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
