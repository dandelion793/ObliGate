import os
import tempfile
import shutil

def probe_01_get_sysinfo_facts_absent():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns '{}' when '/proc/sysinfo' is absent"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        return LinuxHardware.get_sysinfo_facts()
    except AttributeError:
        # Method doesn't exist yet in unchanged code
        return None
    except Exception as e:
        return type(e).__name__

def probe_02_get_sysinfo_facts_present_empty():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns mapping with exactly keys when '/proc/sysinfo' present but empty"""
    # Create temporary directory and mock /proc/sysinfo
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        # Write empty file
        with open(proc_sysinfo, 'w') as f:
            pass
            
        # Monkey patch os.path.exists and get_file_content
        original_exists = os.path.exists
        original_get_content = None
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        def mock_get_file_content(path):
            if path == '/proc/sysinfo':
                return ''
            # Import inside to avoid early import errors
            from ansible.module_utils.facts.utils import get_file_content as real_get_content
            return real_get_content(path)
        
        # Temporarily replace the functions
        os.path.exists = mock_exists
        try:
            from ansible.module_utils.facts.utils import get_file_content
            original_get_content = get_file_content
        except ImportError:
            pass
        
        # Try to call the method
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            # Restore
            os.path.exists = original_exists
            if original_get_content is not None:
                from ansible.module_utils.facts.utils import get_file_content
                # Can't easily restore without more complex mocking
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_03_get_sysinfo_facts_present_manufacturer_only():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns mapping with only system_vendor when only Manufacturer: present"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        # Write file with only Manufacturer line
        with open(proc_sysinfo, 'w') as f:
            f.write("Manufacturer: IBM\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_04_get_sysinfo_facts_present_type_only():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns mapping with only product_name when only Type: present"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Type: z15\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_05_get_sysinfo_facts_present_sequence_only():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns mapping with only product_serial when only Sequence Code: present"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Sequence Code: 00123456789\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_06_get_sysinfo_facts_present_all_keys():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns mapping with all five keys when all lines present"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Manufacturer: IBM\n")
            f.write("Type: z15\n")
            f.write("Sequence Code: 00123456789\n")
            f.write("Version: 1.0\n")
            f.write("UUID: 123e4567-e89b-12d3-a456-426614174000\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_07_get_sysinfo_facts_serial_leading_zeros():
    """O01: 'LinuxHardware.get_sysinfo_facts' removes leading zeros from product_serial"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Sequence Code: 0000123456\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_08_get_sysinfo_facts_serial_no_leading_zeros():
    """O01: 'LinuxHardware.get_sysinfo_facts' preserves serial without leading zeros"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Sequence Code: 123456\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_09_get_sysinfo_facts_case_insensitive():
    """O01: 'LinuxHardware.get_sysinfo_facts' handles case variations in sysinfo file headers"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("manufacturer: IBM\n")
            f.write("TYPE: z15\n")
            f.write("sequence code: 00123456789\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_10_get_sysinfo_facts_mixed_content():
    """O01: 'LinuxHardware.get_sysinfo_facts' ignores non-matching lines and extracts only relevant ones"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Some other info: value\n")
            f.write("Manufacturer: IBM\n")
            f.write("Irrelevant line\n")
            f.write("Type: z15\n")
            f.write("More noise\n")
            f.write("Sequence Code: 00123456789\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_11_get_sysinfo_facts_whitespace_handling():
    """O01: 'LinuxHardware.get_sysinfo_facts' handles whitespace around colons and values"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Manufacturer:   IBM   \n")
            f.write("Type : z15 \n")
            f.write("Sequence Code : 00123456789 \n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_12_get_sysinfo_facts_missing_keys():
    """O01: 'LinuxHardware.get_sysinfo_facts' returns 'NA' for missing keys"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Manufacturer: IBM\n")
            # Missing Type, Sequence Code, Version, UUID
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_13_preserve_get_dmi_facts_signature():
    """PRESERVE: get_dmi_facts method signature and basic behavior remains unchanged"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        # Check if method exists and can be called without args
        method = getattr(LinuxHardware, 'get_dmi_facts', None)
        if method is None:
            return None
        # Try to get the method's signature or at least confirm it's callable
        return callable(method)
    except Exception as e:
        return type(e).__name__

def probe_14_preserve_populate_method():
    """PRESERVE: populate method continues to call get_dmi_facts and other hardware methods"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        # Check if populate method exists and has expected structure
        method = getattr(LinuxHardware, 'populate', None)
        if method is None:
            return None
        # Check if it calls get_dmi_facts (by checking source or presence)
        import inspect
        source = inspect.getsource(method) if hasattr(inspect, 'getsource') else ""
        return 'get_dmi_facts' in source or hasattr(method, '__func__')
    except Exception as e:
        return type(e).__name__

def probe_15_preserve_cpu_facts_s390x_handling():
    """PRESERVE: get_cpu_facts maintains s390x-specific logic for processor counts"""
    try:
        from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
        method = getattr(LinuxHardware, 'get_cpu_facts', None)
        if method is None:
            return None
        import inspect
        source = inspect.getsource(method) if hasattr(inspect, 'getsource') else ""
        return 's390x' in source.lower() or 'zp =' in source or 'zmt =' in source
    except Exception as e:
        return type(e).__name__

def probe_16_get_sysinfo_facts_unicode_content():
    """O01: 'LinuxHardware.get_sysinfo_facts' handles unicode content in sysinfo file"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w', encoding='utf-8') as f:
            f.write("Manufacturer: IBM®\n")
            f.write("Type: z15™\n")
            f.write("Sequence Code: 00123456789\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_17_get_sysinfo_facts_empty_lines_and_comments():
    """O01: 'LinuxHardware.get_sysinfo_facts' handles empty lines and comment-like content"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("# This is a comment\n")
            f.write("\n")
            f.write("Manufacturer: IBM\n")
            f.write("  \n")
            f.write("Type: z15\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_18_get_sysinfo_facts_multiple_sequence_codes():
    """O01: 'LinuxHardware.get_sysinfo_facts' uses first Sequence Code line when multiple present"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Sequence Code: 00123456789\n")
            f.write("Sequence Code: 98765432100\n")
            
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_19_get_sysinfo_facts_permission_denied():
    """O01: 'LinuxHardware.get_sysinfo_facts' handles permission denied when reading /proc/sysinfo"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Manufacturer: IBM\n")
        # Make it unreadable
        os.chmod(proc_sysinfo, 0o000)
        
        original_exists = os.path.exists
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        os.path.exists = mock_exists
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
            # Try to restore permissions for cleanup
            try:
                os.chmod(proc_sysinfo, 0o644)
            except:
                pass
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_20_get_sysinfo_facts_symlink_handling():
    """O01: 'LinuxHardware.get_sysinfo_facts' handles /proc/sysinfo as symlink"""
    temp_dir = tempfile.mkdtemp()
    proc_sysinfo = os.path.join(temp_dir, 'sysinfo')
    proc_sysinfo_link = os.path.join(temp_dir, 'sysinfo_link')
    
    try:
        with open(proc_sysinfo, 'w') as f:
            f.write("Manufacturer: IBM\n")
        os.symlink('sysinfo', proc_sysinfo_link)
        
        original_exists = os.path.exists
        original_isfile = os.path.isfile
        
        def mock_exists(path):
            if path == '/proc/sysinfo':
                return True
            return original_exists(path)
        
        def mock_isfile(path):
            if path == '/proc/sysinfo':
                return True
            return original_isfile(path)
        
        os.path.exists = mock_exists
        os.path.isfile = mock_isfile
        
        try:
            from lib.ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            return result
        except AttributeError:
            return None
        except Exception as e:
            return type(e).__name__
        finally:
            os.path.exists = original_exists
            os.path.isfile = original_isfile
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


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
