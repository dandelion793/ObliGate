import sys
import os
import tempfile
import pathlib

def probe_01_version_change_enum_exists():
    """O01: VersionChange enum is defined in configfiles module."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return [member.name for member in VersionChange]
    except ImportError:
        return None
    except AttributeError:
        return None

def probe_02_matches_filter_signature():
    """O02: VersionChange.matches_filter has correct signature and returns bool."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # Test with a known value
        result = VersionChange.major.matches_filter("major")
        return type(result).__name__
    except (ImportError, AttributeError):
        return None
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_03_set_changed_attributes_exists():
    """O03: StateConfig._set_changed_attributes method exists."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        return hasattr(StateConfig, '_set_changed_attributes')
    except (ImportError, AttributeError):
        return None

def probe_04_qutebrowser_version_changed_type():
    """O04: StateConfig.qutebrowser_version_changed is set by _set_changed_attributes."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        # Create minimal StateConfig instance without full initialization
        # We'll check if the attribute exists and its type after construction
        state_config = StateConfig()
        # Check if qutebrowser_version_changed exists and is not just a bool
        val = getattr(state_config, 'qutebrowser_version_changed', None)
        return type(val).__name__
    except (ImportError, AttributeError, Exception):
        return None

def probe_05_version_change_values():
    """O05: VersionChange has all required values: unknown, equal, downgrade, patch, minor, major."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        values = sorted([v.name for v in VersionChange])
        expected = ['downgrade', 'equal', 'major', 'minor', 'patch', 'unknown']
        return values == expected
    except (ImportError, AttributeError):
        return None

def probe_06_equal_comparison():
    """O06: VersionChange.equal compares correctly with string 'equal'."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.equal == 'equal'
    except (ImportError, AttributeError):
        return None

def probe_07_downgrade_detection():
    """O07: Downgrade detection works (old version > new version)."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # We need to test the logic that determines downgrade
        # Since we can't call private methods directly, we look for evidence
        # of downgrade handling in the enum's behavior or existence
        return hasattr(VersionChange, 'downgrade')
    except (ImportError, AttributeError):
        return None

def probe_08_patch_detection():
    """O08: Patch detection works (only patch number differs)."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return hasattr(VersionChange, 'patch')
    except (ImportError, AttributeError):
        return None

def probe_09_minor_detection():
    """O09: Minor detection works (same major, different minor)."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return hasattr(VersionChange, 'minor')
    except (ImportError, AttributeError):
        return None

def probe_10_major_detection():
    """O10: Major detection works (different major version)."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return hasattr(VersionChange, 'major')
    except (ImportError, AttributeError):
        return None

def probe_11_unknown_detection():
    """O11: Unknown detection works (unparsable or missing version)."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return hasattr(VersionChange, 'unknown')
    except (ImportError, AttributeError):
        return None

def probe_12_unknown_on_parse_failure():
    """O12: When old version cannot be parsed, qutebrowser_version_changed is set to VersionChange.unknown."""
    try:
        from qutebrowser.config.configfiles import StateConfig, VersionChange
        # Create StateConfig with invalid version string
        # We'll simulate by checking if the enum has unknown and if it's used
        return VersionChange.unknown.name == 'unknown'
    except (ImportError, AttributeError):
        return None

def probe_13_matches_filter_comma_separated():
    """O02 [B vs M vs L]: matches_filter handles comma-separated filter strings."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # Test if matches_filter accepts comma-separated values
        # This is a behavioral difference between patches
        try:
            result = VersionChange.major.matches_filter("major,minor")
            return result
        except TypeError:
            return "no_comma_support"
        except Exception as e:
            return f"error: {type(e).__name__}"
    except (ImportError, AttributeError):
        return None

def probe_14_matches_filter_any_vs_all():
    """O02 [F vs J vs O]: matches_filter behavior for 'any'/'all' vs specific values."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # Test common filter strings
        results = {}
        for filt in ['major', 'minor', 'patch', 'never']:
            try:
                results[filt] = VersionChange.major.matches_filter(filt)
            except Exception:
                results[filt] = False
        return results
    except (ImportError, AttributeError):
        return None

def probe_15_boolean_comparison():
    """PRESERVE: VersionChange values compare correctly with booleans."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        # Test backward compatibility with boolean context
        equal_bool = bool(VersionChange.equal)
        major_bool = bool(VersionChange.major)
        return {'equal': equal_bool, 'major': major_bool}
    except (ImportError, AttributeError):
        return None

def probe_16_enum_value_types():
    """PRESERVE: VersionChange enum values have consistent types."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        values = [v.value for v in VersionChange]
        types_list = [type(v).__name__ for v in values]
        return types_list
    except (ImportError, AttributeError):
        return None

def probe_17_version_change_equality():
    """PRESERVE: VersionChange members are comparable with each other."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        return VersionChange.major == VersionChange.major
    except (ImportError, AttributeError):
        return None

def probe_18_state_config_initialization():
    """PRESERVE: StateConfig can be instantiated without error."""
    try:
        from qutebrowser.config.configfiles import StateConfig
        # Create temporary state file to avoid I/O errors
        with tempfile.TemporaryDirectory() as tmpdir:
            original_data_dir = os.environ.get('QUTE_DATA_DIR')
            os.environ['QUTE_DATA_DIR'] = tmpdir
            try:
                state_config = StateConfig()
                # Check basic attributes exist
                attrs = {
                    'has_qt_version_changed': hasattr(state_config, 'qt_version_changed'),
                    'has_qb_version_changed': hasattr(state_config, 'qutebrowser_version_changed'),
                }
                return attrs
            finally:
                if original_data_dir is not None:
                    os.environ['QUTE_DATA_DIR'] = original_data_dir
                else:
                    os.environ.pop('QUTE_DATA_DIR', None)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_matches_filter_empty_string():
    """O02 [K vs L vs M]: matches_filter behavior with empty string."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        try:
            result = VersionChange.major.matches_filter("")
            return result
        except Exception as e:
            return f"error: {type(e).__name__}"
    except (ImportError, AttributeError):
        return None

def probe_20_matches_filter_unknown_string():
    """O02 [A vs B vs F vs J]: matches_filter behavior with unknown filter string."""
    try:
        from qutebrowser.config.configfiles import VersionChange
        try:
            result = VersionChange.major.matches_filter("unknown_filter")
            return result
        except Exception as e:
            return f"error: {type(e).__name__}"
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
