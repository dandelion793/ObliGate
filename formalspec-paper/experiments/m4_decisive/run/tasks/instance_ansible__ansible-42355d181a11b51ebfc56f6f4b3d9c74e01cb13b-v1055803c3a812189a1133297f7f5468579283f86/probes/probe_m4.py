import sys
from unittest.mock import Mock, patch

def probe_01_delegate_to_resolved_before_loop():
    """O01: The task executor must resolve the final `delegate_to` value for a task before any loop iteration begins"""
    # Simulate TaskExecutor._get_loop_items() execution path
    # Check that delegate_to resolution happens before loop items are fetched
    # We observe whether _ansible_loop_cache is used (indicating prior delegation resolution)
    try:
        from ansible.executor.task_executor import TaskExecutor
        # We can't instantiate full executor without complex setup, so we check method structure
        # Instead, verify that the method doesn't use _ansible_loop_cache when delegate_to is present
        # by examining the source logic: if delegate_to exists, it should be resolved before loop
        # Since we can't run actual execution, we check for presence of delegation-related logic
        # in the _get_loop_items method that would indicate pre-loop resolution
        import inspect
        source = inspect.getsource(TaskExecutor._get_loop_items)
        # Look for patterns indicating delegation handling before loop evaluation
        has_delegate_check = 'delegate_to' in source and 'loop' in source and '_ansible_loop_cache' in source
        return {'has_delegate_loop_interaction': has_delegate_check}
    except ImportError:
        return {'error': 'TaskExecutor not importable'}

def probe_02_variable_manager_access():
    """O02: The task executor must have access to variable management capabilities"""
    try:
        from ansible.executor.task_executor import TaskExecutor
        # Check that TaskExecutor.__init__ accepts variable_manager-like parameter
        import inspect
        sig = inspect.signature(TaskExecutor.__init__)
        has_var_manager = 'variable_manager' in str(sig) or 'vars' in str(sig)
        return {'has_variable_manager_param': has_var_manager}
    except ImportError:
        return {'error': 'TaskExecutor not importable'}

def probe_03_get_delegated_vars_and_hostname_signature():
    """O03: The variable manager must provide a way to retrieve both the delegated hostname and the delegated variables"""
    try:
        from ansible.vars.manager import VariableManager
        # Check if the new method exists and has expected signature
        if hasattr(VariableManager, 'get_delegated_vars_and_hostname'):
            import inspect
            sig = inspect.signature(VariableManager.get_delegated_vars_and_hostname)
            params = list(sig.parameters.keys())
            returns = sig.return_annotation
            return {
                'method_exists': True,
                'params': params,
                'returns_annotation': str(returns)
            }
        else:
            return {'method_exists': False}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_04_task_get_play_method():
    """O04: The task object must provide a way to expose its play context through its parent hierarchy"""
    try:
        from ansible.playbook.task import Task
        # Check if get_play method exists on Task
        if hasattr(Task, 'get_play'):
            import inspect
            sig = inspect.signature(Task.get_play)
            return {
                'method_exists': True,
                'signature': str(sig)
            }
        else:
            return {'method_exists': False}
    except ImportError:
        return {'error': 'Task not importable'}

def probe_05_deprecated_delegation_methods():
    """O05: Variable retrieval must no longer include delegation resolution by default; legacy methods must be deprecated"""
    try:
        from ansible.vars.manager import VariableManager
        # Check get_vars signature for include_delegate_to parameter and deprecation markers
        import inspect
        sig = inspect.signature(VariableManager.get_vars)
        has_include_delegate = 'include_delegate_to' in sig.parameters
        # Check if the parameter has a default value that suggests deprecation
        default_val = sig.parameters.get('include_delegate_to', None)
        default_is_false = default_val and default_val.default is False
        return {
            'has_include_delegate_param': has_include_delegate,
            'default_is_false': default_is_false
        }
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_06_loop_cache_removal():
    """O06: Any internal mechanisms that attempt to cache loop evaluations as a workaround must be removed"""
    try:
        from ansible.executor.task_executor import TaskExecutor
        import inspect
        source = inspect.getsource(TaskExecutor._get_loop_items)
        # Check for _ansible_loop_cache usage - if removed, this should not appear
        uses_loop_cache = '_ansible_loop_cache' in source
        return {'uses_loop_cache': uses_loop_cache}
    except ImportError:
        return {'error': 'TaskExecutor not importable'}

def probe_07_get_delegated_vars_and_hostname_returns_tuple():
    """O03: Verify the new method returns a tuple of (delegated_vars, delegated_host_name)"""
    try:
        from ansible.vars.manager import VariableManager
        if hasattr(VariableManager, 'get_delegated_vars_and_hostname'):
            import inspect
            sig = inspect.signature(VariableManager.get_delegated_vars_and_hostname)
            # Check return annotation for tuple type
            ret = sig.return_annotation
            is_tuple = 'tuple' in str(ret).lower() or 'Tuple' in str(ret)
            return {'return_type_is_tuple': is_tuple}
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_08_task_get_play_returns_play_object():
    """O04: Verify get_play returns Play object"""
    try:
        from ansible.playbook.task import Task
        if hasattr(Task, 'get_play'):
            import inspect
            sig = inspect.signature(Task.get_play)
            ret = sig.return_annotation
            returns_play = 'Play' in str(ret) or 'play' in str(ret).lower()
            return {'returns_play_object': returns_play}
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'Task not importable'}

def probe_09_get_vars_include_delegate_to_default():
    """O05: Check default value of include_delegate_to parameter in get_vars"""
    try:
        from ansible.vars.manager import VariableManager
        import inspect
        sig = inspect.signature(VariableManager.get_vars)
        param = sig.parameters.get('include_delegate_to', None)
        if param:
            return {'include_delegate_to_default': param.default}
        else:
            return {'param_missing': True}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_10_get_delegated_vars_and_hostname_inputs():
    """O03: Verify the new method accepts templar, task, and variables inputs"""
    try:
        from ansible.vars.manager import VariableManager
        if hasattr(VariableManager, 'get_delegated_vars_and_hostname'):
            import inspect
            sig = inspect.signature(VariableManager.get_delegated_vars_and_hostname)
            params = list(sig.parameters.keys())
            expected = ['self', 'templar', 'task', 'variables']
            return {
                'has_expected_params': params == expected,
                'params': params
            }
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_11_task_get_play_traverses_hierarchy():
    """O04: Verify get_play traverses parent hierarchy to find Play"""
    try:
        from ansible.playbook.task import Task
        if hasattr(Task, 'get_play'):
            import inspect
            source = inspect.getsource(Task.get_play)
            # Look for parent traversal logic
            has_parent_traversal = ('parent' in source and 'Play' in source) or ('_parent' in source)
            return {'has_parent_traversal': has_parent_traversal}
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'Task not importable'}

def probe_12_get_delegated_vars_and_hostname_deprecated_warning():
    """O05: Check if legacy delegation methods are marked deprecated"""
    try:
        from ansible.vars.manager import VariableManager
        import inspect
        # Check if get_vars has deprecation warning related to delegation
        source = inspect.getsource(VariableManager.get_vars)
        has_deprecation = 'deprecated' in source.lower() and ('delegate' in source.lower() or 'delegation' in source.lower())
        return {'has_deprecation_warning': has_deprecation}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_13_preserve_get_vars_signature():
    """PRESERVE: get_vars maintains its existing signature for backward compatibility"""
    try:
        from ansible.vars.manager import VariableManager
        import inspect
        sig = inspect.signature(VariableManager.get_vars)
        params = list(sig.parameters.keys())
        # Original signature should still have play, host, task, etc.
        expected_core = ['play', 'host', 'task']
        has_core_params = all(p in params for p in expected_core)
        return {'has_core_params': has_core_params, 'params': params}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_14_preserve_task_attributes():
    """PRESERVE: Task class maintains its core attributes (action, args, delegate_to)"""
    try:
        from ansible.playbook.task import Task
        # Check that core attributes exist
        attrs = ['action', 'args', 'delegate_to']
        present_attrs = [attr for attr in attrs if hasattr(Task, attr) or attr in Task.__dict__]
        return {'present_attrs': present_attrs, 'count': len(present_attrs)}
    except ImportError:
        return {'error': 'Task not importable'}

def probe_15_preserve_variable_manager_init():
    """PRESERVE: VariableManager.__init__ maintains its existing parameters"""
    try:
        from ansible.vars.manager import VariableManager
        import inspect
        sig = inspect.signature(VariableManager.__init__)
        params = list(sig.parameters.keys())
        expected = ['self', 'loader', 'inventory', 'version_info']
        has_expected = all(p in params for p in expected)
        return {'has_expected_init_params': has_expected, 'params': params}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_16_get_delegated_vars_and_hostname_none_handling():
    """O03: Verify method handles None inputs gracefully"""
    try:
        from ansible.vars.manager import VariableManager
        if hasattr(VariableManager, 'get_delegated_vars_and_hostname'):
            import inspect
            sig = inspect.signature(VariableManager.get_delegated_vars_and_hostname)
            # Check if it accepts None for templar/task/variables
            params = list(sig.parameters.values())
            nullable_params = []
            for p in params:
                if p.name != 'self':
                    # Check if parameter allows None (no type restriction or Union with None)
                    ann = p.annotation
                    if ann == inspect.Parameter.empty or 'None' in str(ann) or 'Optional' in str(ann):
                        nullable_params.append(p.name)
            return {'nullable_params': nullable_params}
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_17_task_get_play_returns_none_for_orphan():
    """O04: Verify get_play returns None when no Play is found in hierarchy"""
    try:
        from ansible.playbook.task import Task
        if hasattr(Task, 'get_play'):
            import inspect
            sig = inspect.signature(Task.get_play)
            ret = sig.return_annotation
            # Check if return annotation includes None
            returns_none = 'None' in str(ret) or 'Optional' in str(ret) or ret == inspect.Signature.empty
            return {'returns_none_possible': returns_none}
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'Task not importable'}

def probe_18_get_delegated_vars_and_hostname_output_types():
    """O03: Verify output types match specification (dict, str|None)"""
    try:
        from ansible.vars.manager import VariableManager
        if hasattr(VariableManager, 'get_delegated_vars_and_hostname'):
            import inspect
            sig = inspect.signature(VariableManager.get_delegated_vars_and_hostname)
            ret = sig.return_annotation
            # Check if return annotation indicates (dict, str|None)
            ret_str = str(ret)
            has_dict = 'dict' in ret_str.lower()
            has_str_or_none = 'str' in ret_str.lower() and ('None' in ret_str or '|' in ret_str)
            return {
                'has_dict_in_return': has_dict,
                'has_str_or_none_in_return': has_str_or_none,
                'return_annotation': ret_str
            }
        else:
            return {'method_missing': True}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_19_get_vars_include_delegate_to_false_by_default():
    """O05: Verify include_delegate_to defaults to False to disable legacy behavior"""
    try:
        from ansible.vars.manager import VariableManager
        import inspect
        sig = inspect.signature(VariableManager.get_vars)
        param = sig.parameters.get('include_delegate_to', None)
        if param:
            return {'default_value': param.default}
        else:
            return {'param_not_found': True}
    except ImportError:
        return {'error': 'VariableManager not importable'}

def probe_20_preserve_task_executor_run_method():
    """PRESERVE: TaskExecutor.run() maintains its existing signature and behavior"""
    try:
        from ansible.executor.task_executor import TaskExecutor
        import inspect
        sig = inspect.signature(TaskExecutor.run)
        params = list(sig.parameters.keys())
        # Should have self only
        has_self_only = len(params) == 1 and params[0] == 'self'
        return {'has_self_only': has_self_only, 'params': params}
    except ImportError:
        return {'error': 'TaskExecutor not importable'}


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
