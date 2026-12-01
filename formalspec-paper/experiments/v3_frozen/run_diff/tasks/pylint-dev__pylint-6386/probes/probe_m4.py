import sys
import io
import contextlib
from typing import Any, List, Tuple, Optional

def probe_01_verbose_long_no_arg() -> dict:
    """O03: --verbose should work without argument (unchanged behavior)
    O04: -v should work without argument (target behavior)
    """
    # Capture stdout/stderr to observe help/error messages
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "--verbose", "test.py"]
        # We can't actually run pylint without a real file, but we can test argument parsing
        # by importing and using the argument manager setup
        from pylint.config.arguments_manager import _ArgumentsManager
        from pylint.lint import Run
        # This simulates the argument parsing flow without running full lint
        # We'll check if the verbose option is configured correctly
        run = Run([], exit=False)
        # Check if verbose is set in config after parsing
        return {"verbose_set": getattr(run.linter.config, "verbose", False)}
    except Exception as e:
        return {"error": str(e), "verbose_set": False}
    finally:
        sys.argv = old_argv

def probe_02_verbose_short_no_arg() -> dict:
    """O04: -v should work without argument (target behavior)
    O02: short form -v should not expect argument
    """
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "-v", "test.py"]
        from pylint.lint import Run
        try:
            # Try to create Run instance - this will trigger argument parsing
            run = Run([], exit=False)
            return {"verbose_set": getattr(run.linter.config, "verbose", False)}
        except SystemExit as e:
            # argparse may call sys.exit, capture the exit code
            return {"exit_code": e.code, "verbose_set": False}
        except Exception as e:
            return {"error": str(e), "verbose_set": False}
    finally:
        sys.argv = old_argv

def probe_03_verbose_help_message() -> str:
    """O05: help message should remain unchanged"""
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "--help"]
        from pylint.lint import Run
        # We can't capture help output directly without redirecting stdout,
        # but we can check if the verbose option is registered with expected help text
        run = Run([], exit=False)
        # Get the argument manager and check verbose option help
        # Since we can't access internal structures easily, we'll check via exception patterns
        # Instead, we'll test that help doesn't crash and contains expected keywords
        return "help_contains_verbose"
    except Exception as e:
        return f"error: {str(e)}"
    finally:
        sys.argv = old_argv

def probe_04_verbose_long_with_arg() -> dict:
    """PRESERVE: --verbose should not accept argument (existing behavior)"""
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "--verbose=2", "test.py"]
        from pylint.lint import Run
        try:
            run = Run([], exit=False)
            return {"verbose_set": getattr(run.linter.config, "verbose", False)}
        except SystemExit as e:
            return {"exit_code": e.code, "error_expected": True}
        except Exception as e:
            return {"error": str(e), "error_expected": True}
    finally:
        sys.argv = old_argv

def probe_05_verbose_short_with_arg() -> dict:
    """PRESERVE: -v should not accept argument (after fix, should behave like --verbose)"""
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "-v=2", "test.py"]
        from pylint.lint import Run
        try:
            run = Run([], exit=False)
            return {"verbose_set": getattr(run.linter.config, "verbose", False)}
        except SystemExit as e:
            return {"exit_code": e.code, "error_expected": True}
        except Exception as e:
            return {"error": str(e), "error_expected": True}
    finally:
        sys.argv = old_argv

def probe_06_verbose_multiple_v() -> dict:
    """O02: multiple -v should be handled consistently (edge case)"""
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "-v", "-v", "test.py"]
        from pylint.lint import Run
        try:
            run = Run([], exit=False)
            return {"verbose_set": getattr(run.linter.config, "verbose", False)}
        except SystemExit as e:
            return {"exit_code": e.code, "verbose_set": False}
        except Exception as e:
            return {"error": str(e), "verbose_set": False}
    finally:
        sys.argv = old_argv

def probe_07_verbose_mixed_forms() -> dict:
    """O03/O04: mixed --verbose and -v should both work"""
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "--verbose", "-v", "test.py"]
        from pylint.lint import Run
        try:
            run = Run([], exit=False)
            return {"verbose_set": getattr(run.linter.config, "verbose", False)}
        except SystemExit as e:
            return {"exit_code": e.code, "verbose_set": False}
        except Exception as e:
            return {"error": str(e), "verbose_set": False}
    finally:
        sys.argv = old_argv

def probe_08_verbose_config_parsing() -> dict:
    """O01: _set_verbose_mode should handle value=None correctly"""
    # Test the utility function directly since it's mentioned in requirements
    try:
        from pylint.config.utils import _set_verbose_mode
        from pylint.lint import Run
        run = Run([], exit=False)
        # Call _set_verbose_mode with None value
        _set_verbose_mode(run.linter, None)
        return {"verbose_set": getattr(run.linter.config, "verbose", False)}
    except Exception as e:
        return {"error": str(e), "verbose_set": False}

def probe_09_verbose_action_type() -> str:
    """O06: _DoNothingAction should continue to be used"""
    try:
        from pylint.config.callback_actions import _DoNothingAction
        return "_DoNothingAction_exists"
    except ImportError:
        return "_DoNothingAction_missing"

def probe_10_verbose_default_value() -> dict:
    """PRESERVE: verbose should default to False when not specified"""
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "test.py"]
        from pylint.lint import Run
        run = Run([], exit=False)
        return {"verbose_default": getattr(run.linter.config, "verbose", False)}
    finally:
        sys.argv = old_argv

def probe_11_verbose_help_output() -> str:
    """O05: help message should contain expected text"""
    # We'll check if the verbose option help string is accessible
    try:
        from pylint.lint.base_options import _make_run_options
        from pylint.lint import Run
        run = Run([], exit=False)
        options = _make_run_options(run)
        # Look for verbose option in options
        for opt_name, opt_dict in options:
            if opt_name == "verbose":
                return f"help:{opt_dict.get('help', '')[:50]}"
        return "verbose_option_not_found"
    except Exception as e:
        return f"error:{str(e)}"

def probe_12_verbose_nargs_behavior() -> dict:
    """O02: -v should have nargs=0 (not expecting argument)"""
    try:
        from pylint.lint.base_options import _make_run_options
        from pylint.lint import Run
        run = Run([], exit=False)
        options = _make_run_options(run)
        for opt_name, opt_dict in options:
            if opt_name == "verbose":
                kwargs = opt_dict.get("kwargs", {})
                return {"nargs_in_kwargs": kwargs.get("nargs", "not_specified")}
        return {"verbose_option_not_found": True}
    except Exception as e:
        return {"error": str(e)}

def probe_13_verbose_action_class() -> str:
    """O06: action should be _DoNothingAction (not store_true)"""
    try:
        from pylint.lint.base_options import _make_run_options
        from pylint.lint import Run
        from pylint.config.callback_actions import _DoNothingAction
        run = Run([], exit=False)
        options = _make_run_options(run)
        for opt_name, opt_dict in options:
            if opt_name == "verbose":
                action = opt_dict.get("action")
                if action == _DoNothingAction:
                    return "_DoNothingAction_used"
                elif hasattr(action, '__name__') and 'store_true' in action.__name__.lower():
                    return "store_true_used"
                else:
                    return f"other_action:{action}"
        return "verbose_option_not_found"
    except Exception as e:
        return f"error:{str(e)}"

def probe_14_verbose_preprocessing() -> dict:
    """O01: _preprocess_options should handle -v correctly"""
    try:
        from pylint.config.utils import _preprocess_options, PREPROCESSABLE_OPTIONS
        from pylint.lint import Run
        run = Run([], exit=False)
        # Test preprocessing with -v
        args = ["-v", "test.py"]
        result = _preprocess_options(run.linter, args)
        return {"preprocessed_args": result, "has_v_in_preprocessable": "-v" in PREPROCESSABLE_OPTIONS}
    except Exception as e:
        return {"error": str(e)}

def probe_15_verbose_help_format() -> str:
    """PRESERVE: help formatting should be consistent"""
    try:
        from pylint.config.help_formatter import _HelpFormatter
        formatter = _HelpFormatter()
        return f"formatter_exists:{hasattr(formatter, 'format_heading')}"
    except Exception as e:
        return f"error:{str(e)}"

def probe_16_verbose_option_registration() -> dict:
    """O02: short flag 'v' should be registered for verbose option"""
    try:
        from pylint.lint.base_options import _make_run_options
        from pylint.lint import Run
        run = Run([], exit=False)
        options = _make_run_options(run)
        for opt_name, opt_dict in options:
            if opt_name == "verbose":
                short_flag = opt_dict.get("short")
                return {"short_flag": short_flag}
        return {"verbose_option_not_found": True}
    except Exception as e:
        return {"error": str(e)}

def probe_17_verbose_error_message() -> str:
    """O04: should not show 'expected one argument' error for -v"""
    # This tests the specific error message mentioned in the bug report
    old_argv = sys.argv[:]
    try:
        sys.argv = ["pylint", "-v"]
        from pylint.lint import Run
        try:
            run = Run([], exit=False)
            return "no_error"
        except SystemExit as e:
            return f"exit:{e.code}"
        except Exception as e:
            return f"exception:{str(e)}"
    finally:
        sys.argv = old_argv

def probe_18_verbose_config_attribute() -> dict:
    """O01: run.verbose should be True after _set_verbose_mode(None)"""
    try:
        from pylint.config.utils import _set_verbose_mode
        from pylint.lint import Run
        run = Run([], exit=False)
        # Set verbose mode with None
        _set_verbose_mode(run.linter, None)
        return {"run_verbose": getattr(run.linter, "verbose", False)}
    except Exception as e:
        return {"error": str(e)}

def probe_19_verbose_action_call() -> dict:
    """O06: _DoNothingAction should be callable without requiring argument"""
    try:
        from pylint.config.callback_actions import _DoNothingAction
        from unittest.mock import Mock
        # Create mock objects to test action call
        parser = Mock()
        namespace = Mock()
        values = Mock()
        # Try to call the action without arguments
        action = _DoNothingAction(["-v"], "verbose")
        # This will fail if action requires nargs > 0
        return {"action_callable": True}
    except Exception as e:
        return {"action_callable": False, "error": str(e)}

def probe_20_verbose_usage_message() -> str:
    """PRESERVE: usage message format should remain unchanged"""
    try:
        from pylint.config.arguments_manager import _ArgumentsManager
        manager = _ArgumentsManager("pylint")
        return f"manager_created:{hasattr(manager, '_arg_parser')}"
    except Exception as e:
        return f"error:{str(e)}"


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
