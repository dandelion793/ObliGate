import argparse
import io
import sys
from unittest.mock import patch

def probe_01_subparser_inherits_missing_args_message():
    """PRESERVE: CommandParser created with missing_args_message retains it"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message="test message")
    return parser.missing_args_message

def probe_02_subparser_inherits_called_from_command_line():
    """PRESERVE: CommandParser created with called_from_command_line retains it"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True)
    return parser.called_from_command_line

def probe_03_subparser_error_method_calls_super_when_called_from_cli():
    """O03: Subparser error() method should call super().error() when called_from_command_line is True"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True)
    # We'll capture the error behavior by checking if it raises SystemExit (argparse default) vs CommandError
    try:
        parser.error("test error")
        return "systemexit_not_raised"
    except SystemExit:
        return "systemexit_raised"
    except Exception as e:
        return type(e).__name__

def probe_04_subparser_error_method_raises_commanderror_when_not_called_from_cli():
    """O04: Subparser error() method should raise CommandError when called_from_command_line is False"""
    from django.core.management.base import CommandParser, CommandError
    parser = CommandParser(called_from_command_line=False)
    try:
        parser.error("test error")
        return "commanderror_not_raised"
    except CommandError:
        return "commanderror_raised"
    except SystemExit:
        return "systemexit_raised"
    except Exception as e:
        return type(e).__name__

def probe_05_add_subparsers_returns_subparsers_action():
    """PRESERVE: add_subparsers returns an _SubParsersAction instance"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    subparsers = parser.add_subparsers()
    return type(subparsers).__name__

def probe_06_subparsers_action_has_add_parser_method():
    """PRESERVE: _SubParsersAction has add_parser method"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    subparsers = parser.add_subparsers()
    return hasattr(subparsers, 'add_parser')

def probe_07_subparser_created_via_add_parser_is_commandparser():
    """O07: Subparser created via add_parser() should be a CommandParser instance (not plain ArgumentParser)"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message="test", called_from_command_line=True)
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    return type(subparser).__name__

def probe_08_subparser_inherits_missing_args_message_from_parent():
    """O08: Subparser should inherit missing_args_message from parent CommandParser"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message="parent message", called_from_command_line=True)
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    return getattr(subparser, 'missing_args_message', None)

def probe_09_subparser_inherits_called_from_command_line_from_parent():
    """O09: Subparser should inherit called_from_command_line from parent CommandParser"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message="test", called_from_command_line=False)
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    return getattr(subparser, 'called_from_command_line', None)

def probe_10_subparser_error_method_behavior_matches_parent():
    """O10: Subparser error() method should have same behavior as parent (call super or raise CommandError)"""
    from django.core.management.base import CommandParser, CommandError
    # Test with called_from_command_line=True
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    
    # Capture what happens when we call error on subparser
    try:
        subparser.error("test error")
        return "subparser_systemexit_not_raised"
    except SystemExit:
        return "subparser_systemexit_raised"
    except CommandError:
        return "subparser_commanderror_raised"
    except Exception as e:
        return f"subparser_other_{type(e).__name__}"

def probe_11_subparser_parse_args_calls_parent_parse_args_logic():
    """O11: Subparser parse_args should use CommandParser's parse_args logic (including missing_args_message check)"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message="no args", called_from_command_line=True)
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    # Add an argument to make missing args detectable
    subparser.add_argument("required_arg")
    
    # Try parsing with no args - should trigger missing_args_message handling
    try:
        subparser.parse_args([])
        return "no_error_on_empty_args"
    except SystemExit:
        return "systemexit_on_empty_args"
    except Exception as e:
        return f"other_error_on_empty_args_{type(e).__name__}"

def probe_12_subparser_error_message_formatting():
    """O12: Subparser error messages should be formatted consistently with parent (human-facing, not stack traces)"""
    from django.core.management.base import CommandParser
    import sys
    from io import StringIO
    
    # Capture stderr output
    old_stderr = sys.stderr
    captured_stderr = StringIO()
    sys.stderr = captured_stderr
    
    try:
        parser = CommandParser(called_from_command_line=True)
        subparsers = parser.add_subparsers()
        subparser = subparsers.add_parser("test")
        subparser.add_argument("required_arg")
        
        # This should produce a clean usage message, not a stack trace
        try:
            subparser.parse_args([])
            return "no_error_raised"
        except SystemExit as e:
            # Check if stderr contains usage info rather than traceback
            stderr_content = captured_stderr.getvalue()
            has_usage = "usage:" in stderr_content.lower() or "error:" in stderr_content
            has_traceback = "traceback" in stderr_content.lower()
            return {"has_usage": has_usage, "has_traceback": has_traceback, "stderr_len": len(stderr_content)}
        except Exception as e:
            return f"other_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_13_subparser_add_parser_accepts_kwargs():
    """PRESERVE: add_parser accepts kwargs and passes them to parser constructor"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    subparsers = parser.add_subparsers()
    # Try adding a subparser with custom kwargs
    subparser = subparsers.add_parser("test", description="test desc")
    return subparser.description

def probe_14_subparser_inherits_formatter_class():
    """O14: Subparser should inherit formatter_class from parent CommandParser"""
    from django.core.management.base import CommandParser, DjangoHelpFormatter
    parser = CommandParser(formatter_class=DjangoHelpFormatter)
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    return type(subparser.formatter_class).__name__ if hasattr(subparser, 'formatter_class') else None

def probe_15_subparser_error_method_preserves_message_formatting():
    """O15: Subparser error() method should preserve the same message formatting logic as parent"""
    from django.core.management.base import CommandParser
    import sys
    from io import StringIO
    
    old_stderr = sys.stderr
    captured_stderr = StringIO()
    sys.stderr = captured_stderr
    
    try:
        parser = CommandParser(called_from_command_line=True)
        subparsers = parser.add_subparsers()
        subparser = subparsers.add_parser("test")
        
        try:
            subparser.error("custom error")
            return "no_error_raised"
        except SystemExit:
            stderr_content = captured_stderr.getvalue()
            # Check if the error message appears in stderr
            return "error_message_in_stderr" if "custom error" in stderr_content else "error_message_not_found"
        except Exception as e:
            return f"other_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_16_subparser_created_with_required_subparser():
    """O16: When parent has required=True for subparsers, subparser creation should respect CommandParser inheritance"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True, missing_args_message="parent missing")
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    # Check if subparser has the required attributes
    return {
        'subparser_type': type(subparser).__name__,
        'has_missing_args_message': hasattr(subparser, 'missing_args_message'),
        'has_called_from_command_line': hasattr(subparser, 'called_from_command_line')
    }

def probe_17_subparser_add_argument_works_after_creation():
    """PRESERVE: Subparser can have arguments added after creation"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    subparser.add_argument("--test-option")
    return len(subparser._actions)

def probe_18_subparser_parse_args_handles_required_positional():
    """O18: Subparser parse_args should handle required positional arguments with proper error formatting"""
    from django.core.management.base import CommandParser
    import sys
    from io import StringIO
    
    old_stderr = sys.stderr
    captured_stderr = StringIO()
    sys.stderr = captured_stderr
    
    try:
        parser = CommandParser(called_from_command_line=True)
        subparsers = parser.add_subparsers()
        subparser = subparsers.add_parser("test")
        subparser.add_argument("required_pos")
        
        try:
            subparser.parse_args([])
            return "no_error_on_missing_required"
        except SystemExit:
            stderr_content = captured_stderr.getvalue()
            # Should contain human-readable error, not traceback
            return "systemexit_with_stderr" if stderr_content.strip() else "systemexit_no_stderr"
        except Exception as e:
            return f"other_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_19_subparser_inherits_all_commandparser_attributes():
    """O19: Subparser should inherit all relevant CommandParser attributes, not just missing_args_message and called_from_command_line"""
    from django.core.management.base import CommandParser
    parser = CommandParser(
        missing_args_message="test",
        called_from_command_line=True,
        prog="test_prog"
    )
    subparsers = parser.add_subparsers()
    subparser = subparsers.add_parser("test")
    
    # Check inheritance of key attributes
    return {
        'missing_args_message': getattr(subparser, 'missing_args_message', None),
        'called_from_command_line': getattr(subparser, 'called_from_command_line', None),
        'prog': getattr(subparser, 'prog', None),
        'is_commandparser': isinstance(subparser, CommandParser)
    }

def probe_20_subparser_error_method_consistency_across_instances():
    """O20: All subparsers created from the same parent should have consistent error behavior"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers()
    
    # Create two subparsers
    subparser1 = subparsers.add_parser("one")
    subparser2 = subparsers.add_parser("two")
    
    # Check both have same type and attributes
    return {
        'subparser1_type': type(subparser1).__name__,
        'subparser2_type': type(subparser2).__name__,
        'subparser1_is_cmdparser': isinstance(subparser1, CommandParser),
        'subparser2_is_cmdparser': isinstance(subparser2, CommandParser),
        'both_have_missing_args': (
            hasattr(subparser1, 'missing_args_message') and 
            hasattr(subparser2, 'missing_args_message')
        )
    }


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
