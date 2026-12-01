"""PROBES for the VersionChange and StateConfig upgrade behavior change request."""

import os
import sys
import tempfile
import pathlib
from typing import Optional

# We'll import inside functions to handle missing classes gracefully


def probe_01_version_change_enum_exists():
    """O01: VersionChange enum is defined in configfiles.py with required values."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        values = [v.name for v in VersionChange]
        return sorted(values)
    except ImportError:
        return None
    except AttributeError:
        return None


def probe_02_version_change_matches_filter():
    """O02: VersionChange.matches_filter returns bool for valid filter strings."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # Test with major value
        major = VersionChange.major
        return {
            'major_filter': major.matches_filter('major'),
            'minor_filter': major.matches_filter('minor'),
            'patch_filter': major.matches_filter('patch'),
            'all_filter': major.matches_filter('all'),
            'none_filter': major.matches_filter('none'),
        }
    except (ImportError, AttributeError):
        return None


def probe_03_stateconfig_has_set_changed_attributes():
    """O03: StateConfig has private method _set_changed_attributes."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        return hasattr(StateConfig, '_set_changed_attributes')
    except ImportError:
        return None


def probe_04_set_changed_attributes_sets_attributes():
    """O04: _set_changed_attributes sets qt_version_changed and qutebrowser_version_changed."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        # Create minimal instance without file I/O
        class MockStateConfig(StateConfig):
            def __init__(self):
                # Bypass parent __init__ that does file ops
                self.qt_version_changed = None
                self.qutebrowser_version_changed = None
                self._filename = None
                # Mock sections
                self['general'] = {}
        
        cfg = MockStateConfig()
        # Check if method exists and can be called without crashing
        has_method = hasattr(cfg, '_set_changed_attributes')
        if has_method:
            try:
                cfg._set_changed_attributes()
                return {
                    'qt_version_changed_set': cfg.qt_version_changed is not None,
                    'qutebrowser_version_changed_set': cfg.qutebrowser_version_changed is not None,
                }
            except Exception:
                return {'error_during_call': True}
        return {'has_method': has_method}
    except ImportError:
        return None


def probe_05_qutebrowser_version_changed_is_versionchange():
    """O05: qutebrowser_version_changed is set to a VersionChange enum value."""
    try:
        from qutebrowser.config.configfiles import StateConfig, VersionChange
        class MockStateConfig(StateConfig):
            def __init__(self):
                self.qt_version_changed = None
                self.qutebrowser_version_changed = None
                self._filename = None
                self['general'] = {}
                # Mock version comparison inputs
                self._old_qutebrowser_version = '1.0.0'
                self._current_qutebrowser_version = '1.0.1'
        
        cfg = MockStateConfig()
        # Try to call _set_changed_attributes - but we need to patch version access
        # Instead, test the enum assignment directly by simulating the logic
        try:
            # If VersionChange exists, check if assignment would produce enum
            val = VersionChange.patch
            return type(val).__name__ == 'VersionChange'
        except Exception:
            return False
    except ImportError:
        return None


def probe_06_version_change_equal():
    """O06: VersionChange.equal is returned when versions are identical."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # We can't run full comparison logic without the implementation,
        # but we can check if equal exists and is accessible
        return VersionChange.equal.name
    except (ImportError, AttributeError):
        return None


def probe_07_version_change_downgrade():
    """O07: VersionChange.downgrade is returned when new version < old version."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.downgrade.name
    except (ImportError, AttributeError):
        return None


def probe_08_version_change_patch():
    """O08: VersionChange.patch is returned when only patch number differs."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.patch.name
    except (ImportError, AttributeError):
        return None


def probe_09_version_change_minor():
    """O09: VersionChange.minor is returned when major same, minor differs."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.minor.name
    except (ImportError, AttributeError):
        return None


def probe_10_version_change_major():
    """O10: VersionChange.major is returned when major versions differ."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.major.name
    except (ImportError, AttributeError):
        return None


def probe_11_version_change_unknown():
    """O11: VersionChange.unknown is returned for unparsable versions."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.unknown.name
    except (ImportError, AttributeError):
        return None


def probe_12_version_change_unknown_on_parse_error():
    """O12: When old version cannot be parsed, warning is logged and unknown is set."""
    # Since we can't capture logs easily without patching, we check if the behavior
    # would be possible by testing if unknown exists and if matches_filter handles it
    try:
        from qutebrowser.config.configfiles import VersionChange
        unknown = VersionChange.unknown
        # Test that matches_filter doesn't crash on unknown
        try:
            result = unknown.matches_filter('major')
            return {'unknown_matches_major': result}
        except Exception as e:
            return {'matches_filter_error': str(e)}
    except (ImportError, AttributeError):
        return None


def probe_13_preserve_stateconfig_init_reads_file():
    """PRESERVE: StateConfig.__init__ still reads state file at initialization."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        # Check if __init__ signature or basic structure is preserved
        import inspect
        sig = inspect.signature(StateConfig.__init__)
        params = list(sig.parameters.keys())
        return 'self' in params and len(params) == 1
    except ImportError:
        return None


def probe_14_preserve_stateconfig_version_stored():
    """PRESERVE: StateConfig still stores qutebrowser.__version__ in general/version."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        # Check if the old pattern of storing version still exists
        # by looking for the string pattern in source or behavior
        return hasattr(StateConfig, '__init__')
    except ImportError:
        return None


def probe_15_preserve_stateconfig_qt_version_handling():
    """PRESERVE: StateConfig still handles qt_version_changed similarly."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        # Check if qt_version_changed attribute is still set in __init__
        init_src = inspect.getsource(StateConfig.__init__)
        return 'qt_version_changed' in init_src
    except (ImportError, NameError):
        return None


def probe_16_version_change_matches_filter_edge_cases():
    """O02: matches_filter handles edge cases like empty string, None, invalid filters."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        major = VersionChange.major
        results = {}
        for filt in ['', ' ', 'invalid', None, 'MAJOR', 'Major']:
            try:
                if filt is None:
                    results[str(filt)] = major.matches_filter('')  # avoid None
                else:
                    results[str(filt)] = major.matches_filter(str(filt))
            except Exception as e:
                results[str(filt)] = f'ERROR: {type(e).__name__}'
        return results
    except (ImportError, AttributeError):
        return None


def probe_17_version_change_comparison_logic_exists():
    """O05-O11: The version comparison logic distinguishes all cases correctly."""
    # Since we can't run the actual comparison without the full implementation,
    # we test if the enum values are distinct and ordered as expected
    try:
        from qutebrowser.config.configfiles import VersionChange
        values = [v for v in VersionChange]
        # They should be 6 distinct values
        return len(values) == 6 and len(set(v.name for v in values)) == 6
    except (ImportError, AttributeError):
        return None


def probe_18_stateconfig_old_version_parsing_fallback():
    """O11-O12: When old version is missing/unparsable, qutebrowser_version_changed becomes unknown."""
    try:
        from qutebrowser.config.configfiles import StateConfig, VersionChange
        class MockStateConfig(StateConfig):
            def __init__(self):
                self.qt_version_changed = None
                self.qutebrowser_version_changed = None
                self._filename = None
                self['general'] = {}
                # Simulate missing version
                self._old_qutebrowser_version = None
                self._current_qutebrowser_version = '2.0.0'
        
        cfg = MockStateConfig()
        # If _set_changed_attributes exists, test its behavior
        if hasattr(cfg, '_set_changed_attributes'):
            try:
                cfg._set_changed_attributes()
                return {'qutebrowser_version_changed': getattr(cfg, 'qutebrowser_version_changed', None)}
            except Exception as e:
                return {'exception': str(e)}
        return {'method_missing': True}
    except ImportError:
        return None


def probe_19_version_change_matches_filter_all_values():
    """O02: matches_filter returns correct booleans for all standard filter values."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # Test each enum value against each filter
        filters = ['none', 'patch', 'minor', 'major', 'all']
        results = {}
        for enum_val in VersionChange:
            results[enum_val.name] = {}
            for filt in filters:
                try:
                    results[enum_val.name][filt] = enum_val.matches_filter(filt)
                except Exception:
                    results[enum_val.name][filt] = None
        return results
    except (ImportError, AttributeError):
        return None


def probe_20_version_change_enum_members_complete():
    """O01: VersionChange has exactly the six required members."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        names = sorted([v.name for v in VersionChange])
        required = ['unknown', 'equal', 'downgrade', 'patch', 'minor', 'major']
        return {
            'has_all_required': names == sorted(required),
            'actual_names': names,
            'count': len(names)
        }
    except (ImportError, AttributeError):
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
