import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_mount_facts_module_exists():
    """O01: Check that mount_facts module file exists in expected location"""
    try:
        with open('lib/ansible/modules/mount_facts.py', 'r') as f:
            content = f.read()
        return {'exists': True, 'size': len(content)}
    except (IOError, OSError):
        return {'exists': False}

def probe_02_mount_facts_importable():
    """O01: Check that mount_facts can be imported without error"""
    try:
        import lib.ansible.modules.mount_facts
        return {'importable': True}
    except ImportError as e:
        return {'importable': False, 'error': str(e)}
    except Exception as e:
        return {'importable': False, 'error': str(e)}

def probe_03_devices_filtering_supported():
    """O03: Check that devices parameter accepts fnmatch patterns"""
    try:
        # Try to import the module and check for devices parameter in docstring or signature
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        # Since module may not exist yet, check if we can at least access the expected attribute
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'devices' in doc or 'devices:' in doc:
                return {'devices_param_present': True}
        return {'devices_param_present': False}
    except ImportError:
        return {'devices_param_present': False}
    except Exception:
        return {'devices_param_present': False}

def probe_04_fstypes_filtering_supported():
    """O03: Check that fstypes parameter accepts fnmatch patterns"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'fstypes' in doc or 'fstypes:' in doc:
                return {'fstypes_param_present': True}
        return {'fstypes_param_present': False}
    except ImportError:
        return {'fstypes_param_present': False}
    except Exception:
        return {'fstypes_param_present': False}

def probe_05_sources_parameter_configurable():
    """O02: Check that sources parameter is configurable and accepts list of sources"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'sources' in doc or 'sources:' in doc:
                return {'sources_param_present': True}
        return {'sources_param_present': False}
    except ImportError:
        return {'sources_param_present': False}
    except Exception:
        return {'sources_param_present': False}

def probe_06_mount_binary_parameter_supported():
    """O02: Check that mount_binary parameter is supported"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'mount_binary' in doc or 'mount_binary:' in doc:
                return {'mount_binary_param_present': True}
        return {'mount_binary_param_present': False}
    except ImportError:
        return {'mount_binary_param_present': False}
    except Exception:
        return {'mount_binary_param_present': False}

def probe_07_timeout_parameter_configurable():
    """O06: Check that timeout parameter is configurable"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'timeout' in doc or 'timeout:' in doc:
                return {'timeout_param_present': True}
        return {'timeout_param_present': False}
    except ImportError:
        return {'timeout_param_present': False}
    except Exception:
        return {'timeout_param_present': False}

def probe_08_on_timeout_parameter_supported():
    """O06: Check that on_timeout parameter supports error/warn/ignore"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'on_timeout' in doc or 'on_timeout:' in doc:
                return {'on_timeout_param_present': True}
        return {'on_timeout_param_present': False}
    except ImportError:
        return {'on_timeout_param_present': False}
    except Exception:
        return {'on_timeout_param_present': False}

def probe_09_include_aggregate_mounts_parameter():
    """O05: Check that include_aggregate_mounts parameter controls duplicate handling"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'include_aggregate_mounts' in doc or 'include_aggregate_mounts:' in doc:
                return {'include_aggregate_param_present': True}
        return {'include_aggregate_param_present': False}
    except ImportError:
        return {'include_aggregate_param_present': False}
    except Exception:
        return {'include_aggregate_param_present': False}

def probe_10_uuid_resolution_attempted():
    """O04: Check that device UUID resolution is attempted"""
    try:
        # Check if get_partition_uuid function exists and is used in mount facts logic
        from lib.ansible.module_utils.facts.hardware.linux import get_partition_uuid
        # Test with a mock partition name
        with patch('os.listdir') as mock_listdir, patch('os.path.realpath') as mock_realpath:
            mock_listdir.return_value = ['abc123']
            mock_realpath.return_value = '/dev/sda1'
            result = get_partition_uuid('sda1')
        return {'uuid_resolution_function_exists': True, 'result': result}
    except ImportError:
        return {'uuid_resolution_function_exists': False}
    except Exception as e:
        return {'uuid_resolution_function_exists': False, 'error': str(e)}

def probe_11_disk_usage_gathering():
    """O04: Check that disk usage statistics are gathered"""
    try:
        from lib.ansible.module_utils.facts.utils import get_mount_size
        # Test with a mock path that doesn't exist to see if function is callable
        result = get_mount_size('/nonexistent/path')
        return {'get_mount_size_callable': True, 'result': result}
    except ImportError:
        return {'get_mount_size_callable': False}
    except Exception as e:
        return {'get_mount_size_callable': False, 'error': str(e)}

def probe_12_gpfs_mount_inclusion():
    """PRESERVE: Check current ansible_mounts behavior with GPFS mounts (pre-fix)"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        # Simulate mtab line parsing logic that skips non-/ devices
        # This reproduces the current behavior described in the issue
        test_lines = [
            'store04 /mnt/nobackup gpfs rw,relatime 0 0',
            '/dev/sda1 / ext4 rw,relatime 0 0'
        ]
        
        # Replicate the filtering logic from the issue description
        filtered_mounts = []
        for line in test_lines:
            parts = line.split()
            if len(parts) >= 3:
                device = parts[0]
                fstype = parts[2]
                # Current logic: skip if not starting with '/' and no ':/' and not gpfs
                # But the bug is that it DOES skip gpfs - so this should filter out store04
                if not device.startswith('/') and ':/' not in device:
                    # This is the buggy condition that skips GPFS
                    continue
                filtered_mounts.append({'device': device, 'fstype': fstype})
        
        return {
            'gpfs_mounts_filtered': len([m for m in filtered_mounts if m['fstype'] == 'gpfs']) == 0,
            'total_mounts_found': len(filtered_mounts),
            'filtered_mounts': filtered_mounts
        }
    except ImportError:
        return {'gpfs_mounts_filtered': True, 'error': 'LinuxHardware not importable'}
    except Exception as e:
        return {'gpfs_mounts_filtered': True, 'error': str(e)}

def probe_13_standard_mount_inclusion():
    """PRESERVE: Check that standard /-prefixed mounts are included"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        test_lines = [
            '/dev/sda1 / ext4 rw,relatime 0 0',
            '/dev/mapper/vg-root /home xfs rw,relatime 0 0'
        ]
        
        filtered_mounts = []
        for line in test_lines:
            parts = line.split()
            if len(parts) >= 3:
                device = parts[0]
                fstype = parts[2]
                if not device.startswith('/') and ':/' not in device:
                    continue
                filtered_mounts.append({'device': device, 'fstype': fstype})
        
        return {
            'standard_mounts_included': len(filtered_mounts) == len(test_lines),
            'total_mounts_found': len(filtered_mounts),
            'filtered_mounts': filtered_mounts
        }
    except ImportError:
        return {'standard_mounts_included': False, 'error': 'LinuxHardware not importable'}
    except Exception as e:
        return {'standard_mounts_included': False, 'error': str(e)}

def probe_14_nfs_mount_handling():
    """PRESERVE: Check current handling of NFS mounts (which use :/ pattern)"""
    try:
        test_lines = [
            'server:/export /mnt/nfs nfs rw,relatime 0 0',
            '192.168.1.10:/data /mnt/data nfs4 rw,relatime 0 0'
        ]
        
        filtered_mounts = []
        for line in test_lines:
            parts = line.split()
            if len(parts) >= 3:
                device = parts[0]
                fstype = parts[2]
                if not device.startswith('/') and ':/' not in device:
                    continue
                filtered_mounts.append({'device': device, 'fstype': fstype})
        
        return {
            'nfs_mounts_included': len(filtered_mounts) == len(test_lines),
            'total_mounts_found': len(filtered_mounts),
            'filtered_mounts': filtered_mounts
        }
    except Exception as e:
        return {'nfs_mounts_included': False, 'error': str(e)}

def probe_15_fuse_mount_handling():
    """PRESERVE: Check current handling of FUSE mounts (which may not start with /)"""
    try:
        test_lines = [
            'sshfs#user@host:/remote /mnt/sshfs fuse.sshfs rw,nosuid,nodev,relatime 0 0',
            'gvfsd-fuse /run/user/1000/gvfs fuse.gvfsd-fuse rw,nosuid,nodev,relatime 0 0'
        ]
        
        filtered_mounts = []
        for line in test_lines:
            parts = line.split()
            if len(parts) >= 3:
                device = parts[0]
                fstype = parts[2]
                if not device.startswith('/') and ':/' not in device:
                    continue
                filtered_mounts.append({'device': device, 'fstype': fstype})
        
        return {
            'fuse_mounts_filtered': len(filtered_mounts) == 0,
            'total_mounts_found': len(filtered_mounts),
            'filtered_mounts': filtered_mounts
        }
    except Exception as e:
        return {'fuse_mounts_filtered': True, 'error': str(e)}

def probe_16_timeout_warning_behavior():
    """PRESERVE: Check that timeout warning is issued when mount facts timeout"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        # Check if the timeout warning code exists in the populate method
        # Look for the pattern "No mount facts were gathered due to timeout."
        import inspect
        source = inspect.getsource(LinuxHardware.populate)
        has_timeout_warning = 'No mount facts were gathered due to timeout.' in source
        return {'has_timeout_warning': has_timeout_warning}
    except ImportError:
        return {'has_timeout_warning': False}
    except Exception as e:
        return {'has_timeout_warning': False, 'error': str(e)}

def probe_17_mount_facts_output_structure():
    """O05: Check that mount_facts output includes mount_points dictionary"""
    try:
        # Check if the expected output structure is documented or implied
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'mount_points' in doc or 'mount_points:' in doc:
                return {'mount_points_in_output': True}
        return {'mount_points_in_output': False}
    except ImportError:
        return {'mount_points_in_output': False}
    except Exception:
        return {'mount_points_in_output': False}

def probe_18_aggregate_mounts_output_structure():
    """O05: Check that mount_facts output includes aggregate_mounts list"""
    try:
        import lib.ansible.modules.mount_facts
        module = lib.ansible.modules.mount_facts
        if hasattr(module, 'DOCUMENTATION'):
            doc = module.DOCUMENTATION
            if 'aggregate_mounts' in doc or 'aggregate_mounts:' in doc:
                return {'aggregate_mounts_in_output': True}
        return {'aggregate_mounts_in_output': False}
    except ImportError:
        return {'aggregate_mounts_in_output': False}
    except Exception:
        return {'aggregate_mounts_in_output': False}

def probe_19_warning_for_duplicates():
    """O05: Check that warning is issued for duplicate mount points"""
    try:
        # Check if warning functionality is available
        from lib.ansible.module_utils.common.warnings import warn
        # Test that warn function exists and is callable
        return {'warn_function_exists': callable(warn)}
    except ImportError:
        return {'warn_function_exists': False}
    except Exception as e:
        return {'warn_function_exists': False, 'error': str(e)}

def probe_20_timeout_error_class_available():
    """O06: Check that TimeoutError class is available for timeout handling"""
    try:
        from lib.ansible.module_utils.facts.timeout import TimeoutError
        return {'timeout_error_class_available': True}
    except ImportError:
        return {'timeout_error_class_available': False}
    except Exception as e:
        return {'timeout_error_class_available': False, 'error': str(e)}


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
