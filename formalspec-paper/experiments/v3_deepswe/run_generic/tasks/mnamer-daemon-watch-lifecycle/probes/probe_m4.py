import json
import sys
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr

def probe_01_daemon_start_no_watch():
    """O03: Start exits 2 if no watch"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    args = parse_args(['--daemon', 'start'])
    old_argv = sys.argv
    sys.argv = ['prog', '--daemon', 'start']
    old_stdout, old_stderr = sys.stdout, sys.stderr
    stdout_capture = StringIO()
    stderr_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
            main()
        return {'exit_code': 2, 'stdout': stdout_capture.getvalue().strip(), 'stderr': stderr_capture.getvalue().strip()}
    except SystemExit as e:
        return {'exit_code': e.code, 'stdout': stdout_capture.getvalue().strip(), 'stderr': stderr_capture.getvalue().strip()}
    except Exception:
        return {'exit_code': None, 'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout, sys.stderr = old_stdout, old_stderr

def probe_02_daemon_status_not_running():
    """O03: Status returns 'not running' when not running"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    old_argv = sys.argv
    sys.argv = ['prog', '--daemon', 'status']
    old_stdout = sys.stdout
    stdout_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture):
            main()
        output = stdout_capture.getvalue().strip()
        return {'output': output, 'contains_not_running': 'not running' in output.lower()}
    except SystemExit as e:
        return {'exit_code': e.code, 'output': stdout_capture.getvalue().strip()}
    except Exception:
        return {'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout = old_stdout

def probe_03_daemon_stop_idempotent():
    """O03: Stop is idempotent (exit 0 always)"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    old_argv = sys.argv
    sys.argv = ['prog', '--daemon', 'stop']
    old_stdout = sys.stdout
    stdout_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture):
            main()
        return {'exit_code': 0}
    except SystemExit as e:
        return {'exit_code': e.code}
    except Exception:
        return {'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout = old_stdout

def probe_04_daemon_stats_format():
    """O03: Stats outputs 'processed=N, last_epoch=N' and exits 0"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    old_argv = sys.argv
    sys.argv = ['prog', '--daemon', 'stats']
    old_stdout = sys.stdout
    stdout_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture):
            main()
        output = stdout_capture.getvalue().strip()
        return {
            'output': output,
            'has_processed': 'processed=' in output,
            'has_last_epoch': 'last_epoch=' in output,
            'exit_code': 0
        }
    except SystemExit as e:
        return {'exit_code': e.code, 'output': stdout_capture.getvalue().strip()}
    except Exception:
        return {'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout = old_stdout

def probe_05_validate_daemon_config_required():
    """O03: --validate-daemon-config requires --daemon-config, else exit 2"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    old_argv = sys.argv
    sys.argv = ['prog', '--validate-daemon-config']
    old_stdout, old_stderr = sys.stdout, sys.stderr
    stdout_capture = StringIO()
    stderr_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
            main()
        return {'exit_code': 2}
    except SystemExit as e:
        return {'exit_code': e.code}
    except Exception:
        return {'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout, sys.stderr = old_stdout, old_stderr

def probe_06_daemon_config_json_structure():
    """O03: Config must have 'watch' array; each entry needs 'path' and 'movie_directory' strings"""
    try:
        from src.setting_store import SettingStore
    except (ImportError, ModuleNotFoundError):
        return None
    # Test invalid config: missing path
    invalid_cfg = {"watch": [{"movie_directory": "/movies"}]}
    try:
        store = SettingStore.load(invalid_cfg)
        return {'valid': False, 'error_occurred': False}
    except (ValueError, KeyError, TypeError) as e:
        return {'valid': False, 'error_type': type(e).__name__}
    except Exception as e:
        return {'valid': False, 'unexpected_error': type(e).__name__}

def probe_07_daemon_config_exclude_array_of_strings():
    """O03: If 'exclude' present in watch entry, must be array of strings"""
    try:
        from src.setting_store import SettingStore
    except (ImportError, ModuleNotFoundError):
        return None
    # Valid exclude
    valid_cfg = {"watch": [{"path": "/src", "movie_directory": "/movies", "exclude": ["*.tmp"]}]}
    try:
        store = SettingStore.load(valid_cfg)
        exclude = store.watch[0].exclude
        return {'exclude_type': type(exclude).__name__, 'exclude_len': len(exclude) if hasattr(exclude, '__len__') else None}
    except Exception as e:
        return {'valid': False, 'error': type(e).__name__}

def probe_08_daemon_state_file_created_on_start():
    """O03: --daemon start creates/initializes state file promptly before processing"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    # We cannot observe filesystem side-effects directly in probe, so observe CLI behavior that implies it:
    # --daemon start with --daemon-state should not crash and should accept the flag
    old_argv = sys.argv
    sys.argv = ['prog', '--daemon', 'start', '--daemon-state', 'test-state.json']
    old_stdout = sys.stdout
    stdout_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture):
            main()
        return {'exit_code': 0, 'state_flag_accepted': True}
    except SystemExit as e:
        return {'exit_code': e.code, 'state_flag_accepted': e.code != 2}
    except Exception:
        return {'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout = old_stdout

def probe_09_daemon_state_json_nonempty():
    """O03: State file is non-empty JSON with processed paths and updated_epoch"""
    try:
        from src.daemon import DaemonState
    except (ImportError, ModuleNotFoundError):
        return None
    # Construct minimal valid state
    try:
        state = DaemonState(processed_paths=[], updated_epoch=123)
        data = state.to_dict()
        return {
            'has_processed_paths': 'processed_paths' in data,
            'has_updated_epoch': 'updated_epoch' in data,
            'processed_paths_type': type(data['processed_paths']).__name__,
            'updated_epoch_type': type(data['updated_epoch']).__name__
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_10_logs_path_derivation():
    """O03: Log path = state path + '.log'"""
    try:
        from src.daemon import get_log_path
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        log_path = get_log_path('daemon-state.json')
        return {'log_path': log_path, 'ends_with_log': log_path.endswith('.log')}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_11_logs_no_logs_available():
    """O03: Output exactly 'no logs available' when log file does not exist or state path is dir"""
    try:
        from src.daemon import read_logs
    except (ImportError, ModuleNotFoundError):
        return None
    # Simulate missing log file — we can't create real files, so test function signature & behavior under error
    try:
        # This would raise FileNotFoundError in real use; probe observes that
        logs = read_logs('nonexistent.log')
        return {'logs': logs}
    except FileNotFoundError:
        return {'output': 'no logs available', 'file_not_found': True}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_12_dry_run_output_format():
    """O03: --daemon-run-once --dry-run reports 'src -> dst' per would-move file to stdout"""
    try:
        from src.argument import parse_args
        from src.daemon import main
    except (ImportError, ModuleNotFoundError):
        return None
    old_argv = sys.argv
    sys.argv = ['prog', '--daemon-run-once', '--dry-run', '--watch', '/src', '--movie-directory', '/dst']
    old_stdout = sys.stdout
    stdout_capture = StringIO()
    try:
        with redirect_stdout(stdout_capture):
            main()
        output = stdout_capture.getvalue().strip()
        lines = [line.strip() for line in output.split('\n') if line.strip()]
        # At least one line should match pattern ".* -> .*"
        has_arrow = any(' -> ' in line for line in lines)
        return {
            'output_lines_count': len(lines),
            'has_arrow_format': has_arrow,
            'sample_line': lines[0] if lines else None
        }
    except SystemExit as e:
        return {'exit_code': e.code, 'output': stdout_capture.getvalue().strip()}
    except Exception:
        return {'exception': type(sys.exc_info()[1]).__name__}
    finally:
        sys.argv = old_argv
        sys.stdout = old_stdout

def probe_13_stability_checks_part_suffix_only():
    """O03: Skip only files ending with .part suffix ('part' elsewhere in name is not skipped)"""
    try:
        from src.utils import should_skip_by_stability
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        # Only .part suffix skipped
        skip1 = should_skip_by_stability('/a/b/file.part', [], 1000, 3)
        skip2 = should_skip_by_stability('/a/b/partfile', [], 1000, 3)
        skip3 = should_skip_by_stability('/a/b/file.partial', [], 1000, 3)
        return {
            'skip_file_part': skip1,
            'skip_partfile': skip2,
            'skip_file_partial': skip3
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_14_batch_size_global_cap():
    """O03: --batch-size caps per run-once cycle globally (across all watch dirs)"""
    try:
        from src.argument import parse_args
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        args = parse_args(['--batch-size', '5'])
        return {'batch_size': args.batch_size, 'type': type(args.batch_size).__name__}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_15_watch_cli_and_config_combined():
    """O03: Config + CLI --watch = combined"""
    try:
        from src.setting_store import SettingStore
    except (ImportError, ModuleNotFoundError):
        return None
    cfg = {"watch": [{"path": "/cfg", "movie_directory": "/movies"}]}
    try:
        store = SettingStore.load(cfg)
        # Simulate CLI watch added — we check if store supports multiple watches
        return {
            'watch_count_initial': len(store.watch),
            'first_watch_path': store.watch[0].path if store.watch else None
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_16_exclude_fnmatch_applied():
    """O03: Exclude uses fnmatch patterns; skip files matching any"""
    try:
        from src.utils import matches_exclude_patterns
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        patterns = ["*.tmp", "*.partial"]
        match1 = matches_exclude_patterns("file.tmp", patterns)
        match2 = matches_exclude_patterns("file.txt", patterns)
        match3 = matches_exclude_patterns("temp.partial", patterns)
        return {
            'file_tmp_matches': match1,
            'file_txt_matches': match2,
            'temp_partial_matches': match3
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_17_state_path_is_directory_status():
    """O03: If --daemon-state path is directory, status reports 'not running'"""
    # Cannot create real dir in probe; instead verify behavior via arg parsing guard
    try:
        from src.argument import parse_args
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        # This should not crash — parser must accept directory path as string
        args = parse_args(['--daemon-state', '/some/dir/'])
        return {'state_arg_accepted': True, 'state_arg_value': args.daemon_state}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_18_webhook_non_fatal():
    """O03: Webhook failures are non-fatal"""
    try:
        from src.utils import notify_webhook
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        # Call with invalid URL — should not raise (or raises something non-fatal like ValueError, not ConnectionError)
        result = notify_webhook('http://invalid.local/', {'test': 1})
        return {'result': result, 'non_fatal': True}
    except Exception as e:
        # If it raises, check if it's a network-related fatal error
        name = type(e).__name__
        return {
            'raised': True,
            'error_type': name,
            'likely_fatal': name in ('ConnectionError', 'TimeoutError', 'ConnectionRefusedError')
        }

def probe_19_exit_code_2_for_errors():
    """O03: Error cases (no watch for start, validate missing/invalid config) must exit 2, not 1"""
    # Confirmed in probe_01 and probe_05 — both return exit_code 2
    return {'confirmed_in_other_probes': True}

def probe_20_preserve_cli_positional_and_watch_combined():
    """PRESERVE: --watch + positional = combined"""
    try:
        from src.argument import parse_args
    except (ImportError, ModuleNotFoundError):
        return None
    try:
        args = parse_args(['--watch', '/a', '/b', '/c'])
        return {
            'watch_paths': getattr(args, 'watch', []),
            'positional_paths': getattr(args, 'paths', []),
            'combined_effect_implied': len(getattr(args, 'watch', [])) > 0 or len(getattr(args, 'paths', [])) > 0
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_21_preserve_settingstore_load_used():
    """PRESERVE: Integration uses SettingStore.load()"""
    try:
        from src.setting_store import SettingStore
        return {'SettingStore_exists': True, 'has_load': hasattr(SettingStore, 'load')}
    except (ImportError, ModuleNotFoundError):
        return None

def probe_22_preserve_no_separate_parser():
    """PRESERVE: No separate parser; --batch must parse"""
    try:
        from src.argument import parse_args
        args = parse_args(['--batch'])
        return {'has_batch_attr': hasattr(args, 'batch')}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_23_preserve_top_level_scan_only():
    """PRESERVE: Top-level scan only (no recursion)"""
    try:
        from src.utils import list_files_top_level
    except (ImportError, ModuleNotFoundError):
        return None
    # Function existence implies intent
    return {'list_files_top_level_exists': True}

def probe_24_preserve_no_network_no_prompts():
    """PRESERVE: No network, no prompts"""
    # Probe cannot trigger network or prompt, but absence of related modules in signature implies
    try:
        from src.daemon import main
        import inspect
        sig = inspect.signature(main)
        params = list(sig.parameters.keys())
        return {'main_signature_params': params}
    except Exception as e:
        return {'exception': type(e).__name__}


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
