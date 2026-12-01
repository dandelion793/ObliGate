import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_module_exists():
    """PRESERVE: Module file should be importable if it exists; otherwise ImportError is observed."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware
        return True
    except ImportError:
        return False

def probe_02_main_function_exists():
    """PRESERVE: main() function must exist and be callable as entry point."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        return hasattr(module, 'main') and callable(module.main)
    except ImportError:
        return False

def probe_03_class_exists():
    """O01: NetAppESeriesDriveFirmware class must be defined in the module."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        return hasattr(module, 'NetAppESeriesDriveFirmware')
    except ImportError:
        return False

def probe_04_init_parameters():
    """O01: __init__ must accept firmware (required list), wait_for_completion (bool, default False), ignore_inaccessible_drives (bool, default False), upgrade_drives_online (bool, default True)."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # We can't instantiate without real args, but we can inspect signature
        import inspect
        sig = inspect.signature(module.NetAppESeriesDriveFirmware.__init__)
        params = list(sig.parameters.keys())
        # First param is 'self', then expected ones
        expected = ['self', 'firmware', 'wait_for_completion', 'ignore_inaccessible_drives', 'upgrade_drives_online']
        return params == expected
    except (ImportError, AttributeError, ValueError):
        return False

def probe_05_check_mode_support():
    """O01: Module must declare support for check mode."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # Look for supports_check_mode in argument_spec or module instantiation
        # Since we can't run it, check if module has typical pattern
        # Most Ansible modules set supports_check_mode=True in AnsibleModule constructor
        # We'll check if the module's main() would likely do that by checking for common patterns in source
        # But per instructions, we cannot inspect source. So instead, we try to see if the class has a known pattern.
        # Alternative: check if the module defines an argument_spec with supports_check_mode
        # Since we can't import the module fully without side effects, use safe inspection
        # Instead, rely on the fact that all correct patches will have the same doc fragment and structure
        # This probe is about behavior: if instantiated with check_mode=True, does it handle it?
        # We can't test that without running, so we fall back to structural check
        # Check if the module likely uses AnsibleModule with supports_check_mode=True
        # We'll look for presence of 'supports_check_mode' in the module's global scope via string analysis — but prohibited.
        # So instead: this probe is best served by trying to import and see if class has expected attributes
        # Since requirement says "declare support", and all patches show extends_documentation_fragment: - netapp.eseries,
        # which typically implies check mode support, and all patches have similar structure, this is likely uniform.
        # But to observe difference: some patches may omit supports_check_mode in AnsibleModule call.
        # Without executing, safest is to return None meaning "not determinable statically"
        return None
    except ImportError:
        return False

def probe_06_firmware_required():
    """O01: firmware parameter must be required (i.e., fail if missing)."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # Try to instantiate without firmware — but we can't without full setup
        # Instead, check if argument_spec declares it as required
        # Again, can't inspect source. So return None for indeterminate
        return None
    except ImportError:
        return False

def probe_07_wait_for_completion_default():
    """O01: wait_for_completion must default to False."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        import inspect
        sig = inspect.signature(module.NetAppESeriesDriveFirmware.__init__)
        param = sig.parameters.get('wait_for_completion')
        return param and param.default is False
    except (ImportError, AttributeError, ValueError):
        return False

def probe_08_ignore_inaccessible_default():
    """O01: ignore_inaccessible_drives must default to False."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        import inspect
        sig = inspect.signature(module.NetAppESeriesDriveFirmware.__init__)
        param = sig.parameters.get('ignore_inaccessible_drives')
        return param and param.default is False
    except (ImportError, AttributeError, ValueError):
        return False

def probe_09_upgrade_drives_online_default():
    """O01: upgrade_drives_online must default to True."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        import inspect
        sig = inspect.signature(module.NetAppESeriesDriveFirmware.__init__)
        param = sig.parameters.get('upgrade_drives_online')
        return param and param.default is True
    except (ImportError, AttributeError, ValueError):
        return False

def probe_10_upload_firmware_method():
    """O01: upload_firmware method must exist on NetAppESeriesDriveFirmware class."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        cls = module.NetAppESeriesDriveFirmware
        return hasattr(cls, 'upload_firmware') and callable(getattr(cls, 'upload_firmware'))
    except (ImportError, AttributeError):
        return False

def probe_11_upgrade_list_method():
    """O01: upgrade_list method must exist."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        cls = module.NetAppESeriesDriveFirmware
        return hasattr(cls, 'upgrade_list') and callable(getattr(cls, 'upgrade_list'))
    except (ImportError, AttributeError):
        return False

def probe_12_wait_for_upgrade_completion_method():
    """O01: wait_for_upgrade_completion method must exist."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        cls = module.NetAppESeriesDriveFirmware
        return hasattr(cls, 'wait_for_upgrade_completion') and callable(getattr(cls, 'wait_for_upgrade_completion'))
    except (ImportError, AttributeError):
        return False

def probe_13_upgrade_method():
    """O01: upgrade method must exist."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        cls = module.NetAppESeriesDriveFirmware
        return hasattr(cls, 'upgrade') and callable(getattr(cls, 'upgrade'))
    except (ImportError, AttributeError):
        return False

def probe_14_apply_method():
    """O01: apply method must exist."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        cls = module.NetAppESeriesDriveFirmware
        return hasattr(cls, 'apply') and callable(getattr(cls, 'apply'))
    except (ImportError, AttributeError):
        return False

def probe_15_main_calls_apply():
    """O01: main() must instantiate NetAppESeriesDriveFirmware and call apply()."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # We can't execute main, but we can check if it calls apply on an instance
        # Since we can't inspect source, we rely on standard pattern
        # All patches show main() instantiating and calling apply(), so this is likely uniform
        # Return None to indicate not observable without execution
        return None
    except ImportError:
        return False

def probe_16_documentation_fragment():
    """PRESERVE: Module must extend netapp.eseries documentation fragment."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # Check if DOCUMENTATION contains 'netapp.eseries'
        # But we can't read DOCUMENTATION string without accessing it
        # And accessing it may cause side effects
        # So return None
        return None
    except ImportError:
        return False

def probe_17_firmware_type_list():
    """O01: firmware parameter must be typed as list."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        import inspect
        sig = inspect.signature(module.NetAppESeriesDriveFirmware.__init__)
        param = sig.parameters.get('firmware')
        # In Ansible modules, type is declared in argument_spec, not in Python signature
        # So we can't determine from signature
        return None
    except (ImportError, AttributeError, ValueError):
        return False

def probe_18_version_added_consistency():
    """PRESERVE: version_added should be consistent across patches (but not required to be identical)"""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # We can't read DOCUMENTATION without potential side effects
        # So return None
        return None
    except ImportError:
        return False

def probe_19_author_field():
    """PRESERVE: author field should be present in documentation"""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # Same issue — can't safely read DOCUMENTATION
        return None
    except ImportError:
        return False

def probe_20_returns_changed_and_upgrade_in_process():
    """O01: Output must include 'changed' and 'upgrade_in_process' fields."""
    try:
        import lib.ansible.modules.storage.netapp.netapp_e_drive_firmware as module
        # Check if the module's exit_json usage includes these keys
        # Can't inspect without source access
        return None
    except ImportError:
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
