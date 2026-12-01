import ast
from sphinx.util.inspect import signature_from_str, object_description, stringify_signature
from sphinx.domains.python import _parse_arglist, _pseudo_parse_arglist
from sphinx.addnodes import desc_signature


def probe_01_tuple_default_in_signature():
    """O01: Test that stringify_signature preserves parentheses for tuple defaults.
    O01 [A vs B vs C vs D]: Different patches handle tuple un-parsing differently.
    """
    # Create a signature string with tuple default argument
    sig_str = "def add_lines(self, lines, color=(1, 1, 1), width=5, label=None, name=None): pass"
    # Extract just the parameter part for testing stringify_signature
    # We'll use signature_from_str to get a proper signature object
    try:
        sig = signature_from_str("(lines, color=(1, 1, 1), width=5, label=None, name=None)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_02_singleton_tuple_default():
    """O01: Test singleton tuple default (x,) which requires comma.
    O01 [A vs C vs D]: Patch A handles singleton tuples differently than C and D.
    """
    try:
        sig = signature_from_str("(x=(1,), y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_03_empty_tuple_default():
    """O01: Test empty tuple default () which should remain as ().
    O01 [A vs C vs D]: Different patches handle empty tuples differently.
    """
    try:
        sig = signature_from_str("(x=(), y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_04_nested_tuple_default():
    """O01: Test nested tuple default ((1, 2), (3, 4)).
    O01 [A vs C vs D]: Patch A's Subscript handling may affect nested cases.
    """
    try:
        sig = signature_from_str("(x=((1, 2), (3, 4)), y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_05_list_default():
    """O02: Test list default [1, 2, 3] to ensure other types are preserved.
    O02 [A vs B vs C vs D]: All patches should preserve non-tuple literals correctly.
    """
    try:
        sig = signature_from_str("(x=[1, 2, 3], y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_06_dict_default():
    """O02: Test dict default {'a': 1, 'b': 2} to ensure other types are preserved.
    O02 [A vs B vs C vs D]: All patches should preserve non-tuple literals correctly.
    """
    try:
        sig = signature_from_str("(x={'a': 1, 'b': 2}, y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_07_string_default():
    """O02: Test string default 'hello' to ensure other types are preserved.
    O02 [A vs B vs C vs D]: All patches should preserve non-tuple literals correctly.
    """
    try:
        sig = signature_from_str("(x='hello', y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_08_none_default():
    """O02: Test None default to ensure other types are preserved.
    O02 [A vs B vs C vs D]: All patches should preserve non-tuple literals correctly.
    """
    try:
        sig = signature_from_str("(x=None, y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_09_number_default():
    """O02: Test number default 42 to ensure other types are preserved.
    O02 [A vs B vs C vs D]: All patches should preserve non-tuple literals correctly.
    """
    try:
        sig = signature_from_str("(x=42, y=2)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_10_object_description_tuple():
    """O03: Test object_description on tuple to ensure behavior is preserved.
    PRESERVE: This tests existing object_description behavior, not the change.
    """
    return object_description((1, 2, 3))


def probe_11_object_description_singleton_tuple():
    """O03: Test object_description on singleton tuple to ensure behavior is preserved.
    PRESERVE: This tests existing object_description behavior, not the change.
    """
    return object_description((1,))


def probe_12_object_description_empty_tuple():
    """O03: Test object_description on empty tuple to ensure behavior is preserved.
    PRESERVE: This tests existing object_description behavior, not the change.
    """
    return object_description(())


def probe_13_parse_arglist_tuple_default():
    """O04: Test _parse_arglist with tuple default to see HTML rendering effect.
    O04 [A vs B vs C vs D]: Different patches affect how _parse_arglist processes tuples.
    """
    try:
        arglist = "lines, color=(1, 1, 1), width=5, label=None, name=None"
        result = _parse_arglist(arglist)
        # Return a string representation of the parsed result
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_14_pseudo_parse_arglist_tuple_default():
    """O04: Test fallback _pseudo_parse_arglist with tuple default.
    O04 [A vs B vs C vs D]: Different patches affect how fallback parsing works.
    """
    try:
        arglist = "lines, color=(1, 1, 1), width=5, label=None, name=None"
        signode = desc_signature()
        _pseudo_parse_arglist(signode, arglist)
        # Return the text content of the signode
        return signode.astext()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_signature_from_str_tuple():
    """O01: Direct test of signature_from_str with tuple default.
    O01 [B vs D]: Patch B and D modify signature_from_ast, affecting this path.
    """
    try:
        sig = signature_from_str("(color=(1, 1, 1))")
        # Get the first parameter's default value representation
        param = list(sig.parameters.values())[0]
        return str(param.default)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_16_signature_from_str_singleton_tuple():
    """O01: Direct test of signature_from_str with singleton tuple.
    O01 [B vs D]: Patch B and D modify signature_from_ast, affecting this path.
    """
    try:
        sig = signature_from_str("(x=(1,))")
        param = list(sig.parameters.values())[0]
        return str(param.default)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_17_stringify_signature_none_default():
    """PRESERVE: Test stringify_signature with None default to ensure no regression.
    PRESERVE: This tests existing behavior that must be maintained.
    """
    try:
        sig = signature_from_str("(x=None)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_18_stringify_signature_number_default():
    """PRESERVE: Test stringify_signature with number default to ensure no regression.
    PRESERVE: This tests existing behavior that must be maintained.
    """
    try:
        sig = signature_from_str("(x=42)")
        return stringify_signature(sig)
    except Exception:
        return None


def probe_19_object_description_dict():
    """O03: Test object_description on dict to ensure behavior is preserved.
    PRESERVE: This tests existing object_description behavior, not the change.
    """
    return object_description({'key': 'value'})


def probe_20_object_description_list():
    """O03: Test object_description on list to ensure behavior is preserved.
    PRESERVE: This tests existing object_description behavior, not the change.
    """
    return object_description([1, 2, 3])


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
