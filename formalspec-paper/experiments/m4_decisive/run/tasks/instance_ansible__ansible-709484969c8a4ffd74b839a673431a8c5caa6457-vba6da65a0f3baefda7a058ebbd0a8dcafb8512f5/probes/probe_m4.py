import sys
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock

def probe_01_uptime_seconds_present_in_openbsd_facts():
    """O01: The fact-gathering logic for BSD-based systems must provide an `uptime_seconds` fact"""
    # Simulate OpenBSDHardware.populate() call and check if uptime_seconds is in returned facts
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    # Mock module and sysctl response
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    
    # Mock run_command to return kern.boottime value
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', ''))
    
    # Patch get_sysctl to return mocked data including kern.boottime
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': '1609459200'}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        facts = hardware.populate()
        return 'uptime_seconds' in facts

def probe_02_uptime_seconds_calculated_correctly():
    """O01: uptime_seconds calculated as current time minus boot time"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', ''))
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': '1609459200'}
        with patch('ansible.module_utils.facts.hardware.openbsd.time.time') as mock_time:
            mock_time.return_value = 1609459260.0  # 60 seconds later
            hardware = OpenBSDHardware()
            hardware.module = mock_module
            facts = hardware.populate()
            return facts.get('uptime_seconds')

def probe_03_sysctl_kern_boottime_called():
    """O01: boot time must be retrieved by running the command `sysctl -n kern.boottime`"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    
    # Track what commands are run
    run_command_calls = []
    def mock_run_command(cmd, *args, **kwargs):
        run_command_calls.append(cmd)
        return (0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', '')
    
    mock_module.run_command = mock_run_command
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': '1609459200'}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        hardware.populate()
        # Check if sysctl -n kern.boottime was called
        return any('kern.boottime' in call for call in run_command_calls)

def probe_04_sysctl_missing_binary_raises_valueerror():
    """O01: If the `sysctl` command cannot be found or executed because the binary is missing, a `ValueError` must be raised"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None  # sysctl not found
    
    hardware = OpenBSDHardware()
    hardware.module = mock_module
    
    try:
        hardware.populate()
        return False
    except ValueError:
        return True
    except Exception:
        return False

def probe_05_sysctl_nonzero_exit_code_omits_uptime():
    """O01: If the command executes but returns a non-zero exit code, uptime_seconds fact should be omitted"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(1, '', 'command failed'))  # non-zero exit code
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        facts = hardware.populate()
        return 'uptime_seconds' not in facts

def probe_06_sysctl_invalid_numeric_output_omits_uptime():
    """O01: If output is not a valid numeric string for the requested fact, uptime_seconds fact should be omitted"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: invalid\n', ''))  # invalid numeric
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': 'invalid'}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        facts = hardware.populate()
        return 'uptime_seconds' not in facts

def probe_07_sysctl_empty_output_omits_uptime():
    """O01: Only used if the output is a non-empty numeric value"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime:\n', ''))  # empty value
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': ''}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        facts = hardware.populate()
        return 'uptime_seconds' not in facts

def probe_08_sysctl_multiline_parsing():
    """O01: The function for collecting sysctl facts must parse both single-line and multiline sysctl outputs"""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    # Simulate multiline output where second line is continuation
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', ''))
    
    # Test get_sysctl directly
    result = get_sysctl(mock_module, ['kern.boottime'])
    return 'kern.boottime' in result and isinstance(result['kern.boottime'], str)

def probe_09_sysctl_whitespace_continuation():
    """O01: Lines starting with whitespace are to be treated as continuations of the previous key's value"""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    # Multiline with continuation (whitespace indented)
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200,\n     usec = 0 }\n', ''))
    
    result = get_sysctl(mock_module, ['kern.boottime'])
    return 'kern.boottime' in result and 'usec' in result['kern.boottime']

def probe_10_sysctl_invalid_line_warning_logged():
    """O01: If a line cannot be parsed, warning must be logged: \"Unable to split sysctl line (<line content>): <exception message>\""""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    # Invalid line that can't be split
    mock_module.run_command = Mock(return_value=(0, 'invalid line without delimiter\nkern.boottime: 1609459200\n', ''))
    
    # Capture warnings by mocking module.warn
    warnings = []
    mock_module.warn = lambda msg: warnings.append(msg)
    
    result = get_sysctl(mock_module, ['kern.boottime'])
    return any('Unable to split sysctl line' in w for w in warnings)

def probe_11_sysctl_command_failure_warning_logged():
    """O01: If sysctl command fails, warning must be logged: \"Unable to read sysctl: <error message>\""""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    # Command fails with OSError
    mock_module.run_command = Mock(side_effect=OSError("No such file"))
    
    warnings = []
    mock_module.warn = lambda msg: warnings.append(msg)
    
    result = get_sysctl(mock_module, ['kern.boottime'])
    return any('Unable to read sysctl' in w for w in warnings)

def probe_12_sysctl_delimiter_support():
    """O01: Must support splitting on `=`, `:`, or space delimiters"""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    
    # Test = delimiter
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime = 1609459200\n', ''))
    result1 = get_sysctl(mock_module, ['kern.boottime'])
    
    # Test : delimiter
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: 1609459200\n', ''))
    result2 = get_sysctl(mock_module, ['kern.boottime'])
    
    # Test space delimiter
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime 1609459200\n', ''))
    result3 = get_sysctl(mock_module, ['kern.boottime'])
    
    return (
        'kern.boottime' in result1 and 
        'kern.boottime' in result2 and 
        'kern.boottime' in result3
    )

def probe_13_freebsd_hardware_includes_uptime():
    """PRESERVE: FreeBSD hardware facts collection should not break existing functionality"""
    try:
        from ansible.module_utils.facts.hardware.freebsd import FreeBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'hw.ncpu: 4\n', ''))
    
    hardware = FreeBSDHardware()
    hardware.module = mock_module
    facts = hardware.populate()
    
    # Check that core facts are still present
    return (
        'processor_count' in facts and
        'memtotal_mb' in facts and
        'swapfree_mb' in facts
    )

def probe_14_openbsd_hardware_includes_uptime():
    """PRESERVE: OpenBSD hardware facts collection should include uptime_seconds without breaking other facts"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', ''))
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {
            'kern.boottime': '1609459200',
            'hw.ncpu': '4',
            'hw.model': 'AMD Ryzen'
        }
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        facts = hardware.populate()
        
        # Check that uptime_seconds is present AND other facts are preserved
        return (
            'uptime_seconds' in facts and
            'processor_count' in facts and
            'processor' in facts
        )

def probe_15_sysctl_empty_dict_on_failure():
    """O01: If sysctl command fails, function must return an empty dictionary"""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(1, '', 'error'))
    
    result = get_sysctl(mock_module, ['kern.boottime'])
    return result == {}

def probe_16_openbsd_uptime_facts_called():
    """O01: The main OpenBSD hardware facts population logic must incorporate the uptime_seconds fact"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', ''))
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': '1609459200'}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        
        # Track if get_uptime_facts is called
        original_method = hardware.get_uptime_facts
        call_count = [0]
        def tracked_method():
            call_count[0] += 1
            return original_method()
        
        hardware.get_uptime_facts = tracked_method
        
        hardware.populate()
        return call_count[0] == 1

def probe_17_sysctl_mixed_valid_invalid_lines():
    """O01: Changes must be applied even when sysctl output contains mixture of valid and invalid lines"""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    # Mixed valid and invalid lines
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: 1609459200\ninvalid line\nhw.ncpu: 4\n', ''))
    
    warnings = []
    mock_module.warn = lambda msg: warnings.append(msg)
    
    result = get_sysctl(mock_module, ['kern.boottime', 'hw.ncpu'])
    return (
        'kern.boottime' in result and 
        'hw.ncpu' in result and
        len(warnings) >= 1
    )

def probe_18_freebsd_no_uptime_by_default():
    """PRESERVE: FreeBSD hardware facts should not include uptime_seconds (not required for FreeBSD)"""
    try:
        from ansible.module_utils.facts.hardware.freebsd import FreeBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'hw.ncpu: 4\n', ''))
    
    hardware = FreeBSDHardware()
    hardware.module = mock_module
    facts = hardware.populate()
    
    return 'uptime_seconds' not in facts

def probe_19_openbsd_uptime_facts_returns_dict():
    """O01: get_uptime_facts must return a dict containing uptime_seconds"""
    try:
        from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    mock_module.run_command = Mock(return_value=(0, 'kern.boottime: { sec = 1609459200, usec = 0 }\n', ''))
    
    with patch('ansible.module_utils.facts.hardware.openbsd.get_sysctl') as mock_get_sysctl:
        mock_get_sysctl.return_value = {'kern.boottime': '1609459200'}
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        result = hardware.get_uptime_facts()
        return isinstance(result, dict) and 'uptime_seconds' in result

def probe_20_sysctl_timeout_handling():
    """PRESERVE: sysctl calls should respect timeout mechanisms"""
    try:
        from ansible.module_utils.facts.sysctl import get_sysctl
    except ImportError:
        return None
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = '/sbin/sysctl'
    # Simulate timeout behavior by raising exception
    mock_module.run_command = Mock(side_effect=Exception("timeout"))
    
    warnings = []
    mock_module.warn = lambda msg: warnings.append(msg)
    
    result = get_sysctl(mock_module, ['kern.boottime'])
    return result == {} and len(warnings) > 0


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
