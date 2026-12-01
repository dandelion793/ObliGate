def probe_01_module_file_exists():
    """O01: Check that the module file path is defined and importable if it exists"""
    try:
        import os
        path = "lib/ansible/modules/storage/netapp/netapp_e_drive_firmware.py"
        return os.path.exists(path)
    except Exception:
        return False


def probe_02_class_definition():
    """O01: Check that NetAppESeriesDriveFirmware class is defined in the module"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        return hasattr(NetAppESeriesDriveFirmware, '__init__')
    except ImportError:
        return False
    except AttributeError:
        return False


def probe_03_main_function_exists():
    """O01: Check that main() function is defined in the module"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import main
        return callable(main)
    except ImportError:
        return False


def probe_04_init_parameters_exposed():
    """O01: Check that __init__ exposes required parameters firmware, wait_for_completion, ignore_inaccessible_drives, upgrade_drives_online"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        # We can't instantiate without module args, but we can check signature
        import inspect
        sig = inspect.signature(NetAppESeriesDriveFirmware.__init__)
        params = list(sig.parameters.keys())
        required = ['firmware', 'wait_for_completion', 'ignore_inaccessible_drives', 'upgrade_drives_online']
        return all(p in params for p in required)
    except ImportError:
        return False
    except Exception:
        return False


def probe_05_check_mode_support_declared():
    """O01: Check that the module declares support for check mode"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        # Check if supports_check_mode attribute exists and is True
        return getattr(NetAppESeriesDriveFirmware, 'supports_check_mode', False) is True
    except ImportError:
        return False


def probe_06_eseries_fragment_used():
    """O01: Check that E-Series connection fragment is used (by checking for expected base class or import pattern)"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_drive_firmware.py", "r") as f:
            content = f.read()
        # Look for common patterns: 'NetAppESeriesModule' base class or 'netapp.eseries' fragment
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module == 'ansible.module_utils.netapp' and any(alias.name == 'NetAppESeriesModule' for alias in node.names):
                    return True
            if isinstance(node, ast.ClassDef):
                for base in node.bases:
                    if isinstance(base, ast.Name) and base.id == 'NetAppESeriesModule':
                        return True
        return False
    except Exception:
        return False


def probe_07_upload_firmware_method_exists():
    """O01: Check that upload_firmware method is implemented"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        return hasattr(NetAppESeriesDriveFirmware, 'upload_firmware')
    except ImportError:
        return False


def probe_08_upgrade_list_method_exists():
    """O01: Check that upgrade_list method is implemented"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        return hasattr(NetAppESeriesDriveFirmware, 'upgrade_list')
    except ImportError:
        return False


def probe_09_wait_for_upgrade_completion_method_exists():
    """O01: Check that wait_for_upgrade_completion method is implemented"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        return hasattr(NetAppESeriesDriveFirmware, 'wait_for_upgrade_completion')
    except ImportError:
        return False


def probe_10_upgrade_method_exists():
    """O01: Check that upgrade method is implemented"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        return hasattr(NetAppESeriesDriveFirmware, 'upgrade')
    except ImportError:
        return False


def probe_11_apply_method_exists():
    """O01: Check that apply method is implemented"""
    try:
        from lib.ansible.modules.storage.netapp.netapp_e_drive_firmware import NetAppESeriesDriveFirmware
        return hasattr(NetAppESeriesDriveFirmware, 'apply')
    except ImportError:
        return False


def probe_12_main_calls_apply():
    """O01: Check that main() function calls apply() method"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_drive_firmware.py", "r") as f:
            content = f.read()
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'main':
                for stmt in node.body:
                    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
                        if isinstance(stmt.value.func, ast.Attribute) and stmt.value.func.attr == 'apply':
                            return True
        return False
    except Exception:
        return False


def probe_13_preserve_netapp_e_storage_system_imports():
    """PRESERVE: Check that netapp_e_storage_system still imports basic_auth_argument_spec and AnsibleModule"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_storage_system.py", "r") as f:
            content = f.read()
        tree = ast.parse(content)
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.module in ['ansible.module_utils.api', 'ansible.module_utils.basic']:
                    imports.extend([alias.name for alias in node.names])
        return 'basic_auth_argument_spec' in imports and 'AnsibleModule' in imports
    except Exception:
        return False


def probe_14_preserve_netapp_e_facts_base_class():
    """PRESERVE: Check that netapp_e_facts still inherits from NetAppESeriesModule"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_facts.py", "r") as f:
            content = f.read()
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef) and node.name == 'Facts':
                for base in node.bases:
                    if isinstance(base, ast.Name) and base.id == 'NetAppESeriesModule':
                        return True
        return False
    except Exception:
        return False


def probe_15_preserve_netapp_e_facts_request_method():
    """PRESERVE: Check that netapp_e_facts still uses self.request() method"""
    try:
        with open("lib/ansible/modules/storage/netapp/netapp_e_facts.py", "r") as f:
            content = f.read()
        return 'self.request(' in content
    except Exception:
        return False


def probe_16_preserve_netapp_e_storage_system_request_function():
    """PRESERVE: Check that netapp_e_storage_system still defines request() function"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_storage_system.py", "r") as f:
            content = f.read()
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'request':
                return True
        return False
    except Exception:
        return False


def probe_17_preserve_netapp_e_storage_system_do_post():
    """PRESERVE: Check that netapp_e_storage_system still defines do_post() function"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_storage_system.py", "r") as f:
            content = f.read()
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == 'do_post':
                return True
        return False
    except Exception:
        return False


def probe_18_error_message_substring_upload():
    """O01: Check that upload_firmware failure includes 'Failed to upload drive firmware' substring"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_drive_firmware.py", "r") as f:
            content = f.read()
        # Look for the exact substring in string literals
        return '"Failed to upload drive firmware"' in content or "'Failed to upload drive firmware'" in content
    except Exception:
        return False


def probe_19_error_message_substring_online_upgrade():
    """O01: Check that upgrade_list failure includes 'Drive is not capable of online upgrade.' substring"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_drive_firmware.py", "r") as f:
            content = f.read()
        return '"Drive is not capable of online upgrade."' in content or "'Drive is not capable of online upgrade.'" in content
    except Exception:
        return False


def probe_20_error_message_substring_timeout():
    """O01: Check that wait_for_upgrade_completion failure includes 'Timed out waiting for drive firmware upgrade.' substring"""
    try:
        import ast
        with open("lib/ansible/modules/storage/netapp/netapp_e_drive_firmware.py", "r") as f:
            content = f.read()
        return '"Timed out waiting for drive firmware upgrade."' in content or "'Timed out waiting for drive firmware upgrade.'" in content
    except Exception:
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
