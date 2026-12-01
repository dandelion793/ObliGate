def probe_01_wrap_var_none():
    """O01: wrap_var(None) returns None unchanged"""
    from ansible.utils.unsafe_proxy import wrap_var
    return wrap_var(None)


def probe_02_wrap_var_text_string():
    """O01: wrap_var('hello') returns an AnsibleUnsafeText instance"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var('hello')
    return {'type': type(result).__name__, 'value': str(result), 'unsafe': hasattr(result, '__UNSAFE__')}


def probe_03_wrap_var_bytes():
    """O01: wrap_var(b'hello') returns an AnsibleUnsafeBytes instance"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(b'hello')
    return {'type': type(result).__name__, 'value': repr(result), 'unsafe': hasattr(result, '__UNSAFE__')}


def probe_04_wrap_var_already_unsafe_text():
    """O01: wrap_var(AnsibleUnsafeText('hello')) returns it unchanged"""
    from ansible.utils.unsafe_proxy import wrap_var, AnsibleUnsafeText
    unsafe = AnsibleUnsafeText('hello')
    result = wrap_var(unsafe)
    return {'is_same_object': result is unsafe, 'type': type(result).__name__}


def probe_05_wrap_var_already_unsafe_bytes():
    """O01: wrap_var(AnsibleUnsafeBytes(b'hello')) returns it unchanged"""
    from ansible.utils.unsafe_proxy import wrap_var, AnsibleUnsafeBytes
    unsafe = AnsibleUnsafeBytes(b'hello')
    result = wrap_var(unsafe)
    return {'is_same_object': result is unsafe, 'type': type(result).__name__}


def probe_06_wrap_var_list():
    """O01: wrap_var(['a', 'b', 1]) returns list with wrapped elements"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(['a', 'b', 1])
    return [type(x).__name__ if hasattr(x, '__UNSAFE__') else type(x).__name__ for x in result]


def probe_07_wrap_var_dict():
    """O01: wrap_var({'k': 'v'}) returns dict with wrapped keys and values"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var({'k': 'v'})
    # Check structure without relying on dict order (Python <3.7)
    keys = list(result.keys())
    values = list(result.values())
    return {
        'key_types': [type(k).__name__ for k in keys],
        'value_types': [type(v).__name__ for v in values],
        'key_unsafe': [hasattr(k, '__UNSAFE__') for k in keys],
        'value_unsafe': [hasattr(v, '__UNSAFE__') for v in values]
    }


def probe_08_wrap_var_set():
    """O01: wrap_var(set(['a', 'b'])) returns set with wrapped elements"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(set(['a', 'b']))
    # Convert to sorted list for deterministic output
    items = sorted([type(x).__name__ for x in result])
    return items


def probe_09_wrap_var_nested_structure():
    """O01: wrap_var({'list': ['a', 'b'], 'nested': {'k': 'v'}}) recursively wraps all levels"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var({'list': ['a', 'b'], 'nested': {'k': 'v'}})
    # Check outer dict keys/values
    outer_keys = list(result.keys())
    outer_values = list(result.values())
    # Check inner list and dict
    inner_list = outer_values[0] if len(outer_values) > 0 else []
    inner_dict = outer_values[1] if len(outer_values) > 1 else {}
    return {
        'outer_key_types': [type(k).__name__ for k in outer_keys],
        'outer_value_types': [type(v).__name__ for v in outer_values],
        'inner_list_types': [type(x).__name__ for x in inner_list] if hasattr(inner_list, '__iter__') and not isinstance(inner_list, (str, bytes)) else [],
        'inner_dict_key_types': [type(k).__name__ for k in inner_dict.keys()] if hasattr(inner_dict, 'keys') else []
    }


def probe_10_unsafe_proxy_not_exported():
    """O01: UnsafeProxy is not in __all__ of ansible.utils.unsafe_proxy"""
    from ansible.utils.unsafe_proxy import __all__
    return 'UnsafeProxy' not in __all__


def probe_11_wrap_var_public_api():
    """O01: wrap_var and AnsibleUnsafe are in __all__ of ansible.utils.unsafe_proxy"""
    from ansible.utils.unsafe_proxy import __all__
    return {'wrap_var_in_all': 'wrap_var' in __all__, 'AnsibleUnsafe_in_all': 'AnsibleUnsafe' in __all__}


def probe_12_task_executor_loop_items_wrapping():
    """PRESERVE: _get_loop_items() behavior for non-None items that are not already unsafe"""
    # This probes the current behavior before change: UnsafeProxy(item) is used
    # We observe whether the code path exists and what it does with a simple string
    from ansible.executor.task_executor import TaskExecutor
    from ansible.utils.unsafe_proxy import UnsafeProxy, wrap_var
    # Simulate what _get_loop_items does for one item
    item = 'test_item'
    # Current behavior: wrap with UnsafeProxy if not already unsafe
    if item is not None and not hasattr(item, '__UNSAFE__'):
        wrapped = UnsafeProxy(item)
    else:
        wrapped = item
    return {'type': type(wrapped).__name__, 'unsafe_attr': hasattr(wrapped, '__UNSAFE__')}


def probe_13_wrap_var_empty_list():
    """O01: wrap_var([]) returns empty list with no changes"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var([])
    return {'length': len(result), 'type': type(result).__name__}


def probe_14_wrap_var_empty_dict():
    """O01: wrap_var({}) returns empty dict"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var({})
    return {'length': len(result), 'type': type(result).__name__}


def probe_15_wrap_var_mixed_types_in_list():
    """O01: wrap_var(['a', b'b', 42, None]) wraps only string/bytes, leaves others"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(['a', b'b', 42, None])
    return [type(x).__name__ for x in result]


def probe_16_wrap_var_recursive_list_of_lists():
    """O01: wrap_var([['a'], ['b']]) wraps recursively"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var([['a'], ['b']])
    # Check outer list type and inner list element types
    return {
        'outer_type': type(result).__name__,
        'inner_types': [type(inner).__name__ for inner in result],
        'inner_element_types': [[type(el).__name__ for el in inner] for inner in result if hasattr(inner, '__iter__') and not isinstance(inner, (str, bytes))]
    }


def probe_17_unsafe_proxy_deprecation_warning_suppression():
    """PRESERVE: UnsafeProxy does not emit deprecation warnings (current behavior)"""
    # We cannot observe warnings directly in probe, but we can check if UnsafeProxy class exists
    # and has no deprecation logic in its __new__ method - this is about current state
    from ansible.utils.unsafe_proxy import UnsafeProxy
    return {'class_exists': True, 'class_name': UnsafeProxy.__name__}


def probe_18_wrap_var_number():
    """O01: wrap_var(42) returns 42 unchanged (not wrapped)"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(42)
    return {'value': result, 'type': type(result).__name__, 'wrapped': hasattr(result, '__UNSAFE__')}


def probe_19_wrap_var_boolean():
    """O01: wrap_var(True) returns True unchanged (not wrapped)"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(True)
    return {'value': result, 'type': type(result).__name__, 'wrapped': hasattr(result, '__UNSAFE__')}


def probe_20_wrap_var_tuple():
    """O01: wrap_var(('a', 'b')) returns tuple with wrapped elements"""
    from ansible.utils.unsafe_proxy import wrap_var
    result = wrap_var(('a', 'b'))
    return [type(x).__name__ for x in result]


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
