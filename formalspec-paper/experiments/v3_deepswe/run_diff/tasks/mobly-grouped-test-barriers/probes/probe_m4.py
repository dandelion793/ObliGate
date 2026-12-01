import threading
import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_no_configs():
    """PRESERVE: With no controller configs, tests run once and group hooks are skipped.
    O01: No entries -> run each test method once; skip group_setup/group_teardown; still run global_setup/global_teardown.
    """
    # Simulate BaseTestClass with empty controller_configs
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {}
    
    class TestClass(BaseTestClass):
        def global_setup(self):
            self.global_setup_called = True
            
        def group_setup(self, devices):
            self.group_setup_called = True
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    # We can't run full execution, but we can check hook presence and behavior
    # The key observation is that group_setup should not be callable in this mode
    # or should not be invoked during normal flow. We check if the method exists
    # and whether it would be called in the intended flow.
    return {
        'has_global_setup': hasattr(test, 'global_setup'),
        'has_group_setup': hasattr(test, 'group_setup'),
        'controller_configs_empty': not bool(config.controller_configs),
    }

def probe_02_implicit_grouping():
    """O02: Implicit mode (entries exist, no dict has key `group`) -> one `default` group.
    O03: group_setup called once with all devices; each test runs once total; then group_teardown once.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    # Implicit mode: controller configs exist but no 'group' key in any entry
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}, {'serial': 'def'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.group_setup_devices = None
            self.group_setup_called = False
            
        def group_setup(self, devices):
            self.group_setup_called = True
            self.group_setup_devices = devices
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    # We observe whether group_setup would receive a list of devices
    # In implicit mode, it should get all registered devices as a list
    return {
        'controller_configs_nonempty': bool(config.controller_configs),
        'has_group_setup_method': hasattr(test, 'group_setup'),
        'group_setup_called': getattr(test, 'group_setup_called', False),
        'group_setup_devices_type': type(getattr(test, 'group_setup_devices', None)),
    }

def probe_03_explicit_grouping():
    """O04: Explicit mode (any dict has key `group`) -> group by `group` (default `default`).
    O05: Per group: group_setup once; run tests once per participant concurrently; then group_teardown once.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    # Explicit mode: at least one config entry has 'group' key
    config.controller_configs = {
        'AndroidDevice': [
            {'serial': 'abc', 'group': 'g1'},
            {'serial': 'def', 'group': 'g1'},
            {'serial': 'xyz', 'group': 'g2'}
        ]
    }
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.groups_seen = set()
            
        def group_setup(self, devices):
            # In explicit mode, group_setup should be called per group
            # We can't observe concurrency directly, but we can check if grouping logic exists
            pass
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    return {
        'has_explicit_groups': any(
            isinstance(entry, dict) and 'group' in entry
            for entries in config.controller_configs.values()
            for entry in (entries if isinstance(entries, list) else [entries])
        ),
        'controller_config_structure': config.controller_configs,
    }

def probe_04_current_device_in_group_hooks():
    """O06: current_device/current_device_id exist only in group_setup, group_teardown, and test methods.
    O07: In group phases they refer to the first device in that group's device list.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}, {'serial': 'def'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.in_group_setup = False
            self.current_device_value = None
            self.current_device_id_value = None
            
        def group_setup(self, devices):
            self.in_group_setup = True
            try:
                self.current_device_value = getattr(self, 'current_device', None)
                self.current_device_id_value = getattr(self, 'current_device_id', None)
            except (AttributeError, RuntimeError):
                self.current_device_value = 'error'
                self.current_device_id_value = 'error'
                
        def test_foo(self):
            pass
    
    test = TestClass(config)
    # We can't trigger group_setup without full runner, but we can check attribute access behavior
    # The obligation is about existence and behavior in those contexts
    return {
        'in_group_setup_context': getattr(test, 'in_group_setup', False),
        'current_device_access_in_group_setup': getattr(test, 'current_device_value', 'not_accessed'),
        'current_device_id_access_in_group_setup': getattr(test, 'current_device_id_value', 'not_accessed'),
    }

def probe_05_current_device_outside_hooks():
    """O06: current_device/current_device_id must raise AttributeError or RuntimeError outside group_setup/group_teardown/test methods.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            # Try to access current_device in __init__ - should fail
            self.access_error = None
            try:
                _ = self.current_device
            except (AttributeError, RuntimeError) as e:
                self.access_error = type(e).__name__
            except Exception as e:
                self.access_error = f"other_{type(e).__name__}"
    
    test = TestClass(config)
    return {'current_device_access_error': test.access_error}

def probe_06_synchronized_step_outside_hooks():
    """O08: synchronized_step allowed only in group_setup, group_teardown, and test methods; otherwise raise signals.TestError.
    O09: details must include literal substring 'synchronized_step'.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    from mobly import signals
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.error_type = None
            self.error_details = None
            try:
                # Try to call synchronized_step in __init__
                self.synchronized_step('test')
            except signals.TestError as e:
                self.error_type = type(e).__name__
                self.error_details = str(e)
            except Exception as e:
                self.error_type = f"other_{type(e).__name__}"
                self.error_details = str(e)
    
    test = TestClass(config)
    return {
        'synchronized_step_error_type': test.error_type,
        'synchronized_step_contains_substring': 'synchronized_step' in (test.error_details or ''),
    }

def probe_07_synchronized_context_behavior():
    """O10: synchronized_context syncs on entry only.
    O11: In group_setup/group_teardown, synchronized_* never blocks.
    O12: In test methods, explicit mode syncs all participants in current group; otherwise immediate no-op.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    # For explicit mode
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc', 'group': 'g1'}, {'serial': 'def', 'group': 'g1'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.sync_context_works = True
            self.sync_context_error = None
            try:
                # We can't actually execute context manager without running test,
                # but we can check if method exists and signature
                import inspect
                sig = inspect.signature(self.synchronized_context)
                self.sync_context_signature = str(sig)
            except Exception as e:
                self.sync_context_error = str(e)
    
    test = TestClass(config)
    return {
        'synchronized_context_exists': hasattr(test, 'synchronized_context'),
        'sync_context_error': test.sync_context_error,
        'sync_context_signature': getattr(test, 'sync_context_signature', None),
    }

def probe_08_timeout_validation():
    """O13: timeout<0 -> ValueError; timeout==0 -> signals.TestError.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    from mobly import signals
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.negative_timeout_error = None
            self.zero_timeout_error = None
            try:
                self.synchronized_step('test', timeout=-1)
            except ValueError as e:
                self.negative_timeout_error = 'ValueError'
            except Exception as e:
                self.negative_timeout_error = type(e).__name__
                
            try:
                self.synchronized_step('test', timeout=0)
            except signals.TestError as e:
                self.zero_timeout_error = 'TestError'
            except Exception as e:
                self.zero_timeout_error = type(e).__name__
    
    test = TestClass(config)
    return {
        'negative_timeout_error': test.negative_timeout_error,
        'zero_timeout_error': test.zero_timeout_error,
    }

def probe_09_global_setup_error_handling():
    """O14: global_setup error records under global_setup, runs no tests, still runs global_teardown.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    from mobly import signals
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.global_setup_error = None
            self.global_teardown_called = False
            
        def global_setup(self):
            raise signals.TestError("setup failed")
            
        def global_teardown(self):
            self.global_teardown_called = True
    
    test = TestClass(config)
    # We can observe whether global_teardown would be called after global_setup failure
    return {
        'global_setup_raises_TestError': True,  # By construction
        'global_teardown_called': getattr(test, 'global_teardown_called', False),
    }

def probe_10_group_setup_error_handling():
    """O15: group_setup error/False: skip that group's tests, still run group_teardown, continue others.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc', 'group': 'g1'}, {'serial': 'def', 'group': 'g2'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.group_setup_errors = {}
            self.group_teardown_called = {}
            
        def group_setup(self, devices):
            # Simulate error for g1
            if len(devices) == 1 and 'abc' in str(devices):
                raise Exception("group g1 setup failed")
                
        def group_teardown(self, devices):
            group_id = 'g1' if 'abc' in str(devices) else 'g2'
            self.group_teardown_called[group_id] = True
    
    test = TestClass(config)
    return {
        'group_setup_error_simulation': 'simulated',
        'group_teardown_called_keys': list(getattr(test, 'group_teardown_called', {}).keys()),
    }

def probe_11_expect_thread_locality():
    """O16: Expectation failures must be attributed to the correct participant record.
    This probes whether expects recorder is thread-local (required for grouped execution).
    """
    from mobly.expects import recorder
    
    # Check if recorder has thread-local behavior
    # We'll create two threads and see if they have independent state
    import threading
    
    # Use a simple approach: check if recorder has thread-local attributes
    # Since we can't easily run threads in probe, check structure
    recorder_type = type(recorder)
    
    return {
        'recorder_type': recorder_type.__name__,
        'recorder_has_thread_local_attr': hasattr(recorder, '_local') or hasattr(recorder, '_state') or hasattr(recorder, '_thread_local'),
        'recorder_module': recorder.__class__.__module__,
    }

def probe_12_controller_objects_pairing():
    """O17: If registered objects can be paired 1:1 with entries, use objects; otherwise use raw entries.
    O18: Group/id always come from the config entry.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    # Config with dicts having group/id
    config.controller_configs = {
        'AndroidDevice': [
            {'serial': 'abc', 'group': 'g1', 'id': 'device1'},
            {'serial': 'def', 'group': 'g2', 'id': 'device2'}
        ]
    }
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.config_entries = configs.controller_configs
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    # Observe config structure for group/id keys
    entries = []
    for entries_list in config.controller_configs.values():
        if isinstance(entries_list, list):
            for entry in entries_list:
                if isinstance(entry, dict):
                    entries.append({
                        'has_group': 'group' in entry,
                        'has_id': 'id' in entry,
                        'group_value': entry.get('group'),
                        'id_value': entry.get('id'),
                    })
    
    return {
        'config_entries_with_group_id': entries,
        'controller_configs': config.controller_configs,
    }

def probe_13_synchronized_step_barrier_key():
    """O19: Barrier key: (instance, group, current hook/test name, name).
    O20: After completion, reuse creates a new barrier.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc', 'group': 'g1'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.barrier_key_structure = None
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    # We can't observe barrier keys directly, but we can check if synchronized_step exists
    # and has expected parameters
    import inspect
    try:
        sig = inspect.signature(test.synchronized_step)
        params = list(sig.parameters.keys())
        has_name_param = 'name' in params
        has_timeout_param = 'timeout' in params
    except Exception:
        has_name_param = False
        has_timeout_param = False
    
    return {
        'synchronized_step_has_name_param': has_name_param,
        'synchronized_step_has_timeout_param': has_timeout_param,
        'synchronized_step_signature': str(sig) if 'sig' in locals() else 'not_available',
    }

def probe_14_participant_id_default():
    """O21: If entry is a dict: group from `group` (default `default`); id from `id` (default `None`).
    O22: Otherwise: group `default`, id `None`.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    # Test various config entry types
    config.controller_configs = {
        'AndroidDevice': [
            {'serial': 'abc'},  # dict, no group/id -> default group, None id
            {'serial': 'def', 'group': 'custom'},  # dict with group only
            {'serial': 'xyz', 'id': 'myid'},  # dict with id only
            'plain_string',  # non-dict -> default group, None id
        ]
    }
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.config_analysis = configs.controller_configs
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    return {
        'config_entry_types': [
            type(entry).__name__ for entry in config.controller_configs.get('AndroidDevice', [])
        ],
        'first_entry_is_dict': isinstance(config.controller_configs.get('AndroidDevice', [])[0], dict),
        'config_has_plain_string': 'plain_string' in str(config.controller_configs),
    }

def probe_15_global_hooks_existence():
    """PRESERVE: global_setup and global_teardown hooks must exist and be callable.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {}
    
    class TestClass(BaseTestClass):
        def global_setup(self):
            return "global_setup"
            
        def global_teardown(self):
            return "global_teardown"
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    return {
        'has_global_setup': callable(getattr(test, 'global_setup', None)),
        'has_global_teardown': callable(getattr(test, 'global_teardown', None)),
        'global_setup_returns_string': hasattr(test, 'global_setup') and isinstance(test.global_setup(), str),
    }

def probe_16_group_hooks_signature():
    """PRESERVE: group_setup and group_teardown must accept devices parameter.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    import inspect
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def group_setup(self, devices):
            pass
            
        def group_teardown(self, devices):
            pass
            
        def test_foo(self):
            pass
    
    test = TestClass(config)
    results = {}
    for hook_name in ['group_setup', 'group_teardown']:
        hook = getattr(test, hook_name, None)
        if callable(hook):
            try:
                sig = inspect.signature(hook)
                params = list(sig.parameters.keys())
                results[hook_name] = {
                    'has_devices_param': 'devices' in params,
                    'param_count': len(params),
                    'signature': str(sig)
                }
            except Exception:
                results[hook_name] = {'error': 'cannot_inspect'}
        else:
            results[hook_name] = {'exists': False}
    
    return results

def probe_17_synchronized_context_no_block():
    """O23: synchronized_context syncs on entry only (no blocking on exit).
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.context_entered = False
            self.context_exited = False
            
        def test_foo(self):
            # We can't actually run context without execution, but check signature
            pass
    
    test = TestClass(config)
    # Check if synchronized_context exists and has expected signature
    import inspect
    try:
        sig = inspect.signature(test.synchronized_context)
        has_name_param = 'name' in sig.parameters
        has_timeout_param = 'timeout' in sig.parameters
    except Exception:
        has_name_param = False
        has_timeout_param = False
    
    return {
        'synchronized_context_exists': hasattr(test, 'synchronized_context'),
        'synchronized_context_has_name_param': has_name_param,
        'synchronized_context_has_timeout_param': has_timeout_param,
    }

def probe_18_expect_recorder_singleton_vs_thread_local():
    """Key difference probe: recorder behavior across threads.
    O16 [B vs C vs F vs G vs K vs P vs U]: Thread-local vs singleton recorder for expectation attribution.
    """
    from mobly.expects import recorder
    
    # Check recorder implementation differences
    # Look for thread-local attributes or wrapper classes
    attrs = dir(recorder)
    has_local_attr = any(attr.endswith('_local') or 'local' in attr.lower() for attr in attrs)
    has_thread_attr = any('thread' in attr.lower() for attr in attrs)
    recorder_type = type(recorder).__name__
    
    return {
        'recorder_type': recorder_type,
        'has_local_attribute': has_local_attr,
        'has_thread_attribute': has_thread_attr,
        'recorder_dir': attrs[:5],  # First few attrs for inspection
    }

def probe_19_controller_manager_getters():
    """Key difference probe: ControllerManager getter methods for pairing configs with objects.
    O17 [B vs E vs J vs O vs V]: Different approaches to get controller objects by config name.
    """
    from mobly.controller_manager import ControllerManager
    
    # Check what getter methods exist on ControllerManager
    attrs = [attr for attr in dir(ControllerManager) if 'get' in attr.lower() and 'controller' in attr.lower()]
    
    return {
        'controller_manager_getter_methods': attrs,
        'has_get_controller_objects': 'get_controller_objects' in attrs,
        'has_get_paired_objects': 'get_paired_objects' in attrs,
        'has_get_controller_objects_by_config_name': 'get_controller_objects_by_config_name' in attrs,
        'controller_manager_attrs_sample': attrs[:3],
    }

def probe_20_synchronized_step_error_message():
    """O08 [B vs C vs F vs G vs K vs P vs Q vs T vs U]: Error message must contain 'synchronized_step'.
    """
    from mobly.base_test import BaseTestClass
    from mobly.config_parser import TestRunConfig
    from mobly import signals
    
    config = TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    
    class TestClass(BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.error_message = None
            try:
                # Try to call synchronized_step where not allowed (e.g., in __init__)
                self.synchronized_step('test')
            except signals.TestError as e:
                self.error_message = str(e)
            except Exception as e:
                self.error_message = f"{type(e).__name__}: {e}"
    
    test = TestClass(config)
    msg = getattr(test, 'error_message', '')
    return {
        'synchronized_step_error_contains_substring': 'synchronized_step' in msg,
        'error_message_length': len(msg),
        'error_message_preview': msg[:50] if msg else None,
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
