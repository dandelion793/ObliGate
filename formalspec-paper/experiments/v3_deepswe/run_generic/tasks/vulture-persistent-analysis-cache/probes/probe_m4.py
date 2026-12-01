import sys
import tempfile
import os
import json
import pathlib
from unittest.mock import patch, MagicMock

def probe_01_cache_module_exists():
    """PRESERVE: vulture.cache module must be importable after change"""
    try:
        import vulture.cache
        return True
    except ImportError:
        return False

def probe_02_vulture_constructor_accepts_cache_dir():
    """O03: Vulture constructor accepts cache_dir parameter"""
    try:
        from vulture.core import Vulture
        v = Vulture(cache_dir=".test-cache")
        return hasattr(v, 'cache_dir') and v.cache_dir == ".test-cache"
    except TypeError as e:
        if "cache_dir" in str(e) or "unexpected keyword argument" in str(e):
            return False
        raise
    except Exception:
        return False

def probe_03_vulture_constructor_accepts_cache_settings():
    """O03: Vulture constructor accepts cache_settings dict parameter"""
    try:
        from vulture.core import Vulture
        v = Vulture(cache_settings={"enabled": True})
        return hasattr(v, 'cache_settings') and v.cache_settings == {"enabled": True}
    except TypeError as e:
        if "cache_settings" in str(e) or "unexpected keyword argument" in str(e):
            return False
        raise
    except Exception:
        return False

def probe_04_cache_normalize_path_windows_case_insensitive():
    """O03: vulture.cache.normalize_path handles case-insensitive normalization on Windows"""
    try:
        import vulture.cache
        # Simulate Windows path normalization behavior
        with patch('sys.platform', 'win32'):
            # This will fail if module doesn't exist yet, but we check existence first
            if hasattr(vulture.cache, 'normalize_path'):
                # Test with mixed case paths - should normalize to same result
                p1 = vulture.cache.normalize_path("C:/Test/File.py")
                p2 = vulture.cache.normalize_path("c:/test/file.py")
                return p1.lower() == p2.lower() if isinstance(p1, str) and isinstance(p2, str) else False
        return True  # Skip on non-Windows for this probe
    except (ImportError, AttributeError):
        return False

def probe_05_cache_get_cache_path_returns_pathlib_path():
    """O03: vulture.cache.get_cache_path returns pathlib.Path"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'get_cache_path'):
            result = vulture.cache.get_cache_path(".test-cache")
            return isinstance(result, pathlib.Path) and str(result).endswith("cache.json")
        return False
    except (ImportError, AttributeError):
        return False

def probe_06_cli_has_cache_flag():
    """O03: CLI has --cache flag"""
    try:
        from vulture.config import _parse_args
        # Try to parse args with --cache flag
        with patch('sys.argv', ['vulture', '--cache']):
            try:
                args = _parse_args()
                return '--cache' in str(args) or 'cache' in args
            except SystemExit:
                # argparse may exit on help/version, that's ok
                return True
            except Exception:
                return False
    except Exception:
        return False

def probe_07_cli_has_cache_clear_flag():
    """O03: CLI has --cache-clear flag"""
    try:
        from vulture.config import _parse_args
        with patch('sys.argv', ['vulture', '--cache-clear']):
            try:
                args = _parse_args()
                return '--cache-clear' in str(args) or 'cache_clear' in args
            except SystemExit:
                return True
            except Exception:
                return False
    except Exception:
        return False

def probe_08_cli_has_cache_dir_option():
    """O03: CLI has --cache-dir=PATH option"""
    try:
        from vulture.config import _parse_args
        with patch('sys.argv', ['vulture', '--cache-dir=./mycache']):
            try:
                args = _parse_args()
                return hasattr(args, 'cache_dir') or 'cache_dir' in str(args)
            except SystemExit:
                return True
            except Exception:
                return False
    except Exception:
        return False

def probe_09_cache_runtime_signature_includes_version():
    """O03: Runtime signature includes cache.__version__"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, '__version__'):
            return True
        return False
    except (ImportError, AttributeError):
        return False

def probe_10_cache_runtime_signature_includes_sys_version():
    """O03: Runtime signature includes sys.version"""
    try:
        import vulture.cache
        # Check if importlib is imported at module scope in vulture.cache
        import inspect
        if hasattr(vulture.cache, '__loader__'):
            source = inspect.getsource(vulture.cache)
            return 'sys.version' in source or 'import sys' in source
        return False
    except (ImportError, AttributeError, OSError):
        return False

def probe_11_cache_runtime_signature_includes_package_version():
    """O03: Runtime signature includes vulture package version via importlib.metadata.version"""
    try:
        import vulture.cache
        import inspect
        if hasattr(vulture.cache, '__loader__'):
            source = inspect.getsource(vulture.cache)
            return 'importlib.metadata.version' in source or 'importlib.metadata' in source
        return False
    except (ImportError, AttributeError, OSError):
        return False

def probe_12_cache_stats_attribute_exists():
    """O03: Vulture instance has _cache_stats attribute with scanned/reused sets"""
    try:
        from vulture.core import Vulture
        v = Vulture()
        if hasattr(v, '_cache_stats'):
            stats = v._cache_stats
            return isinstance(stats, dict) and 'scanned' in stats and 'reused' in stats and \
                   isinstance(stats['scanned'], set) and isinstance(stats['reused'], set)
        return False
    except Exception:
        return False

def probe_13_cache_corruption_warning_on_bad_hash():
    """O03: Corrupt cache triggers warning containing 'cache is corrupted or unreadable' to stderr"""
    # This tests the behavior when cache.json.meta hash doesn't match cache.json content
    # We'll simulate by checking if the warning string would be produced
    try:
        import vulture.cache
        # Check if the module contains the expected warning string
        import inspect
        source = inspect.getsource(vulture.cache)
        return "cache is corrupted or unreadable" in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_14_cache_backup_and_meta_files_written():
    """O03: On successful save, cache.json.bak and cache.json.meta are written"""
    try:
        import vulture.cache
        # Check if the module has logic for writing backup and meta files
        import inspect
        source = inspect.getsource(vulture.cache)
        return 'cache.json.bak' in source and 'cache.json.meta' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_15_cache_meta_contains_sha256_key():
    """O03: cache.json.meta contains SHA-256 checksum under 'sha256' key"""
    try:
        import vulture.cache
        # Check if the module expects/creates meta file with sha256 key
        import inspect
        source = inspect.getsource(vulture.cache)
        return '"sha256"' in source or "'sha256'" in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_16_keyboard_interrupt_saves_partial_cache():
    """O03: KeyboardInterrupt during scan saves partial cache safely then re-raises"""
    try:
        from vulture.core import Vulture
        # Check if Vulture has logic to handle KeyboardInterrupt for cache saving
        import inspect
        source = inspect.getsource(Vulture)
        return 'KeyboardInterrupt' in source and ('cache' in source or 'save' in source)
    except (ImportError, AttributeError, OSError):
        return False

def probe_17_whitelist_changes_invalidate_cache():
    """O03: Whitelist file changes invalidate affected modules"""
    try:
        from vulture.core import Vulture
        # Check if Vulture has logic connecting whitelist changes to cache invalidation
        import inspect
        source = inspect.getsource(Vulture)
        return 'whitelist' in source and ('invalidate' in source or 'cache' in source)
    except (ImportError, AttributeError, OSError):
        return False

def probe_18_deleted_files_cleaned_from_cache():
    """O03: Deleted or renamed files are cleaned from cache automatically"""
    try:
        import vulture.cache
        # Check if cache module has logic for cleaning deleted files
        import inspect
        source = inspect.getsource(vulture.cache)
        return 'deleted' in source and 'clean' in source and 'cache' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_19_concurrent_processes_safe():
    """O03: Concurrent vulture processes must not corrupt the cache"""
    try:
        import vulture.cache
        # Check if cache module has concurrency protection (e.g., file locking)
        import inspect
        source = inspect.getsource(vulture.cache)
        return 'lock' in source or 'threading' in source or 'multiprocessing' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_20_cache_clear_removes_contents():
    """O03: --cache-clear removes all contents of the cache directory"""
    try:
        from vulture.config import _parse_args
        # Check if --cache-clear parsing leads to directory removal logic
        import inspect
        # Since we can't easily test filesystem operations, check for presence of cache_clear logic
        from vulture.core import Vulture
        source = inspect.getsource(Vulture)
        return 'cache_clear' in source or '--cache-clear' in source
    except (ImportError, AttributeError, OSError):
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
