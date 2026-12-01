import platform
import sys

def probe_01_get_distribution_darwin():
    """O01: get_distribution returns non-None on Darwin"""
    # Import inside function to avoid ImportError on non-Darwin systems
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'Darwin'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_02_get_distribution_sunos():
    """O01: get_distribution returns non-None on SunOS"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'SunOS'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_03_get_distribution_freebsd():
    """O01: get_distribution returns non-None on FreeBSD"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'FreeBSD'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_04_get_distribution_version_darwin():
    """O02: get_distribution_version returns non-None on Darwin"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'Darwin'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_05_get_distribution_version_sunos():
    """O02: get_distribution_version returns non-None on SunOS"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'SunOS'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_06_get_distribution_version_freebsd():
    """O02: get_distribution_version returns non-None on FreeBSD"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'FreeBSD'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_07_get_distribution_linux():
    """PRESERVE: get_distribution returns non-None on Linux (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'Linux'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_08_get_distribution_version_linux():
    """PRESERVE: get_distribution_version returns non-None on Linux (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'Linux'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_09_get_distribution_none_on_unknown():
    """PRESERVE: get_distribution returns None on unknown platform (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'UnknownPlatform'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_10_get_distribution_version_none_on_unknown():
    """PRESERVE: get_distribution_version returns None on unknown platform (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'UnknownPlatform'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_11_get_distribution_darwin_expected():
    """O03: get_distribution returns 'Darwin' on Darwin"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'Darwin'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_12_get_distribution_version_darwin_expected():
    """O03: get_distribution_version returns '19.6.0' on Darwin"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'Darwin'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_13_get_distribution_solaris_expected():
    """O03: get_distribution returns 'Solaris' on SunOS"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'SunOS'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_14_get_distribution_version_solaris_expected():
    """O03: get_distribution_version returns '11.4' on SunOS"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'SunOS'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_15_get_distribution_freebsd_expected():
    """O03: get_distribution returns 'Freebsd' on FreeBSD"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'FreeBSD'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_16_get_distribution_version_freebsd_expected():
    """O03: get_distribution_version returns '12.1' on FreeBSD"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'FreeBSD'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_17_get_distribution_case_sensitivity():
    """PRESERVE: get_distribution case handling for Linux (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'Linux'
        # Mock distro.id() to return lowercase for testing case handling
        import lib.ansible.module_utils.common.sys_info as sys_info_module
        original_distro_id = sys_info_module.distro.id
        sys_info_module.distro.id = lambda: 'ubuntu'
        try:
            return get_distribution()
        finally:
            sys_info_module.distro.id = original_distro_id
            platform.system = original_system
    except ImportError:
        return None

def probe_18_get_distribution_version_empty_fallback():
    """PRESERVE: get_distribution_version returns empty string when version is None on Linux (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'Linux'
        # Mock distro.version() to return None
        import lib.ansible.module_utils.common.sys_info as sys_info_module
        original_distro_version = sys_info_module.distro.version
        sys_info_module.distro.version = lambda: None
        try:
            return get_distribution_version()
        finally:
            sys_info_module.distro.version = original_distro_version
            platform.system = original_system
    except ImportError:
        return None

def probe_19_get_distribution_none_on_windows():
    """PRESERVE: get_distribution returns None on Windows (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution
        original_system = platform.system
        platform.system = lambda: 'Windows'
        try:
            return get_distribution()
        finally:
            platform.system = original_system
    except ImportError:
        return None

def probe_20_get_distribution_version_none_on_windows():
    """PRESERVE: get_distribution_version returns None on Windows (unchanged behavior)"""
    try:
        from lib.ansible.module_utils.common.sys_info import get_distribution_version
        original_system = platform.system
        platform.system = lambda: 'Windows'
        try:
            return get_distribution_version()
        finally:
            platform.system = original_system
    except ImportError:
        return None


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
