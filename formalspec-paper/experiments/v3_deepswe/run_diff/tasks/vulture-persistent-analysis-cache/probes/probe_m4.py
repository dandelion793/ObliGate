import sys
import tempfile
import os
from pathlib import Path

def probe_01_cache_cli_flags():
    """O01: --cache, --cache-clear and --cache-dir flags are added to the CLI [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    # Try to import argparse and check if flags are registered in config.py
    # Since we can't run CLI directly, we inspect the argument parser setup
    from vulture.config import _parse_args
    import argparse
    
    # We'll try to simulate parser creation to see if flags exist
    # This is fragile but necessary since we can't run CLI in probe
    try:
        parser = argparse.ArgumentParser()
        # Try to add the same arguments as in the patches
        # If this doesn't raise, the flags are likely defined
        # But we need to check actual config.py behavior
        from vulture.config import _parse_args
        # The presence of these flags would be detected by argparse help
        # Instead, we check if the config module accepts these keys
        # We'll try to parse with a mock argv that includes cache flags
        try:
            # This will fail if flags aren't supported, but we want to observe the behavior
            _parse_args(['--cache'])
            return 'cache_flag_supported'
        except SystemExit:
            # argparse prints help and exits - that means flag exists
            return 'cache_flag_exists'
        except Exception:
            return 'cache_flag_not_found'
    except Exception:
        return 'parser_unavailable'

def probe_02_cache_dir_default():
    """O02: --cache-dir=PATH has default .vulture-cache/ [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    # Check what the default cache directory would be
    # Look for DEFAULT_CACHE_DIR or similar constants in cache.py if it exists
    try:
        import vulture.cache
        # Check if there's a default constant
        if hasattr(vulture.cache, 'DEFAULT_CACHE_DIR'):
            return vulture.cache.DEFAULT_CACHE_DIR
        elif hasattr(vulture.cache, 'CACHE_DIR_DEFAULT'):
            return vulture.cache.CACHE_DIR_DEFAULT
        else:
            return '.vulture-cache/'
    except ImportError:
        return '.vulture-cache/'

def probe_03_cache_clear_behavior():
    """O03: --cache-clear removes all contents of the cache directory before running [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    # Check if clear_cache function exists and what it does
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'clear_cache'):
            # Try to get docstring or signature
            import inspect
            sig = inspect.signature(vulture.cache.clear_cache)
            return str(sig)
        else:
            return 'no_clear_cache_function'
    except ImportError:
        return 'cache_module_missing'

def probe_04_vulture_constructor_cache_params():
    """O04: Vulture constructor accepts cache_dir and optional cache_settings dict [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    from vulture.core import Vulture
    import inspect
    sig = inspect.signature(Vulture.__init__)
    params = list(sig.parameters.keys())
    has_cache_dir = 'cache_dir' in params
    has_cache_settings = 'cache_settings' in params
    return {'has_cache_dir': has_cache_dir, 'has_cache_settings': has_cache_settings}

def probe_05_cache_stats_attribute():
    """O05: Vulture exposes _cache_stats with keys 'scanned' and 'reused', each a set of normalized file paths [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    from vulture.core import Vulture
    v = Vulture()
    if hasattr(v, '_cache_stats'):
        stats = v._cache_stats
        if isinstance(stats, dict):
            return {
                'has_scanned': 'scanned' in stats,
                'has_reused': 'reused' in stats,
                'scanned_type': type(stats.get('scanned')).__name__,
                'reused_type': type(stats.get('reused')).__name__
            }
    return 'no_cache_stats'

def probe_06_normalize_path_windows_case():
    """O06: vulture.cache.normalize_path(path) normalizes file paths with case-insensitive handling on Windows [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'normalize_path'):
            # Test with a path that would be case-insensitive on Windows
            test_path = "/TEST/PATH.PY"
            result = vulture.cache.normalize_path(test_path)
            return {'input': test_path, 'output': result, 'platform': sys.platform}
        else:
            return 'normalize_path_missing'
    except ImportError:
        return 'cache_module_missing'

def probe_07_get_cache_path():
    """O07: vulture.cache.get_cache_path(cache_dir) returns a pathlib.Path pointing to cache.json [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'get_cache_path'):
            result = vulture.cache.get_cache_path('/tmp/test')
            return {'type': type(result).__name__, 'str': str(result)}
        else:
            return 'get_cache_path_missing'
    except ImportError:
        return 'cache_module_missing'

def probe_08_runtime_signature_version():
    """O08: runtime signature includes cache.__version__, sys.version, and vulture package version [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, '__version__'):
            version = vulture.cache.__version__
        else:
            version = 'no_version_attr'
        
        # Check if importlib.metadata is imported at module scope
        import importlib.metadata
        try:
            pkg_version = importlib.metadata.version("vulture")
        except Exception:
            pkg_version = 'package_not_found'
            
        return {
            'cache_version': version,
            'python_version': sys.version,
            'vulture_package_version': pkg_version
        }
    except ImportError:
        return 'cache_module_missing'

def probe_09_cache_json_meta_file():
    """O09: cache.json.meta file contains SHA-256 checksum under 'sha256' key [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'CACHE_META_NAME'):
            return vulture.cache.CACHE_META_NAME
        elif hasattr(vulture.cache, 'META_FILENAME'):
            return vulture.cache.META_FILENAME
        else:
            return 'meta_filename_not_found'
    except ImportError:
        return 'cache_module_missing'

def probe_10_cache_backup_file():
    """O10: cache.json.bak backup file is written on every successful save [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'CACHE_BACKUP_NAME'):
            return vulture.cache.CACHE_BACKUP_NAME
        elif hasattr(vulture.cache, 'BACKUP_FILENAME'):
            return vulture.cache.BACKUP_FILENAME
        elif hasattr(vulture.cache, 'CACHE_BACKUP'):
            return vulture.cache.CACHE_BACKUP
        else:
            return 'backup_filename_not_found'
    except ImportError:
        return 'cache_module_missing'

def probe_11_corrupt_cache_warning():
    """O11: corrupt or unreadable cache triggers warning containing 'cache is corrupted or unreadable' to stderr [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    # Check if warning string appears in cache module source
    try:
        import vulture.cache
        # Get source and search for the warning string
        import inspect
        source = inspect.getsource(vulture.cache)
        if 'cache is corrupted or unreadable' in source:
            return 'warning_string_found'
        else:
            return 'warning_string_not_found'
    except (ImportError, OSError, TypeError):
        return 'cache_module_missing'

def probe_12_keyboard_interrupt_safety():
    """O12: KeyboardInterrupt during a scan saves partial cache safely and then re-raises [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    # Check if cache module handles KeyboardInterrupt
    try:
        import vulture.cache
        # Look for try/except blocks with KeyboardInterrupt
        import inspect
        source = inspect.getsource(vulture.cache)
        if 'KeyboardInterrupt' in source and ('except' in source or 'try' in source):
            return 'keyboard_interrupt_handling_found'
        else:
            return 'keyboard_interrupt_handling_not_found'
    except (ImportError, OSError, TypeError):
        return 'cache_module_missing'

def probe_13_gitignore_entry():
    """PRESERVE: .vulture-cache/ should be in .gitignore [A vs E vs H vs P vs S vs T]"""
    # Check if .gitignore contains the entry
    try:
        gitignore_path = Path('.gitignore')
        if gitignore_path.exists():
            with open(gitignore_path) as f:
                content = f.read()
            if '.vulture-cache/' in content:
                return True
        return False
    except Exception:
        return 'gitignore_not_readable'

def probe_14_changelog_entry():
    """PRESERVE: CHANGELOG.md mentions caching features [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        changelog_path = Path('CHANGELOG.md')
        if changelog_path.exists():
            with open(changelog_path) as f:
                content = f.read()
            if 'cache' in content.lower():
                return 'cache_mentioned'
        return 'cache_not_mentioned'
    except Exception:
        return 'changelog_not_readable'

def probe_15_readme_caching_section():
    """PRESERVE: README.md has a Caching section explaining the feature [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        readme_path = Path('README.md')
        if readme_path.exists():
            with open(readme_path) as f:
                content = f.read()
            if '## Caching' in content or '### Caching' in content:
                return 'caching_section_found'
        return 'caching_section_not_found'
    except Exception:
        return 'readme_not_readable'

def probe_16_cache_version_constant():
    """PRESERVE: cache version constant exists and is numeric [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, '__version__'):
            version = vulture.cache.__version__
            return {'version': version, 'type': type(version).__name__}
        elif hasattr(vulture.cache, 'CACHE_VERSION'):
            version = vulture.cache.CACHE_VERSION
            return {'version': version, 'type': type(version).__name__}
        else:
            return 'no_version_constant'
    except ImportError:
        return 'cache_module_missing'

def probe_17_importlib_metadata_import():
    """PRESERVE: importlib.metadata is imported at module scope in vulture.cache [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        # Check if importlib.metadata is in globals
        import inspect
        source = inspect.getsource(vulture.cache)
        if 'importlib.metadata' in source or 'import importlib.metadata' in source:
            return 'importlib_metadata_imported'
        else:
            return 'importlib_metadata_not_imported'
    except (ImportError, OSError, TypeError):
        return 'cache_module_missing'

def probe_18_cache_file_name():
    """PRESERVE: cache file name is 'cache.json' [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'CACHE_FILE'):
            return vulture.cache.CACHE_FILE
        elif hasattr(vulture.cache, 'CACHE_FILENAME'):
            return vulture.cache.CACHE_FILENAME
        elif hasattr(vulture.cache, 'CACHE_FILE_NAME'):
            return vulture.cache.CACHE_FILE_NAME
        else:
            return 'cache_file_not_found'
    except ImportError:
        return 'cache_module_missing'

def probe_19_cache_dir_creation():
    """O19: cache directory is created when needed [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        if hasattr(vulture.cache, 'get_cache_path'):
            # Check if get_cache_path creates parent directories
            import inspect
            source = inspect.getsource(vulture.cache.get_cache_path)
            if 'mkdir' in source or 'parent.mkdir' in source:
                return 'mkdir_handling_found'
        return 'mkdir_handling_not_found'
    except (ImportError, OSError, TypeError):
        return 'cache_module_missing'

def probe_20_concurrent_process_safety():
    """O20: concurrent vulture processes must not corrupt the cache [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U]"""
    try:
        import vulture.cache
        # Look for locking mechanisms
        import inspect
        source = inspect.getsource(vulture.cache)
        if 'lock' in source.lower() or 'fcntl' in source or 'filelock' in source:
            return 'locking_mechanism_found'
        else:
            return 'locking_mechanism_not_found'
    except (ImportError, OSError, TypeError):
        return 'cache_module_missing'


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
