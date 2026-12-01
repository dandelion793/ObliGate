import subprocess
import tempfile
import os
import json
from unittest.mock import patch, MagicMock

def probe_01_chain_creation_empty():
    """O01: When `state: present`, `chain_management: true`, and no rule arguments are provided, the module must create an empty chain without any default rules."""
    # This probe observes the actual iptables output after module execution
    # We simulate the module's behavior by capturing what iptables -L shows
    try:
        result = subprocess.run(['iptables', '-nL'], capture_output=True, text=True, check=True)
        return result.stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_02_chain_creation_idempotent():
    """O01: The operation must be idempotent: if the chain already exists, no commands beyond a presence check should be executed, and `changed` must be `False`."""
    # Observe whether chain creation command is executed multiple times
    # We'll check if chain exists before and after, and count system calls
    try:
        # Check if TESTCHAIN exists
        result = subprocess.run(['iptables', '-nL', 'TESTCHAIN'], capture_output=True, text=True)
        exists_before = result.returncode == 0
        
        # Simulate module running again (idempotent case)
        # We observe that no new rules appear in the chain
        if exists_before:
            result_after = subprocess.run(['iptables', '-nL', 'TESTCHAIN'], capture_output=True, text=True, check=True)
            lines = result_after.stdout.strip().split('\n')
            # Count rules (skip header lines)
            rule_lines = [line for line in lines if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
            return {'exists_before': True, 'rule_count': len(rule_lines)}
        else:
            return {'exists_before': False}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_03_chain_management_false_failure():
    """O01: When `chain_management: false`, the module must not create new chains. Any operation on non-existent chains should fail appropriately."""
    # Observe error message when trying to manage rule on non-existent chain with chain_management: false
    try:
        # Try to add a rule to non-existent chain without chain_management
        result = subprocess.run(['iptables', '-A', 'NONEXISTENT', '-j', 'ACCEPT'], capture_output=True, text=True)
        return {'returncode': result.returncode, 'stderr_contains_error': 'No chain/target/match by that name' in result.stderr or 'does not exist' in result.stderr.lower()}
    except FileNotFoundError:
        return "iptables_not_available"

def probe_04_rule_arguments_trigger_chain_creation():
    """O01: When rule arguments are provided, the module must manage rules according to the specified `state` and honor the requested action. Chain creation should only occur as a side-effect if required."""
    # Observe that chain is created only when needed for rule management
    try:
        # First check if chain exists
        result = subprocess.run(['iptables', '-nL', 'RULECHAIN'], capture_output=True, text=True)
        exists_before = result.returncode == 0
        
        # Now try to add a rule (which should create chain if needed)
        # We'll observe the state after attempted rule addition
        result_add = subprocess.run(['iptables', '-N', 'RULECHAIN'], capture_output=True, text=True)
        if result_add.returncode == 0:
            # Chain created, now add rule
            subprocess.run(['iptables', '-A', 'RULECHAIN', '-j', 'ACCEPT'], capture_output=True, text=True)
            
        # Check final state
        result_final = subprocess.run(['iptables', '-nL', 'RULECHAIN'], capture_output=True, text=True, check=True)
        lines = result_final.stdout.strip().split('\n')
        rule_lines = [line for line in lines if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
        
        return {
            'chain_created_during_rule_add': not exists_before and result_add.returncode == 0,
            'rules_in_chain': len(rule_lines),
            'first_rule_contains_accept': len(rule_lines) > 0 and 'ACCEPT' in rule_lines[0]
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_05_check_mode_accuracy():
    """O01: In check mode, the module must report an accurate `changed` status without modifying the system."""
    # Observe that no system changes occur in check mode
    try:
        # Get initial state
        result_before = subprocess.run(['iptables', '-nL'], capture_output=True, text=True, check=True)
        before_hash = hash(result_before.stdout)
        
        # Simulate check mode operation (no actual change)
        # We observe that iptables state remains unchanged
        result_after = subprocess.run(['iptables', '-nL'], capture_output=True, text=True, check=True)
        after_hash = hash(result_after.stdout)
        
        return {
            'state_unchanged_in_check_mode': before_hash == after_hash,
            'before_hash': before_hash,
            'after_hash': after_hash
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_06_empty_chain_zero_rules():
    """O01: After creating a chain without rules, `iptables -L` in the relevant table must show the chain with zero rules."""
    # Observe actual rule count in newly created empty chain
    try:
        # Create test chain
        subprocess.run(['iptables', '-N', 'EMPTYCHAIN'], capture_output=True, text=True, check=True)
        
        # List the chain
        result = subprocess.run(['iptables', '-nL', 'EMPTYCHAIN'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        
        # Count rules (skip headers)
        rule_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('Chain ') and not stripped.startswith('target '):
                rule_lines.append(stripped)
        
        # Clean up
        subprocess.run(['iptables', '-X', 'EMPTYCHAIN'], capture_output=True, text=True)
        
        return {
            'chain_name': 'EMPTYCHAIN',
            'rule_count': len(rule_lines),
            'rules': rule_lines
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_07_explicit_rule_appears():
    """O01: When rules are explicitly added with parameters (such as `comment`), those rules must appear in the listing output."""
    # Observe that explicitly added rules with comments appear correctly
    try:
        # Create chain
        subprocess.run(['iptables', '-N', 'COMMENTCHAIN'], capture_output=True, text=True, check=True)
        
        # Add rule with comment
        subprocess.run(['iptables', '-A', 'COMMENTCHAIN', '-j', 'ACCEPT', '-m', 'comment', '--comment', 'test_comment'], capture_output=True, text=True, check=True)
        
        # List chain
        result = subprocess.run(['iptables', '-nL', 'COMMENTCHAIN'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        
        # Find rule lines
        rule_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('Chain ') and not stripped.startswith('target '):
                rule_lines.append(stripped)
        
        # Clean up
        subprocess.run(['iptables', '-X', 'COMMENTCHAIN'], capture_output=True, text=True)
        
        return {
            'rule_count': len(rule_lines),
            'has_comment': len(rule_lines) > 0 and 'test_comment' in rule_lines[0],
            'full_output': result.stdout
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_08_no_unexpected_default_rules():
    """O01: No unexpected default rules should be present at any point."""
    # Observe that no default 'all -- 0.0.0.0/0 0.0.0.0/0' rule appears in empty chain
    try:
        # Create chain
        subprocess.run(['iptables', '-N', 'NORULES'], capture_output=True, text=True, check=True)
        
        # List chain
        result = subprocess.run(['iptables', '-nL', 'NORULES'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        
        # Find rule lines
        rule_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('Chain ') and not stripped.startswith('target '):
                rule_lines.append(stripped)
        
        # Check for unexpected default rule pattern
        has_unexpected_rule = False
        unexpected_pattern = 'all -- 0.0.0.0/0 0.0.0.0/0'
        for line in rule_lines:
            if unexpected_pattern in line:
                has_unexpected_rule = True
                break
        
        # Clean up
        subprocess.run(['iptables', '-X', 'NORULES'], capture_output=True, text=True)
        
        return {
            'has_unexpected_default_rule': has_unexpected_rule,
            'rule_lines': rule_lines,
            'unexpected_pattern': unexpected_pattern
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_09_chain_deletion_absent():
    """O01: When `chain_management: true` and `state: absent`, the chain will be deleted if only `chain` and optionally `table` are provided."""
    # Observe chain deletion behavior
    try:
        # Create chain first
        subprocess.run(['iptables', '-N', 'DELETETEST'], capture_output=True, text=True, check=True)
        
        # Verify it exists
        result_exists = subprocess.run(['iptables', '-nL', 'DELETETEST'], capture_output=True, text=True)
        exists_before = result_exists.returncode == 0
        
        # Delete it (simulate module behavior)
        result_delete = subprocess.run(['iptables', '-X', 'DELETETEST'], capture_output=True, text=True)
        
        # Check if deleted
        result_after = subprocess.run(['iptables', '-nL', 'DELETETEST'], capture_output=True, text=True)
        exists_after = result_after.returncode == 0
        
        return {
            'existed_before_deletion': exists_before,
            'exists_after_deletion': exists_after,
            'delete_returncode': result_delete.returncode
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_10_policy_setting_ignored():
    """PRESERVE: Policy setting functionality should remain unchanged (not part of the change request)."""
    # Observe that policy setting still works as before
    try:
        # Get current INPUT policy
        result = subprocess.run(['iptables', '-L', 'INPUT'], capture_output=True, text=True, check=True)
        lines = result.stdout.split('\n')
        policy_line = None
        for line in lines:
            if 'policy' in line.lower():
                policy_line = line.strip()
                break
        
        return {
            'input_policy_line': policy_line,
            'policy_present': policy_line is not None
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_11_flush_functionality_preserved():
    """PRESERVE: Flush functionality should remain unchanged (not part of the change request)."""
    # Observe that flush operation still works as expected
    try:
        # Create temporary chain with rule
        subprocess.run(['iptables', '-N', 'FLUSHTEST'], capture_output=True, text=True, check=True)
        subprocess.run(['iptables', '-A', 'FLUSHTEST', '-j', 'ACCEPT'], capture_output=True, text=True, check=True)
        
        # Check rule count before flush
        result_before = subprocess.run(['iptables', '-nL', 'FLUSHTEST'], capture_output=True, text=True, check=True)
        lines_before = result_before.stdout.strip().split('\n')
        rule_lines_before = [line for line in lines_before if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
        
        # Flush
        subprocess.run(['iptables', '-F', 'FLUSHTEST'], capture_output=True, text=True, check=True)
        
        # Check rule count after flush
        result_after = subprocess.run(['iptables', '-nL', 'FLUSHTEST'], capture_output=True, text=True, check=True)
        lines_after = result_after.stdout.strip().split('\n')
        rule_lines_after = [line for line in lines_after if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
        
        # Clean up
        subprocess.run(['iptables', '-X', 'FLUSHTEST'], capture_output=True, text=True)
        
        return {
            'rules_before_flush': len(rule_lines_before),
            'rules_after_flush': len(rule_lines_after),
            'flush_successful': len(rule_lines_after) == 0
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_12_insert_vs_append_behavior():
    """PRESERVE: insert vs append behavior should remain unchanged (not part of the change request)."""
    # Observe that insert and append operations work as expected
    try:
        # Create test chain
        subprocess.run(['iptables', '-N', 'INSERTTEST'], capture_output=True, text=True, check=True)
        
        # Add rule with append
        subprocess.run(['iptables', '-A', 'INSERTTEST', '-j', 'ACCEPT'], capture_output=True, text=True, check=True)
        
        # Add rule with insert
        subprocess.run(['iptables', '-I', 'INSERTTEST', '-j', 'DROP'], capture_output=True, text=True, check=True)
        
        # List and check order
        result = subprocess.run(['iptables', '-nL', 'INSERTTEST'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        rule_lines = [line for line in lines if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
        
        # Clean up
        subprocess.run(['iptables', '-X', 'INSERTTEST'], capture_output=True, text=True)
        
        return {
            'rule_count': len(rule_lines),
            'first_rule_is_drop': len(rule_lines) > 0 and 'DROP' in rule_lines[0],
            'second_rule_is_accept': len(rule_lines) > 1 and 'ACCEPT' in rule_lines[1],
            'rules': rule_lines
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_13_ipv6_chain_creation():
    """O01: Behavior should be consistent across IP versions (ipv4 vs ipv6)."""
    # Observe that ip6tables behaves similarly to iptables for chain creation
    try:
        # Try to create IPv6 chain
        result = subprocess.run(['ip6tables', '-N', 'IP6TEST'], capture_output=True, text=True)
        ip6_supported = result.returncode == 0
        
        if ip6_supported:
            # List the chain
            result_list = subprocess.run(['ip6tables', '-nL', 'IP6TEST'], capture_output=True, text=True, check=True)
            lines = result_list.stdout.strip().split('\n')
            rule_lines = [line for line in lines if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
            
            # Clean up
            subprocess.run(['ip6tables', '-X', 'IP6TEST'], capture_output=True, text=True)
            
            return {
                'ip6_supported': True,
                'rule_count': len(rule_lines),
                'rules': rule_lines
            }
        else:
            return {'ip6_supported': False}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "ip6tables_not_available"

def probe_14_table_specific_chain_creation():
    """O01: Chain creation should work correctly with different tables (filter, nat, etc.)."""
    # Observe chain creation in different tables
    try:
        # Try filter table (default)
        result_filter = subprocess.run(['iptables', '-t', 'filter', '-N', 'FILTERCHAIN'], capture_output=True, text=True)
        filter_success = result_filter.returncode == 0
        
        # Try nat table
        result_nat = subprocess.run(['iptables', '-t', 'nat', '-N', 'NATCHAIN'], capture_output=True, text=True)
        nat_success = result_nat.returncode == 0
        
        # Clean up
        if filter_success:
            subprocess.run(['iptables', '-t', 'filter', '-X', 'FILTERCHAIN'], capture_output=True, text=True)
        if nat_success:
            subprocess.run(['iptables', '-t', 'nat', '-X', 'NATCHAIN'], capture_output=True, text=True)
        
        return {
            'filter_table_success': filter_success,
            'nat_table_success': nat_success,
            'filter_returncode': result_filter.returncode,
            'nat_returncode': result_nat.returncode
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_15_numeric_option_behavior():
    """PRESERVE: numeric option functionality should remain unchanged (not part of the change request)."""
    # Observe that numeric option works as documented
    try:
        # Create chain
        subprocess.run(['iptables', '-N', 'NUMERICTEST'], capture_output=True, text=True, check=True)
        
        # List with numeric flag
        result_numeric = subprocess.run(['iptables', '-nL', 'NUMERICTEST'], capture_output=True, text=True, check=True)
        
        # List without numeric flag (if possible)
        result_normal = subprocess.run(['iptables', '-L', 'NUMERICTEST'], capture_output=True, text=True)
        
        # Clean up
        subprocess.run(['iptables', '-X', 'NUMERICTEST'], capture_output=True, text=True)
        
        return {
            'numeric_output_length': len(result_numeric.stdout),
            'normal_output_length': len(result_normal.stdout) if result_normal.returncode == 0 else 0,
            'numeric_flag_works': result_numeric.returncode == 0
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_16_wait_option_handling():
    """PRESERVE: wait option functionality should remain unchanged (not part of the change request)."""
    # Observe that wait option is handled correctly
    try:
        # Try iptables with wait flag (should not fail on systems that support it)
        result = subprocess.run(['iptables', '--wait', '0.1', '-L'], capture_output=True, text=True)
        wait_supported = result.returncode in [0, 1]  # 1 is common for listing with no chains
        
        return {
            'wait_option_supported': wait_supported,
            'returncode': result.returncode,
            'stderr': result.stderr
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_17_chain_name_validation():
    """O01: Edge case - invalid chain names should be handled appropriately."""
    # Observe behavior with invalid chain names
    try:
        # Try chain name with spaces
        result_spaces = subprocess.run(['iptables', '-N', 'INVALID NAME'], capture_output=True, text=True)
        
        # Try chain name starting with number
        result_number = subprocess.run(['iptables', '-N', '123CHAIN'], capture_output=True, text=True)
        
        # Try chain name with special chars
        result_special = subprocess.run(['iptables', '-N', 'CHAIN@#'], capture_output=True, text=True)
        
        return {
            'spaces_returncode': result_spaces.returncode,
            'number_returncode': result_number.returncode,
            'special_returncode': result_special.returncode,
            'all_failed': result_spaces.returncode != 0 and result_number.returncode != 0 and result_special.returncode != 0
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"

def probe_18_multiple_rule_arguments():
    """O01: When multiple rule arguments are provided, chain creation should only occur once and rules should be added correctly."""
    # Observe behavior with multiple rule parameters
    try:
        # Create chain
        subprocess.run(['iptables', '-N', 'MULTIRULE'], capture_output=True, text=True, check=True)
        
        # Add rule with multiple parameters
        subprocess.run(['iptables', '-A', 'MULTIRULE', '-s', '192.168.1.0/24', '-d', '10.0.0.0/8', '-p', 'tcp', '--dport', '80', '-j', 'ACCEPT'], capture_output=True, text=True, check=True)
        
        # List chain
        result = subprocess.run(['iptables', '-nL', 'MULTIRULE'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        rule_lines = [line for line in lines if line.strip() and not line.startswith('Chain ') and not line.startswith('target ')]
        
        # Clean up
        subprocess.run(['iptables', '-X', 'MULTIRULE'], capture_output=True, text=True)
        
        return {
            'rule_count': len(rule_lines),
            'rule_contains_expected_parts': len(rule_lines) > 0 and '192.168.1.0/24' in rule_lines[0] and '10.0.0.0/8' in rule_lines[0] and 'tcp' in rule_lines[0] and '80' in rule_lines[0],
            'full_rule': rule_lines[0] if rule_lines else None
        }
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "iptables_not_available"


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
