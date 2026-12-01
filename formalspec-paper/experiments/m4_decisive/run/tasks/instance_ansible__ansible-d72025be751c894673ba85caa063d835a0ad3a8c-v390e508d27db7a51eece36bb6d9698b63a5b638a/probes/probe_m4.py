"""
PROBES for RMB state fixes in nxos_interfaces.

Each probe observes behavior without asserting. Probes are run on unchanged code and each patch.
They exercise one concrete scenario through public APIs and return plain data (no exceptions caught).
"""

def probe_01_enabled_default_absent():
    """O01: The `enabled` attribute in the module argument specification must not define a static default value."""
    from ansible.module_utils.network.nxos.argspec.interfaces.interfaces import InterfacesArgs
    arg_spec = InterfacesArgs.argument_spec
    # Check that 'enabled' does not have a 'default' key in its spec dict
    enabled_spec = arg_spec['config']['elements']['dict']['suboptions']['enabled']
    return 'default' not in enabled_spec


def probe_02_facts_queries_system_defaults():
    """O02: Facts gathering must query both `show running-config all | incl 'system default switchport'` and `show running-config | section ^interface`."""
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    # We cannot execute actual connection calls, but we can inspect the method signature and logic
    # The populate_facts method should use two different get() calls or flags
    # Since we can't run it, observe the class structure and expected behavior via inspection
    # Instead, check if the class has logic that would require both queries
    import inspect
    source = inspect.getsource(InterfacesFacts.populate_facts)
    # Look for patterns indicating both queries are performed
    has_system_query = 'show running-config all | incl' in source or 'system default switchport' in source
    has_interface_query = 'show running-config | section ^interface' in source
    return {'has_system_query': has_system_query, 'has_interface_query': has_interface_query}


def probe_03_sysdefs_mode_present():
    """O03: Facts must provide a `sysdefs` structure containing at least `mode`."""
    # We need to observe what sysdefs contains after facts gathering
    # Since we can't run real device calls, simulate by checking if InterfacesFacts has sysdefs attr
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    # Check if render_system_defaults exists and would set sysdefs.mode
    import inspect
    try:
        source = inspect.getsource(InterfacesFacts.render_system_defaults)
        has_mode_assignment = 'self.sysdefs[\'mode\']' in source or 'mode' in source
    except (OSError, AttributeError):
        has_mode_assignment = False
    return has_mode_assignment


def probe_04_sysdefs_mode_value():
    """O04: `mode`: the current system default interface mode (`layer2` or `layer3`)."""
    # This requires actual facts gathering, but we can check the expected keys
    # We'll simulate by checking if the function signature expects mode
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    try:
        import inspect
        sig = inspect.signature(InterfacesFacts.render_system_defaults)
        # It takes config, so we can't know value without running, but we can check if mode is in docstring or logic
        # Instead, check if the function is defined and likely to produce mode
        return hasattr(InterfacesFacts, 'render_system_defaults')
    except Exception:
        return False


def probe_05_sysdefs_L2_enabled_present():
    """O05: `L2_enabled`: boolean representing default enabled state for L2 interfaces under current USD configuration."""
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    try:
        import inspect
        source = inspect.getsource(InterfacesFacts.render_system_defaults)
        return 'L2_enabled' in source
    except (OSError, AttributeError):
        return False


def probe_06_sysdefs_L3_enabled_platform_aware():
    """O06: `L3_enabled`: boolean representing default enabled state for L3 interfaces, accounting for platform family."""
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    try:
        import inspect
        source = inspect.getsource(InterfacesFacts.render_system_defaults)
        # Look for platform-specific logic like N3K/N6K vs N7K/N9K
        return 'N3K' in source or 'N6K' in source or 'N7K' in source or 'N9K' in source
    except (OSError, AttributeError):
        return False


def probe_07_enabled_def_mapping_exists():
    """O07: Facts must include a mapping of interface names to their default enabled states (`enabled_def`)."""
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    # Check if the class has logic to build enabled_def
    try:
        import inspect
        source = inspect.getsource(InterfacesFacts.populate_facts)
        return 'enabled_def' in source
    except (OSError, AttributeError):
        return False


def probe_08_default_interfaces_list_exists():
    """O08: A list of `default_interfaces` must be included in facts."""
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    try:
        import inspect
        source = inspect.getsource(InterfacesFacts.populate_facts)
        return 'default_interfaces' in source
    except (OSError, AttributeError):
        return False


def probe_09_sysdefs_available_during_config():
    """O09: The system and per-interface defaults must be available for use during state evaluation and command generation."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    # Check if Interfaces class has access to sysdefs (e.g., via self._module or facts)
    try:
        import inspect
        source = inspect.getsource(Interfaces.set_state)
        return 'sysdefs' in source or 'facts' in source
    except (OSError, AttributeError):
        return False


def probe_10_default_interfaces_in_comparison():
    """O10: The configuration logic must incorporate `default_interfaces` into the comparison set."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces.set_config)
        return 'default_interfaces' in source
    except (OSError, AttributeError):
        return False


def probe_11_replaced_applies_system_mode():
    """O11: In the `replaced` state, if desired config does not specify mode and current differs from system defaults, apply system mode."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces._state_replaced)
        return 'mode' in source and ('system' in source or 'sysdefs' in source)
    except (OSError, AttributeError):
        return False


def probe_12_overridden_resets_to_system_defaults():
    """O12: In the `overridden` state, attributes for all interfaces not present in playbook must be reset to system defaults."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces._state_overridden)
        return 'system' in source or 'sysdefs' in source or 'default' in source
    except (OSError, AttributeError):
        return False


def probe_13_default_enabled_determination():
    """O13: The default administrative state (`enabled`) must be determined based on interface name, mode, and system defaults."""
    from ansible.module_utils.network.nxos.nxos import default_intf_enabled
    # Check if function exists and has expected signature
    import inspect
    sig = inspect.signature(default_intf_enabled)
    params = list(sig.parameters.keys())
    return {'has_name': 'name' in params, 'has_sysdefs': 'sysdefs' in params, 'has_mode': 'mode' in params}


def probe_14_shutdown_only_when_differs():
    """O14: When resetting attributes, `shutdown`/`no shutdown` must only be issued when current enabled state differs from computed default."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces.del_attribs)
        # Look for conditional logic around enabled
        return 'enabled' in source and ('if' in source and '==' in source or '!=' in source)
    except (OSError, AttributeError):
        return False


def probe_15_shutdown_only_when_desired_differs():
    """O15: When applying new attributes, `shutdown`/`no shutdown` must only be issued when desired state differs from existing or default state."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces.add_commands)
        return 'enabled' in source and ('if' in source and '==' in source or '!=' in source)
    except (OSError, AttributeError):
        return False


def probe_16_command_generation_minimal():
    """O16: The configuration logic must compare desired and current interface states to generate only necessary commands."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces.set_commands)
        return 'diff' in source or 'dict_diff' in source
    except (OSError, AttributeError):
        return False


def probe_17_idempotent_merged():
    """O17: Repeated execution must not result in repeated/toggling commands. Idempotence across all states."""
    # This is a behavioral probe — we can't run twice, but we can check if the logic supports idempotence
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    try:
        import inspect
        source = inspect.getsource(Interfaces._state_merged)
        return 'diff' in source or 'set_commands' in source
    except (OSError, AttributeError):
        return False


def probe_18_edit_config_public_wrapper():
    """PRESERVE: `edit_config` is a public wrapper around the connection’s `edit_config`."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    # Check if edit_config method exists and is public
    return hasattr(Interfaces, 'edit_config') and callable(getattr(Interfaces, 'edit_config'))


def probe_19_default_enabled_method_exists():
    """PRESERVE: `default_enabled` method exists with expected inputs."""
    from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
    # Check if method exists and has expected signature
    import inspect
    try:
        sig = inspect.signature(Interfaces.default_enabled)
        params = list(sig.parameters.keys())
        return len(params) == 3 and 'want' in params and 'have' in params and 'action' in params
    except (ValueError, AttributeError):
        return False


def probe_20_render_system_defaults_exists():
    """PRESERVE: `render_system_defaults` method exists in InterfacesFacts."""
    from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
    return hasattr(InterfacesFacts, 'render_system_defaults') and callable(getattr(InterfacesFacts, 'render_system_defaults'))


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
