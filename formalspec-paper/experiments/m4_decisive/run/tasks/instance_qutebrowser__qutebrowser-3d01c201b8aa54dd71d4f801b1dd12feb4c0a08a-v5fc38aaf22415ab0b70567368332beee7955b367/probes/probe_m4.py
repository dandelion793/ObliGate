"""PROBES for qutebrowser.utils.resources change request."""

import sys
import pathlib
import importlib_resources
from typing import Any, Dict, List, Optional, Union

def probe_01_preload_scans_subdirs() -> Dict[str, Any]:
    """O01: preload() must scan html/, javascript/, javascript/quirks/ for .html/.js files and populate cache."""
    # Import inside function to handle missing interfaces gracefully
    try:
        from qutebrowser.utils import resources
        # Try to call preload and inspect cache state
        original_cache = getattr(resources, '_resource_cache', {}).copy()
        try:
            resources.preload_resources()
        except Exception:
            pass  # Let exception propagate as observation
        cache = getattr(resources, '_resource_cache', {})
        # Return structure info about what's in cache
        html_files = [k for k in cache.keys() if k.startswith('html/') and k.endswith('.html')]
        js_files = [k for k in cache.keys() if k.endswith('.js')]
        return {
            'cache_keys_count': len(cache),
            'html_html_count': len(html_files),
            'js_count': len(js_files),
            'has_quirks_js': any(k.startswith('javascript/quirks/') for k in js_files),
            'cache_keys_sample': sorted(list(cache.keys()))[:5],
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except AttributeError:
        return {'error': 'preload_resources or _resource_cache not found'}

def probe_02_glob_path_types() -> Dict[str, Any]:
    """O02: _glob_resources must work with pathlib.Path and zipfile.Path."""
    try:
        from qutebrowser.utils import resources
        # Check if _glob_resources exists and inspect its signature or behavior
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        # We can't construct zipfile.Path without a real zip, so check signature
        import inspect
        sig = inspect.signature(glob_func)
        params = list(sig.parameters.keys())
        return {
            'has_resource_path_param': 'resource_path' in params,
            'param_count': len(params),
            'signature': str(sig),
        }
    except ImportError:
        return {'error': 'resources module not importable'}

def probe_03_glob_html_only_immediate() -> Dict[str, Any]:
    """O03: _glob_resources(resource_root, 'html', '.html') yields only immediate .html files."""
    try:
        from qutebrowser.utils import resources
        # Try to call _glob_resources with mock-like inputs
        # Since we can't create real resource paths, check behavior via inspection
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        import inspect
        source = inspect.getsource(glob_func) if hasattr(inspect, 'getsource') else ''
        # Look for patterns indicating it filters by extension and doesn't recurse
        has_glob_star = '*{ext}' in source or 'glob(f"*{ext}")' in source
        has_endswith = '.name.endswith(ext)' in source or 'endswith(ext)' in source
        return {
            'uses_glob_pattern': has_glob_star,
            'uses_endswith_check': has_endswith,
            'source_length': len(source) if source else 0,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_04_glob_subdir_html() -> Dict[str, Any]:
    """O04: _glob_resources(resource_root, 'html/subdir', '.html') yields subdir .html files."""
    try:
        from qutebrowser.utils import resources
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        import inspect
        source = inspect.getsource(glob_func) if hasattr(inspect, 'getsource') else ''
        # Check for path joining logic that handles subdirectories
        has_posix_join = 'posixpath.join' in source or 'join(subdir,' in source
        has_path_join = '.join(' in source and 'subdir' in source
        return {
            'uses_posix_join': has_posix_join,
            'uses_path_join': has_path_join,
            'source_contains_subdir': 'subdir' in source,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_05_read_file_uses_cache_after_preload() -> Dict[str, Any]:
    """O05: After preload(), read_file(filename) returns cached content without filesystem access."""
    try:
        from qutebrowser.utils import resources
        # Check if read_file checks cache first
        read_func = getattr(resources, 'read_file', None)
        if read_func is None:
            return {'error': 'read_file not found'}
        import inspect
        source = inspect.getsource(read_func) if hasattr(inspect, 'getsource') else ''
        # Look for cache check pattern
        has_cache_check = 'if filename in _resource_cache:' in source or 'in _resource_cache' in source
        has_path_read = '_resource_path(' in source and ('read_text' in source or 'read_bytes' in source)
        return {
            'has_cache_check': has_cache_check,
            'has_path_read_call': has_path_read,
            'cache_check_position': source.find('if filename in') if has_cache_check else -1,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_06_frozen_mode_behavior() -> Dict[str, Any]:
    """O06: All behaviors hold in both frozen and unfrozen modes."""
    try:
        from qutebrowser.utils import resources
        # Check how _resource_path behaves with sys.frozen
        resource_path_func = getattr(resources, '_resource_path', None)
        if resource_path_func is None:
            return {'error': '_resource_path not found'}
        import inspect
        source = inspect.getsource(resource_path_func) if hasattr(inspect, 'getsource') else ''
        has_frozen_check = 'hasattr(sys, \'frozen\')' in source or 'sys.frozen' in source
        has_importlib = 'importlib_resources.files' in source
        return {
            'has_frozen_check': has_frozen_check,
            'uses_importlib_resources': has_importlib,
            'sys_frozen_reference_count': source.count('sys.frozen') if source else 0,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_07_preload_populates_cache_dict() -> Dict[str, Any]:
    """O01: preload_resources populates _resource_cache dict keyed by relative POSIX paths."""
    try:
        from qutebrowser.utils import resources
        cache = getattr(resources, '_resource_cache', None)
        if cache is None:
            return {'error': '_resource_cache not found'}
        return {
            'cache_type': type(cache).__name__,
            'cache_is_dict': isinstance(cache, dict),
            'cache_id': id(cache),
        }
    except ImportError:
        return {'error': 'resources module not importable'}

def probe_08_glob_returns_posix_paths() -> Dict[str, Any]:
    """O02: _glob_resources yields relative POSIX paths."""
    try:
        from qutebrowser.utils import resources
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        import inspect
        source = inspect.getsource(glob_func) if hasattr(inspect, 'getsource') else ''
        has_as_posix = '.as_posix()' in source
        has_posixpath = 'posixpath' in source
        return {
            'uses_as_posix': has_as_posix,
            'uses_posixpath': has_posixpath,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_09_path_function_exists() -> Dict[str, Any]:
    """PRESERVE: path() function exists and resolves resource-relative filename to Path."""
    try:
        from qutebrowser.utils import resources
        path_func = getattr(resources, 'path', None)
        if path_func is None:
            return {'exists': False}
        # Check signature
        import inspect
        sig = inspect.signature(path_func)
        params = list(sig.parameters.keys())
        return {
            'exists': True,
            'takes_filename': len(params) == 1 and params[0] == 'filename',
            'returns_pathlib': True,  # assumed by docstring
        }
    except ImportError:
        return {'exists': False}

def probe_10_keyerror_workaround_exists() -> Dict[str, Any]:
    """PRESERVE: keyerror_workaround context manager normalizes KeyError to FileNotFoundError."""
    try:
        from qutebrowser.utils import resources
        cm = getattr(resources, 'keyerror_workaround', None)
        if cm is None:
            return {'exists': False}
        import inspect
        sig = inspect.signature(cm)
        return {
            'exists': True,
            'is_context_manager': hasattr(cm, '__enter__') and hasattr(cm, '__exit__'),
        }
    except ImportError:
        return {'exists': False}

def probe_11_resource_path_assertions() -> Dict[str, Any]:
    """PRESERVE: _resource_path has assertions against absolute paths and .. navigation."""
    try:
        from qutebrowser.utils import resources
        resource_path_func = getattr(resources, '_resource_path', None)
        if resource_path_func is None:
            return {'error': '_resource_path not found'}
        import inspect
        source = inspect.getsource(resource_path_func) if hasattr(inspect, 'getsource') else ''
        has_abs_check = 'assert not posixpath.isabs' in source or 'assert not os.path.isabs' in source
        has_pardir_check = 'os.path.pardir not in' in source or 'assert os.path.pardir not in' in source
        return {
            'has_absolute_path_assertion': has_abs_check,
            'has_pardir_assertion': has_pardir_check,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_12_glob_ext_validation() -> Dict[str, Any]:
    """O02: _glob_resources validates ext argument (no '*' and starts with '.')."""
    try:
        from qutebrowser.utils import resources
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        import inspect
        source = inspect.getsource(glob_func) if hasattr(inspect, 'getsource') else ''
        has_star_assert = 'assert \'*\' not in ext' in source
        has_dot_assert = 'assert ext.startswith(\'.\')' in source
        return {
            'has_star_assertion': has_star_assert,
            'has_dot_assertion': has_dot_assert,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_13_preload_calls_glob_three_times() -> Dict[str, Any]:
    """O01: preload_resources calls _glob_resources three times for the three subdirs."""
    try:
        from qutebrowser.utils import resources
        preload_func = getattr(resources, 'preload_resources', None)
        if preload_func is None:
            return {'error': 'preload_resources not found'}
        import inspect
        source = inspect.getsource(preload_func) if hasattr(inspect, 'getsource') else ''
        # Count occurrences of _glob_resources call
        call_count = source.count('_glob_resources(')
        return {
            'glob_calls_count': call_count,
            'expected_calls': 3,
            'has_html_js_quirks': all(sub in source for sub in ['html', 'javascript', 'quirks']),
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_14_read_file_binary_unchanged() -> Dict[str, Any]:
    """PRESERVE: read_file_binary behavior is unchanged (no caching, direct filesystem access)."""
    try:
        from qutebrowser.utils import resources
        binary_func = getattr(resources, 'read_file_binary', None)
        if binary_func is None:
            return {'error': 'read_file_binary not found'}
        import inspect
        source = inspect.getsource(binary_func) if hasattr(inspect, 'getsource') else ''
        has_cache_check = 'in _resource_cache' in source
        return {
            'has_cache_check': has_cache_check,
            'cache_check_absent': not has_cache_check,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_15_resource_cache_initial_state() -> Dict[str, Any]:
    """PRESERVE: _resource_cache starts as empty dict."""
    try:
        from qutebrowser.utils import resources
        cache = getattr(resources, '_resource_cache', None)
        if cache is None:
            return {'error': '_resource_cache not found'}
        return {
            'initial_length': len(cache),
            'is_empty_at_start': len(cache) == 0,
        }
    except ImportError:
        return {'error': 'resources module not importable'}

def probe_16_glob_resource_path_type_check() -> Dict[str, Any]:
    """O02: _glob_resources checks isinstance(resource_path, pathlib.Path) for filesystem case."""
    try:
        from qutebrowser.utils import resources
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        import inspect
        source = inspect.getsource(glob_func) if hasattr(inspect, 'getsource') else ''
        has_isinstance_path = 'isinstance(resource_path, pathlib.Path)' in source
        has_pathlib_import = 'import pathlib' in source or 'from pathlib import' in source
        return {
            'has_pathlib_instance_check': has_isinstance_path,
            'imports_pathlib': has_pathlib_import,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_17_preload_reads_content() -> Dict[str, Any]:
    """O01: preload_resources reads file contents and stores in cache."""
    try:
        from qutebrowser.utils import resources
        preload_func = getattr(resources, 'preload_resources', None)
        if preload_func is None:
            return {'error': 'preload_resources not found'}
        import inspect
        source = inspect.getsource(preload_func) if hasattr(inspect, 'getsource') else ''
        has_read_file_call = 'read_file(name)' in source or 'read_file(' in source
        has_cache_assignment = '_resource_cache[name] =' in source
        return {
            'calls_read_file': has_read_file_call,
            'assigns_to_cache': has_cache_assignment,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_18_resource_keyerror_workaround_exists() -> Dict[str, Any]:
    """PRESERVE: _resource_keyerror_workaround context manager exists."""
    try:
        from qutebrowser.utils import resources
        cm = getattr(resources, '_resource_keyerror_workaround', None)
        if cm is None:
            return {'exists': False}
        return {
            'exists': True,
            'is_context_manager': hasattr(cm, '__enter__') and hasattr(cm, '__exit__'),
        }
    except ImportError:
        return {'exists': False}

def probe_19_glob_subdir_slash_handling() -> Dict[str, Any]:
    """O04: _glob_resources handles subdir with trailing slash correctly."""
    try:
        from qutebrowser.utils import resources
        glob_func = getattr(resources, '_glob_resources', None)
        if glob_func is None:
            return {'error': '_glob_resources not found'}
        import inspect
        source = inspect.getsource(glob_func) if hasattr(inspect, 'getsource') else ''
        # Check for path joining that preserves subdir structure
        has_subdir_in_path = 'path = resource_path / subdir' in source or 'resource_path / subdir' in source
        return {
            'uses_path_division': has_subdir_in_path,
            'subdir_used_in_path': 'subdir' in source and '/' in source,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}

def probe_20_read_file_encoding() -> Dict[str, Any]:
    """PRESERVE: read_file uses utf-8 encoding."""
    try:
        from qutebrowser.utils import resources
        read_func = getattr(resources, 'read_file', None)
        if read_func is None:
            return {'error': 'read_file not found'}
        import inspect
        source = inspect.getsource(read_func) if hasattr(inspect, 'getsource') else ''
        has_utf8 = 'encoding=\'utf-8\'' in source or 'encoding="utf-8"' in source
        return {
            'uses_utf8_encoding': has_utf8,
        }
    except ImportError:
        return {'error': 'resources module not importable'}
    except Exception as e:
        return {'error': f'inspection failed: {type(e).__name__}'}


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
