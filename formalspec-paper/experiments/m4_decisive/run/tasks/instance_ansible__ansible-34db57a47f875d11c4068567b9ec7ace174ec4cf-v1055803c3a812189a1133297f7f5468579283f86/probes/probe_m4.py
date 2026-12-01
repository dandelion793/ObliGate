import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_initialization_from_proc_cpuinfo():
    """O01: The fact must be initialized from the existing processor count value (processor_occurence) derived from /proc/cpuinfo."""
    # Mock get_file_lines to return cpuinfo with 4 processors
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = [
            'processor\t: 0',
            'processor\t: 1',
            'processor\t: 2',
            'processor\t: 3',
            'vendor_id\t: GenuineIntel'
        ]
        # Mock os.access to allow reading
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            # Import and call get_cpu_facts
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            # Create a minimal mock module
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # Check if processor_nproc is present and equals initial processor count
            # In original code, processor_occurence would be 4 from the 4 'processor' lines
            # But note: the current get_cpu_facts doesn't have processor_nproc yet
            # So we expect it NOT to be present in unchanged code
            return 'processor_nproc' in facts

def probe_02_sched_getaffinity_available():
    """O01: If os.sched_getaffinity(0) is available, the fact must report the length of the returned CPU affinity mask."""
    # Mock os.sched_getaffinity to be available and return a set of 2 CPUs
    with patch('os.sched_getaffinity') as mock_sched_getaffinity:
        mock_sched_getaffinity.return_value = {0, 1}
        with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
            mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2', 'processor\t: 3']
            with patch('os.access') as mock_access:
                mock_access.return_value = True
                from ansible.module_utils.facts.hardware.linux import LinuxHardware
                from ansible.module_utils.basic import AnsibleModule
                
                mock_module = MagicMock()
                mock_module.run_command_environ_update = {}
                mock_module.get_bin_path = MagicMock()
                mock_module.run_command = MagicMock()
                
                hardware = LinuxHardware(mock_module)
                facts = hardware.get_cpu_facts()
                
                # In patched implementation, processor_nproc should be 2
                # But in unchanged code, it won't exist, so we check for presence
                return facts.get('processor_nproc')

def probe_03_sched_getaffinity_unavailable():
    """O01: If os.sched_getaffinity is not available, fall back to nproc binary."""
    # Mock os.sched_getaffinity to raise AttributeError (not available)
    with patch('os.sched_getaffinity', side_effect=AttributeError):
        # Mock get_bin_path to find nproc
        with patch('ansible.module_utils.common.process.get_bin_path') as mock_get_bin_path:
            mock_get_bin_path.return_value = '/usr/bin/nproc'
            # Mock run_command to return '3' with rc=0
            with patch('ansible.module_utils.facts.hardware.linux.LinuxHardware.run_command') as mock_run_command:
                mock_run_command.return_value = (0, '3\n', '')
                with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                    mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2', 'processor\t: 3']
                    with patch('os.access') as mock_access:
                        mock_access.return_value = True
                        from ansible.module_utils.facts.hardware.linux import LinuxHardware
                        from ansible.module_utils.basic import AnsibleModule
                        
                        mock_module = MagicMock()
                        mock_module.run_command_environ_update = {}
                        mock_module.get_bin_path = mock_get_bin_path
                        mock_module.run_command = mock_run_command
                        
                        hardware = LinuxHardware(mock_module)
                        facts = hardware.get_cpu_facts()
                        
                        return facts.get('processor_nproc')

def probe_04_nproc_binary_not_found():
    """O01: If nproc binary not found, retain initial value from /proc/cpuinfo."""
    # Mock os.sched_getaffinity to raise AttributeError
    with patch('os.sched_getaffinity', side_effect=AttributeError):
        # Mock get_bin_path to raise ValueError
        with patch('ansible.module_utils.common.process.get_bin_path', side_effect=ValueError('not found')):
            with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2', 'processor\t: 3']
                with patch('os.access') as mock_access:
                    mock_access.return_value = True
                    from ansible.module_utils.facts.hardware.linux import LinuxHardware
                    from ansible.module_utils.basic import AnsibleModule
                    
                    mock_module = MagicMock()
                    mock_module.run_command_environ_update = {}
                    mock_module.get_bin_path = MagicMock(side_effect=ValueError('not found'))
                    mock_module.run_command = MagicMock()
                    
                    hardware = LinuxHardware(mock_module)
                    facts = hardware.get_cpu_facts()
                    
                    # Should fall back to processor_occurence which is 4
                    return facts.get('processor_nproc')

def probe_05_nproc_binary_fails():
    """O01: If nproc binary execution fails (non-zero return code), retain initial value."""
    # Mock os.sched_getaffinity to raise AttributeError
    with patch('os.sched_getaffinity', side_effect=AttributeError):
        # Mock get_bin_path to find nproc
        with patch('ansible.module_utils.common.process.get_bin_path') as mock_get_bin_path:
            mock_get_bin_path.return_value = '/usr/bin/nproc'
            # Mock run_command to return rc=1
            with patch('ansible.module_utils.facts.hardware.linux.LinuxHardware.run_command') as mock_run_command:
                mock_run_command.return_value = (1, '', 'error')
                with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                    mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2', 'processor\t: 3']
                    with patch('os.access') as mock_access:
                        mock_access.return_value = True
                        from ansible.module_utils.facts.hardware.linux import LinuxHardware
                        from ansible.module_utils.basic import AnsibleModule
                        
                        mock_module = MagicMock()
                        mock_module.run_command_environ_update = {}
                        mock_module.get_bin_path = mock_get_bin_path
                        mock_module.run_command = mock_run_command
                        
                        hardware = LinuxHardware(mock_module)
                        facts = hardware.get_cpu_facts()
                        
                        return facts.get('processor_nproc')

def probe_06_processor_vcpus_unchanged():
    """PRESERVE: The implementation must not modify or change the behavior of existing processor facts such as ansible_processor_vcpus."""
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = [
            'processor\t: 0',
            'processor\t: 1',
            'vendor_id\t: GenuineIntel',
            'cpu cores\t: 2',
            'siblings\t: 4'
        ]
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # Check that processor_vcpus is computed and present
            # In original code, it should be computed as processor_threads_per_core * processor_count * processor_cores
            # With our mock data: siblings=4, cpu cores=2, so threads_per_core=2, count=1 (since only one physical id), cores=2 -> vcpus=4
            return facts.get('processor_vcpus')

def probe_07_processor_count_unchanged():
    """PRESERVE: The implementation must not modify or change the behavior of existing processor facts such as ansible_processor_count."""
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2', 'processor\t: 3']
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            return facts.get('processor_count')

def probe_08_processor_cores_unchanged():
    """PRESERVE: The implementation must not modify or change the behavior of existing processor facts such as ansible_processor_cores."""
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = [
            'processor\t: 0',
            'processor\t: 1',
            'cpu cores\t: 2'
        ]
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            return facts.get('processor_cores')

def probe_09_processor_threads_per_core_unchanged():
    """PRESERVE: The implementation must not modify or change the behavior of existing processor facts such as ansible_processor_threads_per_core."""
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = [
            'processor\t: 0',
            'processor\t: 1',
            'siblings\t: 4',
            'cpu cores\t: 2'
        ]
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            return facts.get('processor_threads_per_core')

def probe_10_public_name_exposed():
    """O01: The key processor_nproc must be included in the returned facts dictionary and exposed through the setup module under the public name ansible_processor_nproc."""
    # This probe checks the naming convention - the internal key should be processor_nproc
    # and it should be exposed as ansible_processor_nproc in the final facts
    # Since setup module wraps the facts, we check the internal key presence
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1']
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # Check if processor_nproc key exists in the returned facts
            return 'processor_nproc' in facts

def probe_11_no_proc_cpuinfo_access():
    """O01: When /proc/cpuinfo is not accessible, the fallback logic should still work."""
    # Mock os.access to deny access to /proc/cpuinfo
    with patch('os.access') as mock_access:
        mock_access.return_value = False
        # Mock os.sched_getaffinity to return 1 CPU
        with patch('os.sched_getaffinity') as mock_sched_getaffinity:
            mock_sched_getaffinity.return_value = {0}
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # Should still have processor_nproc from sched_getaffinity
            return facts.get('processor_nproc')

def probe_12_nproc_returns_non_integer():
    """O01: When nproc returns non-integer output, fallback to initial value."""
    # Mock os.sched_getaffinity to raise AttributeError
    with patch('os.sched_getaffinity', side_effect=AttributeError):
        # Mock get_bin_path to find nproc
        with patch('ansible.module_utils.common.process.get_bin_path') as mock_get_bin_path:
            mock_get_bin_path.return_value = '/usr/bin/nproc'
            # Mock run_command to return non-integer output
            with patch('ansible.module_utils.facts.hardware.linux.LinuxHardware.run_command') as mock_run_command:
                mock_run_command.return_value = (0, 'invalid\n', '')
                with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                    mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2']
                    with patch('os.access') as mock_access:
                        mock_access.return_value = True
                        from ansible.module_utils.facts.hardware.linux import LinuxHardware
                        from ansible.module_utils.basic import AnsibleModule
                        
                        mock_module = MagicMock()
                        mock_module.run_command_environ_update = {}
                        mock_module.get_bin_path = mock_get_bin_path
                        mock_module.run_command = mock_run_command
                        
                        hardware = LinuxHardware(mock_module)
                        facts = hardware.get_cpu_facts()
                        
                        # Should fall back to processor_occurence = 3
                        return facts.get('processor_nproc')

def probe_13_empty_cpuinfo():
    """O01: When /proc/cpuinfo is empty, processor_occurence should be 0."""
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = []
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # processor_occurence should be 0, so processor_nproc should be 0 if no other methods succeed
            return facts.get('processor_nproc')

def probe_14_sched_getaffinity_empty_set():
    """O01: When os.sched_getaffinity(0) returns empty set, processor_nproc should be 0."""
    with patch('os.sched_getaffinity') as mock_sched_getaffinity:
        mock_sched_getaffinity.return_value = set()
        with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
            mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2']
            with patch('os.access') as mock_access:
                mock_access.return_value = True
                from ansible.module_utils.facts.hardware.linux import LinuxHardware
                from ansible.module_utils.basic import AnsibleModule
                
                mock_module = MagicMock()
                mock_module.run_command_environ_update = {}
                mock_module.get_bin_path = MagicMock()
                mock_module.run_command = MagicMock()
                
                hardware = LinuxHardware(mock_module)
                facts = hardware.get_cpu_facts()
                
                return facts.get('processor_nproc')

def probe_15_nproc_returns_whitespace():
    """O01: When nproc returns whitespace-only output, fallback to initial value."""
    with patch('os.sched_getaffinity', side_effect=AttributeError):
        with patch('ansible.module_utils.common.process.get_bin_path') as mock_get_bin_path:
            mock_get_bin_path.return_value = '/usr/bin/nproc'
            with patch('ansible.module_utils.facts.hardware.linux.LinuxHardware.run_command') as mock_run_command:
                mock_run_command.return_value = (0, '   \n', '')
                with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                    mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1']
                    with patch('os.access') as mock_access:
                        mock_access.return_value = True
                        from ansible.module_utils.facts.hardware.linux import LinuxHardware
                        from ansible.module_utils.basic import AnsibleModule
                        
                        mock_module = MagicMock()
                        mock_module.run_command_environ_update = {}
                        mock_module.get_bin_path = mock_get_bin_path
                        mock_module.run_command = mock_run_command
                        
                        hardware = LinuxHardware(mock_module)
                        facts = hardware.get_cpu_facts()
                        
                        return facts.get('processor_nproc')

def probe_16_processor_nproc_in_final_facts():
    """O01: The processor_nproc key must be included in the returned facts dictionary."""
    # This is similar to probe_10 but focuses on the dictionary inclusion requirement
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1']
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # Check the exact key presence and type
            nproc_val = facts.get('processor_nproc')
            return {'key_exists': 'processor_nproc' in facts, 'value_type': type(nproc_val).__name__ if nproc_val is not None else None}

def probe_17_ansible_processor_nproc_exposed():
    """O01: Exposed through setup module under the public name ansible_processor_nproc."""
    # Since setup module wraps the facts, we check if the public name mapping exists
    # In the setup module, facts are prefixed with 'ansible_' automatically
    # So processor_nproc becomes ansible_processor_nproc
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1']
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # The setup module will add 'ansible_' prefix, so we check if the key would be present
            # This probe observes whether the internal key exists, which is necessary for exposure
            return 'processor_nproc' in facts

def probe_18_no_side_effects_on_other_facts():
    """PRESERVE: The implementation must not modify or change the behavior of existing processor facts."""
    with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
        mock_get_lines.return_value = [
            'processor\t: 0',
            'processor\t: 1',
            'vendor_id\t: GenuineIntel',
            'model name\t: Intel(R) Core(TM) i7-8650U CPU @ 1.90GHz',
            'cpu cores\t: 2',
            'siblings\t: 4'
        ]
        with patch('os.access') as mock_access:
            mock_access.return_value = True
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            from ansible.module_utils.basic import AnsibleModule
            
            mock_module = MagicMock()
            mock_module.run_command_environ_update = {}
            mock_module.get_bin_path = MagicMock()
            mock_module.run_command = MagicMock()
            
            hardware = LinuxHardware(mock_module)
            facts = hardware.get_cpu_facts()
            
            # Collect all existing processor facts to ensure they're present and unchanged
            existing_keys = [
                'processor', 'processor_count', 'processor_cores', 
                'processor_threads_per_core', 'processor_vcpus'
            ]
            result = {}
            for key in existing_keys:
                result[key] = key in facts
            return result

def probe_19_sched_getaffinity_exception():
    """O01: When os.sched_getaffinity raises an exception, fallback to nproc."""
    with patch('os.sched_getaffinity', side_effect=OSError('Permission denied')):
        with patch('ansible.module_utils.common.process.get_bin_path') as mock_get_bin_path:
            mock_get_bin_path.return_value = '/usr/bin/nproc'
            with patch('ansible.module_utils.facts.hardware.linux.LinuxHardware.run_command') as mock_run_command:
                mock_run_command.return_value = (0, '2\n', '')
                with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                    mock_get_lines.return_value = ['processor\t: 0', 'processor\t: 1', 'processor\t: 2', 'processor\t: 3']
                    with patch('os.access') as mock_access:
                        mock_access.return_value = True
                        from ansible.module_utils.facts.hardware.linux import LinuxHardware
                        from ansible.module_utils.basic import AnsibleModule
                        
                        mock_module = MagicMock()
                        mock_module.run_command_environ_update = {}
                        mock_module.get_bin_path = mock_get_bin_path
                        mock_module.run_command = mock_run_command
                        
                        hardware = LinuxHardware(mock_module)
                        facts = hardware.get_cpu_facts()
                        
                        return facts.get('processor_nproc')

def probe_20_nproc_path_not_in_env():
    """O01: When nproc is not in PATH but in sbin paths, get_bin_path should find it."""
    with patch('os.sched_getaffinity', side_effect=AttributeError):
        # Mock get_bin_path to simulate finding nproc in /usr/sbin
        with patch('ansible.module_utils.common.process.get_bin_path') as mock_get_bin_path:
            mock_get_bin_path.return_value = '/usr/sbin/nproc'
            with patch('ansible.module_utils.facts.hardware.linux.LinuxHardware.run_command') as mock_run_command:
                mock_run_command.return_value = (0, '1\n', '')
                with patch('ansible.module_utils.facts.hardware.linux.get_file_lines') as mock_get_lines:
                    mock_get_lines.return_value = ['processor\t: 0']
                    with patch('os.access') as mock_access:
                        mock_access.return_value = True
                        from ansible.module_utils.facts.hardware.linux import LinuxHardware
                        from ansible.module_utils.basic import AnsibleModule
                        
                        mock_module = MagicMock()
                        mock_module.run_command_environ_update = {}
                        mock_module.get_bin_path = mock_get_bin_path
                        mock_module.run_command = mock_run_command
                        
                        hardware = LinuxHardware(mock_module)
                        facts = hardware.get_cpu_facts()
                        
                        return facts.get('processor_nproc')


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
