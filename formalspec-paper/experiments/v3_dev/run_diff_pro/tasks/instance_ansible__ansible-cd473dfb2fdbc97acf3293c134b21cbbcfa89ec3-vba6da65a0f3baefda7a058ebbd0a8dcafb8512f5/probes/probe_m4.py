import sys
import tempfile
import os
from io import StringIO

def probe_01_hosts_none():
    """O01: Play.load should not mutate name from hosts; get_name should compute dynamically when name not set and hosts is sequence.
    Also tests that _validate_hosts raises AnsibleParserError for None hosts.
    """
    # Import inside function to avoid early failures
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Test case: hosts: null (None) in data
    data = {'hosts': None}
    try:
        play = Play.load(data)
        # If no exception, check get_name behavior
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_02_hosts_empty_list():
    """O01: _validate_hosts should raise AnsibleParserError when hosts is empty list.
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': []}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_03_hosts_string():
    """O01: get_name should return hosts as-is when hosts is not a sequence (i.e., string).
    """
    from ansible.playbook.play import Play
    
    data = {'hosts': 'localhost'}
    play = Play.load(data)
    name = play.get_name()
    return {'name': name}

def probe_04_hosts_sequence_strings():
    """O01: get_name should join sequence elements with comma when hosts is sequence.
    """
    from ansible.playbook.play import Play
    
    data = {'hosts': ['web', 'db']}
    play = Play.load(data)
    name = play.get_name()
    return {'name': name}

def probe_05_hosts_sequence_with_none():
    """O01: _validate_hosts should raise AnsibleParserError when sequence contains None.
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': ['web', None]}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_06_hosts_sequence_with_dict():
    """O01: _validate_hosts should raise AnsibleParserError when sequence contains non-string-like values (dict).
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': ['web', {'foo': 'bar'}]}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_07_hosts_int():
    """O01: _validate_hosts should raise AnsibleParserError when hosts is neither string nor sequence (int).
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': 42}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_08_hosts_not_present():
    """O01: Validation should not occur when hosts key is not present in _ds.
    """
    from ansible.playbook.play import Play
    
    data = {'name': 'test play'}
    play = Play.load(data)
    name = play.get_name()
    return {'name': name, 'hosts_in_ds': 'hosts' in getattr(play, '_ds', {})}

def probe_09_name_explicitly_set():
    """O01: get_name should return explicit name when set, regardless of hosts.
    """
    from ansible.playbook.play import Play
    
    data = {'name': 'my play', 'hosts': ['web', 'db']}
    play = Play.load(data)
    name = play.get_name()
    return {'name': name}

def probe_10_hosts_bytes_sequence():
    """O01: get_name should handle bytes sequences properly (join with comma).
    Also tests validation of bytes elements.
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    from ansible.module_utils.six import binary_type
    
    # Create bytes sequence
    data = {'hosts': [b'web', b'db']}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'type': type(name).__name__}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e), 'type': None}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}", 'type': None}

def probe_11_hosts_mixed_types():
    """O01: _validate_hosts should raise AnsibleParserError when sequence contains mixed types including non-string-like.
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': ['web', 42]}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_12_hosts_empty_string():
    """O01: _validate_hosts should raise AnsibleParserError when hosts is empty string.
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': ''}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_13_preserve_load_signature():
    """PRESERVE: Play.load signature remains unchanged (static method with same parameters).
    """
    from ansible.playbook.play import Play
    
    # Check that the method exists and has expected signature
    import inspect
    sig = inspect.signature(Play.load)
    params = list(sig.parameters.keys())
    return {'params': params, 'is_static': True}

def probe_14_preserve_get_name_signature():
    """PRESERVE: Play.get_name signature remains unchanged (instance method, no parameters).
    """
    from ansible.playbook.play import Play
    
    import inspect
    sig = inspect.signature(Play.get_name)
    params = list(sig.parameters.keys())
    return {'params': params, 'first_param': params[0] if params else None}

def probe_15_preserve_ansibleparsererror_import():
    """PRESERVE: AnsibleParserError is imported and available in the module.
    """
    from ansible.errors import AnsibleParserError
    return {'class_name': AnsibleParserError.__name__}

def probe_16_hosts_none_with_name():
    """O01: When name is explicitly set, hosts=None should not affect get_name.
    """
    from ansible.playbook.play import Play
    
    data = {'name': 'explicit', 'hosts': None}
    play = Play.load(data)
    name = play.get_name()
    return {'name': name}

def probe_17_hosts_sequence_with_none_and_name():
    """O01: When name is explicitly set, invalid hosts should not prevent loading (validation may or may not occur).
    """
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'name': 'explicit', 'hosts': ['web', None]}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except AnsibleParserError as e:
        return {'name': None, 'exception': str(e)}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_18_hosts_unicode_string():
    """O01: get_name should handle unicode strings correctly.
    """
    from ansible.playbook.play import Play
    
    data = {'hosts': 'café'}
    play = Play.load(data)
    name = play.get_name()
    return {'name': name, 'type': type(name).__name__}

def probe_19_hosts_list_with_empty_string():
    """O01: _validate_hosts should not raise error for empty string in list (empty string is valid host value).
    """
    from ansible.playbook.play import Play
    
    data = {'hosts': ['web', '']}
    try:
        play = Play.load(data)
        name = play.get_name()
        return {'name': name, 'exception': None}
    except Exception as e:
        return {'name': None, 'exception': f"{type(e).__name__}: {str(e)}"}

def probe_20_hosts_none_in_ds_but_not_value():
    """O01: Validation should only occur when 'hosts' is in _ds, not when it's derived from attributes.
    This tests the distinction between _ds and attribute access.
    """
    from ansible.playbook.play import Play
    
    # Create play without hosts in data, then set hosts attribute
    data = {}
    play = Play.load(data)
    # This should not trigger validation since 'hosts' not in _ds
    # We can't directly set play.hosts in old code, but we can check state
    return {'hosts_in_ds': 'hosts' in getattr(play, '_ds', {}), 'has_hosts_attr': hasattr(play, 'hosts')}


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
