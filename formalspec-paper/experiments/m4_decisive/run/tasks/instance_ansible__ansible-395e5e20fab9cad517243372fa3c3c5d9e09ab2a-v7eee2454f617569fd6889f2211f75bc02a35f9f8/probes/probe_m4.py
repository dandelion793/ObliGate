import warnings
from io import StringIO
import sys

def probe_01_iterating_states_exist():
    """O01: IteratingStates enumeration is defined and has expected members"""
    from lib.ansible.executor.play_iterator import IteratingStates
    members = list(IteratingStates.__members__.keys())
    return sorted(members)

def probe_02_failed_states_exist():
    """O01: FailedStates enumeration is defined and has expected members"""
    from lib.ansible.executor.play_iterator import FailedStates
    members = list(FailedStates.__members__.keys())
    return sorted(members)

def probe_03_class_attribute_access_deprecated():
    """O03: Accessing PlayIterator.ITERATING_TASKS emits deprecation warning"""
    warnings_list = []
    def warning_handler(message, category, filename, lineno, file=None, line=None):
        warnings_list.append(str(message))
    
    old_warn = warnings.warn
    warnings.warn = warning_handler
    
    try:
        from lib.ansible.executor.play_iterator import PlayIterator
        _ = PlayIterator.ITERATING_TASKS
        return warnings_list
    finally:
        warnings.warn = old_warn

def probe_04_instance_attribute_access_deprecated():
    """O04: Accessing PlayIterator instance attribute ITERATING_TASKS emits deprecation warning"""
    warnings_list = []
    def warning_handler(message, category, filename, lineno, file=None, line=None):
        warnings_list.append(str(message))
    
    old_warn = warnings.warn
    warnings.warn = warning_handler
    
    try:
        from lib.ansible.executor.play_iterator import PlayIterator, HostState
        # Create minimal PlayIterator instance
        class MockInventory:
            pass
        class MockPlay:
            pass
        class MockPlayContext:
            pass
        class MockVariableManager:
            pass
        
        pi = PlayIterator(MockInventory(), MockPlay(), MockPlayContext(), MockVariableManager(), {})
        # Access deprecated attribute on instance
        _ = pi.ITERATING_TASKS
        return warnings_list
    finally:
        warnings.warn = old_warn

def probe_05_hoststate_str_contains_enum_names():
    """O05: HostState.__str__() shows human-friendly state names instead of numbers"""
    from lib.ansible.executor.play_iterator import HostState, IteratingStates, FailedStates
    # Create a HostState with known enum values
    hs = HostState([])
    hs.run_state = IteratingStates.TASKS
    hs.fail_state = FailedStates.TASKS | FailedStates.SETUP
    
    # Capture string output
    s = str(hs)
    return {
        'run_state_contains': 'TASKS' in s,
        'fail_state_contains': 'SETUP|TASKS' in s or 'TASKS|SETUP' in s,
        'full_string': s
    }

def probe_06_iterating_states_values_match_legacy():
    """O06: IteratingStates values match legacy integer constants"""
    from lib.ansible.executor.play_iterator import IteratingStates, PlayIterator
    legacy = {
        'SETUP': PlayIterator.ITERATING_SETUP,
        'TASKS': PlayIterator.ITERATING_TASKS,
        'RESCUE': PlayIterator.ITERATING_RESCUE,
        'ALWAYS': PlayIterator.ITERATING_ALWAYS,
        'COMPLETE': PlayIterator.ITERATING_COMPLETE
    }
    enum_vals = {
        'SETUP': IteratingStates.SETUP.value,
        'TASKS': IteratingStates.TASKS.value,
        'RESCUE': IteratingStates.RESCUE.value,
        'ALWAYS': IteratingStates.ALWAYS.value,
        'COMPLETE': IteratingStates.COMPLETE.value
    }
    return {
        'legacy': legacy,
        'enum': enum_vals,
        'match': legacy == enum_vals
    }

def probe_07_failed_states_bitwise_semantics():
    """O06: FailedStates supports bitwise operations correctly"""
    from lib.ansible.executor.play_iterator import FailedStates
    # Test bitwise OR
    combined = FailedStates.SETUP | FailedStates.TASKS
    # Test membership
    has_setup = FailedStates.SETUP in combined
    has_tasks = FailedStates.TASKS in combined
    # Test value
    return {
        'combined_value': combined.value,
        'has_setup': has_setup,
        'has_tasks': has_tasks,
        'none_value': FailedStates.NONE.value
    }

def probe_08_playiterator_class_redirects_to_enums():
    """O03: PlayIterator class attributes redirect to enum members"""
    from lib.ansible.executor.play_iterator import PlayIterator, IteratingStates, FailedStates
    # Check that accessing legacy names returns correct enum members
    return {
        'ITERATING_TASKS': PlayIterator.ITERATING_TASKS == IteratingStates.TASKS,
        'FAILED_TASKS': PlayIterator.FAILED_TASKS == FailedStates.TASKS,
        'ITERATING_SETUP': PlayIterator.ITERATING_SETUP == IteratingStates.SETUP,
        'FAILED_NONE': PlayIterator.FAILED_NONE == FailedStates.NONE
    }

def probe_09_hoststate_run_state_comparison():
    """O06: HostState run_state can be compared with IteratingStates members"""
    from lib.ansible.executor.play_iterator import HostState, IteratingStates
    hs = HostState([])
    hs.run_state = IteratingStates.TASKS.value
    # Test comparison with enum member
    return {
        'equals_enum_member': hs.run_state == IteratingStates.TASKS,
        'equals_enum_value': hs.run_state == IteratingStates.TASKS.value,
        'run_state_value': hs.run_state
    }

def probe_10_hoststate_fail_state_bitwise_check():
    """O06: HostState fail_state supports bitwise checks with FailedStates"""
    from lib.ansible.executor.play_iterator import HostState, FailedStates
    hs = HostState([])
    hs.fail_state = FailedStates.SETUP | FailedStates.TASKS
    # Test bitwise AND check
    has_setup = (hs.fail_state & FailedStates.SETUP) != 0
    has_tasks = (hs.fail_state & FailedStates.TASKS) != 0
    return {
        'has_setup': has_setup,
        'has_tasks': has_tasks,
        'fail_state_value': hs.fail_state
    }

def probe_11_meta_playiterator_used():
    """O03: MetaPlayIterator metaclass is used for PlayIterator"""
    from lib.ansible.executor.play_iterator import PlayIterator
    return {
        'metaclass_name': PlayIterator.__class__.__name__,
        'is_meta_playiterator': 'MetaPlayIterator' in str(PlayIterator.__class__)
    }

def probe_12_iterating_states_is_intenum():
    """O01: IteratingStates inherits from IntEnum"""
    from lib.ansible.executor.play_iterator import IteratingStates
    return {
        'is_intenum': issubclass(IteratingStates, int),
        'is_enum': hasattr(IteratingStates, '__members__')
    }

def probe_13_failed_states_is_intflag():
    """O01: FailedStates inherits from IntFlag"""
    from lib.ansible.executor.play_iterator import FailedStates
    return {
        'is_intflag': hasattr(FailedStates, '__or__') and hasattr(FailedStates, '__and__'),
        'has_flags': len(FailedStates.__members__) > 0
    }

def probe_14_preserve_hoststate_init():
    """PRESERVE: HostState.__init__() still works with empty blocks list"""
    from lib.ansible.executor.play_iterator import HostState
    hs = HostState([])
    return {
        'cur_block': hs.cur_block,
        'run_state': hs.run_state,
        'fail_state': hs.fail_state,
        'pending_setup': hs.pending_setup
    }

def probe_15_preserve_playiterator_init():
    """PRESERVE: PlayIterator.__init__() still works with minimal args"""
    from lib.ansible.executor.play_iterator import PlayIterator
    class MockInventory: pass
    class MockPlay: pass
    class MockPlayContext: pass
    class MockVariableManager: pass
    
    pi = PlayIterator(MockInventory(), MockPlay(), MockPlayContext(), MockVariableManager(), {})
    return {
        'blocks_length': len(pi._blocks),
        'host_states_empty': len(pi._host_states) == 0
    }

def probe_16_preserve_hoststate_copy():
    """PRESERVE: HostState.copy() preserves all state attributes"""
    from lib.ansible.executor.play_iterator import HostState, IteratingStates, FailedStates
    hs1 = HostState([])
    hs1.run_state = IteratingStates.TASKS
    hs1.fail_state = FailedStates.TASKS
    hs1.cur_regular_task = 42
    hs1.pending_setup = True
    
    hs2 = hs1.copy()
    return {
        'run_state_equal': hs1.run_state == hs2.run_state,
        'fail_state_equal': hs1.fail_state == hs2.fail_state,
        'cur_regular_task_equal': hs1.cur_regular_task == hs2.cur_regular_task,
        'pending_setup_equal': hs1.pending_setup == hs2.pending_setup
    }

def probe_17_preserve_get_next_task_for_host():
    """PRESERVE: get_next_task_for_host() returns tuple of (state, task)"""
    from lib.ansible.executor.play_iterator import PlayIterator, HostState
    class MockInventory: pass
    class MockPlay: pass
    class MockPlayContext: pass
    class MockVariableManager: pass
    
    pi = PlayIterator(MockInventory(), MockPlay(), MockPlayContext(), MockVariableManager(), {})
    # Create host state manually
    hs = HostState([])
    hs.run_state = 0  # ITERATING_SETUP
    # Simulate get_host_state returning this state
    pi._host_states['test_host'] = hs
    
    # Mock host object
    class MockHost:
        name = 'test_host'
    
    result = pi.get_next_task_for_host(MockHost())
    return {
        'result_type': type(result).__name__,
        'result_length': len(result) if isinstance(result, (tuple, list)) else None,
        'first_element_type': type(result[0]).__name__ if isinstance(result, (tuple, list)) and len(result) > 0 else None
    }

def probe_18_preserve_hoststate_eq():
    """PRESERVE: HostState.__eq__() works correctly"""
    from lib.ansible.executor.play_iterator import HostState
    hs1 = HostState([])
    hs2 = HostState([])
    hs1.run_state = 1
    hs2.run_state = 1
    return hs1 == hs2

def probe_19_preserve_hoststate_repr():
    """PRESERVE: HostState.__repr__() produces expected format"""
    from lib.ansible.executor.play_iterator import HostState
    hs = HostState([])
    repr_str = repr(hs)
    return {
        'starts_with': repr_str.startswith('HostState('),
        'ends_with': repr_str.endswith(')'),
        'contains_blocks': 'blocks' in repr_str
    }

def probe_20_preserve_playiterator_attributes():
    """PRESERVE: PlayIterator still has legacy attributes accessible as integers"""
    from lib.ansible.executor.play_iterator import PlayIterator
    return {
        'iterating_setup': PlayIterator.ITERATING_SETUP,
        'iterating_tasks': PlayIterator.ITERATING_TASKS,
        'failed_none': PlayIterator.FAILED_NONE,
        'failed_tasks': PlayIterator.FAILED_TASKS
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
