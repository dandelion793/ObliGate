import io
import sys
import tempfile
import yaml
from mobly import base_test, config_parser, signals, test_runner
from mobly import records
from mobly import runtime_test_info


def probe_01_no_controller_configs():
    """PRESERVE: With no controller configs, global_setup/teardown run, group hooks skipped."""
    # Create minimal config with empty controller_configs
    config = config_parser.TestRunConfig()
    config.controller_configs = {}
    config.log_path = tempfile.mkdtemp()
    
    # Create dummy test class that records which hooks were called
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.hooks_called = []
        
        def global_setup(self):
            self.hooks_called.append('global_setup')
        
        def global_teardown(self):
            self.hooks_called.append('global_teardown')
        
        def setup_class(self):
            pass
        
        def teardown_class(self):
            pass
    
    test = TestClass(config)
    # We can't run full execution, but we can check hook existence and basic behavior
    # The probe observes whether the hooks exist and can be called without error
    try:
        if hasattr(test, 'global_setup'):
            test.global_setup()
        if hasattr(test, 'global_teardown'):
            test.global_teardown()
        return {'has_global_setup': hasattr(test, 'global_setup'),
                'has_global_teardown': hasattr(test, 'global_teardown'),
                'hooks_called': getattr(test, 'hooks_called', [])}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}


def probe_02_implicit_grouping():
    """O03: With controller configs present but no 'group' keys, one default group is formed."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}, {'serial': 'def'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.group_info = {}
        
        def group_setup(self, devices):
            self.group_info['group_setup_devices'] = len(devices)
            self.group_info['group_setup_first_id'] = getattr(devices[0], 'id', None) if devices else None
        
        def group_teardown(self, devices):
            self.group_info['group_teardown_devices'] = len(devices)
    
    test = TestClass(config)
    # Check if group_setup exists and what it would receive in implicit mode
    return {'has_group_setup': hasattr(test, 'group_setup'),
            'has_group_teardown': hasattr(test, 'group_teardown'),
            'controller_config_count': len(config.controller_configs.get('AndroidDevice', []))}


def probe_03_explicit_grouping():
    """O03: With controller configs containing 'group' keys, grouping by those values occurs."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {
        'AndroidDevice': [
            {'serial': 'abc', 'group': 'group1'},
            {'serial': 'def', 'group': 'group2'},
            {'serial': 'ghi', 'group': 'group1'}
        ]
    }
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.groups_observed = set()
        
        def group_setup(self, devices):
            # In explicit mode, this would be called once per group
            self.groups_observed.add(len(devices))
    
    test = TestClass(config)
    return {'controller_configs_structure': config.controller_configs,
            'has_group_hooks': hasattr(test, 'group_setup') and hasattr(test, 'group_teardown'),
            'config_has_group_keys': any(
                isinstance(cfg, dict) and 'group' in cfg 
                for cfg in config.controller_configs.get('AndroidDevice', [])
            )}


def probe_04_current_device_in_group_hooks():
    """O03: current_device/current_device_id exist only in group_setup/group_teardown/test methods."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.attributes_checked = {}
        
        def global_setup(self):
            # Should raise AttributeError or RuntimeError
            try:
                _ = self.current_device
                self.attributes_checked['global_setup_current_device'] = True
            except (AttributeError, RuntimeError):
                self.attributes_checked['global_setup_current_device'] = False
            
            try:
                _ = self.current_device_id
                self.attributes_checked['global_setup_current_device_id'] = True
            except (AttributeError, RuntimeError):
                self.attributes_checked['global_setup_current_device_id'] = False
        
        def group_setup(self, devices):
            # Should be accessible
            try:
                _ = self.current_device
                self.attributes_checked['group_setup_current_device'] = True
            except (AttributeError, RuntimeError):
                self.attributes_checked['group_setup_current_device'] = False
            
            try:
                _ = self.current_device_id
                self.attributes_checked['group_setup_current_device_id'] = True
            except (AttributeError, RuntimeError):
                self.attributes_checked['group_setup_current_device_id'] = False
    
    test = TestClass(config)
    # We can't run full lifecycle, but we can check attribute access patterns
    # Simulate what would happen in each context
    result = {}
    # Check in global_setup context
    try:
        test.global_setup()
        result['global_setup_attrs'] = getattr(test, 'attributes_checked', {})
    except Exception:
        result['global_setup_error'] = str(type(sys.exc_info()[1]).__name__)
    
    # Check in group_setup context
    try:
        test.group_setup([object()])  # dummy device
        result['group_setup_attrs'] = getattr(test, 'attributes_checked', {})
    except Exception:
        result['group_setup_error'] = str(type(sys.exc_info()[1]).__name__)
    
    return result


def probe_05_synchronized_step_restricted_context():
    """O03: synchronized_step allowed only in group_setup/group_teardown/test methods."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.errors = []
        
        def global_setup(self):
            try:
                # This should raise signals.TestError with 'synchronized_step' in details
                self.synchronized_step('test')
            except signals.TestError as e:
                if 'synchronized_step' in str(e):
                    self.errors.append('global_setup_correct_error')
                else:
                    self.errors.append('global_setup_wrong_error')
            except Exception as e:
                self.errors.append(f'global_setup_other_error_{type(e).__name__}')
        
        def group_setup(self, devices):
            try:
                self.synchronized_step('test')
                self.errors.append('group_setup_no_error')
            except Exception as e:
                self.errors.append(f'group_setup_error_{type(e).__name__}')
    
    test = TestClass(config)
    # Test global_setup context
    try:
        test.global_setup()
    except Exception:
        pass
    
    # Test group_setup context
    try:
        test.group_setup([object()])
    except Exception:
        pass
    
    return {'errors': getattr(test, 'errors', [])}


def probe_06_synchronized_context_restricted_context():
    """O03: synchronized_context allowed only in group_setup/group_teardown/test methods."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.errors = []
        
        def global_setup(self):
            try:
                with self.synchronized_context('test'):
                    pass
            except signals.TestError as e:
                if 'synchronized_step' in str(e):
                    self.errors.append('global_setup_correct_error')
                else:
                    self.errors.append('global_setup_wrong_error')
            except Exception as e:
                self.errors.append(f'global_setup_other_error_{type(e).__name__}')
        
        def group_setup(self, devices):
            try:
                with self.synchronized_context('test'):
                    pass
                self.errors.append('group_setup_no_error')
            except Exception as e:
                self.errors.append(f'group_setup_error_{type(e).__name__}')
    
    test = TestClass(config)
    # Test global_setup context
    try:
        test.global_setup()
    except Exception:
        pass
    
    # Test group_setup context
    try:
        test.group_setup([object()])
    except Exception:
        pass
    
    return {'errors': getattr(test, 'errors', [])}


def probe_07_synchronized_step_timeout_validation():
    """O03: synchronized_step raises ValueError for timeout<0, TestError for timeout==0."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.errors = []
        
        def group_setup(self, devices):
            # Test timeout < 0
            try:
                self.synchronized_step('test', timeout=-1)
                self.errors.append('negative_timeout_no_error')
            except ValueError:
                self.errors.append('negative_timeout_value_error')
            except Exception as e:
                self.errors.append(f'negative_timeout_other_{type(e).__name__}')
            
            # Test timeout == 0
            try:
                self.synchronized_step('test', timeout=0)
                self.errors.append('zero_timeout_no_error')
            except signals.TestError as e:
                if 'synchronized_step' in str(e):
                    self.errors.append('zero_timeout_test_error')
                else:
                    self.errors.append('zero_timeout_wrong_test_error')
            except Exception as e:
                self.errors.append(f'zero_timeout_other_{type(e).__name__}')
    
    test = TestClass(config)
    try:
        test.group_setup([object()])
    except Exception:
        pass
    
    return {'errors': getattr(test, 'errors', [])}


def probe_08_group_setup_error_handling():
    """O03: group_setup error/False skips that group's tests but still runs group_teardown."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}, {'serial': 'def'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.hooks_called = []
        
        def group_setup(self, devices):
            self.hooks_called.append(f'group_setup_{len(devices)}')
            return False  # simulate failure
        
        def group_teardown(self, devices):
            self.hooks_called.append(f'group_teardown_{len(devices)}')
        
        def test_example(self):
            pass
    
    test = TestClass(config)
    # Check if both hooks are defined and would be called in sequence
    return {'has_group_setup': hasattr(test, 'group_setup'),
            'has_group_teardown': hasattr(test, 'group_teardown'),
            'group_setup_returns_false': hasattr(test, 'group_setup')}


def probe_09_global_setup_error_handling():
    """O03: global_setup error records under global_setup, runs no tests, still runs global_teardown."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.hooks_called = []
        
        def global_setup(self):
            self.hooks_called.append('global_setup')
            raise Exception('global_setup_failed')
        
        def global_teardown(self):
            self.hooks_called.append('global_teardown')
        
        def test_example(self):
            pass
    
    test = TestClass(config)
    return {'has_global_setup': hasattr(test, 'global_setup'),
            'has_global_teardown': hasattr(test, 'global_teardown'),
            'global_setup_raises': hasattr(test, 'global_setup')}


def probe_10_participant_id_extraction():
    """O03: Participant id extracted from 'id' key in dict config, default None."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {
        'AndroidDevice': [
            {'serial': 'abc', 'id': 'device1'},
            {'serial': 'def'},
            'simple_string'
        ]
    }
    config.log_path = tempfile.mkdtemp()
    
    # Extract participant info as described in requirements
    participants = []
    for entry in config.controller_configs.get('AndroidDevice', []):
        if isinstance(entry, dict):
            group = entry.get('group', 'default')
            device_id = entry.get('id', None)
        else:
            group = 'default'
            device_id = None
        participants.append({'group': group, 'id': device_id})
    
    return {'participants': participants}


def probe_11_group_setup_device_list_first_device():
    """O03: In group_setup/group_teardown, current_device refers to first device in group."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}, {'serial': 'def'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.device_refs = {}
        
        def group_setup(self, devices):
            # In group_setup, current_device should refer to devices[0]
            try:
                # We can't access current_device directly without proper setup,
                # but we can observe the expected behavior pattern
                self.device_refs['group_setup_devices_len'] = len(devices)
                self.device_refs['group_setup_first_serial'] = getattr(devices[0], 'serial', None) if devices else None
            except Exception as e:
                self.device_refs['group_setup_error'] = str(e)
    
    test = TestClass(config)
    try:
        test.group_setup([type('Device', (), {'serial': 'abc'})(), type('Device', (), {'serial': 'def'})()])
        return {'group_setup_info': getattr(test, 'device_refs', {})}
    except Exception as e:
        return {'group_setup_exception': str(type(e).__name__)}


def probe_12_test_method_context_device():
    """O03: In test methods, explicit mode uses executing participant; implicit uses first device."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}, {'serial': 'def'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.test_context = {}
        
        def test_example(self):
            # In test method context, current_device should be available
            # and refer to the executing participant
            try:
                # We can't access current_device without proper execution context,
                # but we can check if the attribute exists and would be set
                self.test_context['has_current_device_attr'] = hasattr(self, 'current_device')
                self.test_context['has_current_device_id_attr'] = hasattr(self, 'current_device_id')
            except Exception as e:
                self.test_context['test_error'] = str(e)
    
    test = TestClass(config)
    try:
        test.test_example()
        return {'test_context': getattr(test, 'test_context', {})}
    except Exception as e:
        return {'test_exception': str(type(e).__name__)}


def probe_13_synchronized_step_barrier_key():
    """O03: Barrier key is (instance, group, current hook/test name, name)."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.barrier_info = {}
        
        def group_setup(self, devices):
            # The barrier key construction would involve these components
            # We can't access internal barrier logic, but we can observe
            # what parameters would be available in this context
            self.barrier_info['in_group_setup'] = True
            self.barrier_info['devices_count'] = len(devices) if devices else 0
            self.barrier_info['hook_name'] = 'group_setup'
    
    test = TestClass(config)
    try:
        test.group_setup([object()])
        return {'barrier_context': getattr(test, 'barrier_info', {})}
    except Exception as e:
        return {'barrier_exception': str(type(e).__name__)}


def probe_14_synchronized_context_entry_only():
    """O03: synchronized_context syncs on entry only."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.context_entries = 0
        
        def group_setup(self, devices):
            # synchronized_context should only sync at entry, not exit
            try:
                with self.synchronized_context('test'):
                    self.context_entries += 1
            except Exception as e:
                self.context_entries = f'error_{type(e).__name__}'
    
    test = TestClass(config)
    try:
        test.group_setup([object()])
        return {'context_entries': getattr(test, 'context_entries', 0)}
    except Exception as e:
        return {'context_exception': str(type(e).__name__)}


def probe_15_empty_controller_configs():
    """PRESERVE: Empty controller_configs list should be handled gracefully."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': []}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.empty_config_handled = True
    
    test = TestClass(config)
    return {'controller_configs_empty': len(config.controller_configs.get('AndroidDevice', [])) == 0,
            'test_created_successfully': isinstance(test, TestClass)}


def probe_16_mixed_config_types():
    """O03: Mixed config types (dict and non-dict) handled correctly for group/id extraction."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {
        'AndroidDevice': [
            {'serial': 'abc', 'group': 'group1', 'id': 'dev1'},
            {'serial': 'def', 'group': 'group2'},
            'string_config',
            123
        ]
    }
    config.log_path = tempfile.mkdtemp()
    
    # Extract groups and ids as specified
    participants = []
    for entry in config.controller_configs.get('AndroidDevice', []):
        if isinstance(entry, dict):
            group = entry.get('group', 'default')
            device_id = entry.get('id', None)
        else:
            group = 'default'
            device_id = None
        participants.append({'type': type(entry).__name__, 'group': group, 'id': device_id})
    
    return {'participants': participants}


def probe_17_synchronized_step_timeout_exception_handling():
    """O03: On synchronized_step timeout/exception, waiters released, cleanup done, TestError raised."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.timeout_handling = {}
        
        def group_setup(self, devices):
            # Simulate timeout handling - we can't actually trigger timeout in probe,
            # but we can check if the interface exists and would raise appropriate error
            try:
                # This would normally block, but in probe we just check signature
                sig = inspect.signature(self.synchronized_step)
                self.timeout_handling['has_timeout_param'] = 'timeout' in sig.parameters
            except Exception as e:
                self.timeout_handling['signature_error'] = str(e)
    
    test = TestClass(config)
    try:
        test.group_setup([object()])
        return {'timeout_handling': getattr(test, 'timeout_handling', {})}
    except Exception as e:
        return {'timeout_exception': str(type(e).__name__)}


def probe_18_global_teardown_always_runs():
    """PRESERVE: global_teardown runs even if tests fail."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.teardown_ran = False
        
        def global_teardown(self):
            self.teardown_ran = True
        
        def test_failing(self):
            raise Exception('test failed')
    
    test = TestClass(config)
    return {'has_global_teardown': hasattr(test, 'global_teardown'),
            'global_teardown_attribute_exists': callable(getattr(test, 'global_teardown', None))}


def probe_19_group_teardown_after_test_failure():
    """O03: group_teardown runs even if tests fail."""
    config = config_parser.TestRunConfig()
    config.controller_configs = {'AndroidDevice': [{'serial': 'abc'}]}
    config.log_path = tempfile.mkdtemp()
    
    class TestClass(base_test.BaseTestClass):
        def __init__(self, configs):
            super().__init__(configs)
            self.group_teardown_ran = False
        
        def group_teardown(self, devices):
            self.group_teardown_ran = True
        
        def test_failing(self):
            raise Exception('test failed')
    
    test = TestClass(config)
    return {'has_group_teardown': hasattr(test, 'group_teardown'),
            'group_teardown_callable': callable(getattr(test, 'group_teardown', None))}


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
