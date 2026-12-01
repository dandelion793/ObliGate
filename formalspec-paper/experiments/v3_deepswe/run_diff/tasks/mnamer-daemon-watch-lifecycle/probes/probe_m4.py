"""
Behaviour probes for the daemon mode change request.

Each probe observes; it never asserts. Probes are run on unchanged code and all patches
to distinguish behavioural differences.
"""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock


def probe_01_daemon_flag_detection():
    """O01: CLI --daemon start|stop|status|logs|stats|restart is recognized as daemon mode.
    All patches must detect --daemon flag and route to daemon handling instead of CLI frontend.
    PRESERVE: unchanged code should not recognize --daemon flags (fallback to CLI).
    """
    # Simulate command line with --daemon start
    original_argv = sys.argv[:]
    try:
        sys.argv = ["mnamer", "--daemon", "start"]
        # Try to import main and see if it routes to daemon
        # Since we can't execute full main without side effects, check if daemon module exists
        # and if settings parsing would recognize the flag
        try:
            from mnamer.argument import parse_arguments
            settings = parse_arguments(["--daemon", "start"])
            return hasattr(settings, 'daemon') and settings.daemon == "start"
        except ImportError:
            # If argument module missing, assume unchanged code
            return False
    finally:
        sys.argv = original_argv


def probe_02_daemon_run_once_flag():
    """O02: --daemon-run-once [--dry-run] is recognized as daemon mode.
    PRESERVE: unchanged code should not recognize --daemon-run-once.
    """
    original_argv = sys.argv[:]
    try:
        sys.argv = ["mnamer", "--daemon-run-once"]
        try:
            from mnamer.argument import parse_arguments
            settings = parse_arguments(["--daemon-run-once"])
            return hasattr(settings, 'daemon_run_once') and settings.daemon_run_once
        except ImportError:
            return False
    finally:
        sys.argv = original_argv


def probe_03_validate_daemon_config_flag():
    """O03: --validate-daemon-config (requires --daemon-config) is recognized.
    O03 [A vs F vs S]: Some patches may validate config structure differently or exit codes.
    """
    original_argv = sys.argv[:]
    try:
        sys.argv = ["mnamer", "--validate-daemon-config", "--daemon-config", "config.json"]
        try:
            from mnamer.argument import parse_arguments
            settings = parse_arguments(["--validate-daemon-config", "--daemon-config", "config.json"])
            has_flag = hasattr(settings, 'validate_daemon_config') and settings.validate_daemon_config
            has_config = hasattr(settings, 'daemon_config') and settings.daemon_config
            return has_flag and has_config
        except ImportError:
            return False
    finally:
        sys.argv = original_argv


def probe_04_daemon_state_default():
    """O04: --daemon-state <path> (default daemon-state.json).
    O04 [B vs L vs S vs V]: Different patches use different default paths or handling.
    """
    try:
        from mnamer.argument import parse_arguments
        settings = parse_arguments([])
        if hasattr(settings, 'daemon_state'):
            return str(settings.daemon_state)
        return None
    except ImportError:
        return None


def probe_05_watch_multiple_paths():
    """O05: --watch accepts multiple paths (space-separated); combine with positional.
    O05 [A vs D vs F vs Q vs V]: Patch implementations differ in how they combine watch sources.
    """
    try:
        from mnamer.argument import parse_arguments
        # Simulate --watch /a /b and positional /c /d
        settings = parse_arguments(["--watch", "/a", "/b", "/c", "/d"])
        if hasattr(settings, 'watch'):
            return list(settings.watch)
        return []
    except ImportError:
        return []


def probe_06_daemon_config_structure():
    """O06: --daemon-config: JSON {"watch":[{"path","movie_directory","exclude"?:["*.tmp",...]}]}.
    O06 [G vs I vs P vs T]: Validation strictness differs - some require non-empty watch, others allow [].
    """
    # Create a minimal valid config file
    config_path = Path("test_config.json")
    try:
        config_data = {"watch": [{"path": "/test", "movie_directory": "/movies"}]}
        config_path.write_text(json.dumps(config_data))
        
        # Try to load config via different patch patterns
        # Since we can't know which patch is applied, test if config loading is available
        try:
            from mnamer.daemon import load_config
            result = load_config(config_path)
            return isinstance(result, list) and len(result) > 0
        except (ImportError, AttributeError):
            try:
                from mnamer.daemon import parse_config
                watches, error = parse_config(config_path)
                return watches is not None
            except (ImportError, AttributeError):
                return False
    finally:
        if config_path.exists():
            config_path.unlink()


def probe_07_exclude_patterns_handling():
    """O07: Optional exclude per watch: fnmatch patterns; skip files matching any.
    O07 [A vs G vs I vs P]: Different patches implement exclude filtering differently (e.g., case sensitivity, pattern matching logic).
    """
    try:
        from mnamer.daemon import _is_excluded
        # But _is_excluded is likely private. Instead, test if exclude functionality exists
        # Check if WatchEntry has exclude field
        from mnamer.daemon import WatchEntry
        entry = WatchEntry(path="/test", movie_directory="/movies", exclude=["*.tmp"])
        return hasattr(entry, 'exclude') and isinstance(entry.exclude, list)
    except (ImportError, AttributeError):
        return False


def probe_08_daemon_start_non_blocking():
    """O08: Start: exit 2 if no watch; returns promptly (non-blocking); daemon processes async.
    O08 [A vs B vs F vs S vs V]: Different patches handle startup validation and non-blocking behaviour differently.
    """
    # Test if daemon start fails when no watch is provided
    try:
        from mnamer.argument import parse_arguments
        settings = parse_arguments(["--daemon", "start"])
        # Check if settings has watch-related attributes
        has_watch_attr = hasattr(settings, 'watch') or hasattr(settings, 'targets')
        return has_watch_attr
    except ImportError:
        return False


def probe_09_daemon_restart_behaviour():
    """O09: Restart: stop if running then start; if not running, just start.
    O09 [A vs B vs F vs S vs V]: Implementation differences in restart logic (e.g., state checking).
    """
    try:
        from mnamer.daemon import Daemon
        # Can't test actual restart without side effects, so check interface
        daemon = Daemon(MagicMock())
        return hasattr(daemon, 'restart')
    except (ImportError, AttributeError):
        return False


def probe_10_daemon_status_output():
    """O10: Status: running/not running.
    O10 [A vs B vs F vs S vs V]: Different patches return different status formats or values.
    """
    try:
        from mnamer.daemon import Daemon
        daemon = Daemon(MagicMock())
        return hasattr(daemon, 'status')
    except (ImportError, AttributeError):
        return False


def probe_11_daemon_stats_output():
    """O11: Stats: processed=N, last_epoch=N; exit 0.
    O11 [A vs B vs F vs S vs V]: Different patches serialize stats differently (keys, types, formatting).
    """
    try:
        from mnamer.daemon import Daemon
        daemon = Daemon(MagicMock())
        if hasattr(daemon, 'stats'):
            stats = daemon.stats()
            # Return the structure we observe
            return {
                'has_processed': 'processed' in stats,
                'has_last_epoch': 'last_epoch' in stats,
                'processed_type': type(stats.get('processed')) if 'processed' in stats else None,
                'last_epoch_type': type(stats.get('last_epoch')) if 'last_epoch' in stats else None
            }
        return {}
    except (ImportError, AttributeError):
        return {}


def probe_12_daemon_logs_output():
    """O12: Logs: Log path = state path + ".log"; --lines N: tail-like; "no logs available" when missing.
    O12 [A vs B vs F vs S vs V]: Different patches implement log path construction and missing log handling differently.
    """
    try:
        from mnamer.daemon import _log_path
        state_path = Path("daemon-state.json")
        log_path = _log_path(state_path)
        return str(log_path)
    except (ImportError, AttributeError):
        try:
            from mnamer.daemon import DaemonState
            state = DaemonState("daemon-state.json")
            return str(state.log_path)
        except (ImportError, AttributeError):
            return None


def probe_13_daemon_state_initialization():
    """O13: --daemon start creates/initializes state file promptly (before any processing).
    O13 [A vs L vs S vs V]: Different patches initialize state at different points in the lifecycle.
    """
    try:
        from mnamer.daemon import DaemonState
        state = DaemonState("test-state.json")
        # Check if initialization method exists
        return hasattr(state, 'create_if_missing') or hasattr(state, 'create')
    except (ImportError, AttributeError):
        return False


def probe_14_daemon_state_directory_handling():
    """O14: State path is directory: Status: not running. Logs: "no logs available". Stop: exit 0 (idempotent).
    O14 [L vs S vs U]: Different patches handle directory state paths with varying robustness.
    """
    try:
        from mnamer.daemon import DaemonState
        # Create a temporary directory path
        dir_path = Path("test-dir")
        dir_path.mkdir(exist_ok=True)
        try:
            state = DaemonState(dir_path)
            # Check if it detects directory correctly
            is_dir = getattr(state, 'is_directory', lambda: False)()
            return is_dir
        finally:
            if dir_path.exists():
                # Clean up
                try:
                    dir_path.rmdir()
                except OSError:
                    pass
    except (ImportError, AttributeError):
        return False


def probe_15_stability_parameters():
    """O15: --stability-interval-ms <ms>: poll interval; --stability-checks <count>: number of checks.
    O15 [A vs G vs I vs P vs S]: Different patches use different defaults or validation for stability parameters.
    """
    try:
        from mnamer.argument import parse_arguments
        settings = parse_arguments(["--stability-interval-ms", "500", "--stability-checks", "3"])
        interval = getattr(settings, 'stability_interval_ms', None)
        checks = getattr(settings, 'stability_checks', None)
        return {'interval': interval, 'checks': checks}
    except ImportError:
        return {'interval': None, 'checks': None}


def probe_16_batch_size_global():
    """O16: --batch-size caps per run-once cycle globally (across all watch dirs, not per watch); 0 = no files.
    O16 [D vs F vs S vs V]: Different patches interpret batch-size=0 differently (skip all vs process all).
    """
    try:
        from mnamer.argument import parse_arguments
        settings = parse_arguments(["--batch-size", "0"])
        batch_size = getattr(settings, 'batch_size', None)
        return batch_size
    except ImportError:
        return None


def probe_17_part_suffix_skipping():
    """O17: Skip only files ending with .part suffix ("part" elsewhere in name is not skipped).
    O17 [A vs G vs I vs S vs U]: Different patches implement .part suffix checking with varying strictness.
    """
    try:
        from mnamer.daemon import _should_skip_part_file
        # But this is likely private. Instead, check if part skipping logic exists
        # Look for constants or methods related to partial files
        import mnamer.daemon as daemon_module
        return hasattr(daemon_module, 'PARTIAL_SUFFIX') or hasattr(daemon_module, '_is_partial')
    except (ImportError, AttributeError):
        return False


def probe_18_webhook_non_fatal():
    """O18: Webhook non-fatal.
    O18 [A vs P vs S vs T]: Different patches handle webhook failures with varying error resilience.
    """
    try:
        from mnamer.daemon import Daemon
        daemon = Daemon(MagicMock())
        return hasattr(daemon, 'notify_webhook') or hasattr(daemon, '_notify_webhook')
    except (ImportError, AttributeError):
        return False


def probe_19_dry_run_output():
    """O19: Dry-run: --daemon-run-once --dry-run reports one line per would-move file (src -> dst) to stdout.
    O19 [A vs F vs S vs V]: Different patches format dry-run output differently (prefixes, spacing, ordering).
    """
    try:
        from mnamer.argument import parse_arguments
        settings = parse_arguments(["--daemon-run-once", "--dry-run"])
        return hasattr(settings, 'dry_run') and settings.dry_run
    except ImportError:
        return False


def probe_20_exit_codes_error():
    """O20: Error cases (no watch for start, validate missing/invalid config) must exit 2, not 1.
    O20 [A vs B vs F vs I vs S vs V]: Different patches use different exit codes for validation errors.
    """
    # This is hard to probe without execution, so check if validation function exists
    try:
        from mnamer.daemon import validate_daemon_config
        return True
    except (ImportError, AttributeError):
        try:
            from mnamer.daemon import validate_config
            return True
        except (ImportError, AttributeError):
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
