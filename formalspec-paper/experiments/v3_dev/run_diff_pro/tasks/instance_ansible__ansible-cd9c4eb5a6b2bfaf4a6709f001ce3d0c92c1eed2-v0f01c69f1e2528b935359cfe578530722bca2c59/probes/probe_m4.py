import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock

def probe_01_returns_empty_dict_when_sysinfo_absent():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns '{}' when '/proc/sysinfo' is absent"""
    # Simulate absence of /proc/sysinfo by mocking os.path.exists
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = False
        # Import the module and class dynamically to avoid ImportError if method doesn't exist
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            hw = LinuxHardware(MagicMock())
            result = hw.get_sysinfo_facts()
            return result
        except (ImportError, AttributeError):
            # Method doesn't exist in unchanged code
            return {}

def probe_02_returns_dict_with_exact_keys_when_sysinfo_present():
    """O01: when present, returns a mapping with exactly the keys system_vendor, 'product_name', 'product_serial', 'product_version', and 'product_uuid'"""
    # Create a temporary /proc/sysinfo file with minimal content
    with tempfile.TemporaryDirectory() as tmpdir:
        sysinfo_path = os.path.join(tmpdir, 'sysinfo')
        with open(sysinfo_path, 'w') as f:
            f.write("Manufacturer: IBM\n")
            f.write("Type: z15\n")
            f.write("Sequence Code: 001234567\n")
            f.write("Version: R2.1\n")
            f.write("UUID: 123e4567-e89b-12d3-a456-426614174000\n")
        
        with patch('os.path.exists') as mock_exists:
            mock_exists.return_value = True
            with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
                mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\nVersion: R2.1\nUUID: 123e4567-e89b-12d3-a456-426614174000\n"
                try:
                    from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                    hw = LinuxHardware(MagicMock())
                    result = hw.get_sysinfo_facts()
                    # Return just the keys to observe structure
                    return sorted(result.keys()) if isinstance(result, dict) else result
                except (ImportError, AttributeError):
                    return {}

def probe_03_product_serial_leading_zeros_removed():
    """O01: with leading zeros removed from the serial; any key not discovered remains 'NA' [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    # Test with serial having leading zeros
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('product_serial', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'

def probe_04_product_serial_all_zeros_case():
    """O01: handles all-zeros serial correctly [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    # Test with serial being all zeros
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 000000000\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('product_serial', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'

def probe_05_missing_keys_remain_na():
    """O01: any key not discovered remains 'NA' [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    # Test with only Manufacturer present
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return {
                    'system_vendor': result.get('system_vendor', 'MISSING'),
                    'product_name': result.get('product_name', 'MISSING'),
                    'product_serial': result.get('product_serial', 'MISSING'),
                    'product_version': result.get('product_version', 'MISSING'),
                    'product_uuid': result.get('product_uuid', 'MISSING')
                }
            except (ImportError, AttributeError):
                return {'ERROR': 'NOT_IMPLEMENTED'}

def probe_06_sysinfo_not_present_returns_empty_dict():
    """O01: returns '{}' when '/proc/sysinfo' is absent [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    # This is same as probe_01 but we want to verify consistency
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = False
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            hw = LinuxHardware(MagicMock())
            result = hw.get_sysinfo_facts()
            return result
        except (ImportError, AttributeError):
            return {}

def probe_07_sysinfo_empty_content_handling():
    """O01: handles empty /proc/sysinfo content gracefully [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = ""
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result
            except (ImportError, AttributeError):
                return {}

def probe_08_sysinfo_whitespace_only_content():
    """O01: handles whitespace-only /proc/sysinfo content [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "   \n\t\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result
            except (ImportError, AttributeError):
                return {}

def probe_09_sysinfo_malformed_lines():
    """O01: handles malformed lines (no colon) gracefully [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nInvalid line without colon\nType: z15\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return {
                    'system_vendor': result.get('system_vendor', 'MISSING'),
                    'product_name': result.get('product_name', 'MISSING')
                }
            except (ImportError, AttributeError):
                return {'ERROR': 'NOT_IMPLEMENTED'}

def probe_10_sysinfo_duplicate_keys():
    """O01: handles duplicate keys (last occurrence wins) [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nManufacturer: Red Hat\nType: z15\nType: z16\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return {
                    'system_vendor': result.get('system_vendor', 'MISSING'),
                    'product_name': result.get('product_name', 'MISSING')
                }
            except (ImportError, AttributeError):
                return {'ERROR': 'NOT_IMPLEMENTED'}

def probe_11_populate_calls_get_sysinfo_facts():
    """PRESERVE: populate() method calls get_sysinfo_facts() when available [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    # Check if populate method attempts to call get_sysinfo_facts
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        # Mock the method to see if it's called
        hw = LinuxHardware(MagicMock())
        # We can't easily detect if it's called without patching, so instead check if the method exists
        # and if populate would call it by inspecting the source or behavior
        # Instead, we'll try to call populate and see if it fails when get_sysinfo_facts is missing
        # But since we can't modify the real populate, we'll check existence
        has_method = hasattr(hw, 'get_sysinfo_facts')
        return has_method
    except ImportError:
        return False

def probe_12_get_sysinfo_facts_exists():
    """PRESERVE: get_sysinfo_facts method exists on LinuxHardware class [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        hw = LinuxHardware(MagicMock())
        return hasattr(hw, 'get_sysinfo_facts')
    except ImportError:
        return False

def probe_13_integration_with_hardware_facts():
    """PRESERVE: get_sysinfo_facts results are integrated into hardware_facts dictionary [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    # This is hard to test without the full setup, but we can check if the pattern exists
    # by looking for the integration pattern in the populate method
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        # We'll check if the method exists and if the class has the expected structure
        hw = LinuxHardware(MagicMock())
        # Try to call populate with mocks
        with patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_cpu_facts') as mock_cpu, \
             patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_memory_facts') as mock_mem, \
             patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_dmi_facts') as mock_dmi, \
             patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_device_facts') as mock_dev, \
             patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_uptime_facts') as mock_uptime, \
             patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_lvm_facts') as mock_lvm, \
             patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_mount_facts') as mock_mount:
            mock_cpu.return_value = {}
            mock_mem.return_value = {}
            mock_dmi.return_value = {}
            mock_dev.return_value = {}
            mock_uptime.return_value = {}
            mock_lvm.return_value = {}
            mock_mount.return_value = {}
            
            # Mock get_sysinfo_facts if it exists
            if hasattr(hw, 'get_sysinfo_facts'):
                with patch('lib.ansible.module_utils.facts.hardware.linux.LinuxHardware.get_sysinfo_facts') as mock_sysinfo:
                    mock_sysinfo.return_value = {'system_vendor': 'IBM'}
                    result = hw.populate()
                    # Check if system_vendor appears in result
                    return 'system_vendor' in result
            else:
                return False
    except ImportError:
        return False

def probe_14_sysinfo_fails_gracefully_on_ioerror():
    """O01: handles IOError/OSError from reading /proc/sysinfo gracefully [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.side_effect = OSError("Permission denied")
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result
            except (ImportError, AttributeError):
                return {}

def probe_15_sysinfo_fails_gracefully_on_ioerror_alternative():
    """O01: handles IOError/OSError from reading /proc/sysinfo gracefully (alternative path) [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.side_effect = IOError("No such file")
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result
            except (ImportError, AttributeError):
                return {}

def probe_16_product_version_from_version_line():
    """O01: product_version comes from 'Version:' line [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\nVersion: R2.1\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('product_version', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'

def probe_17_product_uuid_from_uuid_line():
    """O01: product_uuid comes from 'UUID:' line [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\nUUID: 123e4567-e89b-12d3-a456-426614174000\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('product_uuid', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'

def probe_18_product_serial_from_sequence_code_line():
    """O01: product_serial comes from 'Sequence Code:' line [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('product_serial', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'

def probe_19_system_vendor_from_manufacturer_line():
    """O01: system_vendor comes from 'Manufacturer:' line [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('system_vendor', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'

def probe_20_product_name_from_type_line():
    """O01: product_name comes from 'Type:' line [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True
        with patch('lib.ansible.module_utils.facts.hardware.linux.get_file_content') as mock_get_content:
            mock_get_content.return_value = "Manufacturer: IBM\nType: z15\nSequence Code: 001234567\n"
            try:
                from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
                hw = LinuxHardware(MagicMock())
                result = hw.get_sysinfo_facts()
                return result.get('product_name', 'MISSING')
            except (ImportError, AttributeError):
                return 'NOT_IMPLEMENTED'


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
