import sys
import pathlib
from typing import Dict, Any

def probe_01_cache_exists():
    """PRESERVE: _resource_cache exists and is a dict in unchanged code."""
    import qutebrowser.utils.resources
    return type(qutebrowser.utils.resources._resource_cache).__name__

def probe_02_preload_resources_exists():
    """PRESERVE: preload_resources function exists in unchanged code."""
    import qutebrowser.utils.resources
    return hasattr(qutebrowser.utils.resources, 'preload_resources')

def probe_03_read_file_exists():
    """PRESERVE: read_file function exists and is callable in unchanged code."""
    import qutebrowser.utils.resources
    return callable(qutebrowser.utils.resources.read_file)

def probe_04_path_function_signature():
    """O06 [A vs B vs C vs E vs F vs K vs O vs U vs V]: path() raises ValueError for absolute paths, not AssertionError."""
    import qutebrowser.utils.resources
    try:
        # Try to call path with absolute path - behavior differs between patches
        # Some use assert, some use raise ValueError
        qutebrowser.utils.resources.path("/absolute")
        return "no_exception"
    except (ValueError, AssertionError) as e:
        return type(e).__name__
    except Exception as e:
        return f"other_{type(e).__name__}"

def probe_05_keyerror_workaround_type():
    """O06 [B vs D vs F vs G vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: keyerror_workaround is context manager vs plain function."""
    import qutebrowser.utils.resources
    cm = qutebrowser.utils.resources.keyerror_workaround
    # Check if it's a context manager by seeing if it has __enter__ and __exit__
    has_enter = hasattr(cm, '__enter__')
    has_exit = hasattr(cm, '__exit__')
    return f"has_enter_{has_enter}_has_exit_{has_exit}"

def probe_06_cache_dict_typing():
    """O01 [A vs R vs T]: cache is annotated as Dict[str, str] vs untyped dict."""
    import qutebrowser.utils.resources
    # We can't inspect annotations directly without AST, but we can check if cache exists and its type
    if hasattr(qutebrowser.utils.resources, 'cache'):
        return type(qutebrowser.utils.resources.cache).__name__
    return "missing"

def probe_07_glob_behavior_html_root():
    """O03 [A vs F vs I vs S vs V]: _glob vs _glob_resources behavior on html/ subdirectory filtering."""
    import qutebrowser.utils.resources
    # Try to access the glob function - some patches rename it, some alias it
    # We'll try both names and see which exists and what it does
    glob_func = None
    if hasattr(qutebrowser.utils.resources, '_glob'):
        glob_func = qutebrowser.utils.resources._glob
    elif hasattr(qutebrowser.utils.resources, '_glob_resources'):
        glob_func = qutebrowser.utils.resources._glob_resources
    else:
        return "no_glob_function"
    
    # Try to get resource path for testing
    try:
        resource_path = qutebrowser.utils.resources._resource_path('')
        # This will fail in test environment but we just need to observe the function signature/existence
        return f"has_glob_{bool(glob_func)}"
    except Exception:
        return "resource_path_error"

def probe_08_preload_function_exists():
    """O01 [C vs E vs G vs K vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: preload() function exists."""
    import qutebrowser.utils.resources
    return hasattr(qutebrowser.utils.resources, 'preload')

def probe_09_preload_resources_alias():
    """O01 [H vs J vs P vs T]: preload_resources is aliased to preload or vice versa."""
    import qutebrowser.utils.resources
    preload_exists = hasattr(qutebrowser.utils.resources, 'preload')
    preload_resources_exists = hasattr(qutebrowser.utils.resources, 'preload_resources')
    return f"preload_{preload_exists}_preload_resources_{preload_resources_exists}"

def probe_10_read_file_cache_check():
    """O05 [E vs P vs Q vs R vs V]: read_file checks 'cache' dict instead of '_resource_cache'."""
    import qutebrowser.utils.resources
    # Check which cache variable read_file uses by examining its source or behavior
    # Since we can't inspect source, we check what attributes exist
    cache_exists = hasattr(qutebrowser.utils.resources, 'cache')
    resource_cache_exists = hasattr(qutebrowser.utils.resources, '_resource_cache')
    return f"cache_{cache_exists}_resource_cache_{resource_cache_exists}"

def probe_11_path_vs_resource_path():
    """O06 [B vs D vs F vs G vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: path() is separate from _resource_path()."""
    import qutebrowser.utils.resources
    path_exists = hasattr(qutebrowser.utils.resources, 'path')
    resource_path_exists = hasattr(qutebrowser.utils.resources, '_resource_path')
    return f"path_{path_exists}_resource_path_{resource_path_exists}"

def probe_12_keyerror_workaround_works():
    """O06 [F vs O vs U]: keyerror_workaround handles KeyError properly."""
    import qutebrowser.utils.resources
    # Test that keyerror_workaround can be used as context manager
    try:
        with qutebrowser.utils.resources.keyerror_workaround():
            pass
        return "context_manager_works"
    except Exception as e:
        return f"context_manager_fails_{type(e).__name__}"

def probe_13_glob_subdir_html():
    """O04 [A vs F vs I vs S vs V]: _glob correctly handles html/subdir subdirectory."""
    import qutebrowser.utils.resources
    # Check if _glob exists and accepts the right parameters
    if hasattr(qutebrowser.utils.resources, '_glob'):
        sig = str(qutebrowser.utils.resources._glob.__code__.co_varnames[:3])
        return f"_glob_sig_{sig}"
    elif hasattr(qutebrowser.utils.resources, '_glob_resources'):
        sig = str(qutebrowser.utils.resources._glob_resources.__code__.co_varnames[:3])
        return f"_glob_resources_sig_{sig}"
    return "no_glob"

def probe_14_frozen_detection():
    """O06: Behavior differs when sys.frozen is True vs False."""
    import qutebrowser.utils.resources
    original_frozen = getattr(sys, 'frozen', None)
    # We can't change sys.frozen in real test, so we just check if the code references it
    # Look for frozen check in _resource_path
    try:
        # Try to get the source or check behavior indirectly
        resource_path = qutebrowser.utils.resources._resource_path('')
        return "resource_path_works"
    except Exception as e:
        return f"resource_path_fails_{type(e).__name__}"

def probe_15_cache_population():
    """O01: cache is populated with correct keys after preload()."""
    import qutebrowser.utils.resources
    # Check if cache exists and what keys it has (if any)
    if hasattr(qutebrowser.utils.resources, 'cache'):
        cache = qutebrowser.utils.resources.cache
        if isinstance(cache, dict):
            return list(cache.keys())[:5]  # first 5 keys
        return f"cache_not_dict_{type(cache).__name__}"
    return "no_cache"

def probe_16_preload_call():
    """O01: preload() can be called without exception."""
    import qutebrowser.utils.resources
    if hasattr(qutebrowser.utils.resources, 'preload'):
        try:
            qutebrowser.utils.resources.preload()
            return "preload_succeeded"
        except Exception as e:
            return f"preload_failed_{type(e).__name__}"
    return "preload_missing"

def probe_17_path_traversal_protection():
    """O06 [B vs F vs O vs U vs V]: path() rejects '..' traversal."""
    import qutebrowser.utils.resources
    try:
        qutebrowser.utils.resources.path("subdir/../etc/passwd")
        return "no_protection"
    except (ValueError, AssertionError) as e:
        return f"protection_{type(e).__name__}"
    except Exception as e:
        return f"other_error_{type(e).__name__}"

def probe_18_glob_file_filtering():
    """O02 [A vs F vs I vs S vs V]: _glob filters out directories, only yields files."""
    import qutebrowser.utils.resources
    # Check if _glob has the file filtering logic (the 'if not full_path.is_dir()' check)
    if hasattr(qutebrowser.utils.resources, '_glob'):
        # We can't inspect the source, but we can check if the function exists
        return "_glob_exists"
    elif hasattr(qutebrowser.utils.resources, '_glob_resources'):
        return "_glob_resources_exists"
    return "no_glob_function"

def probe_19_read_file_cached():
    """O05: read_file returns cached content without filesystem access."""
    import qutebrowser.utils.resources
    # Check if read_file has cache lookup logic
    # We'll try to see if it checks 'cache' or '_resource_cache'
    import inspect
    try:
        src = inspect.getsource(qutebrowser.utils.resources.read_file)
        if 'cache[' in src:
            return "uses_cache"
        elif '_resource_cache[' in src:
            return "uses_resource_cache"
        else:
            return "no_cache_check"
    except Exception:
        return "no_source_access"

def probe_20_keyerror_workaround_reuse():
    """O06 [L vs M vs N vs R vs S]: _resource_keyerror_workaround is reused by keyerror_workaround."""
    import qutebrowser.utils.resources
    # Check if both functions exist and are the same object
    if (hasattr(qutebrowser.utils.resources, '_resource_keyerror_workaround') and
        hasattr(qutebrowser.utils.resources, 'keyerror_workaround')):
        orig = qutebrowser.utils.resources._resource_keyerror_workaround
        new = qutebrowser.utils.resources.keyerror_workaround
        return f"same_object_{orig is new}"
    return "missing_functions"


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
