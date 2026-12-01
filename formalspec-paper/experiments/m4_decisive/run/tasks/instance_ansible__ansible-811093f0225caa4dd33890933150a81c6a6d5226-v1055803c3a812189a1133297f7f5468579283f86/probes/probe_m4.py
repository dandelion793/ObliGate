# probe_handlers.py

def probe_01_iterating_states_handlers():
    """O01: IteratingStates enum includes HANDLERS value"""
    from lib.ansible.executor.play_iterator import IteratingStates
    return {'HANDLERS': hasattr(IteratingStates, 'HANDLERS'), 'HANDLERS_value': getattr(IteratingStates, 'HANDLERS', None)}

def probe_02_failedstates_handlers():
    """O01: FailedStates enum includes HANDLERS flag"""
    from lib.ansible.executor.play_iterator import FailedStates
    return {'HANDLERS_flag': hasattr(FailedStates, 'HANDLERS'), 'HANDLERS_value': getattr(FailedStates, 'HANDLERS', None)}

def probe_03_hoststate_fields():
    """O01: HostState tracks handlers, cur_handlers_task, pre_flushing_run_state, and update_handlers"""
    from lib.ansible.executor.play_iterator import HostState
    state = HostState([])
    attrs = ['handlers', 'cur_handlers_task', 'pre_flushing_run_state', 'update_handlers']
    return {attr: hasattr(state, attr) for attr in attrs}

def probe_04_hoststate_str_deterministic():
    """O01: HostState.__str__ includes new fields and is deterministic"""
    from lib.ansible.executor.play_iterator import HostState
    state = HostState([])
    state.handlers = []
    state.cur_handlers_task = 0
    state.pre_flushing_run_state = None
    state.update_handlers = True
    s1 = str(state)
    # Create identical state
    state2 = HostState([])
    state2.handlers = []
    state2.cur_handlers_task = 0
    state2.pre_flushing_run_state = None
    state2.update_handlers = True
    s2 = str(state2)
    return {'str_consistent': s1 == s2, 'has_handlers': 'handlers=' in s1, 'has_cur_handlers_task': 'cur_handlers_task=' in s1}

def probe_05_hoststate_eq_deterministic():
    """O01: HostState.__eq__ compares new fields"""
    from lib.ansible.executor.play_iterator import HostState
    state1 = HostState([])
    state1.handlers = [1, 2]
    state1.cur_handlers_task = 5
    state1.pre_flushing_run_state = 'TASKS'
    state1.update_handlers = True
    
    state2 = HostState([])
    state2.handlers = [1, 2]
    state2.cur_handlers_task = 5
    state2.pre_flushing_run_state = 'TASKS'
    state2.update_handlers = True
    
    state3 = HostState([])
    state3.handlers = [1, 2]
    state3.cur_handlers_task = 6  # different
    state3.pre_flushing_run_state = 'TASKS'
    state3.update_handlers = True
    
    return {
        'equal_same': state1 == state2,
        'equal_different': state1 == state3,
        'equal_different_field': state1.handlers == state2.handlers and state1.cur_handlers_task != state3.cur_handlers_task
    }

def probe_06_playiterator_host_states_property():
    """O01: PlayIterator exposes host_states property"""
    from lib.ansible.executor.play_iterator import PlayIterator
    from lib.ansible.playbook.play import Play
    from lib.ansible.inventory.host import Host
    from lib.ansible.inventory.manager import InventoryManager
    from lib.ansible.parsing.dataloader import DataLoader
    from lib.ansible.vars.manager import VariableManager
    
    # Minimal mock objects
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=[])
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    play = Play()
    
    try:
        pi = PlayIterator(inventory, play, None, variable_manager, {})
        return {'has_host_states_prop': hasattr(pi, 'host_states')}
    except Exception:
        return {'has_host_states_prop': False, 'exception': True}

def probe_07_playiterator_get_state_for_host():
    """O01: PlayIterator exposes get_state_for_host method"""
    from lib.ansible.executor.play_iterator import PlayIterator
    from lib.ansible.playbook.play import Play
    from lib.ansible.inventory.host import Host
    from lib.ansible.inventory.manager import InventoryManager
    from lib.ansible.parsing.dataloader import DataLoader
    from lib.ansible.vars.manager import VariableManager
    
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=[])
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    play = Play()
    
    try:
        pi = PlayIterator(inventory, play, None, variable_manager, {})
        return {'has_get_state_for_host': hasattr(pi, 'get_state_for_host')}
    except Exception:
        return {'has_get_state_for_host': False, 'exception': True}

def probe_08_block_get_tasks_returns_flat_list():
    """O01: Block.get_tasks() returns flattened list spanning block/rescue/always"""
    from lib.ansible.playbook.block import Block
    from lib.ansible.playbook.task import Task
    
    # Create a simple block with nested structure
    block = Block()
    task1 = Task()
    task2 = Task()
    inner_block = Block()
    inner_block.block = [task2]
    block.block = [task1, inner_block]
    block.rescue = [Task()]
    block.always = [Task()]
    
    try:
        tasks = block.get_tasks()
        return {
            'has_get_tasks': hasattr(block, 'get_tasks'),
            'is_list': isinstance(tasks, list),
            'length_gt_0': len(tasks) > 0,
            'includes_nested': any(isinstance(t, Task) for t in tasks)
        }
    except Exception as e:
        return {'has_get_tasks': hasattr(block, 'get_tasks'), 'exception': str(e)}

def probe_09_playiterator_handlers_flattened():
    """O01: PlayIterator.handlers holds flattened play level list of handlers"""
    from lib.ansible.executor.play_iterator import PlayIterator
    from lib.ansible.playbook.play import Play
    from lib.ansible.inventory.host import Host
    from lib.ansible.inventory.manager import InventoryManager
    from lib.ansible.parsing.dataloader import DataLoader
    from lib.ansible.vars.manager import VariableManager
    
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=[])
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    play = Play()
    
    try:
        pi = PlayIterator(inventory, play, None, variable_manager, {})
        return {'has_handlers_attr': hasattr(pi, 'handlers')}
    except Exception:
        return {'has_handlers_attr': False, 'exception': True}

def probe_10_any_errors_fatal_handler_honored():
    """O01: Handler execution honors any_errors_fatal consistently"""
    from lib.ansible.executor.play_iterator import PlayIterator
    from lib.ansible.playbook.play import Play
    from lib.ansible.inventory.host import Host
    from lib.ansible.inventory.manager import InventoryManager
    from lib.ansible.parsing.dataloader import DataLoader
    from lib.ansible.vars.manager import VariableManager
    
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=[])
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    play = Play()
    play.any_errors_fatal = True
    
    try:
        pi = PlayIterator(inventory, play, None, variable_manager, {})
        return {'any_errors_fatal_set': pi._play.any_errors_fatal}
    except Exception:
        return {'any_errors_fatal_set': False, 'exception': True}

def probe_11_linear_strategy_serial_respected():
    """O01: Linear strategy respects serial during handler execution"""
    from lib.ansible.executor.play_iterator import PlayIterator
    from lib.ansible.playbook.play import Play
    from lib.ansible.inventory.host import Host
    from lib.ansible.inventory.manager import InventoryManager
    from lib.ansible.parsing.dataloader import DataLoader
    from lib.ansible.vars.manager import VariableManager
    
    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources=[])
    variable_manager = VariableManager(loader=loader, inventory=inventory)
    play = Play()
    play.serial = 2
    
    try:
        pi = PlayIterator(inventory, play, None, variable_manager, {})
        return {'serial_set': pi._play.serial}
    except Exception:
        return {'serial_set': False, 'exception': True}

def probe_12_meta_flush_handlers_conditional_support():
    """O01: meta: flush_handlers supports when conditionals"""
    from lib.ansible.playbook.task import Task
    
    try:
        task = Task()
        task.action = 'meta'
        task.args = {'_raw_params': 'flush_handlers'}
        task.when = ['true']
        return {
            'has_when': hasattr(task, 'when') and task.when,
            'action_is_meta': task.action == 'meta',
            'args_contains_flush': 'flush_handlers' in str(task.args)
        }
    except Exception as e:
        return {'exception': str(e)}

def probe_13_meta_tasks_as_handlers_allowed():
    """O01: Meta tasks are allowed as handlers"""
    from lib.ansible.playbook.handler import Handler
    from lib.ansible.playbook.task import Task
    
    try:
        handler = Handler()
        handler.action = 'meta'
        handler.args = {'_raw_params': 'noop'}
        return {
            'handler_action_meta': handler.action == 'meta',
            'handler_args_noop': 'noop' in str(handler.args)
        }
    except Exception as e:
        return {'exception': str(e)}

def probe_14_flush_handlers_not_usable_as_handler():
    """O01: meta: flush_handlers must not be usable as a handler"""
    from lib.ansible.playbook.handler import Handler
    from lib.ansible.playbook.task import Task
    
    try:
        handler = Handler()
        handler.action = 'meta'
        handler.args = {'_raw_params': 'flush_handlers'}
        # This should either fail or be detectable as invalid
        return {
            'flush_in_args': 'flush_handlers' in str(handler.args),
            'action_meta': handler.action == 'meta'
        }
    except Exception as e:
        return {'exception': str(e), 'flush_handlers_rejected': 'flush_handlers' in str(e)}

def probe_15_force_handlers_compile_inserts_flush_blocks():
    """O01: When force_handlers enabled, compile() inserts flush_block in always sections"""
    from lib.ansible.playbook.play import Play
    from lib.ansible.playbook.block import Block
    
    try:
        play = Play()
        play.force_handlers = True
        # Simulate compile call - we check if the interface exists
        return {'force_handlers_attr': hasattr(play, 'force_handlers')}
    except Exception as e:
        return {'exception': str(e)}

def probe_16_task_copy_preserves_uuid():
    """O01: Task.copy() preserves internal _uuid"""
    from lib.ansible.playbook.task import Task
    
    try:
        task1 = Task()
        uuid1 = getattr(task1, '_uuid', None)
        task2 = task1.copy()
        uuid2 = getattr(task2, '_uuid', None)
        return {
            'uuid_exists': uuid1 is not None,
            'uuid_preserved': uuid1 == uuid2,
            'uuid_type': type(uuid1).__name__ if uuid1 else None
        }
    except Exception as e:
        return {'exception': str(e)}

def probe_17_handler_remove_host_clears_notified_hosts():
    """O01: Handler.remove_host(host) clears notified_hosts for given host"""
    from lib.ansible.playbook.handler import Handler
    from lib.ansible.inventory.host import Host
    
    try:
        handler = Handler()
        host = Host('testhost')
        handler.notify_host(host)
        before_count = len(handler.notified_hosts)
        handler.remove_host(host)
        after_count = len(handler.notified_hosts)
        return {
            'notified_before': before_count,
            'notified_after': after_count,
            'cleared': after_count < before_count or (before_count == 1 and after_count == 0)
        }
    except Exception as e:
        return {'exception': str(e)}

def probe_18_clear_host_errors_method_exists():
    """PRESERVE: clear_host_errors method exists on PlayIterator"""
    from lib.ansible.executor.play_iterator import PlayIterator
    return {'has_clear_host_errors': hasattr(PlayIterator, 'clear_host_errors')}

def probe_19_get_state_for_host_method_exists():
    """PRESERVE: get_state_for_host method exists on PlayIterator"""
    from lib.ansible.executor.play_iterator import PlayIterator
    return {'has_get_state_for_host': hasattr(PlayIterator, 'get_state_for_host')}

def probe_20_remove_host_method_exists():
    """PRESERVE: remove_host method exists on Handler"""
    from lib.ansible.playbook.handler import Handler
    return {'has_remove_host': hasattr(Handler, 'remove_host')}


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
