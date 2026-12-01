def probe_01_match_set_required_together():
    """O01: When match_set is provided without match_set_flags, no rule is generated (invalid config)."""
    try:
        from ansible.modules.iptables import main
        # Simulate module invocation with only match_set
        args = {
            'state': 'present',
            'chain': 'INPUT',
            'jump': 'ACCEPT',
            'match_set': 'admin_hosts'
        }
        # We cannot call main directly without full context, so instead inspect module structure
        # Since we're observing behavior, we look for presence of parameters in argument spec
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        # Instead, observe whether the module's argument spec includes both parameters
        # This probe observes whether the parameters exist and are documented together
        has_match_set = 'match_set' in doc
        has_match_set_flags = 'match_set_flags' in doc
        return {'has_match_set': has_match_set, 'has_match_set_flags': has_match_set_flags}
    except ImportError:
        return {'error': 'iptables module not importable'}
    except Exception as e:
        return {'exception': str(e)}


def probe_02_match_set_flags_values_restricted():
    """O01: match_set_flags accepts only exact values: 'src', 'dst', 'src,dst', 'dst,src'."""
    try:
        from ansible.modules.iptables import main
        # We observe the argument specification for allowed values
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        # Look for enumeration of allowed values in the docstring
        # Since we can't run validation without full execution context, observe docstring content
        lines = doc.split('\n')
        flags_line = None
        for line in lines:
            if 'match_set_flags' in line and 'address' in line.lower():
                flags_line = line
                break
        if flags_line:
            # Check if exact values are mentioned
            values = ['src', 'dst', 'src,dst', 'dst,src']
            found = [v for v in values if v in flags_line or v.upper() in flags_line]
            return {'allowed_values_found': sorted(found), 'total_allowed': len(values)}
        return {'flags_line_found': False}
    except Exception as e:
        return {'exception': str(e)}


def probe_03_match_set_inversion_with_bang():
    """O01: When using inversion operator (!) with match_set, the set-based match is inverted."""
    try:
        from ansible.modules.iptables import main
        # Observe whether the module supports inversion syntax for match_set
        # Check if documentation mentions inversion support for match_set
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        # Look for inversion patterns near match_set description
        lines = doc.split('\n')
        inversion_mentions = []
        for line in lines:
            if 'match_set' in line and ('!' in line or 'invert' in line.lower() or 'negate' in line.lower()):
                inversion_mentions.append(line.strip())
        return {'inversion_mentions': inversion_mentions}
    except Exception as e:
        return {'exception': str(e)}


def probe_04_match_set_appears_without_explicit_match_set():
    """O01: When match_set and match_set_flags are provided, -m set --match-set appears even without match: ['set']."""
    try:
        from ansible.modules.iptables import main
        # Observe whether the module's rule construction logic automatically adds -m set when match_set is present
        # Check source code for presence of automatic -m set insertion logic
        import inspect
        import ansible.modules.iptables as iptables_module
        # Get source of main function or relevant builder
        try:
            source = inspect.getsource(iptables_module.main)
            has_auto_m_set = '-m set' in source and 'match_set' in source
            has_match_set_logic = 'match_set' in source and 'match_set_flags' in source
            return {'has_auto_m_set': has_auto_m_set, 'has_match_set_logic': has_match_set_logic}
        except (OSError, TypeError):
            # Fallback: check for presence of match_set in argument parsing
            argspec = inspect.signature(iptables_module.main) if hasattr(iptables_module.main, '__signature__') else None
            return {'argspec_available': argspec is not None}
    except Exception as e:
        return {'exception': str(e)}


def probe_05_match_set_flags_validation():
    """O01: Validation enforces that match_set and match_set_flags must both be present or both absent."""
    try:
        from ansible.modules.iptables import main
        # Observe validation logic: check if module raises error when only one is provided
        # Since we can't execute without full Ansible context, inspect argument spec for required pairs
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        # Look for validation language in docstring
        validation_lines = []
        for line in doc.split('\n'):
            if ('match_set' in line or 'match_set_flags' in line) and ('required' in line.lower() or 'must' in line.lower() or 'both' in line.lower()):
                validation_lines.append(line.strip())
        return {'validation_mentions': validation_lines}
    except Exception as e:
        return {'exception': str(e)}


def probe_06_match_set_integration_with_protocol():
    """O01: Rule construction integrates match_set with other options like protocol, preserving order."""
    try:
        from ansible.modules.iptables import main
        # Observe whether protocol option appears before or after set extension in generated command
        # Check source for ordering logic in rule assembly
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            # Look for ordering clues: protocol before -m set, or set extension placement
            protocol_positions = [i for i, line in enumerate(source.split('\n')) if 'protocol' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if '-m set' in line or 'match_set' in line]
            return {'protocol_positions': protocol_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_07_match_set_integration_with_jump():
    """O01: Rule construction integrates match_set with jump option, preserving iptables syntax order."""
    try:
        from ansible.modules.iptables import main
        # Observe ordering: jump should come after match extensions per iptables syntax
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            jump_positions = [i for i, line in enumerate(source.split('\n')) if 'jump' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line or '-m set' in line]
            return {'jump_positions': jump_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_08_match_set_integration_with_comment():
    """O01: Rule construction integrates match_set with comment option without altering existing behavior."""
    try:
        from ansible.modules.iptables import main
        # Observe whether comment parameter is handled independently of match_set logic
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            comment_positions = [i for i, line in enumerate(source.split('\n')) if 'comment' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'comment_positions': comment_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_09_match_set_empty_string_handling():
    """O01: Empty string for match_set_flags is rejected (not in allowed values)."""
    try:
        from ansible.modules.iptables import main
        # Observe validation behavior for empty string
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        lines = doc.split('\n')
        empty_handling = []
        for line in lines:
            if 'empty' in line.lower() and ('match_set_flags' in line or 'flag' in line.lower()):
                empty_handling.append(line.strip())
        return {'empty_handling_mentions': empty_handling}
    except Exception as e:
        return {'exception': str(e)}


def probe_10_match_set_case_sensitivity():
    """O01: match_set_flags values are case-sensitive (only lowercase 'src', 'dst', etc. accepted)."""
    try:
        from ansible.modules.iptables import main
        # Observe documentation for case requirements
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        lines = doc.split('\n')
        case_mentions = []
        for line in lines:
            if 'case' in line.lower() and ('match_set_flags' in line or 'src' in line or 'dst' in line):
                case_mentions.append(line.strip())
        return {'case_mentions': case_mentions}
    except Exception as e:
        return {'exception': str(e)}


def probe_11_preserve_existing_match_behavior():
    """PRESERVE: Existing 'match' parameter behavior remains unchanged when match_set is not used."""
    try:
        from ansible.modules.iptables import main
        # Observe that existing match parameter functionality is unaffected
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        # Check that match parameter documentation still exists and is unchanged
        match_section = 'match:' in doc
        match_desc = 'Specifies a match to use' in doc
        return {'match_section_exists': match_section, 'match_desc_exists': match_desc}
    except Exception as e:
        return {'exception': str(e)}


def probe_12_preserve_chain_parameter_behavior():
    """PRESERVE: chain parameter behavior remains unchanged when match_set is used."""
    try:
        from ansible.modules.iptables import main
        # Observe chain parameter documentation and usage is unaffected
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        chain_section = 'chain:' in doc
        chain_desc = 'Specify the iptables chain' in doc
        return {'chain_section_exists': chain_section, 'chain_desc_exists': chain_desc}
    except Exception as e:
        return {'exception': str(e)}


def probe_13_preserve_protocol_parameter_behavior():
    """PRESERVE: protocol parameter behavior remains unchanged when match_set is used."""
    try:
        from ansible.modules.iptables import main
        # Observe protocol parameter documentation and usage is unaffected
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        protocol_section = 'protocol:' in doc
        protocol_desc = 'The protocol of the rule' in doc
        return {'protocol_section_exists': protocol_section, 'protocol_desc_exists': protocol_desc}
    except Exception as e:
        return {'exception': str(e)}


def probe_14_preserve_jump_parameter_behavior():
    """PRESERVE: jump parameter behavior remains unchanged when match_set is used."""
    try:
        from ansible.modules.iptables import main
        # Observe jump parameter documentation and usage is unaffected
        import ansible.modules.iptables as iptables_module
        doc = getattr(iptables_module, 'DOCUMENTATION', '')
        jump_section = 'jump:' in doc
        jump_desc = 'This specifies the target of the rule' in doc
        return {'jump_section_exists': jump_section, 'jump_desc_exists': jump_desc}
    except Exception as e:
        return {'exception': str(e)}


def probe_15_match_set_with_in_interface():
    """O01: match_set integrates correctly with in_interface parameter."""
    try:
        from ansible.modules.iptables import main
        # Observe whether in_interface appears in same rule construction logic as match_set
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            in_interface_positions = [i for i, line in enumerate(source.split('\n')) if 'in_interface' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'in_interface_positions': in_interface_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_16_match_set_with_destination_port():
    """O01: match_set integrates correctly with destination_port parameter."""
    try:
        from ansible.modules.iptables import main
        # Observe destination_port integration with match_set
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            dest_port_positions = [i for i, line in enumerate(source.split('\n')) if 'destination_port' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'dest_port_positions': dest_port_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_17_match_set_with_ctstate():
    """O01: match_set integrates correctly with ctstate parameter."""
    try:
        from ansible.modules.iptables import main
        # Observe ctstate integration with match_set
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            ctstate_positions = [i for i, line in enumerate(source.split('\n')) if 'ctstate' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'ctstate_positions': ctstate_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_18_match_set_with_syn():
    """O01: match_set integrates correctly with syn parameter."""
    try:
        from ansible.modules.iptables import main
        # Observe syn parameter integration with match_set
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            syn_positions = [i for i, line in enumerate(source.split('\n')) if 'syn' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'syn_positions': syn_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_19_match_set_with_fragment():
    """O01: match_set integrates correctly with fragment parameter."""
    try:
        from ansible.modules.iptables import main
        # Observe fragment parameter integration with match_set
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            fragment_positions = [i for i, line in enumerate(source.split('\n')) if 'fragment' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'fragment_positions': fragment_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


def probe_20_match_set_with_limit():
    """O01: match_set integrates correctly with limit parameter."""
    try:
        from ansible.modules.iptables import main
        # Observe limit parameter integration with match_set
        import inspect
        import ansible.modules.iptables as iptables_module
        try:
            source = inspect.getsource(iptables_module.main)
            limit_positions = [i for i, line in enumerate(source.split('\n')) if 'limit' in line and 'add' in line.lower()]
            set_positions = [i for i, line in enumerate(source.split('\n')) if 'match_set' in line]
            return {'limit_positions': limit_positions, 'set_positions': set_positions}
        except (OSError, TypeError):
            return {'source_inspect_failed': True}
    except Exception as e:
        return {'exception': str(e)}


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
