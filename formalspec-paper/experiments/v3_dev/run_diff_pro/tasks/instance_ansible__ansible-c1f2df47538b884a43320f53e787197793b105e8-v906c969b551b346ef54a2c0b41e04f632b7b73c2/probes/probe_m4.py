import sys
import os
from unittest.mock import Mock, patch

def probe_01_module_exists():
    """O01: Check if the module file exists and can be imported."""
    try:
        import lib.ansible.modules.network.f5.bigip_message_routing_route
        return True
    except ImportError:
        return False

def probe_02_argument_spec():
    """O02: Check that argument_spec defines required parameters with correct types and defaults."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        return {
            'name_required': 'name' in spec.argument_spec and spec.argument_spec['name'].get('required'),
            'state_default': spec.argument_spec.get('state', {}).get('default') == 'present',
            'partition_default': spec.argument_spec.get('partition', {}).get('default') == 'Common',
            'peer_selection_mode_choices': spec.argument_spec.get('peer_selection_mode', {}).get('choices') == ['ratio', 'sequential'],
            'state_choices': spec.argument_spec.get('state', {}).get('choices') == ['present', 'absent']
        }
    except (ImportError, AttributeError):
        return {'error': 'ArgumentSpec not found'}

def probe_03_peers_normalization():
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test peers normalization with partition."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        # Test with simple peer list and Common partition
        params = {'peers': ['peer1', 'peer2'], 'partition': 'Common'}
        mp = ModuleParameters(params=params)
        # Access peers property to trigger normalization
        peers = getattr(mp, 'peers', None)
        return {'peers': peers}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_04_parameter_exposure():
    """O04: Check that normalized values for name, partition, description, etc. are exposed."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {
            'name': 'test_route',
            'partition': 'MyPartition',
            'description': 'Test desc',
            'src_address': '10.0.0.1',
            'dst_address': '10.0.0.2',
            'peer_selection_mode': 'ratio',
            'peers': ['p1', 'p2']
        }
        mp = ModuleParameters(params=params)
        return {
            'name': getattr(mp, 'name', None),
            'partition': getattr(mp, 'partition', None),
            'description': getattr(mp, 'description', None),
            'src_address': getattr(mp, 'src_address', None),
            'dst_address': getattr(mp, 'dst_address', None),
            'peer_selection_mode': getattr(mp, 'peer_selection_mode', None),
            'peers': getattr(mp, 'peers', None)
        }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_05_parameter_classes():
    """O05: Verify ModuleParameters and ApiParameters classes exist and have consistent field mappings."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters, ApiParameters
        # Check both classes exist
        module_exists = hasattr(ModuleParameters, '__init__')
        api_exists = hasattr(ApiParameters, '__init__')
        
        # Test basic instantiation
        mp = ModuleParameters(params={'name': 'test'})
        ap = ApiParameters(params={'name': 'test'})
        
        # Check they expose same fields
        fields = ['name', 'partition', 'description', 'src_address', 'dst_address', 'peer_selection_mode', 'peers']
        mp_fields = {f: getattr(mp, f, None) for f in fields}
        ap_fields = {f: getattr(ap, f, None) for f in fields}
        
        return {
            'module_exists': module_exists,
            'api_exists': api_exists,
            'mp_fields': mp_fields,
            'ap_fields': ap_fields
        }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_06_difference_logic():
    """O06 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test difference detection for description, src_address, dst_address, peers."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import Difference, ModuleParameters, ApiParameters
        
        # Create want and have with differences
        want_params = {'description': 'new desc', 'src_address': '1.1.1.1', 'dst_address': '2.2.2.2', 'peers': ['p1', 'p2']}
        have_params = {'description': 'old desc', 'src_address': '1.1.1.1', 'dst_address': '3.3.3.3', 'peers': ['p1']}
        
        want = ModuleParameters(params=want_params)
        have = ApiParameters(params=have_params)
        
        diff = Difference(want=want, have=have)
        
        # Test individual comparison methods
        desc_diff = getattr(diff, 'description', lambda: None)()
        src_diff = getattr(diff, 'src_address', lambda: None)()
        dst_diff = getattr(diff, 'dst_address', lambda: None)()
        peers_diff = getattr(diff, 'peers', lambda: None)()
        
        return {
            'description_diff': desc_diff,
            'src_address_diff': src_diff,
            'dst_address_diff': dst_diff,
            'peers_diff': peers_diff
        }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_07_present_nonexistent():
    """O07: Test state=present when route does not exist - should return changed=True."""
    try:
        # Mock the manager to simulate non-existent route
        with patch('lib.ansible.modules.network.f5.bigip_message_routing_route.BaseManager.exists') as mock_exists:
            mock_exists.return_value = False
            
            from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleManager
            # Create a minimal mock module
            mock_module = Mock()
            mock_module.params = {
                'name': 'test_route',
                'state': 'present',
                'partition': 'Common'
            }
            
            mm = ModuleManager(module=mock_module)
            result = mm.exec_module()
            
            return {
                'changed': result.get('changed'),
                'name': result.get('name'),
                'state': result.get('state')
            }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_08_present_update():
    """O08 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test state=present when route exists but differs - should return changed=True."""
    try:
        # Mock the manager to simulate existing route with differences
        with patch('lib.ansible.modules.network.f5.bigip_message_routing_route.BaseManager.exists') as mock_exists, \
             patch('lib.ansible.modules.network.f5.bigip_message_routing_route.BaseManager.read_current_from_device') as mock_read:
            
            mock_exists.return_value = True
            
            # Mock current state
            from lib.ansible.modules.network.f5.bigip_message_routing_route import ApiParameters
            mock_read.return_value = ApiParameters(params={
                'description': 'old desc',
                'src_address': '1.1.1.1',
                'dst_address': '2.2.2.2',
                'peers': ['p1']
            })
            
            from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleManager
            mock_module = Mock()
            mock_module.params = {
                'name': 'test_route',
                'state': 'present',
                'partition': 'Common',
                'description': 'new desc',
                'peers': ['p1', 'p2']
            }
            
            mm = ModuleManager(module=mock_module)
            result = mm.exec_module()
            
            return {
                'changed': result.get('changed'),
                'description': result.get('description'),
                'peers': result.get('peers')
            }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_09_result_inclusion():
    """O09: Test that result dictionary includes description, src_address, dst_address, peer_selection_mode, and peers when provided or changed."""
    try:
        # Mock to simulate a change scenario
        with patch('lib.ansible.modules.network.f5.bigip_message_routing_route.BaseManager.exists') as mock_exists, \
             patch('lib.ansible.modules.network.f5.bigip_message_routing_route.BaseManager.read_current_from_device') as mock_read:
            
            mock_exists.return_value = True
            from lib.ansible.modules.network.f5.bigip_message_routing_route import ApiParameters
            mock_read.return_value = ApiParameters(params={'description': 'old'})
            
            from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleManager
            mock_module = Mock()
            mock_module.params = {
                'name': 'test_route',
                'state': 'present',
                'description': 'new desc',
                'src_address': '1.1.1.1',
                'dst_address': '2.2.2.2',
                'peer_selection_mode': 'ratio',
                'peers': ['p1', 'p2']
            }
            
            mm = ModuleManager(module=mock_module)
            result = mm.exec_module()
            
            # Check which fields are present in result
            return {
                'description_in_result': 'description' in result,
                'src_address_in_result': 'src_address' in result,
                'dst_address_in_result': 'dst_address' in result,
                'peer_selection_mode_in_result': 'peer_selection_mode' in result,
                'peers_in_result': 'peers' in result,
                'result_keys': list(result.keys())
            }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_10_preserve_f5_utils_import():
    """PRESERVE: Check that f5_utils.py is still importable and has expected functions."""
    try:
        from lib.ansible.module_utils.f5_utils import fq_name, fq_list_names, f5_argument_spec
        return {
            'fq_name_exists': callable(fq_name),
            'fq_list_names_exists': callable(fq_list_names),
            'f5_argument_spec_exists': callable(f5_argument_spec)
        }
    except (ImportError, AttributeError) as e:
        return {'error': str(e)}

def probe_11_preserve_compare_module():
    """PRESERVE: Check that compare.py module is still importable and has expected functions."""
    try:
        from lib.ansible.module_utils.network.f5.compare import cmp_simple_list, cmp_str_with_none
        return {
            'cmp_simple_list_exists': callable(cmp_simple_list),
            'cmp_str_with_none_exists': callable(cmp_str_with_none)
        }
    except (ImportError, AttributeError) as e:
        return {'error': str(e)}

def probe_12_preserve_dns_nameserver():
    """PRESERVE: Check that bigip_dns_nameserver.py is still importable and has expected classes."""
    try:
        from lib.ansible.modules.network.f5.bigip_dns_nameserver import Parameters, ApiParameters, ModuleParameters
        return {
            'dns_parameters_exists': hasattr(Parameters, '__init__'),
            'dns_api_parameters_exists': hasattr(ApiParameters, '__init__'),
            'dns_module_parameters_exists': hasattr(ModuleParameters, '__init__')
        }
    except (ImportError, AttributeError) as e:
        return {'error': str(e)}

def probe_13_peers_empty_list():
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test peers normalization with empty list."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {'peers': [], 'partition': 'Common'}
        mp = ModuleParameters(params=params)
        peers = getattr(mp, 'peers', None)
        return {'peers': peers}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_14_peers_none():
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test peers normalization with None."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {'peers': None, 'partition': 'Common'}
        mp = ModuleParameters(params=params)
        peers = getattr(mp, 'peers', None)
        return {'peers': peers}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_15_peer_selection_mode_default():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test peer_selection_mode default value."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        default = spec.argument_spec.get('peer_selection_mode', {}).get('default')
        choices = spec.argument_spec.get('peer_selection_mode', {}).get('choices')
        return {
            'default': default,
            'choices': choices
        }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_16_state_default():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test state parameter default value."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        default = spec.argument_spec.get('state', {}).get('default')
        return {'default': default}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_17_partition_default():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test partition parameter default value."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        default = spec.argument_spec.get('partition', {}).get('default')
        return {'default': default}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_18_peers_single_string():
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test peers normalization with single string (not list)."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        # Some patches might handle single string differently than list
        params = {'peers': 'single_peer', 'partition': 'Common'}
        mp = ModuleParameters(params=params)
        peers = getattr(mp, 'peers', None)
        return {'peers': peers}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_19_absent_state():
    """O07/O08 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test state=absent behavior."""
    try:
        with patch('lib.ansible.modules.network.f5.bigip_message_routing_route.BaseManager.exists') as mock_exists:
            mock_exists.return_value = True
            
            from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleManager
            mock_module = Mock()
            mock_module.params = {
                'name': 'test_route',
                'state': 'absent',
                'partition': 'Common'
            }
            
            mm = ModuleManager(module=mock_module)
            result = mm.exec_module()
            
            return {
                'changed': result.get('changed'),
                'state': result.get('state')
            }
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}

def probe_20_description_none():
    """O04 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test description=None handling."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {'description': None, 'partition': 'Common'}
        mp = ModuleParameters(params=params)
        description = getattr(mp, 'description', None)
        return {'description': description}
    except (ImportError, AttributeError, Exception) as e:
        return {'error': str(e)}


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
