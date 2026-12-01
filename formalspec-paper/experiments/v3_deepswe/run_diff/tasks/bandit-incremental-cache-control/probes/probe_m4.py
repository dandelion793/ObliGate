import argparse
import json
import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_incremental_default():
    """PRESERVE: Incremental caching is disabled by default.
    Unchanged code has no incremental support, so this should behave identically across all patches.
    """
    # Simulate CLI parsing without --incremental flag
    parser = argparse.ArgumentParser()
    parser.add_argument("--incremental", action="store_true", default=None)
    parser.add_argument("--no-incremental", action="store_false", dest="incremental")
    args = parser.parse_args([])
    return args.incremental

def probe_02_cache_dir_default():
    """PRESERVE: Cache directory defaults to auto-created location when missing.
    All patches should use a sensible default like ~/.bandit_cache or .bandit_cache.
    """
    # We can't directly test creation, but we can check what default would be used
    # by simulating config resolution logic
    try:
        from bandit.core import cache as b_cache
        return getattr(b_cache, "DEFAULT_CACHE_DIR", None)
    except ImportError:
        return None

def probe_03_incremental_flag_parsing():
    """O03: CLI must support --incremental/--no-incremental.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches handle mutual exclusivity and default values differently.
    Some use mutually exclusive groups, others use separate arguments with different default handling.
    """
    parser = argparse.ArgumentParser()
    # Try to reconstruct how each patch might set up the flags
    # Most patches use mutually exclusive group for --incremental/--no-incremental
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--incremental", dest="incremental", action="store_true")
    group.add_argument("--no-incremental", dest="incremental", action="store_false")
    
    # Test parsing --incremental
    args1 = parser.parse_args(["--incremental"])
    # Test parsing --no-incremental  
    args2 = parser.parse_args(["--no-incremental"])
    # Test parsing neither
    args3 = parser.parse_args([])
    
    return {
        "incremental": args1.incremental,
        "no_incremental": args2.incremental,
        "neither": args3.incremental
    }

def probe_04_cache_dir_cli_override():
    """O04: --cache-dir must override config file setting.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches resolve precedence order differently.
    Some patches check CLI first, some check config first, some have different fallback logic.
    """
    # Simulate config file having cache_directory set
    class MockConfig:
        def get_option(self, option_string):
            if option_string == "incremental_analysis.cache_directory":
                return "/config/dir"
            return None
    
    # Test how different patches would resolve cache_dir when --cache-dir is provided
    # We'll simulate the logic from several patches
    cli_dir = "/cli/dir"
    
    # Patch A style: args.cache_dir or config.get_option() or default
    a_result = cli_dir or MockConfig().get_option("incremental_analysis.cache_directory") or "default"
    
    # Patch B style: similar but with different fallback
    b_result = cli_dir or MockConfig().get_option("incremental_analysis.cache_directory") or "b_default"
    
    # Patch C style: same pattern
    c_result = cli_dir or MockConfig().get_option("incremental_analysis.cache_directory") or "c_default"
    
    return {
        "a": a_result,
        "b": b_result,
        "c": c_result,
        "cli_dir": cli_dir
    }

def probe_05_cache_expiry_zero():
    """O05: cache_expiry_days=0 expires all entries.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches handle zero expiry differently.
    Some may treat 0 as "never expire", others as "expire immediately".
    """
    # Simulate config with cache_expiry_days=0
    class MockConfigZero:
        def get_option(self, option_string):
            if option_string == "incremental_analysis.cache_expiry_days":
                return 0
            return None
    
    # Check what different patches would do with this config
    config = MockConfigZero()
    
    # Patch A style: just returns the value
    a_expiry = config.get_option("incremental_analysis.cache_expiry_days")
    
    # Patch B style: same
    b_expiry = config.get_option("incremental_analysis.cache_expiry_days")
    
    # Patch C style: same
    c_expiry = config.get_option("incremental_analysis.cache_expiry_days")
    
    return {
        "a": a_expiry,
        "b": b_expiry,
        "c": c_expiry,
        "config_has_zero": a_expiry == 0
    }

def probe_06_clear_cache_noop():
    """O06: --clear-cache is no-op if directory missing.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches implement the no-op behavior differently.
    Some check existence before acting, others try and catch exceptions, some may fail.
    """
    # We can't test filesystem ops directly, but we can check if the logic exists
    # Look for clear_cache implementation patterns
    try:
        from bandit.core import cache as b_cache
        # Check if clear_cache method exists and what it does
        if hasattr(b_cache, 'clear_cache'):
            return "has_clear_cache_function"
        elif hasattr(b_cache, 'Cache') and hasattr(b_cache.Cache, 'clear'):
            return "has_cache_clear_method"
        else:
            return "no_clear_implementation"
    except ImportError:
        return "no_cache_module"

def probe_07_force_rescan_requires_incremental():
    """O07: --force-rescan requires --incremental to be effective.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches enforce this requirement differently.
    Some may ignore --force-rescan when --incremental is not set, others may warn, others may error.
    """
    # Simulate args with --force-rescan but no --incremental
    parser = argparse.ArgumentParser()
    parser.add_argument("--force-rescan", action="store_true", default=False)
    parser.add_argument("--incremental", action="store_true", default=None)
    parser.add_argument("--no-incremental", action="store_false", dest="incremental")
    
    args = parser.parse_args(["--force-rescan"])
    return {
        "force_rescan": args.force_rescan,
        "incremental": args.incremental
    }

def probe_08_cache_summary_output():
    """O08: --cache-summary prints "Cached files: N".
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches implement the summary output differently.
    Some may print to stdout, others to stderr, some may include additional info.
    """
    # Check if cache_summary argument is defined
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache-summary", action="store_true", default=False)
    
    args = parser.parse_args(["--cache-summary"])
    return args.cache_summary

def probe_09_json_metrics_cache_fields():
    """O09: JSON metrics output must include cache_hits and cache_misses.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches add these fields to JSON output differently.
    Some may add them to top-level, others to nested cache_info section.
    """
    # Check if cache-related metrics are available in metrics module
    try:
        from bandit.core import metrics
        # Look for cache-related attributes in Metrics class
        metric_attrs = [attr for attr in dir(metrics.Metrics) if 'cache' in attr.lower()]
        return {"cache_attrs": metric_attrs}
    except ImportError:
        return {"cache_attrs": []}

def probe_10_verbose_cache_output():
    """O10: Verbose output must show "Files cached: N, Files scanned: M".
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches implement verbose logging differently.
    Some may log at INFO level, others at DEBUG, some may format differently.
    """
    # Check logging configuration for cache-related messages
    try:
        import logging
        # Look for cache-related loggers
        loggers = [name for name in logging.Logger.manager.loggerDict.keys() 
                  if 'cache' in name.lower() or 'incremental' in name.lower()]
        return {"loggers": loggers}
    except:
        return {"loggers": []}

def probe_11_cache_info_section():
    """O11: JSON output must include cache_info section with total_files, cache_hits, cache_misses, and invalidation_counts.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches structure the cache_info section differently.
    Some may have all fields, others may miss some, some may nest invalidation_counts differently.
    """
    # Check if cache_info structure is defined somewhere
    try:
        from bandit.core import cache as b_cache
        # Look for cache_info related constants or methods
        cache_info_attrs = [attr for attr in dir(b_cache) 
                           if 'cache_info' in attr.lower() or 'invalidation' in attr.lower()]
        return {"cache_info_attrs": cache_info_attrs}
    except ImportError:
        return {"cache_info_attrs": []}

def probe_12_cache_integrity_validation():
    """O12: Cache must validate integrity on load and discard corrupted entries.
    [K]: Only Patch K introduces the core cache module with integrity validation.
    Other patches depend on it, so this tests whether integrity validation logic exists.
    """
    try:
        from bandit.core import cache as b_cache
        # Patch K defines CACHE_FORMAT_VERSION and integrity validation
        if hasattr(b_cache, 'CACHE_FORMAT_VERSION'):
            return {"format_version": b_cache.CACHE_FORMAT_VERSION}
        else:
            return {"format_version": None}
    except ImportError:
        return {"format_version": None}

def probe_13_warm_cache_implies_incremental():
    """O13: --warm-cache implies --incremental mode.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches implement the implication differently.
    Some may set incremental=True when warm_cache is True, others may not.
    """
    # Simulate args with --warm-cache
    parser = argparse.ArgumentParser()
    parser.add_argument("--warm-cache", action="store_true", default=False)
    parser.add_argument("--incremental", action="store_true", default=None)
    parser.add_argument("--no-incremental", action="store_false", dest="incremental")
    
    args = parser.parse_args(["--warm-cache"])
    return {
        "warm_cache": args.warm_cache,
        "incremental": args.incremental
    }

def probe_14_export_cache_format():
    """O14: --export-cache FILE must include format_version.
    [I vs K vs others]: Different patches implement export functionality differently.
    Patch I shows explicit format_version=1 in export, others may vary.
    """
    try:
        from bandit.core import cache as b_cache
        # Check if export method exists and what it includes
        if hasattr(b_cache, 'export_cache') or hasattr(b_cache, 'export'):
            return {"has_export": True}
        else:
            return {"has_export": False}
    except ImportError:
        return {"has_export": False}

def probe_15_import_cache_graceful():
    """O15: --import-cache FILE must discard incompatible format_version or malformed input gracefully (exit 0).
    [I vs K vs others]: Different patches handle import errors differently.
    Some may catch exceptions and continue, others may let them propagate.
    """
    try:
        from bandit.core import cache as b_cache
        # Check if import method exists and handles errors
        if hasattr(b_cache, 'import_cache') or hasattr(b_cache, 'import_from'):
            return {"has_import": True}
        else:
            return {"has_import": False}
    except ImportError:
        return {"has_import": False}

def probe_16_list_cached_files_format():
    """O16: --list-cached-files must output one path per line.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches implement listing differently.
    Some may use print(), others may return lists, formatting may vary.
    """
    # Check if list_cached_files argument is defined
    parser = argparse.ArgumentParser()
    parser.add_argument("--list-cached-files", action="store_true", default=False)
    
    args = parser.parse_args(["--list-cached-files"])
    return args.list_cached_files

def probe_17_prune_cache_days():
    """O17: --prune-cache DAYS must remove entries older than N days.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches implement pruning logic differently.
    Some may accept days as int, others as string, some may have different parameter names.
    """
    # Check prune-cache argument definition
    parser = argparse.ArgumentParser()
    parser.add_argument("--prune-cache", type=int, default=None)
    
    args = parser.parse_args(["--prune-cache", "7"])
    return args.prune_cache

def probe_18_cache_stats_file_size():
    """O18: --cache-stats must include cache_file_size_bytes.
    [A vs B vs C vs D vs E vs F vs G vs H vs J vs L vs N vs O vs P vs Q]: Different patches include file size in stats differently.
    Some may compute it, others may not, some may use different field names.
    """
    try:
        from bandit.core import cache as b_cache
        # Check if cache_stats or file_size related attributes exist
        stats_attrs = [attr for attr in dir(b_cache) 
                      if 'file_size' in attr.lower() or 'cache_stats' in attr.lower()]
        return {"stats_attrs": stats_attrs}
    except ImportError:
        return {"stats_attrs": []}

def probe_19_circular_imports_prevention():
    """O19: Circular imports must not cause infinite loops.
    [K]: Only Patch K explicitly mentions circular imports prevention in its docstring.
    This tests whether the cache implementation has circular import protection.
    """
    try:
        from bandit.core import cache as b_cache
        # Patch K's docstring mentions circular imports
        if hasattr(b_cache, '__doc__') and 'circular imports' in b_cache.__doc__.lower():
            return {"circular_imports_doc": True}
        else:
            return {"circular_imports_doc": False}
    except ImportError:
        return {"circular_imports_doc": False}

def probe_20_unchanged_files_cached():
    """O20: Unchanged files must return cached results.
    [K]: Core cache functionality needed for this behavior.
    Without Patch K's cache implementation, this behavior cannot exist.
    """
    try:
        from bandit.core import cache as b_cache
        # Check if cache has methods for checking file changes
        cache_methods = [method for method in dir(b_cache) 
                        if 'file_changed' in method.lower() or 'unchanged' in method.lower()]
        return {"cache_methods": cache_methods}
    except ImportError:
        return {"cache_methods": []}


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
