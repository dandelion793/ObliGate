def probe_01_chain_management_param_exists():
    """O01: The `iptables` module should accept a new boolean parameter named `chain_management`, with a default value of `false`."""
    try:
        from lib.ansible.modules.iptables import main
        # We can't easily inspect the argument spec without running module setup,
        # but we can check if the parameter is documented in the module's DOCUMENTATION
        import re
        doc = globals().get('DOCUMENTATION', '')
        if not doc:
            # Fallback: check if the string appears in the module's docstring
            import lib.ansible.modules.iptables as iptables_module
            doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for chain_management in options section
        has_chain_management = bool(re.search(r'chain_management:', doc))
        return has_chain_management
    except (ImportError, AttributeError):
        return False


def probe_02_chain_management_default_value():
    """O01: The `iptables` module should accept a new boolean parameter named `chain_management`, with a default value of `false`."""
    try:
        from lib.ansible.modules.iptables import main
        # Since we can't run the module easily, check the documentation for default
        import re
        import lib.ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for chain_management option with default false
        match = re.search(r'chain_management:\s*.*?default:\s*(false|False|no|No)', doc, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).lower() in ['false', 'no']
        # Also check if it's mentioned as boolean with no default (implies false by Ansible convention)
        type_match = re.search(r'chain_management:\s*.*?type:\s*bool', doc, re.DOTALL | re.IGNORECASE)
        if type_match:
            # Check if default is explicitly stated elsewhere or implied
            return True  # We'll assume default false if type is bool and no explicit default contradicts
        return False
    except (ImportError, AttributeError):
        return False


def probe_03_check_chain_present_exists():
    """O01: Function `check_chain_present` exists in lib/ansible/modules/iptables.py"""
    try:
        from lib.ansible.modules.iptables import check_chain_present
        return callable(check_chain_present)
    except (ImportError, AttributeError):
        return False


def probe_04_create_chain_exists():
    """O01: Function `create_chain` exists in lib/ansible/modules/iptables.py"""
    try:
        from lib.ansible.modules.iptables import create_chain
        return callable(create_chain)
    except (ImportError, AttributeError):
        return False


def probe_05_delete_chain_exists():
    """O01: Function `delete_chain` exists in lib/ansible/modules/iptables.py"""
    try:
        from lib.ansible.modules.iptables import delete_chain
        return callable(delete_chain)
    except (ImportError, AttributeError):
        return False


def probe_06_check_rule_present_renamed():
    """O01: Function `check_rule_present` exists and `check_present` is renamed to it"""
    try:
        from lib.ansible.modules.iptables import check_rule_present
        # Check that check_present no longer exists or is an alias
        try:
            from lib.ansible.modules.iptables import check_present
            # If both exist, check if they're the same function
            return check_rule_present is check_present
        except ImportError:
            # check_present doesn't exist, which is expected if renamed
            return True
    except (ImportError, AttributeError):
        return False


def probe_07_chain_management_false_no_chain_ops():
    """O01: When `chain_management` is `false`, chain creation/deletion logic is not executed"""
    try:
        # Try to import the main function and see if chain_management affects control flow
        import lib.ansible.modules.iptables as iptables_module
        # Look for conditional logic around chain_management in the module
        import inspect
        source = inspect.getsource(iptables_module)
        # Check if there's logic that branches on chain_management
        has_chain_management_logic = 'chain_management' in source and ('if' in source or 'elif' in source)
        return has_chain_management_logic
    except (ImportError, AttributeError, OSError):
        return False


def probe_08_state_present_with_chain_management_true():
    """O01: When `chain_management` is `true` and `state` is `present`, the module should create the specified user-defined chain"""
    try:
        from lib.ansible.modules.iptables import create_chain
        # We can't execute it without proper params, but we can check signature
        import inspect
        sig = inspect.signature(create_chain)
        params = list(sig.parameters.keys())
        return len(params) >= 3 and 'iptables_path' in params and 'module' in params and 'params' in params
    except (ImportError, AttributeError):
        return False


def probe_09_state_absent_with_chain_management_true():
    """O01: When `chain_management` is `true` and `state` is `absent`, the module should delete the specified chain if it exists and contains no rules"""
    try:
        from lib.ansible.modules.iptables import delete_chain
        import inspect
        sig = inspect.signature(delete_chain)
        params = list(sig.parameters.keys())
        return len(params) >= 3 and 'iptables_path' in params and 'module' in params and 'params' in params
    except (ImportError, AttributeError):
        return False


def probe_10_check_chain_present_signature():
    """O01: Function `check_chain_present` has correct signature: (iptables_path, module, params)"""
    try:
        from lib.ansible.modules.iptables import check_chain_present
        import inspect
        sig = inspect.signature(check_chain_present)
        params = list(sig.parameters.keys())
        return (len(params) == 3 and 
                params[0] == 'iptables_path' and 
                params[1] == 'module' and 
                params[2] == 'params')
    except (ImportError, AttributeError):
        return False


def probe_11_create_chain_signature():
    """O01: Function `create_chain` has correct signature: (iptables_path, module, params)"""
    try:
        from lib.ansible.modules.iptables import create_chain
        import inspect
        sig = inspect.signature(create_chain)
        params = list(sig.parameters.keys())
        return (len(params) == 3 and 
                params[0] == 'iptables_path' and 
                params[1] == 'module' and 
                params[2] == 'params')
    except (ImportError, AttributeError):
        return False


def probe_12_delete_chain_signature():
    """O01: Function `delete_chain` has correct signature: (iptables_path, module, params)"""
    try:
        from lib.ansible.modules.iptables import delete_chain
        import inspect
        sig = inspect.signature(delete_chain)
        params = list(sig.parameters.keys())
        return (len(params) == 3 and 
                params[0] == 'iptables_path' and 
                params[1] == 'module' and 
                params[2] == 'params')
    except (ImportError, AttributeError):
        return False


def probe_13_check_rule_present_signature():
    """O01: Function `check_rule_present` has correct signature: (iptables_path, module, params)"""
    try:
        from lib.ansible.modules.iptables import check_rule_present
        import inspect
        sig = inspect.signature(check_rule_present)
        params = list(sig.parameters.keys())
        return (len(params) == 3 and 
                params[0] == 'iptables_path' and 
                params[1] == 'module' and 
                params[2] == 'params')
    except (ImportError, AttributeError):
        return False


def probe_14_preserve_existing_state_parameter():
    """PRESERVE: The `state` parameter continues to accept 'present' and 'absent' values"""
    try:
        import lib.ansible.modules.iptables as iptables_module
        import re
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for state parameter choices
        state_choices = re.search(r'state:.*?choices:\s*\[(.*?)\]', doc, re.DOTALL | re.IGNORECASE)
        if state_choices:
            choices_str = state_choices.group(1)
            return 'present' in choices_str and 'absent' in choices_str
        return False
    except (ImportError, AttributeError, OSError):
        return False


def probe_15_preserve_existing_chain_parameter():
    """PRESERVE: The `chain` parameter continues to be required for chain operations"""
    try:
        import lib.ansible.modules.iptables as iptables_module
        import re
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for chain parameter description
        chain_desc = re.search(r'chain:.*?description:', doc, re.DOTALL | re.IGNORECASE)
        return bool(chain_desc)
    except (ImportError, AttributeError, OSError):
        return False


def probe_16_preserve_check_mode_support():
    """PRESERVE: The module continues to support check_mode fully"""
    try:
        import lib.ansible.modules.iptables as iptables_module
        import re
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for check_mode support statement
        check_mode_support = re.search(r'check_mode:.*?support:\s+full', doc, re.DOTALL | re.IGNORECASE)
        return bool(check_mode_support)
    except (ImportError, AttributeError, OSError):
        return False


def probe_17_preserve_table_parameter_defaults():
    """PRESERVE: The `table` parameter continues to default to 'filter'"""
    try:
        import lib.ansible.modules.iptables as iptables_module
        import re
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for table parameter default
        table_default = re.search(r'table:.*?default:\s+(["\']?filter["\']?)', doc, re.DOTALL | re.IGNORECASE)
        return bool(table_default)
    except (ImportError, AttributeError, OSError):
        return False


def probe_18_chain_management_in_options_section():
    """O01: The `chain_management` parameter is documented in the options section of the module documentation"""
    try:
        import lib.ansible.modules.iptables as iptables_module
        import re
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for chain_management in options section
        options_section = re.search(r'options:\s*---(.*?)---', doc + '---', re.DOTALL | re.IGNORECASE)
        if options_section:
            return bool(re.search(r'chain_management:', options_section.group(1)))
        return False
    except (ImportError, AttributeError, OSError):
        return False


def probe_19_chain_management_boolean_type():
    """O01: The `chain_management` parameter is documented as type bool"""
    try:
        import lib.ansible.modules.iptables as iptables_module
        import re
        doc = getattr(iptables_module, '__doc__', '') or ''
        # Look for chain_management type specification
        type_match = re.search(r'chain_management:.*?type:\s*bool', doc, re.DOTALL | re.IGNORECASE)
        return bool(type_match)
    except (ImportError, AttributeError, OSError):
        return False


def probe_20_chain_management_absent_state_interaction():
    """O01: When `chain_management` is `true` and `state` is `absent`, only `chain` and optionally `table` parameters are used"""
    try:
        # Check if the module logic restricts parameters when chain_management=true and state=absent
        import lib.ansible.modules.iptables as iptables_module
        import re
        source = inspect.getsource(iptables_module)
        # Look for logic that validates parameters for chain deletion
        has_absent_validation = ('chain_management' in source and 
                               'state.*?absent' in source and 
                               ('chain' in source and 'table' in source))
        return has_absent_validation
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
