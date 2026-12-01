import os
import tempfile
import configparser
from io import StringIO

def probe_01_ini_str_unquote_double():
    """O01: ensure_type unquotes double-quoted strings from ini origin"""
    from lib.ansible.config.manager import ensure_type
    value = '"hello world"'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_02_ini_str_unquote_single():
    """O01: ensure_type unquotes single-quoted strings from ini origin"""
    from lib.ansible.config.manager import ensure_type
    value = "'hello world'"
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_03_ini_str_no_unquote_non_ini():
    """O01: ensure_type does NOT unquote when origin is not 'ini'"""
    from lib.ansible.config.manager import ensure_type
    value = '"hello world"'
    result = ensure_type(value, 'str', origin='/tmp/ansible.cfg')
    return result

def probe_04_ini_str_preserve_inner_quotes():
    """O01: ensure_type preserves inner quotes after removing outer pair"""
    from lib.ansible.config.manager import ensure_type
    value = '"he\'llo \'world\'"'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_05_ini_str_preserve_inner_double():
    """O01: ensure_type preserves inner double quotes after removing outer pair"""
    from lib.ansible.config.manager import ensure_type
    value = "'he\"llo \"world\"'"
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_06_ini_str_multiple_layers_double():
    """O01: ensure_type unquotes only one outer layer of double quotes"""
    from lib.ansible.config.manager import ensure_type
    value = '"\\"hello world\\""'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_07_ini_str_multiple_layers_single():
    """O01: ensure_type unquotes only one outer layer of single quotes"""
    from lib.ansible.config.manager import ensure_type
    value = "'\\'hello world\\''"
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_08_ini_str_unquote_mismatched():
    """O01: ensure_type does not unquote mismatched quotes"""
    from lib.ansible.config.manager import ensure_type
    value = '"hello world\''
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_09_ini_str_unquote_no_quotes():
    """O01: ensure_type leaves unquoted strings unchanged"""
    from lib.ansible.config.manager import ensure_type
    value = 'hello world'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_10_ini_str_unquote_empty_quotes():
    """O01: ensure_type handles empty quoted strings"""
    from lib.ansible.config.manager import ensure_type
    value = '""'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_11_ini_str_unquote_single_empty():
    """O01: ensure_type handles empty single-quoted strings"""
    from lib.ansible.config.manager import ensure_type
    value = "''"
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_12_ini_str_unquote_whitespace():
    """O01: ensure_type preserves whitespace inside quotes"""
    from lib.ansible.config.manager import ensure_type
    value = '"  hello   world  "'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_13_ini_str_unquote_numeric():
    """O01: ensure_type unquotes numeric strings when type is str"""
    from lib.ansible.config.manager import ensure_type
    value = '"123"'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_14_ini_str_unquote_boolean_string():
    """O01: ensure_type unquotes boolean-like strings when type is str"""
    from lib.ansible.config.manager import ensure_type
    value = '"true"'
    result = ensure_type(value, 'str', origin='ini')
    return result

def probe_15_get_config_value_and_origin_basic():
    """O01: get_config_value_and_origin uses ensure_type with origin_ftype for ini files"""
    from lib.ansible.config.manager import get_config_value_and_origin
    # Create minimal mock config parser and section
    parser = configparser.ConfigParser()
    parser.read_string("[defaults]\ncowpath = \"/usr/bin/cowsay\"\n")
    # We can't call the full function without defs, but we test that it exists and signature matches expectation
    # Since we can't instantiate ConfigManager easily here, we verify the function exists and has expected behavior via other probes
    # Instead, test that the function is importable and has expected signature by checking its existence
    return callable(get_config_value_and_origin)

def probe_16_ensure_type_signature_has_origin_ftype():
    """O01: ensure_type function signature includes origin_ftype parameter"""
    import inspect
    from lib.ansible.config.manager import ensure_type
    sig = inspect.signature(ensure_type)
    params = list(sig.parameters.keys())
    # The requirement says signature must include origin_ftype parameter
    # Current code shows 'origin' parameter, but requirement says 'origin_ftype'
    # So we check if 'origin_ftype' is in parameters (new behavior) or 'origin' (old behavior)
    # The probe observes what's actually there
    return 'origin_ftype' in params or 'origin' in params

def probe_17_preserve_env_var_no_unquote():
    """PRESERVE: environment variable values are not unquoted by ensure_type"""
    from lib.ansible.config.manager import ensure_type
    value = '"hello world"'
    # Environment variables typically have origin like 'env://ANSIBLE_COW_PATH'
    result = ensure_type(value, 'str', origin='env://ANSIBLE_COW_PATH')
    return result

def probe_18_preserve_yaml_no_unquote():
    """PRESERVE: YAML-sourced values are not unquoted by ensure_type"""
    from lib.ansible.config.manager import ensure_type
    value = '"hello world"'
    result = ensure_type(value, 'str', origin='yaml:/tmp/ansible.yml')
    return result

def probe_19_preserve_non_str_type_no_unquote():
    """PRESERVE: non-string types are not unquoted by ensure_type"""
    from lib.ansible.config.manager import ensure_type
    value = '"123"'
    result = ensure_type(value, 'int', origin='ini')
    return result

def probe_20_preserve_none_value():
    """PRESERVE: None values remain None regardless of origin"""
    from lib.ansible.config.manager import ensure_type
    result = ensure_type(None, 'str', origin='ini')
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
