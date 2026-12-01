import sys
import traceback
from io import StringIO

def probe_01_load_name_derivation_not_in_load():
    """O01: Play.load should not mutate or derive the name field from hosts; name derivation should be deferred to get_name."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Create minimal play data with hosts but no name
    data = {'hosts': ['web', 'db']}
    
    # Load the play
    try:
        play = Play.load(data)
        # Check that name was not set during load (should be None initially)
        # Since Play.load calls load_data which sets attributes, we need to check the internal state
        # But the requirement is about not deriving name in load - so we verify get_name behavior instead
        # We'll check that get_name returns the joined hosts when name is not set
        return {'name_derived_in_get_name': True, 'play_has_name_attr': hasattr(play, 'name') and play.name is not None}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}

def probe_02_get_name_sequence_join():
    """O01: get_name should compute name dynamically by joining elements in hosts with comma when name is not set and hosts is a sequence."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Create play with sequence hosts but no name
    data = {'hosts': ['web', 'db', 'cache']}
    play = Play()
    play._ds = data
    play.hosts = data['hosts']
    
    # Simulate that name was not set during load
    if hasattr(play, 'name'):
        delattr(play, 'name')
    
    # Call get_name and observe result
    try:
        name = play.get_name()
        return {'name': name, 'type': type(name).__name__}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}

def probe_03_get_name_non_sequence_returns_as_is():
    """O01: get_name should return hosts as is when hosts is not a sequence."""
    from ansible.playbook.play import Play
    
    # Test with string hosts
    data = {'hosts': 'all'}
    play = Play()
    play._ds = data
    play.hosts = data['hosts']
    
    if hasattr(play, 'name'):
        delattr(play, 'name')
    
    try:
        name = play.get_name()
        return {'name': name, 'hosts_type': type(data['hosts']).__name__}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}

def probe_04_get_name_none_returns_empty_string():
    """O01: get_name should return empty string when hosts is None."""
    from ansible.playbook.play import Play
    
    data = {'hosts': None}
    play = Play()
    play._ds = data
    play.hosts = data['hosts']
    
    if hasattr(play, 'name'):
        delattr(play, 'name')
    
    try:
        name = play.get_name()
        return {'name': name, 'hosts_is_none': play.hosts is None}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}

def probe_05_validate_hosts_called_when_hosts_present():
    """O01: _validate_hosts should be called when hosts key exists in _ds."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # We need to test that validation occurs when hosts is present
    # Since _validate_hosts is new, we'll check behavior by attempting invalid hosts
    data = {'hosts': []}  # empty list should trigger validation error
    
    try:
        play = Play.load(data)
        return {'validation_occurred': False, 'play_loaded': True}
    except AnsibleParserError as e:
        if "Hosts list cannot be empty" in str(e):
            return {'validation_occurred': True, 'error_message': str(e)}
        else:
            return {'validation_occurred': False, 'unexpected_error': str(e)}
    except Exception as e:
        return {'validation_occurred': False, 'other_error': str(type(e).__name__)}

def probe_06_validate_hosts_empty_list():
    """O01: _validate_hosts should raise AnsibleParserError when hosts is present but empty."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': []}
    
    try:
        Play.load(data)
        return {'error_raised': False}
    except AnsibleParserError as e:
        if "Hosts list cannot be empty" in str(e):
            return {'error_raised': True, 'message_contains': 'Hosts list cannot be empty'}
        else:
            return {'error_raised': True, 'wrong_message': str(e)}
    except Exception as e:
        return {'error_raised': False, 'unexpected_exception': str(type(e).__name__)}

def probe_07_validate_hosts_none_value():
    """O01: _validate_hosts should raise AnsibleParserError when hosts is None."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': None}
    
    try:
        Play.load(data)
        return {'error_raised': False}
    except AnsibleParserError as e:
        if "Hosts list cannot be empty" in str(e):
            return {'error_raised': True, 'message_contains': 'Hosts list cannot be empty'}
        else:
            return {'error_raised': True, 'wrong_message': str(e)}
    except Exception as e:
        return {'error_raised': False, 'unexpected_exception': str(type(e).__name__)}

def probe_08_validate_hosts_sequence_with_none_element():
    """O01: _validate_hosts should raise AnsibleParserError when sequence contains None."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    data = {'hosts': ['web', None, 'db']}
    
    try:
        Play.load(data)
        return {'error_raised': False}
    except AnsibleParserError as e:
        if "Hosts list cannot contain values of 'None'" in str(e):
            return {'error_raised': True, 'message_contains': "cannot contain values of 'None'"}
        else:
            return {'error_raised': True, 'wrong_message': str(e)}
    except Exception as e:
        return {'error_raised': False, 'unexpected_exception': str(type(e).__name__)}

def probe_09_validate_hosts_sequence_with_invalid_type():
    """O01: _validate_hosts should raise AnsibleParserError when sequence contains non-string-like type."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Use a dict as invalid host value
    data = {'hosts': ['web', {'invalid': 'host'}, 'db']}
    
    try:
        Play.load(data)
        return {'error_raised': False}
    except AnsibleParserError as e:
        if "Hosts list contains an invalid host value" in str(e):
            return {'error_raised': True, 'message_contains': 'invalid host value'}
        else:
            return {'error_raised': True, 'wrong_message': str(e)}
    except Exception as e:
        return {'error_raised': False, 'unexpected_exception': str(type(e).__name__)}

def probe_10_validate_hosts_non_sequence_non_string():
    """O01: _validate_hosts should raise AnsibleParserError when hosts is neither string nor sequence."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Use integer as invalid hosts value
    data = {'hosts': 42}
    
    try:
        Play.load(data)
        return {'error_raised': False}
    except AnsibleParserError as e:
        if "Hosts list must be a sequence or string" in str(e):
            return {'error_raised': True, 'message_contains': 'sequence or string'}
        else:
            return {'error_raised': True, 'wrong_message': str(e)}
    except Exception as e:
        return {'error_raised': False, 'unexpected_exception': str(type(e).__name__)}

def probe_11_validate_hosts_not_called_when_absent():
    """O01: Validation should not occur when hosts key is not present in _ds."""
    from ansible.playbook.play import Play
    
    # Data without hosts key
    data = {'name': 'test play', 'tasks': []}
    
    try:
        play = Play.load(data)
        # If we get here without exception, validation was not triggered
        return {'validation_not_called': True, 'play_loaded': True, 'name': play.name}
    except Exception as e:
        return {'validation_not_called': False, 'error': str(type(e).__name__)}

def probe_12_is_sequence_util_used():
    """O01: ansible.utils.collection_loader.is_sequence should be used to decide whether hosts is a sequence."""
    # Since we can't directly observe internal implementation, we test behavior that depends on is_sequence
    # The requirement is about using is_sequence, so we test with various sequence types
    # We'll try to detect if the validation logic treats different sequence types consistently
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Test with tuple (should be treated as sequence)
    data_tuple = {'hosts': ('web', 'db')}
    
    try:
        play_tuple = Play.load(data_tuple)
        tuple_works = True
    except Exception:
        tuple_works = False
    
    # Test with list (should be treated as sequence)
    data_list = {'hosts': ['web', 'db']}
    
    try:
        play_list = Play.load(data_list)
        list_works = True
    except Exception:
        list_works = False
    
    return {'tuple_handled_as_sequence': tuple_works, 'list_handled_as_sequence': list_works}

def probe_13_preserve_original_load_behavior_for_valid_input():
    """PRESERVE: Original Play.load behavior for valid input should remain unchanged."""
    from ansible.playbook.play import Play
    
    # Valid play data that should work in both old and new versions
    data = {'name': 'test', 'hosts': 'all', 'tasks': []}
    
    try:
        play = Play.load(data)
        return {'success': True, 'name': play.name, 'hosts': play.hosts}
    except Exception as e:
        return {'success': False, 'error': str(type(e).__name__)}

def probe_14_preserve_get_name_returns_name_attr_when_set():
    """PRESERVE: get_name should return self.name when name is already set."""
    from ansible.playbook.play import Play
    
    data = {'name': 'custom name', 'hosts': ['web', 'db']}
    play = Play()
    play._ds = data
    play.name = data['name']
    play.hosts = data['hosts']
    
    try:
        name = play.get_name()
        return {'name_returned': name, 'expected': data['name']}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}

def probe_15_preserve_play_load_accepts_string_hosts():
    """PRESERVE: Play.load should still accept string hosts value."""
    from ansible.playbook.play import Play
    
    data = {'hosts': 'localhost'}
    
    try:
        play = Play.load(data)
        return {'success': True, 'hosts_type': type(play.hosts).__name__, 'hosts_value': play.hosts}
    except Exception as e:
        return {'success': False, 'error': str(type(e).__name__)}

def probe_16_original_exception_avoided():
    """PRESERVE: The original TypeError ('sequence item 1: expected str instance, AnsibleMapping found') should not occur."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # This reproduces the original crash scenario from the bug report
    # where hosts contains non-string values like AnsibleMapping
    # We'll use a simple dict to simulate the AnsibleMapping issue
    data = {'hosts': ['web', {'invalid': 'mapping'}]}
    
    try:
        play = Play.load(data)
        return {'original_exception_avoided': True, 'play_loaded': True}
    except TypeError as e:
        if "sequence item" in str(e) and "expected str instance" in str(e):
            return {'original_exception_occurred': True, 'message': str(e)}
        else:
            return {'original_exception_occurred': False, 'different_type_error': str(e)}
    except AnsibleParserError as e:
        # This is the expected new behavior
        return {'original_exception_avoided': True, 'new_validation_error': True, 'message': str(e)}
    except Exception as e:
        return {'original_exception_avoided': True, 'other_exception': str(type(e).__name__)}

def probe_17_validate_hosts_empty_string():
    """O01: _validate_hosts should handle empty string hosts appropriately."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Empty string should be allowed as it's a valid string hosts value
    data = {'hosts': ''}
    
    try:
        play = Play.load(data)
        return {'empty_string_allowed': True, 'hosts_value': play.hosts}
    except AnsibleParserError as e:
        if "Hosts list must be a sequence or string" in str(e):
            return {'empty_string_rejected': True, 'message': str(e)}
        else:
            return {'empty_string_rejected': False, 'validation_error': str(e)}
    except Exception as e:
        return {'empty_string_error': str(type(e).__name__), 'message': str(e)}

def probe_18_validate_hosts_unicode_string():
    """O01: _validate_hosts should accept unicode string hosts."""
    from ansible.playbook.play import Play
    
    # Unicode string should be accepted
    data = {'hosts': u'localhost'}
    
    try:
        play = Play.load(data)
        return {'unicode_string_accepted': True, 'hosts_type': type(play.hosts).__name__}
    except Exception as e:
        return {'unicode_string_error': str(type(e).__name__), 'message': str(e)}

def probe_19_validate_hosts_bytes_string():
    """O01: _validate_hosts should accept bytes string hosts."""
    from ansible.playbook.play import Play
    
    # Bytes string should be accepted
    data = {'hosts': b'localhost'}
    
    try:
        play = Play.load(data)
        return {'bytes_string_accepted': True, 'hosts_type': type(play.hosts).__name__}
    except Exception as e:
        return {'bytes_string_error': str(type(e).__name__), 'message': str(e)}

def probe_20_validate_hosts_mixed_sequence_types():
    """O01: _validate_hosts should handle mixed sequence types consistently."""
    from ansible.playbook.play import Play
    from ansible.errors import AnsibleParserError
    
    # Test with different sequence types that should all be validated
    test_cases = [
        {'hosts': ['web', 'db'], 'type': 'list'},
        {'hosts': ('web', 'db'), 'type': 'tuple'},
        {'hosts': {'web', 'db'}, 'type': 'set'},  # Note: set is not ordered but should be detected as sequence
    ]
    
    results = {}
    for i, case in enumerate(test_cases):
        try:
            Play.load(case)
            results[f'case_{i}'] = 'success'
        except AnsibleParserError as e:
            results[f'case_{i}'] = f'validation_error: {str(e)}'
        except Exception as e:
            results[f'case_{i}'] = f'other_error: {str(type(e).__name__)}'
    
    return results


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
