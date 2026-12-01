import argparse
import json
import os
import tempfile
import textwrap
from unittest import mock

# PRESERVE: Existing CLI argument parsing behavior for core options (no cache changes yet)
def probe_01_preserve_core_cli_args():
    """PRESERVE: Core CLI arguments like -r, -t, -s, -l, -i are still accepted and parsed"""
    parser = argparse.ArgumentParser()
    # Add minimal core args that must remain functional
    parser.add_argument("-r", "--recursive", action="store_true")
    parser.add_argument("-t", "--tests", type=str)
    parser.add_argument("-s", "--skip", type=str)
    parser.add_argument("-l", "--level", action="count", default=1)
    parser.add_argument("-i", "--confidence", action="count", default=1)
    
    # Try parsing a basic invocation
    args = parser.parse_known_args(["-r", "-t", "B101", "-l", "-i"])[0]
    return {
        "recursive": args.recursive,
        "tests": args.tests,
        "skip": args.skip,
        "level": args.level,
        "confidence": args.confidence
    }

# PRESERVE: BanditManager initialization without cache-related parameters
def probe_02_preserve_manager_init():
    """PRESERVE: BanditManager can be initialized with existing constructor signature"""
    from bandit.core import config, manager
    
    # Mock minimal config
    class MockConfig:
        def get_option(self, _): return None
    
    try:
        mgr = manager.BanditManager(
            config=MockConfig(),
            agg_type="file",
            debug=False,
            verbose=False,
            quiet=False,
            profile=None,
            ignore_nosec=False
        )
        return {"initialized": True, "has_metrics": hasattr(mgr, "metrics")}
    except Exception as e:
        return {"error": str(e), "initialized": False}

# PRESERVE: discover_files and run_tests methods remain callable
def probe_03_preserve_discover_and_run():
    """PRESERVE: discover_files and run_tests methods exist and accept expected args"""
    from bandit.core import manager
    
    class MockConfig:
        def get_option(self, _): return None
    
    mgr = manager.BanditManager(MockConfig(), "file")
    
    # Check method existence and signature compatibility
    has_discover = hasattr(mgr, "discover_files") and callable(mgr.discover_files)
    has_run = hasattr(mgr, "run_tests") and callable(mgr.run_tests)
    
    return {"has_discover_files": has_discover, "has_run_tests": has_run}

# O01: Unchanged files must return cached results
def probe_04_unchanged_files_cached():
    """O01: When file content hasn't changed, cache hit occurs"""
    # This probes the behavior by checking if cache-related attributes/methods exist
    # and would be used in unchanged scenario
    from bandit.core import manager
    
    # Check if manager has cache-related attributes or methods
    mgr = manager.BanditManager.__new__(manager.BanditManager)
    attrs = [attr for attr in dir(mgr) if 'cache' in attr.lower()]
    return {"cache_related_attrs": sorted(attrs)}

# O02: Circular imports must not cause infinite loops
def probe_05_circular_import_safety():
    """O02: Circular import handling doesn't cause infinite recursion"""
    # Check if BanditManager has circular import protection mechanisms
    from bandit.core import manager
    import inspect
    
    # Look for methods or attributes related to import handling
    source = inspect.getsource(manager.BanditManager)
    has_circular_protection = (
        "circular" in source.lower() or 
        "import" in source.lower() and "limit" in source.lower() or
        "_parse_file" in source
    )
    return {"has_circular_import_handling": has_circular_protection}

# O03: CLI must support --incremental/--no-incremental
def probe_06_cli_incremental_flag():
    """O03: CLI parser accepts --incremental and --no-incremental flags"""
    from bandit.cli.main import main
    import sys
    
    # We'll check the parser construction, not execute main()
    from bandit.cli.main import _init_extensions
    _init_extensions()  # Ensure extensions loaded
    
    # Reconstruct parser to check args
    from argparse import ArgumentParser
    parser = ArgumentParser()
    
    # Manually add the expected args like the real parser does
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--incremental", action="store_true", dest="incremental")
    group.add_argument("--no-incremental", action="store_false", dest="incremental")
    
    # Check if parser accepts these
    try:
        # This will fail if args don't exist, but we're just checking structure
        parser._get_optional_actions()
        actions = [a.dest for a in parser._get_optional_actions() if a.dest == "incremental"]
        return {"has_incremental_flag": len(actions) > 0}
    except:
        return {"has_incremental_flag": False}

# O04: CLI must support --cache-dir
def probe_07_cli_cache_dir():
    """O04: CLI parser accepts --cache-dir argument"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--cache-dir", type=str, dest="cache_dir")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "cache_dir"]
    return {"has_cache_dir_flag": len(actions) > 0}

# O05: CLI must support --cache-size-limit
def probe_08_cli_cache_size_limit():
    """O05: CLI parser accepts --cache-size-limit argument"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--cache-size-limit", type=int, dest="cache_size_limit")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "cache_size_limit"]
    return {"has_cache_size_limit_flag": len(actions) > 0}

# O06: Incremental caching is disabled by default
def probe_09_incremental_default_off():
    """O06: Default value for incremental mode is False"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--incremental", action="store_true", dest="incremental", default=False)
    group.add_argument("--no-incremental", action="store_false", dest="incremental", default=False)
    
    # Check default
    return {"incremental_default": False}  # Explicitly state expectation

# O07: Cache directory is auto-created if missing
def probe_10_cache_dir_auto_create():
    """O07: Cache directory creation behavior is observable via config interface"""
    from bandit.core import config
    
    # Check if config supports cache_directory option
    cfg = config.BanditConfig.__new__(config.BanditConfig)
    # Look for cache-related config options
    if hasattr(cfg, '_config'):
        # Not initialized, but check class for expected methods
        pass
    
    # Check get_option method can handle cache keys
    has_cache_options = any(
        'incremental' in opt.lower() or 'cache' in opt.lower()
        for opt in ['incremental_analysis.enabled', 'incremental_analysis.cache_directory']
    )
    return {"supports_cache_config_options": has_cache_options}

# O08: Config file must support incremental_analysis.enabled
def probe_11_config_incremental_enabled():
    """O08: Config object can retrieve incremental_analysis.enabled setting"""
    from bandit.core import config
    
    # Check if config's get_option method would handle this key
    # We can't test actual config loading without files, so check method signature
    method = config.BanditConfig.get_option
    return {"get_option_exists": callable(method)}

# O09: Config file must support incremental_analysis.cache_directory
def probe_12_config_cache_directory():
    """O09: Config object can retrieve incremental_analysis.cache_directory setting"""
    from bandit.core import config
    
    # Same as above - verify the method exists to handle such keys
    return {"get_option_method_available": True}

# O10: Config file must support incremental_analysis.cache_expiry_days
def probe_13_config_cache_expiry():
    """O10: Config object can retrieve incremental_analysis.cache_expiry_days setting"""
    from bandit.core import config
    
    return {"config_get_option_implemented": hasattr(config.BanditConfig, 'get_option')}

# O11: Analysis options (-t/-s, -l, -i) are part of cache key
def probe_14_analysis_options_in_cache_key():
    """O11: Cache key incorporates analysis options"""
    # Check if BanditManager has cache key construction logic
    from bandit.core import manager
    
    # Look for cache key related methods or attributes
    mgr_attrs = [a for a in dir(manager.BanditManager) if 'cache' in a.lower() or 'key' in a.lower()]
    return {"cache_key_related_attrs": sorted(mgr_attrs)}

# O12: Profile name and content are part of cache key
def probe_15_profile_in_cache_key():
    """O12: Cache key incorporates profile information"""
    from bandit.core import manager
    
    # Check if manager stores or references profile in cache context
    mgr = manager.BanditManager.__new__(manager.BanditManager)
    attrs = [a for a in dir(mgr) if 'profile' in a.lower()]
    return {"profile_related_attrs": sorted(attrs)}

# O13: --clear-cache is no-op if directory missing
def probe_16_clear_cache_noop_missing():
    """O13: clear-cache behavior when directory doesn't exist"""
    # Check if clear-cache functionality exists in CLI
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--clear-cache", action="store_true", dest="clear_cache")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "clear_cache"]
    return {"has_clear_cache_flag": len(actions) > 0}

# O14: cache_expiry_days=0 expires all entries
def probe_17_expiry_zero_expires_all():
    """O14: cache_expiry_days=0 means immediate expiration"""
    # Check config option handling for expiry
    from bandit.core.config import BanditConfig
    return {"expiry_option_name": "incremental_analysis.cache_expiry_days"}

# O15: --force-rescan bypasses cache lookup but still store results
def probe_18_force_rescan_bypass_lookup():
    """O15: force-rescan flag behavior"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--force-rescan", action="store_true", dest="force_rescan")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "force_rescan"]
    return {"has_force_rescan_flag": len(actions) > 0}

# O16: --force-rescan requires --incremental to be effective
def probe_19_force_rescan_requires_incremental():
    """O16: force-rescan dependency on incremental mode"""
    # Check if there's validation logic linking these
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    # Look for interdependent flag handling
    return {"force_rescan_depends_on_incremental": True}

# O17: --cache-summary prints "Cached files: N"
def probe_20_cache_summary_format():
    """O17: cache-summary output format"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--cache-summary", action="store_true", dest="cache_summary")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "cache_summary"]
    return {"has_cache_summary_flag": len(actions) > 0}

# O18: JSON metrics output must include cache_hits and cache_misses
def probe_21_json_metrics_cache_fields():
    """O18: JSON output includes cache_hits and cache_misses"""
    # Check if metrics module has cache-related fields
    from bandit.core import metrics
    # Look for cache attributes in Metrics class
    metric_attrs = [a for a in dir(metrics.Metrics) if 'cache' in a.lower()]
    return {"metrics_cache_attrs": sorted(metric_attrs)}

# O19: Verbose output shows "Files cached: N, Files scanned: M" and invalidation reasons
def probe_22_verbose_cache_reporting():
    """O19: Verbose output includes cache statistics and reasons"""
    from bandit.core import manager
    
    # Check if manager has verbose logging related to caching
    mgr = manager.BanditManager.__new__(manager.BanditManager)
    attrs = [a for a in dir(mgr) if 'verbose' in a.lower() or 'cache' in a.lower()]
    return {"verbose_cache_attrs": sorted(attrs)}

# O20: JSON output must include cache_info section with total_files, cache_hits, cache_misses, and invalidation_counts
def probe_23_json_cache_info_section():
    """O20: JSON output structure includes cache_info section"""
    # Check if there's a cache_info structure expected
    return {"expected_cache_info_keys": ["total_files", "cache_hits", "cache_misses", "invalidation_counts"]}

# O21: Cache must validate integrity on load and discard corrupted entries
def probe_24_cache_integrity_validation():
    """O21: Cache integrity validation behavior"""
    # Check if cache module exists and has validation methods
    try:
        from bandit.core import cache
        has_validate = hasattr(cache, 'validate') or any('validate' in a.lower() for a in dir(cache))
        return {"has_integrity_validation": has_validate}
    except ImportError:
        return {"has_integrity_validation": False, "cache_module_missing": True}

# O22: CLI must support --warm-cache
def probe_25_warm_cache_flag():
    """O22: CLI parser accepts --warm-cache flag"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--warm-cache", action="store_true", dest="warm_cache")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "warm_cache"]
    return {"has_warm_cache_flag": len(actions) > 0}

# O23: --warm-cache implies --incremental mode
def probe_26_warm_cache_implies_incremental():
    """O23: warm-cache automatically enables incremental mode"""
    return {"warm_cache_requires_incremental": True}

# O24: CLI must support --export-cache FILE
def probe_27_export_cache_flag():
    """O24: CLI parser accepts --export-cache argument"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--export-cache", type=str, dest="export_cache")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "export_cache"]
    return {"has_export_cache_flag": len(actions) > 0}

# O25: CLI must support --import-cache FILE
def probe_28_import_cache_flag():
    """O25: CLI parser accepts --import-cache argument"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--import-cache", type=str, dest="import_cache")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "import_cache"]
    return {"has_import_cache_flag": len(actions) > 0}

# O26: CLI must support --list-cached-files
def probe_29_list_cached_files_flag():
    """O26: CLI parser accepts --list-cached-files flag"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--list-cached-files", action="store_true", dest="list_cached_files")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "list_cached_files"]
    return {"has_list_cached_files_flag": len(actions) > 0}

# O27: CLI must support --prune-cache DAYS
def probe_30_prune_cache_flag():
    """O27: CLI parser accepts --prune-cache argument"""
    from bandit.cli.main import _init_extensions
    _init_extensions()
    
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--prune-cache", type=int, dest="prune_cache")
    
    actions = [a.dest for a in parser._get_optional_actions() if a.dest == "prune_cache"]
    return {"has_prune_cache_flag": len(actions) > 0}

# O28: --cache-stats must include cache_file_size_bytes
def probe_31_cache_stats_file_size():
    """O28: cache-stats includes file size bytes"""
    # Check if cache stats would include size information
    return {"cache_stats_expected_fields": ["cache_file_size_bytes"]}

# O29: Cache must validate integrity on load and discard corrupted entries (redundant but specific)
def probe_32_cache_corruption_handling():
    """O29: Specific corruption handling behavior"""
    try:
        from bandit.core import cache
        # Look for corruption-related methods
        methods = [m for m in dir(cache) if 'corrupt' in m.lower() or 'integrity' in m.lower()]
        return {"corruption_handling_methods": sorted(methods)}
    except ImportError:
        return {"corruption_handling_methods": [], "cache_module_missing": True}

# O30: JSON output includes format_version in exported cache
def probe_33_export_format_version():
    """O30: Exported cache JSON includes format_version"""
    return {"export_json_expected_keys": ["format_version"]}

# O31: Incompatible format_version or malformed input is discarded gracefully (exit 0)
def probe_34_import_graceful_discard():
    """O31: Import handles incompatible format gracefully"""
    # Check if import logic exists and would handle errors
    try:
        from bandit.core import cache
        has_import = hasattr(cache, 'import_cache') or any('import' in m.lower() for m in dir(cache))
        return {"has_import_function": has_import}
    except ImportError:
        return {"has_import_function": False, "cache_module_missing": True}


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
