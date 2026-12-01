def probe_01_command_module_exists():
    """PRESERVE: eric_eccli_command module file is present and importable"""
    try:
        import lib.ansible.modules.network.eric_eccli.eric_eccli_command
        return True
    except ImportError:
        return False

def probe_02_utils_module_exists():
    """PRESERVE: eric_eccli utils module file is present and importable"""
    try:
        import lib.ansible.module_utils.network.eric_eccli.eric_eccli
        return True
    except ImportError:
        return False

def probe_03_cliconf_plugin_exists():
    """PRESERVE: eric_eccli cliconf plugin file is present and importable"""
    try:
        import lib.ansible.plugins.cliconf.eric_eccli
        return True
    except ImportError:
        return False

def probe_04_terminal_plugin_exists():
    """PRESERVE: eric_eccli terminal plugin file is present and importable"""
    try:
        import lib.ansible.plugins.terminal.eric_eccli
        return True
    except ImportError:
        return False

def probe_05_get_connection_function_signature():
    """O07: get_connection function exists with expected signature in utils module"""
    try:
        from lib.ansible.module_utils.network.eric_eccli.eric_eccli import get_connection
        import inspect
        sig = inspect.signature(get_connection)
        params = list(sig.parameters.keys())
        return {'has_module_param': 'module' in params, 'returns_value': sig.return_annotation != inspect.Signature.empty}
    except (ImportError, AttributeError):
        return {'has_module_param': False, 'returns_value': False}

def probe_06_get_capabilities_function_signature():
    """O09: get_capabilities function exists with expected signature in utils module"""
    try:
        from lib.ansible.module_utils.network.eric_eccli.eric_eccli import get_capabilities
        import inspect
        sig = inspect.signature(get_capabilities)
        params = list(sig.parameters.keys())
        return {'has_module_param': 'module' in params, 'returns_dict': sig.return_annotation in (dict, inspect.Signature.empty)}
    except (ImportError, AttributeError):
        return {'has_module_param': False, 'returns_dict': False}

def probe_07_run_commands_function_signature():
    """O01: run_commands function exists with expected signature in utils module"""
    try:
        from lib.ansible.module_utils.network.eric_eccli.eric_eccli import run_commands
        import inspect
        sig = inspect.signature(run_commands)
        params = list(sig.parameters.keys())
        return {
            'has_module_and_commands': 'module' in params and 'commands' in params,
            'has_check_rc_default': 'check_rc' in params and sig.parameters['check_rc'].default is True
        }
    except (ImportError, AttributeError):
        return {'has_module_and_commands': False, 'has_check_rc_default': False}

def probe_08_main_function_exists():
    """O01: main function exists as entrypoint in command module"""
    try:
        from lib.ansible.modules.network.eric_eccli.eric_eccli_command import main
        return callable(main)
    except (ImportError, AttributeError):
        return False

def probe_09_cliconf_class_exists():
    """O09: Cliconf class exists in cliconf plugin with expected methods"""
    try:
        from lib.ansible.plugins.cliconf.eric_eccli import Cliconf
        methods = [m for m in dir(Cliconf) if not m.startswith('_')]
        return {
            'has_get': 'get' in methods,
            'has_run_commands': 'run_commands' in methods,
            'has_get_capabilities': 'get_capabilities' in methods,
            'has_get_device_info': 'get_device_info' in methods
        }
    except (ImportError, AttributeError):
        return {'has_get': False, 'has_run_commands': False, 'has_get_capabilities': False, 'has_get_device_info': False}

def probe_10_terminal_class_exists():
    """O08: TerminalModule class exists in terminal plugin with expected structure"""
    try:
        from lib.ansible.plugins.terminal.eric_eccli import TerminalModule
        # Check for required attributes or methods that define prompt/error handling
        attrs = [a for a in dir(TerminalModule) if not a.startswith('_')]
        return {
            'has_prompt_regex': hasattr(TerminalModule, 'terminal_stdout_re'),
            'has_error_regex': hasattr(TerminalModule, 'terminal_stderr_re'),
            'has_setup_method': 'on_open_shell' in attrs or 'on_open_shell' in dir(TerminalModule)
        }
    except (ImportError, AttributeError):
        return {'has_prompt_regex': False, 'has_error_regex': False, 'has_setup_method': False}

def probe_11_run_commands_empty_list():
    """O01: run_commands accepts empty commands list and returns empty list"""
    try:
        from lib.ansible.module_utils.network.eric_eccli.eric_eccli import run_commands
        # Mock minimal module-like object
        class MockModule:
            pass
        mock_module = MockModule()
        result = run_commands(mock_module, [])
        return type(result) == list and len(result) == 0
    except (ImportError, AttributeError, TypeError, Exception):
        return 'exception'

def probe_12_wait_for_parameter_acceptance():
    """O02: eric_eccli_command module accepts wait_for parameter (structural check)"""
    try:
        from lib.ansible.modules.network.eric_eccli.eric_eccli_command import main
        # Inspect module argument spec via module's internal structure if available
        # Since we can't instantiate without Ansible context, check for param presence in module source
        import inspect
        import ast
        src = inspect.getsource(main)
        tree = ast.parse(src)
        # Look for wait_for in argument parsing logic (simplified heuristic)
        return 'wait_for' in src or 'wait_for=' in src
    except (ImportError, AttributeError, SyntaxError, OSError):
        return False

def probe_13_match_parameter_values():
    """O04: eric_eccli_command module accepts 'all' and 'any' for match parameter"""
    try:
        from lib.ansible.modules.network.eric_eccli.eric_eccli_command import main
        import inspect
        import ast
        src = inspect.getsource(main)
        return "'all'" in src and "'any'" in src
    except (ImportError, AttributeError, SyntaxError, OSError):
        return False

def probe_14_retries_interval_defaults():
    """O03: eric_eccli_command module defines retries=10 and interval=1 as defaults"""
    try:
        from lib.ansible.modules.network.eric_eccli.eric_eccli_command import main
        import inspect
        import ast
        src = inspect.getsource(main)
        return 'retries=10' in src and 'interval=1' in src
    except (ImportError, AttributeError, SyntaxError, OSError):
        return False

def probe_15_check_mode_warning_on_config():
    """O05: eric_eccli_command module detects config commands in check mode and issues warning"""
    try:
        from lib.ansible.modules.network.eric_eccli.eric_eccli_command import main
        import inspect
        import ast
        src = inspect.getsource(main)
        return 'check_mode' in src and 'warning' in src.lower()
    except (ImportError, AttributeError, SyntaxError, OSError):
        return False

def probe_16_get_capabilities_returns_json_string():
    """O09: get_capabilities returns JSON string (capability reporting contract)"""
    try:
        from lib.ansible.module_utils.network.eric_eccli.eric_eccli import get_capabilities
        # Check return annotation or docstring hint
        import inspect
        sig = inspect.signature(get_capabilities)
        ann = sig.return_annotation
        return ann in (str, inspect.Signature.empty) or 'JSON' in str(ann)
    except (ImportError, AttributeError):
        return False

def probe_17_terminal_setup_raises_on_failure():
    """O08: TerminalModule raises AnsibleConnectionFailure on setup failure (structural)"""
    try:
        from lib.ansible.plugins.terminal.eric_eccli import TerminalModule
        import inspect
        src = inspect.getsource(TerminalModule.on_open_shell)
        return 'AnsibleConnectionFailure' in src or 'raise' in src and 'failure' in src.lower()
    except (ImportError, AttributeError, OSError):
        return False

def probe_18_cliconf_get_device_info_returns_dict():
    """O09: Cliconf.get_device_info returns dict (standard interface)"""
    try:
        from lib.ansible.plugins.cliconf.eric_eccli import Cliconf
        import inspect
        sig = inspect.signature(Cliconf.get_device_info)
        ann = sig.return_annotation
        return ann in (dict, inspect.Signature.empty)
    except (ImportError, AttributeError):
        return False

def probe_19_run_commands_check_rc_default_true():
    """O06: run_commands honors check_rc=True by default for error handling"""
    try:
        from lib.ansible.module_utils.network.eric_eccli.eric_eccli import run_commands
        import inspect
        sig = inspect.signature(run_commands)
        default = sig.parameters['check_rc'].default
        return default is True
    except (ImportError, AttributeError):
        return False

def probe_20_main_returns_stdout_formats():
    """O01: main function produces stdout and stdout_lines in output"""
    try:
        from lib.ansible.modules.network.eric_eccli.eric_eccli_command import main
        import inspect
        src = inspect.getsource(main)
        return 'stdout' in src and 'stdout_lines' in src
    except (ImportError, AttributeError, OSError):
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
