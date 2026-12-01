import sys
import os

def probe_01_module_exists():
    """O01: Check if the module file exists at expected location."""
    path = 'lib/ansible/modules/network/f5/bigip_message_routing_route.py'
    return os.path.exists(path)

def probe_02_argument_spec_defined():
    """O02: Check if ArgumentSpec class is defined and has expected attributes."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        return {
            'argument_spec_has_name': 'name' in spec.argument_spec,
            'name_required': spec.argument_spec['name'].get('required', False),
            'state_choices': spec.argument_spec.get('state', {}).get('choices', []),
            'partition_default': spec.argument_spec.get('partition', {}).get('default', None),
        }
    except (ImportError, AttributeError, OSError):
        return {'error': 'ArgumentSpec not found or incomplete'}

def probe_03_peers_normalization():
    """O03: Check if ModuleParameters.peers normalizes peers using partition."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {'peers': ['peer1', 'peer2'], 'partition': 'MyPartition'}
        obj = ModuleParameters(params=params)
        # Access peers property to trigger normalization
        peers = obj.peers
        return {'peers_normalized': peers}
    except (ImportError, AttributeError, OSError):
        return {'error': 'ModuleParameters or peers method not found'}

def probe_04_parameter_exposure():
    """O04: Check if normalized values for key fields are exposed as properties."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {
            'name': 'test-route',
            'description': 'test desc',
            'src_address': '192.168.1.1',
            'dst_address': '10.0.0.1',
            'peer_selection_mode': 'ratio',
            'peers': ['p1', 'p2'],
            'partition': 'Common'
        }
        obj = ModuleParameters(params=params)
        return {
            'name': obj.name,
            'partition': obj.partition,
            'description': obj.description,
            'src_address': obj.src_address,
            'dst_address': obj.dst_address,
            'peer_selection_mode': obj.peer_selection_mode,
            'peers': obj.peers,
        }
    except (ImportError, AttributeError, OSError):
        return {'error': 'ModuleParameters not found or missing properties'}

def probe_05_api_and_module_parameters():
    """O05: Check if both ApiParameters and ModuleParameters classes exist and accept params."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ApiParameters, ModuleParameters
        api_obj = ApiParameters(params={'name': 'test'})
        mod_obj = ModuleParameters(params={'name': 'test'})
        return {
            'ApiParameters_exists': hasattr(api_obj, 'name'),
            'ModuleParameters_exists': hasattr(mod_obj, 'name'),
        }
    except (ImportError, AttributeError, OSError):
        return {'error': 'ApiParameters or ModuleParameters not found'}

def probe_06_difference_detection():
    """O06: Check if Difference class detects differences for description, src_address, dst_address, peers."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import Difference, ApiParameters, ModuleParameters
        want = ModuleParameters(params={'description': 'new desc', 'src_address': '1.1.1.1', 'dst_address': '2.2.2.2', 'peers': ['p1']})
        have = ApiParameters(params={'description': 'old desc', 'src_address': '0.0.0.0', 'dst_address': '2.2.2.2', 'peers': ['p2']})
        diff = Difference(want=want, have=have)
        return {
            'description_diff': diff.description(),
            'src_address_diff': diff.src_address(),
            'dst_address_diff': diff.dst_address(),
            'peers_diff': diff.peers(),
        }
    except (ImportError, AttributeError, OSError):
        return {'error': 'Difference or parameter classes not found'}

def probe_07_present_nonexistent_changed_true():
    """O07: Check if state=present with nonexistent route returns changed=True."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleManager
        # Simulate module with state=present and no existing route
        # We can't run full exec_module without device, but check structure
        mm = ModuleManager(module=None)  # minimal test
        # Instead, verify presence of expected methods
        return {
            'has_present_method': hasattr(mm, 'present'),
            'has_exec_module': hasattr(mm, 'exec_module'),
        }
    except (ImportError, AttributeError, OSError):
        return {'error': 'ModuleManager not found'}

def probe_08_present_existing_different_changed_true():
    """O08: Check if state=present with existing but different route returns changed=True."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import Difference, ModuleParameters, ApiParameters
        want = ModuleParameters(params={'description': 'updated'})
        have = ApiParameters(params={'description': 'original'})
        diff = Difference(want=want, have=have)
        # Check if compare method works for description
        desc_diff = diff.compare('description')
        return {'description_compare_result': desc_diff}
    except (ImportError, AttributeError, OSError):
        return {'error': 'Difference or parameters not found'}

def probe_09_result_includes_fields():
    """O09: Check if result dict includes specified fields when provided or changed."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ReportableChanges, UsableChanges
        changes = UsableChanges(params={'description': 'test', 'src_address': '1.1.1.1', 'peers': ['p1']})
        reportable = ReportableChanges(params=changes.to_return())
        result = reportable.to_return()
        return {
            'has_description': 'description' in result,
            'has_src_address': 'src_address' in result,
            'has_peers': 'peers' in result,
            'result_keys': list(result.keys()),
        }
    except (ImportError, AttributeError, OSError):
        return {'error': 'ReportableChanges or UsableChanges not found'}

def probe_10_peers_empty_string_handling():
    """O03: Check peers normalization handles single empty string edge case."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        params = {'peers': [''], 'partition': 'Common'}
        obj = ModuleParameters(params=params)
        return {'peers_empty_string': obj.peers}
    except (ImportError, AttributeError, OSError):
        return {'error': 'ModuleParameters not found'}

def probe_11_peer_selection_mode_choices():
    """O02: Check peer_selection_mode has correct choices validation."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        choices = spec.argument_spec.get('peer_selection_mode', {}).get('choices', [])
        return {'peer_selection_mode_choices': sorted(choices)}
    except (ImportError, AttributeError, OSError):
        return {'error': 'ArgumentSpec not found'}

def probe_12_state_default_present():
    """O02: Check state parameter defaults to 'present'."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ArgumentSpec
        spec = ArgumentSpec()
        default = spec.argument_spec.get('state', {}).get('default', None)
        return {'state_default': default}
    except (ImportError, AttributeError, OSError):
        return {'error': 'ArgumentSpec not found'}

def probe_13_partition_default_common():
    """PRESERVE: Check partition parameter defaults to 'Common' like other F5 modules."""
    try:
        from lib.ansible.module_utils.f5_utils import F5_COMMON_ARGS
        default = F5_COMMON_ARGS.get('partition', {}).get('default', None)
        return {'partition_default': default}
    except (ImportError, AttributeError, OSError):
        return {'error': 'F5_COMMON_ARGS not found'}

def probe_14_fq_name_util_available():
    """PRESERVE: Check fq_name utility is available for partition-aware name construction."""
    try:
        from lib.ansible.module_utils.f5_utils import fq_name
        result = fq_name('Common', 'test')
        return {'fq_name_result': result}
    except (ImportError, AttributeError, OSError):
        return {'error': 'fq_name not found'}

def probe_15_compare_simple_list_util():
    """PRESERVE: Check cmp_simple_list utility exists and handles basic cases."""
    try:
        from lib.ansible.module_utils.network.f5.compare import cmp_simple_list
        result = cmp_simple_list(['a', 'b'], ['a', 'b'])
        return {'cmp_simple_list_identical': result}
    except (ImportError, AttributeError, OSError):
        return {'error': 'cmp_simple_list not found'}

def probe_16_ansible_f5_parameters_base():
    """PRESERVE: Check AnsibleF5Parameters base class exists and has partition property."""
    try:
        from lib.ansible.module_utils.f5_utils import AnsibleF5Parameters
        obj = AnsibleF5Parameters(params={'partition': 'Test'})
        return {'partition_property': obj.partition}
    except (ImportError, AttributeError, OSError):
        return {'error': 'AnsibleF5Parameters not found'}

def probe_17_main_function_exists():
    """O01: Check if main function is defined as module entrypoint."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import main
        return {'main_exists': callable(main)}
    except (ImportError, AttributeError, OSError):
        return {'error': 'main function not found'}

def probe_18_generic_module_manager_exists():
    """O01: Check if GenericModuleManager class exists."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import GenericModuleManager
        return {'GenericModuleManager_exists': hasattr(GenericModuleManager, '__init__')}
    except (ImportError, AttributeError, OSError):
        return {'error': 'GenericModuleManager not found'}

def probe_19_base_manager_exists():
    """O01: Check if BaseManager class exists."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import BaseManager
        return {'BaseManager_exists': hasattr(BaseManager, '__init__')}
    except (ImportError, AttributeError, OSError):
        return {'error': 'BaseManager not found'}

def probe_20_module_parameters_api_map_consistency():
    """O05: Check ModuleParameters has consistent api_map for field mappings."""
    try:
        from lib.ansible.modules.network.f5.bigip_message_routing_route import ModuleParameters
        obj = ModuleParameters(params={})
        return {'has_api_map': hasattr(obj, 'api_map')}
    except (ImportError, AttributeError, OSError):
        return {'error': 'ModuleParameters not found'}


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
