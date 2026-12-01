import argparse
import sys
from typing import Iterator, List, Optional, Dict, Any

# We'll import qutebrowser modules inside each probe to avoid ImportError when they don't exist yet
# and to ensure we only import what's needed for that specific probe


def probe_01_qtwebengine_args_signature() -> str:
    """O01: _qtwebengine_args should delegate to _qtwebengine_settings_args with versions, namespace, special_flags"""
    # Try to inspect the signature of _qtwebengine_args if it exists
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        import inspect
        sig = inspect.signature(_qtwebengine_args)
        params = list(sig.parameters.keys())
        return f"params:{','.join(params)}"
    except (ImportError, AttributeError):
        return "missing"


def probe_02_webengine_settings_structure() -> Dict[str, Any]:
    """O02: _WEBENGINE_SETTINGS entry for qt.workarounds.disable_accelerated_2d_canvas should support always/never/auto"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        keys = list(setting.keys())
        # Check if it has the expected keys or callable structure
        has_always = 'always' in keys
        has_never = 'never' in keys
        has_auto = 'auto' in keys or any(callable(v) for v in setting.values())
        return {
            'has_always': has_always,
            'has_never': has_never,
            'has_auto': has_auto,
            'keys': keys,
            'values': [type(v).__name__ for v in setting.values()]
        }
    except (ImportError, AttributeError):
        return {'error': 'missing'}


def probe_03_always_value_yields_flag() -> Optional[str]:
    """O03: The value 'always' should yield '--disable-accelerated-2d-canvas'"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        value = setting.get('always')
        if value == '--disable-accelerated-2d-canvas':
            return value
        return f"unexpected:{value}"
    except (ImportError, AttributeError):
        return None


def probe_04_never_value_yields_none() -> Optional[str]:
    """O04: The value 'never' should yield nothing (None)"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        value = setting.get('never')
        if value is None:
            return "none"
        return f"not_none:{value}"
    except (ImportError, AttributeError):
        return None


def probe_05_auto_value_is_callable() -> bool:
    """O05: The value 'auto' should be a callable that returns 'always' on Qt6 when Chromium major < 111"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        auto_val = setting.get('auto')
        return callable(auto_val)
    except (ImportError, AttributeError):
        return False


def probe_06_qtwebengine_settings_args_signature() -> str:
    """O06: _qtwebengine_settings_args should accept versions, namespace, special_flags"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        import inspect
        sig = inspect.signature(_qtwebengine_settings_args)
        params = list(sig.parameters.keys())
        return f"params:{','.join(params)}"
    except (ImportError, AttributeError):
        return "missing"


def probe_07_callable_auto_invoked_with_args() -> str:
    """O07: If resolved value is callable, _qtwebengine_settings_args should call it with versions, namespace, special_flags"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args, _WEBENGINE_SETTINGS
        # Create minimal mock objects
        class MockVersions:
            chromium_major = 110
            webengine = None
        
        class MockNamespace:
            pass
        
        # Get the auto callable
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        auto_callable = setting.get('auto')
        if not callable(auto_callable):
            return "not_callable"
        
        # Try to call it with mock args
        result = auto_callable(MockVersions(), MockNamespace(), [])
        return f"result:{result}"
    except (ImportError, AttributeError, Exception) as e:
        return f"error:{type(e).__name__}"


def probe_08_non_callable_non_none_yields_directly() -> List[str]:
    """O08: If resolved value is not callable and not None, _qtwebengine_settings_args should yield it directly"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args, _WEBENGINE_SETTINGS
        # Mock config instance to return 'always'
        class MockConfigInstance:
            def get(self, key):
                if key == 'qt.workarounds.disable_accelerated_2d_canvas':
                    return 'always'
                return None
        
        # Temporarily replace config.instance
        original_config = None
        try:
            import qutebrowser.config.config
            original_config = qutebrowser.config.config.instance
            qutebrowser.config.config.instance = MockConfigInstance()
            
            # Capture output from _qtwebengine_settings_args
            args = list(_qtwebengine_settings_args())
            return args
        finally:
            if original_config is not None:
                qutebrowser.config.config.instance = original_config
    except (ImportError, AttributeError, Exception) as e:
        return [f"error:{type(e).__name__}"]


def probe_09_qtwebengine_args_calls_settings_args() -> bool:
    """PRESERVE: _qtwebengine_args should still emit _DISABLE_FEATURES before delegating"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        import inspect
        source = inspect.getsource(_qtwebengine_args)
        # Check if it contains both _DISABLE_FEATURES emission and _qtwebengine_settings_args call
        has_disable_features = '_DISABLE_FEATURES' in source and 'yield' in source and 'yield from' in source
        has_settings_call = '_qtwebengine_settings_args' in source and 'yield from' in source
        return has_disable_features and has_settings_call
    except (ImportError, AttributeError, Exception):
        return False


def probe_10_webengine_settings_args_still_exists() -> bool:
    """PRESERVE: _qtwebengine_settings_args function should still exist and be callable"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        return callable(_qtwebengine_settings_args)
    except (ImportError, AttributeError):
        return False


def probe_11_webengine_settings_dict_still_exists() -> bool:
    """PRESERVE: _WEBENGINE_SETTINGS dictionary should still exist"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        return isinstance(_WEBENGINE_SETTINGS, dict)
    except (ImportError, AttributeError):
        return False


def probe_12_qtwebengine_args_still_exists() -> bool:
    """PRESERVE: _qtwebengine_args function should still exist"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        return callable(_qtwebengine_args)
    except (ImportError, AttributeError):
        return False


def probe_13_auto_callable_returns_always_on_qt6_chromium110() -> str:
    """O05: auto callable should return 'always' on Qt6 when Chromium major < 111"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        auto_callable = setting.get('auto')
        if not callable(auto_callable):
            return "not_callable"
        
        # Mock Qt6 and Chromium 110
        class MockVersions:
            chromium_major = 110
            webengine = None
        
        class MockNamespace:
            pass
        
        result = auto_callable(MockVersions(), MockNamespace(), [])
        return result
    except (ImportError, AttributeError, Exception) as e:
        return f"error:{type(e).__name__}"


def probe_14_auto_callable_returns_never_on_qt5() -> str:
    """O05: auto callable should return 'never' on Qt5"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        auto_callable = setting.get('auto')
        if not callable(auto_callable):
            return "not_callable"
        
        # Mock Qt5 context (chromium_major >= 111 or Qt5 detection)
        class MockVersions:
            chromium_major = 112
            webengine = None
        
        class MockNamespace:
            pass
        
        result = auto_callable(MockVersions(), MockNamespace(), [])
        return result
    except (ImportError, AttributeError, Exception) as e:
        return f"error:{type(e).__name__}"


def probe_15_auto_callable_returns_never_on_qt6_chromium111() -> str:
    """O05: auto callable should return 'never' on Qt6 when Chromium major >= 111"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas', {})
        auto_callable = setting.get('auto')
        if not callable(auto_callable):
            return "not_callable"
        
        # Mock Qt6 and Chromium 111
        class MockVersions:
            chromium_major = 111
            webengine = None
        
        class MockNamespace:
            pass
        
        result = auto_callable(MockVersions(), MockNamespace(), [])
        return result
    except (ImportError, AttributeError, Exception) as e:
        return f"error:{type(e).__name__}"


def probe_16_qtwebengine_args_includes_disable_features() -> bool:
    """PRESERVE: _qtwebengine_args should still emit _DISABLE_FEATURES flags"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args, _DISABLE_FEATURES
        import inspect
        source = inspect.getsource(_qtwebengine_args)
        return _DISABLE_FEATURES in source
    except (ImportError, AttributeError, Exception):
        return False


def probe_17_qtwebengine_args_emits_webengine_settings() -> bool:
    """PRESERVE: _qtwebengine_args should still yield from _qtwebengine_settings_args"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        import inspect
        source = inspect.getsource(_qtwebengine_args)
        return '_qtwebengine_settings_args' in source and 'yield from' in source
    except (ImportError, AttributeError, Exception):
        return False


def probe_18_webengine_settings_contains_other_entries() -> int:
    """PRESERVE: _WEBENGINE_SETTINGS should still contain other settings entries"""
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        return len(_WEBENGINE_SETTINGS)
    except (ImportError, AttributeError):
        return 0


def probe_19_qtwebengine_args_handles_empty_special_flags() -> List[str]:
    """O01: _qtwebengine_args should handle empty special_flags correctly"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        # Create minimal mock objects
        class MockVersions:
            chromium_major = 110
            webengine = None
        
        class MockNamespace(argparse.Namespace):
            debug_flags = []
        
        # Call with empty special_flags
        args = list(_qtwebengine_args(MockVersions(), MockNamespace(), []))
        return args[:5]  # Return first 5 for brevity
    except (ImportError, AttributeError, Exception) as e:
        return [f"error:{type(e).__name__}"]


def probe_20_qtwebengine_settings_args_with_mock_config() -> List[str]:
    """O06/O07/O08: _qtwebengine_settings_args should work with mocked config and args"""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args, _WEBENGINE_SETTINGS
        # Mock config to return 'always' for the setting
        class MockConfigInstance:
            def get(self, key):
                if key == 'qt.workarounds.disable_accelerated_2d_canvas':
                    return 'always'
                return None
        
        # Temporarily replace config.instance
        import qutebrowser.config.config
        original_config = qutebrowser.config.config.instance
        qutebrowser.config.config.instance = MockConfigInstance()
        
        try:
            args = list(_qtwebengine_settings_args())
            return args
        finally:
            qutebrowser.config.config.instance = original_config
    except (ImportError, AttributeError, Exception) as e:
        return [f"error:{type(e).__name__}"]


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
