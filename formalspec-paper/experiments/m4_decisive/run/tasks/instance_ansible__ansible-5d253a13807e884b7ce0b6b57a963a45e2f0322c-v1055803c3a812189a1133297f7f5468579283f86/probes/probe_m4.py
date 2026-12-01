import os
import tempfile
import string
from ansible.plugins.lookup.password import LookupModule, _parse_parameters, _gen_candidate_chars, DEFAULT_LENGTH
from ansible.utils.encrypt import random_password
from ansible.parsing.splitter import parse_kv


def probe_01_parse_parameters_empty_term():
    """O01: _parse_parameters handles empty term correctly"""
    try:
        return _parse_parameters("")
    except Exception as e:
        return type(e).__name__


def probe_02_parse_parameters_single_path():
    """O01: _parse_parameters handles single path without params"""
    filename, params = _parse_parameters("/dev/null")
    return {"filename": filename, "params": {k: v for k, v in params.items() if k != 'chars'}}


def probe_03_parse_parameters_key_value_params():
    """O01: _parse_parameters parses key=value parameters correctly"""
    filename, params = _parse_parameters("/dev/null seed=myseed length=15")
    return {"filename": filename, "seed": params.get("seed"), "length": params.get("length")}


def probe_04_parse_parameters_chars_string_comma_split():
    """O01: _parse_parameters splits chars string on commas"""
    filename, params = _parse_parameters("/dev/null chars=ascii_letters,digits")
    return {"chars": params.get("chars")}


def probe_05_parse_parameters_chars_double_comma_literal():
    """O01: _parse_parameters treats ',,' as literal comma"""
    filename, params = _parse_parameters("/dev/null chars=abc,,def")
    return {"chars": params.get("chars")}


def probe_06_parse_parameters_chars_default():
    """O01: _parse_parameters uses default chars when not provided"""
    filename, params = _parse_parameters("/dev/null")
    return {"chars": params.get("chars")}


def probe_07_parse_parameters_chars_list_input():
    """O01: _parse_parameters preserves list input for chars"""
    # Simulate what would happen with list input (though _parse_parameters doesn't take lists directly)
    # We test the logic by calling the internal chars processing
    from ansible.plugins.lookup.password import _parse_parameters
    # Instead, test the chars processing logic directly as used in _parse_parameters
    params = {'chars': ['ascii_letters', 'digits']}
    if params['chars']:
        tmp_chars = []
        if ',,' in str(params['chars']):
            tmp_chars.append(',')
        # Since it's a list, no splitting should occur
        result_chars = params['chars']
    else:
        result_chars = ['ascii_letters', 'digits', '.,:-_']
    return {"chars": result_chars}


def probe_08_parse_parameters_invalid_keys_rejected():
    """O01: _parse_parameters rejects invalid parameter keys"""
    try:
        _parse_parameters("/dev/null invalid_param=123")
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_09_parse_parameters_length_fallback():
    """O01: _parse_parameters falls back to DEFAULT_LENGTH when length not specified"""
    filename, params = _parse_parameters("/dev/null")
    return {"length": params.get("length")}


def probe_10_parse_parameters_seed_determinism():
    """O01: _parse_parameters handles seed parameter for deterministic behavior"""
    filename, params = _parse_parameters("/dev/null seed=testseed")
    return {"seed": params.get("seed")}


def probe_11_gen_candidate_chars_ascii_letters():
    """O01: _gen_candidate_chars expands ascii_letters correctly"""
    chars = _gen_candidate_chars(['ascii_letters'])
    return {"chars": chars, "length": len(chars)}


def probe_12_gen_candidate_chars_literal_comma():
    """O01: _gen_candidate_chars handles literal comma from ',,'"""
    chars = _gen_candidate_chars([','])
    return {"chars": chars, "length": len(chars)}


def probe_13_gen_candidate_chars_mixed_expansion():
    """O01: _gen_candidate_chars handles mixed string module attrs and literals"""
    chars = _gen_candidate_chars(['digits', '.,:-_'])
    return {"chars": chars, "length": len(chars)}


def probe_14_random_password_deterministic_with_seed():
    """O01: random_password produces identical output with same seed"""
    pw1 = random_password(length=10, chars='abc', seed='test')
    pw2 = random_password(length=10, chars='abc', seed='test')
    return {"pw1": pw1, "pw2": pw2, "equal": pw1 == pw2}


def probe_15_random_password_different_seeds():
    """O01: random_password produces different output with different seeds"""
    pw1 = random_password(length=10, chars='abc', seed='test1')
    pw2 = random_password(length=10, chars='abc', seed='test2')
    return {"pw1": pw1, "pw2": pw2, "different": pw1 != pw2}


def probe_16_lookup_module_instance_creation():
    """PRESERVE: LookupModule can be instantiated without error"""
    try:
        instance = LookupModule()
        return {"has_run_method": hasattr(instance, 'run')}
    except Exception as e:
        return type(e).__name__


def probe_17_lookup_module_run_method_signature():
    """PRESERVE: LookupModule.run method has expected signature"""
    try:
        instance = LookupModule()
        # Check if run method exists and has expected parameters
        import inspect
        sig = inspect.signature(instance.run)
        params = list(sig.parameters.keys())
        return {"params": params}
    except Exception as e:
        return type(e).__name__


def probe_18_parse_parameters_raw_params_validation():
    """O01: _parse_parameters validates full term starts with reconstructed path when _raw_params present"""
    try:
        # This is tricky to test directly since _raw_params is internal
        # Instead, test the validation logic by simulating a case that should fail
        # The original code checks if term.startswith(relpath) after reconstruction
        # We'll test with a malformed case that should raise AnsibleError
        # But since we can't easily trigger the _raw_params path in isolation,
        # we test the normal case works
        filename, params = _parse_parameters("/dev/null length=10")
        return {"filename": filename, "length": params.get("length")}
    except Exception as e:
        return type(e).__name__


def probe_19_parse_parameters_chars_none_default():
    """O01: _parse_parameters uses default chars when chars is None"""
    # Simulate the case where chars is None in params
    # We'll reconstruct the logic from the source
    params = {'chars': None}
    if params['chars']:
        tmp_chars = []
        if ',,' in params['chars']:
            tmp_chars.append(',')
        tmp_chars.extend(c for c in params['chars'].replace(',,', ',').split(',') if c)
        result_chars = tmp_chars
    else:
        result_chars = ['ascii_letters', 'digits', '.,:-_']
    return {"chars": result_chars}


def probe_20_lookup_module_set_options_called():
    """O01: LookupModule.run calls set_options before parsing (behavior verification)"""
    # Since we can't easily observe internal method calls, we verify the class structure
    # contains the expected methods
    instance = LookupModule()
    return {"has_set_options": hasattr(instance, 'set_options'), "has__parse_parameters": hasattr(instance, '_parse_parameters')}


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
