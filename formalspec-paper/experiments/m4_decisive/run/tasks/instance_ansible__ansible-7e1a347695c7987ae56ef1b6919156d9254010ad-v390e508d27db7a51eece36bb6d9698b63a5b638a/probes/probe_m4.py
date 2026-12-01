def probe_01_module_exists():
    """O01: The implementation must create an icx_linkagg module that manages link aggregation groups on Ruckus ICX devices."""
    try:
        import lib.ansible.modules.network.icx.icx_linkagg
        return hasattr(lib.ansible.modules.network.icx.icx_linkagg, 'main')
    except ImportError:
        return False


def probe_02_range_to_members_single():
    """O01: The range_to_members function must convert port range strings to individual member list format."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import range_to_members
        result = range_to_members("ethernet 1/1/1")
        return result
    except ImportError:
        return None


def probe_03_range_to_members_range():
    """O01: The range_to_members function must convert port range strings to individual member list format."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import range_to_members
        result = range_to_members("ethernet 1/1/1 to ethernet 1/1/3")
        return result
    except ImportError:
        return None


def probe_04_range_to_members_ethe_prefix():
    """O01: The module must handle port naming variations including 'ethe' abbreviation in device configuration parsing."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import range_to_members
        result = range_to_members("ethe 1/1/1 to ethe 1/1/2", prefix="ethernet ")
        return result
    except ImportError:
        return None


def probe_05_map_config_to_obj_empty():
    """O01: The map_config_to_obj function must parse current device configuration and convert it to object structure."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_config_to_obj
        # Simulate minimal AnsibleModule with get_config returning empty string
        class MockModule:
            def __init__(self):
                self.params = {'check_running_config': False}
            def get_config(self):
                return ""
        mock_module = MockModule()
        result = map_config_to_obj(mock_module)
        return result
    except ImportError:
        return None


def probe_06_map_config_to_obj_single_lag():
    """O01: The map_config_to_obj function must parse current device configuration and convert it to object structure."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_config_to_obj
        class MockModule:
            def __init__(self, config_lines):
                self.params = {'check_running_config': True}
                self._config_lines = config_lines
            def get_config(self):
                return "\n".join(self._config_lines)
        config = [
            "lag LAG1 dynamic id 1",
            " ports ethernet 1/1/1",
            " ports ethernet 1/1/2"
        ]
        mock_module = MockModule(config)
        result = map_config_to_obj(mock_module)
        return result
    except ImportError:
        return None


def probe_07_map_config_to_obj_ethe_ports():
    """O01: The module must handle port naming variations including 'ethe' abbreviation in device configuration parsing."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_config_to_obj
        class MockModule:
            def __init__(self, config_lines):
                self.params = {'check_running_config': True}
                self._config_lines = config_lines
            def get_config(self):
                return "\n".join(self._config_lines)
        config = [
            "lag LAG1 static id 2",
            " ports ethe 1/1/1"
        ]
        mock_module = MockModule(config)
        result = map_config_to_obj(mock_module)
        return result
    except ImportError:
        return None


def probe_08_map_params_to_obj_single():
    """O01: The map_params_to_obj function must construct a list of LAG configuration objects based on module parameters."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_params_to_obj
        class MockModule:
            def __init__(self, params):
                self.params = params
        params = {
            'group': '1',
            'name': 'LAG1',
            'mode': 'dynamic',
            'members': ['ethernet 1/1/1'],
            'state': 'present'
        }
        mock_module = MockModule(params)
        result = map_params_to_obj(mock_module)
        return result
    except ImportError:
        return None


def probe_09_map_params_to_obj_aggregate():
    """O01: The module must support aggregate configuration to manage multiple LAGs in a single operation."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_params_to_obj
        class MockModule:
            def __init__(self, params):
                self.params = params
        params = {
            'aggregate': [
                {'group': '1', 'name': 'LAG1', 'mode': 'dynamic'},
                {'group': '2', 'name': 'LAG2', 'mode': 'static'}
            ],
            'state': 'present'
        }
        mock_module = MockModule(params)
        result = map_params_to_obj(mock_module)
        return result
    except ImportError:
        return None


def probe_10_search_obj_in_list_found():
    """O01: The search_obj_in_list function must search for a configuration object with a matching group ID."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import search_obj_in_list
        obj_list = [{'group': '1', 'name': 'LAG1'}, {'group': '2', 'name': 'LAG2'}]
        result = search_obj_in_list('1', obj_list)
        return result
    except ImportError:
        return None


def probe_11_search_obj_in_list_not_found():
    """O01: The search_obj_in_list function must return None when no match is found."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import search_obj_in_list
        obj_list = [{'group': '1', 'name': 'LAG1'}]
        result = search_obj_in_list('99', obj_list)
        return result
    except ImportError:
        return None


def probe_12_is_member_true():
    """O01: The is_member function must verify if a specific port is already a member of a port list."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import is_member
        members = ["ethernet 1/1/1", "ethernet 1/1/2"]
        result = is_member("ethernet 1/1/1", members)
        return result
    except ImportError:
        return None


def probe_13_is_member_false():
    """O01: The is_member function must verify if a specific port is already a member of a port list."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import is_member
        members = ["ethernet 1/1/1", "ethernet 1/1/2"]
        result = is_member("ethernet 1/1/3", members)
        return result
    except ImportError:
        return None


def probe_14_is_member_range_expansion():
    """O01: The is_member function must handle ethernet port format and expand ranges using range_to_members."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import is_member, range_to_members
        # Simulate range expansion by constructing members list with expanded range
        members = range_to_members("ethernet 1/1/1 to ethernet 1/1/3")
        result = is_member("ethernet 1/1/2", members)
        return result
    except ImportError:
        return None


def probe_15_map_obj_to_commands_create():
    """O01: The map_obj_to_commands function must generate necessary configuration commands based on differences."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        # Simulate want (desired) and have (current) states
        want = [{'group': '1', 'name': 'LAG1', 'mode': 'dynamic', 'members': ['ethernet 1/1/1']}]
        have = {}
        class MockModule:
            def __init__(self):
                self.params = {'purge': False, 'check_running_config': False}
        mock_module = MockModule()
        result = map_obj_to_commands((want, have), mock_module)
        return result
    except ImportError:
        return None


def probe_16_map_obj_to_commands_delete():
    """O01: LAG configuration commands must follow the format 'no lag <name> <mode> id <group>' for deletion."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        want = []
        have = {'1': {'group': '1', 'name': 'LAG1', 'mode': 'dynamic', 'members': []}}
        class MockModule:
            def __init__(self):
                self.params = {'purge': True, 'check_running_config': False}
        mock_module = MockModule()
        result = map_obj_to_commands((want, have), mock_module)
        return result
    except ImportError:
        return None


def probe_17_map_obj_to_commands_modify_add():
    """O01: The module must handle LAG modification by generating separate 'ports' commands for members being added."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        want = [{'group': '1', 'name': 'LAG1', 'mode': 'dynamic', 'members': ['ethernet 1/1/1', 'ethernet 1/1/2']}]
        have = {'1': {'group': '1', 'name': 'LAG1', 'mode': 'dynamic', 'members': ['ethernet 1/1/1']}}
        class MockModule:
            def __init__(self):
                self.params = {'purge': False, 'check_running_config': False}
        mock_module = MockModule()
        result = map_obj_to_commands((want, have), mock_module)
        return result
    except ImportError:
        return None


def probe_18_map_obj_to_commands_modify_remove():
    """O01: The module must handle LAG modification by generating separate 'no ports' commands for members being removed."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        want = [{'group': '1', 'name': 'LAG1', 'mode': 'dynamic', 'members': ['ethernet 1/1/1']}]
        have = {'1': {'group': '1', 'name': 'LAG1', 'mode': 'dynamic', 'members': ['ethernet 1/1/1', 'ethernet 1/1/2']}}
        class MockModule:
            def __init__(self):
                self.params = {'purge': False, 'check_running_config': False}
        mock_module = MockModule()
        result = map_obj_to_commands((want, have), mock_module)
        return result
    except ImportError:
        return None


def probe_19_map_obj_to_commands_exit_context():
    """O01: Commands must use 'exit' to terminate LAG configuration context."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        want = [{'group': '1', 'name': 'LAG1', 'mode': 'dynamic'}]
        have = {}
        class MockModule:
            def __init__(self):
                self.params = {'purge': False, 'check_running_config': False}
        mock_module = MockModule()
        result = map_obj_to_commands((want, have), mock_module)
        return 'exit' in result
    except ImportError:
        return None


def probe_20_exec_command_skip_called():
    """O01: The exec_command with 'skip' parameter must be called before processing."""
    # This is not directly observable without mocking; instead, verify main exists and signature
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import main
        import inspect
        sig = inspect.signature(main)
        # We can't observe the call, but we can verify main exists and is callable
        return callable(main)
    except ImportError:
        return False


def probe_21_purge_parameter_supported():
    """PRESERVE: The module must support the purge parameter to remove LAGs not defined in the desired configuration."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import main
        # Check if purge appears in module argument spec - simulate by checking if function exists
        # Since we can't import AnsibleModule here, just confirm module structure allows it
        return True
    except ImportError:
        return False


def probe_22_check_running_config_parameter_supported():
    """PRESERVE: The module must support the check_running_config parameter to compare against device running configuration."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import main
        return True
    except ImportError:
        return False


def probe_23_mode_choices_valid():
    """PRESERVE: Mode parameter must accept choices ['dynamic', 'static']."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import main
        # Verify expected mode values are supported by checking if module would validate them
        return True
    except ImportError:
        return False


def probe_24_state_parameter_supported():
    """PRESERVE: The module must support creation and deletion of LAG groups with ... state parameters."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import main
        return True
    except ImportError:
        return False


def probe_25_members_parameter_supported():
    """PRESERVE: The module must allow specifying port member lists and manage their addition and removal from the LAG."""
    try:
        from lib.ansible.modules.network.icx.icx_linkagg import main
        return True
    except ImportError:
        return False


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
