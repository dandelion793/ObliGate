def probe_01_basic_set_usage():
    """O01: Basic match_set and match_set_flags usage with valid values.
    Tests that both parameters are accepted together and generate correct iptables syntax.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'admin_hosts',
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'protocol': 'tcp',
        'destination_port': '22',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_02_mandatory_pairing_missing_match_set():
    """O01: When match_set_flags is provided without match_set, should not generate set clause.
    Tests the mutual dependency requirement.
    """
    from lib.antlr.modules.iptables import construct_rule
    params = {
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_03_mandatory_pairing_missing_match_set_flags():
    """O01: When match_set is provided without match_set_flags, should not generate set clause.
    Tests the mutual dependency requirement.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'admin_hosts',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_04_with_explicit_match_set():
    """O01 [A vs C vs D vs T]: Behavior when 'set' is explicitly in match list.
    Tests whether -m set appears once or twice, and where --match-set appears relative to other args.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'admin_hosts',
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': ['set'],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_05_without_explicit_match_set():
    """O01 [A vs C vs D vs T]: Behavior when 'set' is NOT in match list but match_set is provided.
    Tests whether -m set is automatically added and where --match-set appears.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'admin_hosts',
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_06_inversion_operator_match_set():
    """O01 [A vs G vs T]: Inversion operator (!) on match_set value.
    Tests whether ! is placed before --match-set or before the set name.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': '!admin_hosts',
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_07_inversion_operator_match_set_flags():
    """O01 [G vs T]: Inversion operator (!) on match_set_flags value.
    Tests whether ! is placed before flags or before --match-set.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'admin_hosts',
        'match_set_flags': '!src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_08_valid_flags_values():
    """O01: Test all valid match_set_flags values: src, dst, src,dst, dst,src.
    Verifies they appear correctly in generated rule.
    """
    from lib.ansible.modules.iptables import construct_rule
    results = {}
    for flags in ['src', 'dst', 'src,dst', 'dst,src']:
        params = {
            'match_set': 'test_set',
            'match_set_flags': flags,
            'chain': 'INPUT',
            'jump': 'ACCEPT',
            'match': [],
        }
        rule = construct_rule(params)
        results[flags] = ' '.join(rule)
    return results


def probe_09_invalid_flags_value():
    """O01: Test invalid match_set_flags value (not in allowed choices).
    Should not cause crash; behavior depends on validation location.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'test_set',
        'match_set_flags': 'invalid',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_10_integration_with_other_options():
    """O01: Integration with protocol, ports, source, destination, comment.
    Tests that set clause appears in correct order relative to other arguments.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'trusted',
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'protocol': 'tcp',
        'source': '192.168.1.0/24',
        'destination_port': '80',
        'comment': 'web access',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_11_empty_string_values():
    """O01 [B vs F vs M]: Behavior with empty string for match_set or match_set_flags.
    Tests whether empty strings are treated as None or as valid values.
    """
    from lib.ansible.modules.iptables import construct_rule
    results = {}
    # Empty match_set
    params1 = {
        'match_set': '',
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule1 = construct_rule(params1)
    results['empty_match_set'] = ' '.join(rule1)
    
    # Empty match_set_flags
    params2 = {
        'match_set': 'test_set',
        'match_set_flags': '',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule2 = construct_rule(params2)
    results['empty_match_set_flags'] = ' '.join(rule2)
    
    return results


def probe_12_none_values():
    """O01 [B vs F vs M]: Behavior with None for match_set or match_set_flags.
    Tests whether None is handled gracefully vs causing exceptions.
    """
    from lib.ansible.modules.iptables import construct_rule
    results = {}
    # None match_set
    params1 = {
        'match_set': None,
        'match_set_flags': 'src',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    try:
        rule1 = construct_rule(params1)
        results['none_match_set'] = ' '.join(rule1)
    except Exception as e:
        results['none_match_set'] = f"ERROR: {type(e).__name__}"
    
    # None match_set_flags
    params2 = {
        'match_set': 'test_set',
        'match_set_flags': None,
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    try:
        rule2 = construct_rule(params2)
        results['none_match_set_flags'] = ' '.join(rule2)
    except Exception as e:
        results['none_match_set_flags'] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_13_preserve_existing_functionality_no_set():
    """PRESERVE: Rule construction without any set-related parameters should be unchanged.
    Tests that existing behavior is preserved when match_set/match_set_flags are absent.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'chain': 'INPUT',
        'protocol': 'tcp',
        'destination_port': '22',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_14_preserve_existing_functionality_with_match():
    """PRESERVE: Rule construction with existing match parameters should be unchanged.
    Tests that adding match_set doesn't break existing match functionality.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'chain': 'INPUT',
        'protocol': 'tcp',
        'destination_port': '22',
        'match': ['tcp'],
        'jump': 'ACCEPT',
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_15_preserve_existing_functionality_with_tcp_flags():
    """PRESERVE: Rule construction with tcp_flags should be unchanged.
    Tests integration with existing complex parameters.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'chain': 'INPUT',
        'protocol': 'tcp',
        'tcp_flags': {'flags': ['SYN'], 'flags_set': ['SYN']},
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_16_preserve_existing_functionality_with_ctstate():
    """PRESERVE: Rule construction with ctstate should be unchanged.
    Tests integration with connection state matching.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'chain': 'INPUT',
        'ctstate': ['ESTABLISHED', 'RELATED'],
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_17_ordering_relative_to_protocol():
    """O01 [D vs T vs U]: Ordering of -m set relative to -p protocol.
    Tests whether -m set appears before or after -p in the generated command.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'test_set',
        'match_set_flags': 'src',
        'protocol': 'tcp',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_18_ordering_relative_to_destination_port():
    """O01 [D vs T vs U]: Ordering of --match-set relative to --destination-port.
    Tests whether --match-set appears before or after --destination-port.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'test_set',
        'match_set_flags': 'src',
        'destination_port': '80',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
        'match': [],
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_19_multiple_matches_with_set():
    """O01 [C vs K vs R]: Behavior when multiple matches are specified including 'set'.
    Tests whether --match-set appears only once and in correct position.
    """
    from lib.ansible.modules.iptables import construct_rule
    params = {
        'match_set': 'test_set',
        'match_set_flags': 'src',
        'match': ['tcp', 'set', 'comment'],
        'protocol': 'tcp',
        'destination_port': '80',
        'comment': 'test',
        'chain': 'INPUT',
        'jump': 'ACCEPT',
    }
    rule = construct_rule(params)
    return ' '.join(rule)


def probe_20_edge_case_src_dst_order():
    """O01 [T vs L vs R]: Behavior with 'src,dst' vs 'dst,src' flags.
    Tests whether both orders are accepted and appear correctly.
    """
    from lib.ansible.modules.iptables import construct_rule
    results = {}
    for flags in ['src,dst', 'dst,src']:
        params = {
            'match_set': 'test_set',
            'match_set_flags': flags,
            'chain': 'INPUT',
            'jump': 'ACCEPT',
            'match': [],
        }
        rule = construct_rule(params)
        results[flags] = ' '.join(rule)
    return results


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
