"""PROBES for verbose option behavior change request."""

import sys
import argparse
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_verbose_option_definition():
    """O02: Check that verbose option short form '-v' does not expect an argument in argument definition."""
    # Import inside function to avoid early import errors
    from pylint.lint.base_options import _verbose_option
    # Extract the flags and check if '-v' is present and what action it uses
    flags = _verbose_option.flags
    has_short_v = '-v' in flags
    # Check if the action is _DoNothingAction and doesn't require nargs
    action = _verbose_option.action
    # We need to check the actual argument configuration - look for nargs behavior
    # Since we can't easily inspect nargs from _verbose_option directly, we'll check the expected behavior
    # by examining how it would be registered in arguments_manager
    return {
        'has_short_v': has_short_v,
        'action_type': type(action).__name__ if hasattr(action, '__class__') else str(action),
        'flags': flags
    }

def probe_02_verbose_option_long_form():
    """O03: Check that --verbose works without argument (no error)."""
    # Try to parse --verbose with minimal setup
    try:
        from pylint.config.arguments_manager import _ArgumentsManager
        from pylint.lint.base_options import _verbose_option
        
        # Create a minimal arguments manager
        mgr = _ArgumentsManager(prog='pylint')
        
        # Register the verbose option (simplified)
        from pylint.config.argument import _StoreTrueArgument, _CallableArgument
        # We need to simulate how _verbose_option would be converted
        # Since _verbose_option is a _CallableArgument with _DoNothingAction, we check its properties
        return {
            'long_flag_present': '--verbose' in _verbose_option.flags,
            'is_callable': isinstance(_verbose_option, _CallableArgument),
            'action': type(_verbose_option.action).__name__ if hasattr(_verbose_option.action, '__class__') else str(_verbose_option.action)
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_03_set_verbose_mode_none_value():
    """O01: Check _set_verbose_mode behavior when called with value=None."""
    try:
        from pylint.config.utils import _set_verbose_mode
        # Mock a run object
        run_mock = MagicMock()
        run_mock.verbose = False
        
        # Call with value=None
        _set_verbose_mode(run_mock, None)
        
        return {'verbose_set': run_mock.verbose}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_04_set_verbose_mode_string_value():
    """O01: Check _set_verbose_mode behavior when called with string value (for comparison)."""
    try:
        from pylint.config.utils import _set_verbose_mode
        run_mock = MagicMock()
        run_mock.verbose = False
        
        # Call with string value (should also set to True per requirement)
        _set_verbose_mode(run_mock, "some_value")
        
        return {'verbose_set': run_mock.verbose}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_05_help_message_content():
    """O05: Check that help message for verbose option remains unchanged."""
    try:
        from pylint.lint.base_options import _verbose_option
        help_text = _verbose_option.help
        # Check if it contains expected keywords about verbose mode
        contains_verbose = 'verbose' in help_text.lower()
        contains_description = len(help_text.strip()) > 10  # non-empty descriptive text
        
        return {
            'help_text': help_text,
            'contains_verbose': contains_verbose,
            'non_empty': contains_description
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_06_donothing_action_used():
    """O06: Check that _DoNothingAction is used for verbose option."""
    try:
        from pylint.lint.base_options import _verbose_option
        from pylint.config.argument import _DoNothingAction
        
        action_type = type(_verbose_option.action)
        is_donothing = issubclass(action_type, _DoNothingAction) or action_type == _DoNothingAction
        
        return {
            'action_type': action_type.__name__,
            'is_donothing_action': is_donothing,
            'action_instance': str(_verbose_option.action)
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_07_parse_verbose_long_no_arg():
    """O03: Attempt to parse --verbose without argument and capture result."""
    try:
        from pylint.config.arguments_manager import _ArgumentsManager
        from pylint.lint.base_options import _verbose_option
        
        # Create manager and add verbose option
        mgr = _ArgumentsManager(prog='pylint')
        
        # Simulate adding the verbose option by checking its structure
        # Since we can't easily register it without full setup, check properties
        flags = _verbose_option.flags
        long_flags = [f for f in flags if f.startswith('--')]
        
        return {
            'long_flags': long_flags,
            'has_double_dash_verbose': '--verbose' in flags
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_08_parse_verbose_short_no_arg():
    """O04: Attempt to parse -v without argument and observe behavior."""
    try:
        from pylint.config.arguments_manager import _ArgumentsManager
        from pylint.lint.base_options import _verbose_option
        
        flags = _verbose_option.flags
        short_flags = [f for f in flags if f.startswith('-') and not f.startswith('--')]
        
        return {
            'short_flags': short_flags,
            'has_single_dash_v': '-v' in flags
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_09_argument_parser_nargs_behavior():
    """O02: Check what nargs behavior is expected for -v vs --verbose."""
    try:
        from pylint.lint.base_options import _verbose_option
        # The _verbose_option is a _CallableArgument, so we need to infer nargs behavior
        # In argparse terms, store_true actions have nargs=0, while store actions have nargs=1
        # _DoNothingAction should behave like store_true (nargs=0)
        
        # Check if the option would be registered with nargs=0
        # We can examine the action's behavior
        action = _verbose_option.action
        action_name = type(action).__name__
        
        return {
            'action_name': action_name,
            'likely_nargs_zero': 'DoNothing' in action_name or 'store_true' in action_name.lower()
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_10_verbose_option_metavar():
    """PRESERVE: Check that metavar is not set (should be None for flag options)."""
    try:
        from pylint.lint.base_options import _verbose_option
        metavar = _verbose_option.metavar
        return {
            'metavar': metavar,
            'metavar_is_none': metavar is None
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_11_verbose_option_default():
    """PRESERVE: Check that default value is appropriate for a flag option."""
    try:
        from pylint.lint.base_options import _verbose_option
        default = _verbose_option.default
        return {
            'default': default,
            'default_is_false': default is False
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_12_verbose_option_choices():
    """PRESERVE: Check that choices is not set (not applicable for flag options)."""
    try:
        from pylint.lint.base_options import _verbose_option
        choices = getattr(_verbose_option, 'choices', None)
        return {
            'choices': choices,
            'choices_is_none': choices is None
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_13_verbose_option_type():
    """PRESERVE: Check that type is not set (not applicable for flag options)."""
    try:
        from pylint.lint.base_options import _verbose_option
        type_attr = getattr(_verbose_option, 'type', None)
        return {
            'type': type_attr,
            'type_is_none': type_attr is None
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_14_verbose_option_action_string():
    """PRESERVE: Check that action is not a string but an action class instance."""
    try:
        from pylint.lint.base_options import _verbose_option
        action = _verbose_option.action
        action_type = type(action).__name__
        return {
            'action_type': action_type,
            'action_is_class_instance': not isinstance(action, str)
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_15_verbose_option_help_format():
    """PRESERVE: Check help format contains expected patterns."""
    try:
        from pylint.lint.base_options import _verbose_option
        help_text = _verbose_option.help
        # Should contain words like "verbose", "level", "output"
        words = ['verbose', 'level', 'output', 'information']
        found_words = [word for word in words if word.lower() in help_text.lower()]
        
        return {
            'help_text_length': len(help_text.strip()),
            'found_keywords': found_words,
            'help_contains_verbose': 'verbose' in help_text.lower()
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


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
