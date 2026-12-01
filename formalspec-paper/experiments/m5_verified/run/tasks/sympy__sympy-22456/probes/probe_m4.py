def probe_01_string_args_invariance():
    """PRESERVE: String instances should be reconstructible from their args via func(*args)"""
    from sympy.codegen.ast import String
    s = String("hello")
    # Observe whether s.func(*s.args) produces an equivalent object
    reconstructed = s.func(*s.args)
    return {
        'original_type': type(s).__name__,
        'reconstructed_type': type(reconstructed).__name__,
        'original_args': list(s.args),
        'reconstructed_args': list(reconstructed.args),
        'equality': s == reconstructed,
        'is_same_object': s is reconstructed
    }


def probe_02_string_kwargs_invariance():
    """PRESERVE: String instances should be reconstructible from kwargs() as documented"""
    from sympy.codegen.ast import String
    s = String("world")
    # Observe current kwargs-based reconstruction behavior
    kwargs = s.kwargs()
    reconstructed = s.func(**kwargs)
    return {
        'original_value': getattr(s, 's', None),
        'kwargs_keys': list(kwargs.keys()),
        'kwargs_values': list(kwargs.values()),
        'kwargs_reconstruction_equal': s == reconstructed,
        'kwargs_reconstruction_type': type(reconstructed).__name__
    }


def probe_03_string_empty_string():
    """O03: String("") should satisfy expr.func(*expr.args) == expr"""
    from sympy.codegen.ast import String
    s = String("")
    reconstructed = s.func(*s.args)
    return {
        'input': "",
        'args_length': len(s.args),
        'args_content': list(s.args),
        'reconstruction_equal': s == reconstructed,
        'reconstruction_is_instance': isinstance(reconstructed, String)
    }


def probe_04_string_single_char():
    """O03: String("x") should satisfy expr.func(*expr.args) == expr"""
    from sympy.codegen.ast import String
    s = String("x")
    reconstructed = s.func(*s.args)
    return {
        'input': "x",
        'args_length': len(s.args),
        'args_content': list(s.args),
        'reconstruction_equal': s == reconstructed,
        'original_hash': hash(s),
        'reconstructed_hash': hash(reconstructed)
    }


def probe_05_string_unicode():
    """O03: String("αβγ") should satisfy expr.func(*expr.args) == expr"""
    from sympy.codegen.ast import String
    s = String("αβγ")
    reconstructed = s.func(*s.args)
    return {
        'input': "αβγ",
        'args_length': len(s.args),
        'reconstruction_equal': s == reconstructed,
        'args_first': str(s.args[0]) if s.args else None
    }


def probe_06_string_with_spaces():
    """O03: String("hello world") should satisfy expr.func(*expr.args) == expr"""
    from sympy.codegen.ast import String
    s = String("hello world")
    reconstructed = s.func(*s.args)
    return {
        'input': "hello world",
        'args_length': len(s.args),
        'reconstruction_equal': s == reconstructed,
        'args_repr': repr(s.args)
    }


def probe_07_string_nested_in_basic():
    """O03: When String is nested in Basic subclasses, arg invariance should hold transitively"""
    from sympy.codegen.ast import String
    from sympy.core.basic import Basic
    # Create a minimal Basic subclass instance containing String
    s = String("test")
    # Basic itself doesn't compose String naturally, but we can observe String's behavior directly
    # Since the requirement is about String being a Basic subclass, verify its inheritance and args usage
    return {
        'is_subclass_of_Basic': issubclass(String, Basic),
        'string_has_args_attr': hasattr(s, 'args'),
        'args_type': type(s.args).__name__,
        'args_length': len(s.args)
    }


def probe_08_string_args_vs_kwargs_consistency():
    """O03: For String, *args reconstruction should yield same result as **kwargs reconstruction"""
    from sympy.codegen.ast import String
    s = String("consistency")
    args_recon = s.func(*s.args)
    kwargs_recon = s.func(**s.kwargs())
    return {
        'input': "consistency",
        'args_recon_equal': s == args_recon,
        'kwargs_recon_equal': s == kwargs_recon,
        'args_vs_kwargs_equal': args_recon == kwargs_recon,
        'args_recon_type': type(args_recon).__name__,
        'kwargs_recon_type': type(kwargs_recon).__name__
    }


def probe_09_string_copy_method():
    """PRESERVE: String.copy() should behave consistently with Basic.copy()"""
    from sympy.codegen.ast import String
    s = String("copy_test")
    copied = s.copy()
    return {
        'original_type': type(s).__name__,
        'copied_type': type(copied).__name__,
        'copy_equal': s == copied,
        'copy_is_same_object': s is copied,
        'copy_from_args': s.func(*s.args) == copied
    }


def probe_10_string_hash_consistency():
    """PRESERVE: String hash should be consistent before and after args reconstruction"""
    from sympy.codegen.ast import String
    s = String("hash_test")
    reconstructed = s.func(*s.args)
    return {
        'original_hash': hash(s),
        'reconstructed_hash': hash(reconstructed),
        'hashes_equal': hash(s) == hash(reconstructed),
        'objects_equal': s == reconstructed
    }


def probe_11_string_eq_reflexivity():
    """PRESERVE: String equality should be reflexive (s == s) regardless of construction method"""
    from sympy.codegen.ast import String
    s1 = String("reflexive")
    s2 = String("reflexive")
    s3 = s1.func(*s1.args)
    return {
        's1_equals_s1': s1 == s1,
        's1_equals_s2': s1 == s2,
        's1_equals_s3': s1 == s3,
        's2_equals_s3': s2 == s3,
        'all_three_equal': s1 == s2 == s3
    }


def probe_12_string_getnewargs():
    """PRESERVE: String.__getnewargs__() should return args tuple for pickling compatibility"""
    from sympy.codegen.ast import String
    s = String("getnewargs_test")
    newargs = s.__getnewargs__()
    return {
        'getnewargs_result': list(newargs),
        'args_match': list(s.args) == list(newargs),
        'getnewargs_type': type(newargs).__name__,
        'args_type': type(s.args).__name__
    }


def probe_13_string_multiple_args_handling():
    """O03: String class must accept exactly one positional argument; observe behavior with wrong arity"""
    from sympy.codegen.ast import String
    # This will raise TypeError if String enforces single-arg constraint strictly
    # But we observe what happens when attempting multi-arg construction
    try:
        # Try to construct with multiple args — this should fail or be normalized
        s = String("a", "b")
        return {'multi_arg_construction': 'allowed', 'result_type': type(s).__name__}
    except Exception as e:
        return {'multi_arg_construction': 'rejected', 'error_type': type(e).__name__}


def probe_14_string_none_arg():
    """O03: Behavior when String is instantiated with None (edge case for args invariance)"""
    from sympy.codegen.ast import String
    try:
        s = String(None)
        reconstructed = s.func(*s.args)
        return {
            'none_input_handled': True,
            'original_value': getattr(s, 's', None),
            'reconstruction_equal': s == reconstructed,
            'args_length': len(s.args)
        }
    except Exception as e:
        return {'none_input_handled': False, 'error_type': type(e).__name__}


def probe_15_string_bytes_input():
    """O03: Behavior when String is instantiated with bytes (edge case)"""
    from sympy.codegen.ast import String
    try:
        s = String(b"bytes")
        reconstructed = s.func(*s.args)
        return {
            'bytes_input_handled': True,
            'original_type': type(getattr(s, 's', None)).__name__,
            'reconstruction_equal': s == reconstructed,
            'args_length': len(s.args)
        }
    except Exception as e:
        return {'bytes_input_handled': False, 'error_type': type(e).__name__}


def probe_16_string_func_identity():
    """O03: String.func should be String class itself"""
    from sympy.codegen.ast import String
    s = String("func_identity")
    return {
        'func_is_String_class': s.func is String,
        'func_name': s.func.__name__,
        'type_name': String.__name__,
        'isinstance_func': isinstance(s.func(), String)
    }


def probe_17_string_args_content_type():
    """O03: String.args should contain exactly one element of type str (or compatible)"""
    from sympy.codegen.ast import String
    s = String("content_type")
    args = s.args
    return {
        'args_length': len(args),
        'args_type': type(args).__name__,
        'first_arg_type': type(args[0]).__name__ if args else None,
        'first_arg_value': str(args[0]) if args else None,
        'args_is_tuple': isinstance(args, tuple)
    }


def probe_18_string_repr_roundtrip():
    """PRESERVE: String repr should be deterministic and round-trippable in principle"""
    from sympy.codegen.ast import String
    import ast
    s = String("repr_test")
    s_repr = repr(s)
    # Attempt safe eval-like reconstruction (without eval for security)
    # Instead, just observe structure
    return {
        'repr_contains_class': 'String' in s_repr,
        'repr_contains_value': '"repr_test"' in s_repr or "'repr_test'" in s_repr,
        'repr_length': len(s_repr),
        'repr_starts_with': s_repr[:10] if len(s_repr) > 10 else s_repr
    }


def probe_19_string_sort_key():
    """PRESERVE: String.sort_key() should be computable and comparable"""
    from sympy.codegen.ast import String
    s = String("sort_key")
    try:
        key = s.sort_key()
        return {
            'sort_key_exists': True,
            'key_type': type(key).__name__,
            'key_length': len(key) if hasattr(key, '__len__') else None,
            'key_is_tuple': isinstance(key, tuple)
        }
    except Exception as e:
        return {'sort_key_exists': False, 'error_type': type(e).__name__}


def probe_20_string_hashable_content():
    """PRESERVE: String._hashable_content() should return tuple of args"""
    from sympy.codegen.ast import String
    s = String("hashable_content")
    content = s._hashable_content()
    return {
        'hashable_content_type': type(content).__name__,
        'hashable_content_length': len(content),
        'hashable_content_is_tuple': isinstance(content, tuple),
        'hashable_content_matches_args': content == s.args,
        'content_first': content[0] if content else None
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
