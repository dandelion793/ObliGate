"""
PROBES for docstring default arg tuple parentheses preservation.

Each probe observes behavior without asserting. Probes are run on unchanged code
and all patches to distinguish behavioral differences.
"""

def probe_01_stringify_signature_tuple_default():
    """O01: stringify_signature preserves parentheses around tuple default args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    # Create signature with tuple default: color=(1, 1, 1)
    sig = Signature([
        Parameter('lines', Parameter.POSITIONAL_OR_KEYWORD),
        Parameter('color', Parameter.POSITIONAL_OR_KEYWORD, default=(1, 1, 1)),
        Parameter('width', Parameter.POSITIONAL_OR_KEYWORD, default=5),
        Parameter('label', Parameter.POSITIONAL_OR_KEYWORD, default=None),
        Parameter('name', Parameter.POSITIONAL_OR_KEYWORD, default=None),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_02_stringify_signature_none_default():
    """O02: stringify_signature correctly formats None default args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=None),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_03_stringify_signature_string_default():
    """O02: stringify_signature correctly formats string default args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default="hello"),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_04_stringify_signature_number_default():
    """O02: stringify_signature correctly formats number default args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=42),
        Parameter('y', Parameter.POSITIONAL_OR_KEYWORD, default=3.14),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_05_stringify_signature_list_default():
    """O02: stringify_signature correctly formats list default args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=[1, 2, 3]),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_06_stringify_signature_dict_default():
    """O02: stringify_signature correctly formats dict default args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default={'a': 1}),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_07_stringify_signature_nested_tuple():
    """O01: stringify_signature preserves parentheses around nested tuple defaults"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=((1, 2), (3, 4))),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_08_stringify_signature_empty_tuple():
    """O01: stringify_signature preserves parentheses around empty tuple default"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=()),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_09_object_description_tuple():
    """O03: object_description preserves tuple representation for tuples"""
    from sphinx.util.inspect import object_description
    
    result = object_description((1, 1, 1))
    return result


def probe_10_object_description_none():
    """PRESERVE: object_description preserves None representation"""
    from sphinx.util.inspect import object_description
    
    result = object_description(None)
    return result


def probe_11_object_description_dict():
    """PRESERVE: object_description preserves dict representation"""
    from sphinx.util.inspect import object_description
    
    result = object_description({'key': 'value'})
    return result


def probe_12_object_description_list():
    """PRESERVE: object_description preserves list representation"""
    from sphinx.util.inspect import object_description
    
    result = object_description([1, 2, 3])
    return result


def probe_13_stringify_signature_mixed_defaults():
    """O01+O02: stringify_signature handles mixed default types including tuple"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('a', Parameter.POSITIONAL_OR_KEYWORD, default=(1, 2)),
        Parameter('b', Parameter.POSITIONAL_OR_KEYWORD, default="str"),
        Parameter('c', Parameter.POSITIONAL_OR_KEYWORD, default=None),
        Parameter('d', Parameter.POSITIONAL_OR_KEYWORD, default=42),
        Parameter('e', Parameter.POSITIONAL_OR_KEYWORD, default=[1, 2]),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_14_stringify_signature_keyword_only_tuple():
    """O01: stringify_signature preserves tuple parentheses in keyword-only params"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD),
        Parameter('y', Parameter.KEYWORD_ONLY, default=(1, 1, 1)),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_15_stringify_signature_var_positional():
    """PRESERVE: stringify_signature preserves behavior with *args"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD),
        Parameter('args', Parameter.VAR_POSITIONAL),
        Parameter('color', Parameter.POSITIONAL_OR_KEYWORD, default=(1, 1, 1)),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_16_stringify_signature_var_keyword():
    """PRESERVE: stringify_signature preserves behavior with **kwargs"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD),
        Parameter('kwargs', Parameter.VAR_KEYWORD),
        Parameter('color', Parameter.POSITIONAL_OR_KEYWORD, default=(1, 1, 1)),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_17_stringify_signature_positional_only():
    """PRESERVE: stringify_signature preserves behavior with positional-only params"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_ONLY),
        Parameter('color', Parameter.POSITIONAL_OR_KEYWORD, default=(1, 1, 1)),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_18_object_description_nested_tuple():
    """PRESERVE: object_description preserves nested tuple representation"""
    from sphinx.util.inspect import object_description
    
    result = object_description(((1, 2), (3, 4)))
    return result


def probe_19_stringify_signature_complex_tuple():
    """O01: stringify_signature preserves parentheses around complex tuple defaults"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=(1, "hello", [2, 3], {'a': 4})),
    ])
    
    result = stringify_signature(sig)
    return result


def probe_20_stringify_signature_single_element_tuple():
    """O01: stringify_signature preserves parentheses around single-element tuple default"""
    from sphinx.util.inspect import stringify_signature
    from inspect import Signature, Parameter
    
    sig = Signature([
        Parameter('x', Parameter.POSITIONAL_OR_KEYWORD, default=(42,)),
    ])
    
    result = stringify_signature(sig)
    return result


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
