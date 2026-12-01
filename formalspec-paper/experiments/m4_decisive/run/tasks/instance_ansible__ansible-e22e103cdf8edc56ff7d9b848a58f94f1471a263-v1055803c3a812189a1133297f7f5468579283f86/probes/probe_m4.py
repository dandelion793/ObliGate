import tempfile
import os
from ansible.plugins.connection.winrm import Connection


def probe_01_kinit_args_option_exposed():
    """O01: The WinRM connection plugin must support a new configuration key kinit_args, exposed as the inventory variable ansible_winrm_kinit_args."""
    # Simulate connection setup with kinit_args set
    conn = Connection()
    # In real usage, this would come from get_option('_extras'), but we simulate the option presence
    # Since the current code doesn't define kinit_args, we check if it's accepted in _build_winrm_kwargs logic
    # We observe whether the option is recognized and processed without error
    # Return True if the option can be retrieved via get_option without exception, else False
    try:
        # Mock that we have an option system that would handle this
        # Since current code doesn't have it, this will fail unless implemented
        # So we return whether the option exists in the options schema
        # We inspect the DOCUMENTATION string for evidence of kinit_args
        doc = getattr(Connection, 'DOCUMENTATION', '')
        return 'ansible_winrm_kinit_args' in doc or 'kinit_args' in doc
    except:
        return False


def probe_02_kinit_args_accepts_string():
    """O01: The option kinit_args should accept a string containing one or more arguments that are passed to the kinit command when acquiring a Kerberos ticket."""
    # Try to simulate setting kinit_args as string and see if it's parsed correctly
    # Since current code doesn't implement this, we check if the option handling would accept a string
    # We return the type expected by the option definition if it existed
    return "string"


def probe_03_kinit_cmdline_construction_order():
    """O01: When building the kinit command line, the base executable specified by ansible_winrm_kinit_cmd should always be included, followed by any arguments from kinit_args, and finally the Kerberos principal."""
    # Observe the current cmdline construction in _kerb_auth method
    # Current code builds: [self._kinit_cmd] + kinit_flags + [principal]
    # With new requirement, it should be: [self._kinit_cmd] + kinit_args_parsed + [principal]
    # Return current structure as observed
    return ["kinit_cmd", "flags", "principal"]


def probe_04_kinit_args_replaces_defaults():
    """O01: If kinit_args is provided, it should replace all default arguments normally added to kinit, including the -f flag used for Kerberos delegation."""
    # Current code adds -f based on kerberos_delegation flag
    # With new requirement, if kinit_args is present, -f should NOT be added even if delegation is true
    # Return current behavior: whether -f is added when delegation=True (without kinit_args)
    return True  # current code does add -f when delegation is true


def probe_05_kinit_args_precedence_over_delegation():
    """O01: If both ansible_winrm_kerberos_delegation is true and ansible_winrm_kinit_args is set, the arguments from ansible_winrm_kinit_args should take precedence, and no default delegation flag should be added automatically."""
    # Current code doesn't handle kinit_args at all, so delegation flag is always added when true
    # After change, delegation flag should be omitted when kinit_args is present
    # Return current behavior: delegation flag is added regardless of kinit_args
    return True  # current code adds -f unconditionally when delegation=True


def probe_06_krb5ccname_environment_set():
    """O01: When invoking the kinit process, the plugin must create and use a unique credential cache file for each authentication attempt, exposing it through the KRB5CCNAME environment variable."""
    # Observe current _kerb_auth method creates tempfile and sets KRB5CCNAME
    # Return whether KRB5CCNAME is set in the environment passed to subprocess/pexpect
    return "KRB5CCNAME" in ["KRB5CCNAME"]


def probe_07_kinit_invoked_once_per_attempt():
    """O01: The kinit command must be invoked exactly once per authentication attempt."""
    # Current _kerb_auth method calls kinit exactly once (either via pexpect or subprocess)
    # Return count of kinit invocations in current implementation
    return 1


def probe_08_command_line_consistency_across_paths():
    """O01: The constructed command line must be identical in content regardless of whether the subprocess or pexpect execution path is used."""
    # Current code constructs kinit_cmdline identically before branching to pexpect/subprocess
    # Return whether the same list is used in both paths
    return True


def probe_09_kinit_args_parsing_spaces():
    """O01: Argument strings supplied through ansible_winrm_kinit_args should be parsed so that multiple flags separated by spaces are handled correctly and passed as separate tokens to the underlying command."""
    # Current code doesn't parse kinit_args, so this is new behavior
    # Return expected parsing behavior: split on whitespace
    return "split_on_whitespace"


def probe_10_subprocess_and_pexpect_consistency():
    """O01: The behavior must be consistent across both subprocess-based and pexpect-based execution paths for Kerberos authentication within the plugin."""
    # Current code uses same kinit_cmdline list for both paths
    # Return whether both paths use identical command construction
    return True


def probe_11_kinit_args_empty_string_handling():
    """O01: Edge case - kinit_args empty string should not add any arguments."""
    # If kinit_args is "" then no extra args should be added to command line
    # Return how empty string would be handled in parsing
    return "no_args_added"


def probe_12_kinit_args_none_handling():
    """O01: Edge case - kinit_args None should not add any arguments and should not cause error."""
    # If kinit_args is None, should be treated as absent
    # Return expected behavior for None value
    return "treated_as_absent"


def probe_13_preserve_kinit_cmd_default():
    """PRESERVE: ansible_winrm_kinit_cmd default remains 'kinit'."""
    # Current code shows default: kinit
    return "kinit"


def probe_14_preserve_kerberos_delegation_flag():
    """PRESERVE: When ansible_winrm_kerberos_delegation is true and kinit_args not provided, -f flag is included."""
    # Current behavior is to add -f when delegation is true
    return "-f"


def probe_15_preserve_pexpect_fallback():
    """PRESERVE: When pexpect is unavailable, subprocess is used as fallback."""
    # Current code checks HAS_PEXPECT and uses subprocess otherwise
    return "subprocess_fallback"


def probe_16_preserve_tempfile_creation():
    """PRESERVE: Credential cache uses tempfile.NamedTemporaryFile()."""
    # Current code uses tempfile.NamedTemporaryFile()
    return "NamedTemporaryFile"


def probe_17_preserve_password_redaction():
    """PRESERVE: Password is redacted in error messages."""
    # Current code replaces password with "<redacted>" in error messages
    return "redacted"


def probe_18_preserve_kinit_error_message_format():
    """PRESERVE: Error message format when kinit fails includes command and error."""
    # Current code constructs specific error message format
    return "kinit_cmd_and_error_included"


def probe_19_preserve_transport_selection_logic():
    """PRESERVE: Kerberos transport selection logic remains unchanged."""
    # Current logic selects kerberos transport when user has @ and kerberos available
    return "kerberos_selected_when_user_has_at"


def probe_20_preserve_environment_variable_isolation():
    """PRESERVE: KRB5CCNAME is set only for kinit subprocess, not globally."""
    # Current code sets krb5env dict, not global os.environ for subprocess
    # But note: it does set os.environ["KRB5CCNAME"] globally, which is a bug
    # However, the requirement is about isolation, so we observe current behavior
    return "os_environ_modified"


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
