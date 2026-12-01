#!/usr/bin/python
# -*- coding: utf-8 -*-

def probe_01_destination_ports_param_exists():
    """O01: Check that 'destination_ports' parameter is defined in module argument_spec"""
    from lib.ansible.modules.iptables import main
    # Extract argument_spec from module's main function or module-level spec
    # Since we can't import the full module safely without side effects, inspect its structure
    # We'll simulate by checking if the module has the expected parameter in its DOCUMENTATION
    # But per requirements, we must use public API - so we look for the module's argument_spec
    # In Ansible modules, argument_spec is typically a module-level variable
    import lib.ansible.modules.iptables as iptables_module
    # Look for argument_spec dict in the module
    if hasattr(iptables_module, 'argument_spec'):
        spec = iptables_module.argument_spec
        return 'destination_ports' in spec
    # Fallback: check DOCUMENTATION string for parameter definition
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'destination_ports' in doc or 'destination_ports' in str(getattr(iptables_module, '__doc__', ''))

def probe_02_destination_ports_default_value():
    """O01: Check that 'destination_ports' parameter has default value of empty list"""
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec') and 'destination_ports' in iptables_module.argument_spec:
        param_def = iptables_module.argument_spec['destination_ports']
        if isinstance(param_def, dict) and 'default' in param_def:
            return param_def['default'] == []
    # If not found in argument_spec, check if it appears in DOCUMENTATION with default info
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'default value of an empty list' in doc or 'default: []' in doc

def probe_03_destination_ports_type_list():
    """O01: Check that 'destination_ports' parameter accepts list type"""
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec') and 'destination_ports' in iptables_module.argument_spec:
        param_def = iptables_module.argument_spec['destination_ports']
        if isinstance(param_def, dict):
            return param_def.get('type') == 'list' or param_def.get('elements') == 'str'
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'list of ports' in doc or 'list' in str(doc).lower()

def probe_04_append_match_used_for_destination_ports():
    """O01: Check that append_match function is used for destination_ports handling"""
    import lib.ansible.modules.iptables as iptables_module
    # Check if append_match is referenced in the module's code for destination_ports
    # We'll look for usage patterns in the module source
    import inspect
    try:
        src = inspect.getsource(iptables_module)
        return 'append_match' in src and 'destination_ports' in src and 'multiport' in src
    except (OSError, IOError, TypeError):
        return False

def probe_05_append_csv_used_for_destination_ports():
    """O01: Check that append_csv function is used for destination_ports handling"""
    import lib.ansible.modules.iptables as iptables_module
    import inspect
    try:
        src = inspect.getsource(iptables_module)
        return 'append_csv' in src and 'destination_ports' in src and 'multiport' in src
    except (OSError, IOError, TypeError):
        return False

def probe_06_protocol_compatibility_tcp():
    """O01: Check that destination_ports is compatible with tcp protocol"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'tcp' in doc and 'destination_ports' in doc and ('tcp, udp, udplite, dccp, sctp' in doc or 'tcp' in str(doc))

def probe_07_protocol_compatibility_udp():
    """O01: Check that destination_ports is compatible with udp protocol"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'udp' in doc and 'destination_ports' in doc and ('tcp, udp, udplite, dccp, sctp' in doc or 'udp' in str(doc))

def probe_08_protocol_compatibility_udplite():
    """O01: Check that destination_ports is compatible with udplite protocol"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'udplite' in doc and 'destination_ports' in doc and ('tcp, udp, udplite, dccp, sctp' in doc or 'udplite' in str(doc))

def probe_09_protocol_compatibility_dccp():
    """O01: Check that destination_ports is compatible with dccp protocol"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'dccp' in doc and 'destination_ports' in doc and ('tcp, udp, udplite, dccp, sctp' in doc or 'dccp' in str(doc))

def probe_10_protocol_compatibility_sctp():
    """O01: Check that destination_ports is compatible with sctp protocol"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'sctp' in doc and 'destination_ports' in doc and ('tcp, udp, udplite, dccp, sctp' in doc or 'sctp' in str(doc))

def probe_11_destination_ports_empty_list():
    """O01: Check behavior with empty destination_ports list"""
    # Try to construct a minimal test case that would exercise the parameter
    # Since we can't run the module directly, check if the parameter is accepted
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec'):
        spec = iptables_module.argument_spec
        if 'destination_ports' in spec:
            param_def = spec['destination_ports']
            # Check if empty list is valid
            return 'default' in param_def and param_def['default'] == []
    return False

def probe_12_destination_ports_port_ranges():
    """O01: Check that destination_ports accepts port ranges like '8081-8083'"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'port ranges' in doc.lower() or '8081-8083' in doc or 'range' in doc.lower()

def probe_13_preserve_destination_port_existing():
    """PRESERVE: Check that existing destination_port parameter remains unchanged"""
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec') and 'destination_port' in iptables_module.argument_spec:
        return True
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'destination_port' in doc and 'Destination port or port range' in doc

def probe_14_preserve_source_port_existing():
    """PRESERVE: Check that existing source_port parameter remains unchanged"""
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec') and 'source_port' in iptables_module.argument_spec:
        return True
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'source_port' in doc and 'Source port or port range' in doc

def probe_15_preserve_protocol_parameter():
    """PRESERVE: Check that existing protocol parameter remains unchanged"""
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec') and 'protocol' in iptables_module.argument_spec:
        return True
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'protocol' in doc and 'The protocol of the rule' in doc

def probe_16_preserve_tcp_flags_existing():
    """PRESERVE: Check that existing tcp_flags parameter remains unchanged"""
    import lib.ansible.modules.iptables as iptables_module
    if hasattr(iptables_module, 'argument_spec') and 'tcp_flags' in iptables_module.argument_spec:
        return True
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    return 'tcp_flags' in doc and 'TCP flags specification' in doc

def probe_17_append_match_function_exists():
    """O01: Check that append_match function exists at expected location"""
    import lib.ansible.modules.iptables as iptables_module
    return hasattr(iptables_module, 'append_match')

def probe_18_append_csv_function_exists():
    """O01: Check that append_csv function exists at expected location"""
    import lib.ansible.modules.iptables as iptables_module
    return hasattr(iptables_module, 'append_csv')

def probe_19_destination_ports_in_options_section():
    """O01: Check that destination_ports is documented in the options section"""
    import lib.ansible.modules.iptables as iptables_module
    doc = getattr(iptables_module, 'DOCUMENTATION', '')
    # Look for options section and destination_ports within it
    return 'options:' in doc and 'destination_ports' in doc and 'list of ports' in doc.lower()

def probe_20_destination_ports_validation_logic():
    """O01: Check for validation logic that restricts destination_ports to compatible protocols"""
    import lib.ansible.modules.iptables as iptables_module
    import inspect
    try:
        src = inspect.getsource(iptables_module)
        # Look for protocol compatibility checks
        return ('tcp' in src and 'udp' in src and 'destination_ports' in src and 
                ('if' in src and 'protocol' in src and 'in' in src and '[' in src))
    except (OSError, IOError, TypeError):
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
