import argparse
import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_subparser_inherits_missing_args_message():
    """O01: CommandParser subparsers inherit missing_args_message from parent"""
    from django.core.management.base import CommandParser
    
    # Create parent parser with missing_args_message
    parent = CommandParser(missing_args_message="Parent missing", called_from_command_line=True)
    
    # Get subparsers action and create a subparser
    subparsers = parent.add_subparsers()
    child = subparsers.add_parser("test")
    
    # Check if child has the same missing_args_message
    return getattr(child, 'missing_args_message', None)

def probe_02_subparser_inherits_called_from_command_line():
    """O01: CommandParser subparsers inherit called_from_command_line from parent"""
    from django.core.management.base import CommandParser
    
    # Create parent parser with called_from_command_line=True
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Get subparsers action and create a subparser
    subparsers = parent.add_subparsers()
    child = subparsers.add_parser("test")
    
    # Check if child has the same called_from_command_line
    return getattr(child, 'called_from_command_line', None)

def probe_03_subparser_error_programmatic_mode():
    """O03: CommandParser subparsers raise CommandError with 'Error: ' prefix when called programmatically"""
    from django.core.management.base import CommandParser, CommandError
    
    # Create parent parser for programmatic use (called_from_command_line=False)
    parent = CommandParser(missing_args_message="test", called_from_command_line=False)
    
    # Add subparser with required argument
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test")
    child.add_argument("required_arg", required=True)
    
    # Try to parse without required argument - should raise CommandError
    try:
        child.parse_args([])
        return "no_exception"
    except CommandError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_04_subparser_error_cli_mode():
    """O04: CommandParser subparsers call super().error() when called from command line"""
    from django.core.management.base import CommandParser
    import argparse
    
    # Create parent parser for CLI use (called_from_command_line=True)
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparser with required argument
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test")
    child.add_argument("required_arg", required=True)
    
    # Try to parse without required argument - should call super().error which raises SystemExit
    # We'll capture stderr to see if it contains argparse usage message
    old_stderr = sys.stderr
    captured_stderr = io.StringIO()
    sys.stderr = captured_stderr
    
    try:
        child.parse_args([])
        return "no_exception"
    except SystemExit as e:
        # Check if stderr contains argparse-style error message
        stderr_content = captured_stderr.getvalue()
        sys.stderr = old_stderr
        if "usage:" in stderr_content and "error:" in stderr_content:
            return "argparse_usage_message"
        else:
            return f"systemexit_no_usage:{stderr_content[:100]}"
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception:{type(e).__name__}"

def probe_05_subparser_error_cli_mode_no_stacktrace():
    """O04: CommandParser subparsers show human-readable usage instead of stacktrace in CLI mode"""
    from django.core.management.base import CommandParser
    import argparse
    
    # Create parent parser for CLI use
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparser with required argument
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test")
    child.add_argument("required_arg", required=True)
    
    # Try to parse without required argument and check output format
    old_stderr = sys.stderr
    captured_stderr = io.StringIO()
    sys.stderr = captured_stderr
    
    try:
        child.parse_args([])
        sys.stderr = old_stderr
        return "no_exception"
    except SystemExit:
        stderr_content = captured_stderr.getvalue()
        sys.stderr = old_stderr
        # Look for telltale signs of stacktrace vs clean usage message
        has_traceback = "Traceback" in stderr_content or "File " in stderr_content
        has_usage = "usage:" in stderr_content and "error:" in stderr_content
        return {"has_traceback": has_traceback, "has_usage": has_usage, "content_length": len(stderr_content)}
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception:{type(e).__name__}"

def probe_06_no_subparsers_unchanged():
    """PRESERVE: CommandParser without subparsers works identically before/after change"""
    from django.core.management.base import CommandParser, CommandError
    
    # Create parser without subparsers, with programmatic mode
    parser = CommandParser(missing_args_message="test", called_from_command_line=False)
    parser.add_argument("required", required=True)
    
    # Try parsing without required arg
    try:
        parser.parse_args([])
        return "no_exception"
    except CommandError as e:
        return "command_error_raised"
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_07_no_subparsers_cli_mode():
    """PRESERVE: CommandParser without subparsers shows usage in CLI mode"""
    from django.core.management.base import CommandParser
    
    # Create parser without subparsers, with CLI mode
    parser = CommandParser(missing_args_message="test", called_from_command_line=True)
    parser.add_argument("required", required=True)
    
    old_stderr = sys.stderr
    captured_stderr = io.StringIO()
    sys.stderr = captured_stderr
    
    try:
        parser.parse_args([])
        sys.stderr = old_stderr
        return "no_exception"
    except SystemExit:
        stderr_content = captured_stderr.getvalue()
        sys.stderr = old_stderr
        return {"has_usage": "usage:" in stderr_content and "error:" in stderr_content}
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception:{type(e).__name__}"

def probe_08_subparser_creation_with_none_args():
    """O01: CommandParser subparsers handle None values for inherited args gracefully"""
    from django.core.management.base import CommandParser
    
    # Create parent parser with None values
    parent = CommandParser(missing_args_message=None, called_from_command_line=None)
    
    # Get subparsers action and create a subparser
    subparsers = parent.add_subparsers()
    child = subparsers.add_parser("test")
    
    # Check inheritance of None values
    return {
        "missing_args_message": getattr(child, 'missing_args_message', 'not_found'),
        "called_from_command_line": getattr(child, 'called_from_command_line', 'not_found')
    }

def probe_09_subparser_add_parser_kwargs_passthrough():
    """O05: Subparser creation maintains backward compatibility with existing kwargs"""
    from django.core.management.base import CommandParser
    
    # Create parent parser
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparsers and create subparser with various common kwargs
    subparsers = parent.add_subparsers()
    try:
        child = subparsers.add_parser("test", help="test help", description="test desc")
        # Check if basic attributes are set correctly
        return {
            "help_set": getattr(child, 'help', None) == "test help",
            "description_set": getattr(child, 'description', None) == "test desc"
        }
    except Exception as e:
        return f"exception:{type(e).__name__}"

def probe_10_subparser_error_with_custom_missing_message():
    """O01: CommandParser subparsers use parent's missing_args_message for top-level missing args"""
    from django.core.management.base import CommandParser
    
    # Create parent parser with custom missing_args_message
    parent = CommandParser(missing_args_message="CUSTOM MISSING", called_from_command_line=True)
    
    # Add subparsers (required=True means missing subcommand should trigger missing_args_message)
    subparsers = parent.add_subparsers(required=True)
    
    # Try to parse with no arguments - should use parent's missing_args_message
    old_stderr = sys.stderr
    captured_stderr = io.StringIO()
    sys.stderr = captured_stderr
    
    try:
        parent.parse_args([])
        sys.stderr = old_stderr
        return "no_exception"
    except SystemExit:
        stderr_content = captured_stderr.getvalue()
        sys.stderr = old_stderr
        return {"contains_custom": "CUSTOM MISSING" in stderr_content, "content": stderr_content[:100]}
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception:{type(e).__name__}"

def probe_11_subparser_nested_subparsers():
    """O05: Nested subparsers maintain inheritance chain"""
    from django.core.management.base import CommandParser
    
    # Create parent parser
    parent = CommandParser(missing_args_message="parent", called_from_command_line=False)
    
    # Add first level subparsers
    subparsers1 = parent.add_subparsers()
    child1 = subparsers1.add_parser("level1")
    
    # Add second level subparsers to child1
    subparsers2 = child1.add_subparsers()
    child2 = subparsers2.add_parser("level2")
    
    # Check inheritance at second level
    return {
        "child1_missing": getattr(child1, 'missing_args_message', None),
        "child2_missing": getattr(child2, 'missing_args_message', None),
        "child1_cli": getattr(child1, 'called_from_command_line', None),
        "child2_cli": getattr(child2, 'called_from_command_line', None)
    }

def probe_12_subparser_error_programmatic_mode_no_prefix():
    """O03: CommandParser subparsers raise CommandError without 'Error: ' prefix when called programmatically with custom error handling"""
    from django.core.management.base import CommandParser, CommandError
    
    # Create parent parser for programmatic use
    parent = CommandParser(missing_args_message="test", called_from_command_line=False)
    
    # Add subparser with required argument
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test")
    child.add_argument("required_arg", required=True)
    
    # Try to parse without required argument
    try:
        child.parse_args([])
        return "no_exception"
    except CommandError as e:
        # Check if message starts with 'Error: '
        msg = str(e)
        return {"starts_with_error_prefix": msg.startswith("Error: "), "message": msg}
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_13_subparser_add_subparsers_kwargs():
    """O01: add_subparsers() preserves relevant kwargs for subparser creation"""
    from django.core.management.base import CommandParser
    
    # Create parent parser
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparsers with some kwargs
    subparsers = parent.add_subparsers(title="subcommands", description="available subcommands")
    
    # Check if subparsers action has expected attributes
    return {
        "subparsers_title": getattr(subparsers, 'title', None),
        "subparsers_description": getattr(subparsers, 'description', None)
    }

def probe_14_subparser_error_cli_mode_usage_format():
    """O04: CommandParser subparsers produce standard argparse usage format in CLI mode"""
    from django.core.management.base import CommandParser
    
    # Create parent parser for CLI use
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparser with required argument
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test")
    child.add_argument("required_arg", required=True)
    
    old_stderr = sys.stderr
    captured_stderr = io.StringIO()
    sys.stderr = captured_stderr
    
    try:
        child.parse_args([])
        sys.stderr = old_stderr
        return "no_exception"
    except SystemExit:
        stderr_content = captured_stderr.getvalue()
        sys.stderr = old_stderr
        # Check for standard argparse error format: "usage: ... error: ..."
        lines = stderr_content.strip().split('\n')
        if len(lines) >= 2:
            usage_line = lines[0].strip()
            error_line = lines[1].strip()
            return {
                "first_line_starts_with_usage": usage_line.startswith("usage:"),
                "second_line_starts_with_error": error_line.startswith("manage.py") or error_line.startswith("error:")
            }
        return {"lines_count": len(lines), "content": stderr_content[:100]}
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception:{type(e).__name__}"

def probe_15_subparser_inheritance_override_safety():
    """O05: Subparser inheritance doesn't break when parent attributes are not set"""
    from django.core.management.base import CommandParser
    
    # Create parent parser without setting missing_args_message or called_from_command_line
    parent = CommandParser()
    
    # Add subparsers and create subparser
    subparsers = parent.add_subparsers()
    child = subparsers.add_parser("test")
    
    # Check that child doesn't have unexpected attributes
    return {
        "child_has_missing_args": hasattr(child, 'missing_args_message'),
        "child_has_called_from": hasattr(child, 'called_from_command_line')
    }

def probe_16_subparser_error_programmatic_mode_detailed():
    """O03: CommandParser subparsers raise CommandError with correct returncode in programmatic mode"""
    from django.core.management.base import CommandParser, CommandError
    
    # Create parent parser for programmatic use
    parent = CommandParser(missing_args_message="test", called_from_command_line=False)
    
    # Add subparser with required argument
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test")
    child.add_argument("required_arg", required=True)
    
    # Try to parse without required argument
    try:
        child.parse_args([])
        return "no_exception"
    except CommandError as e:
        return {
            "returncode": getattr(e, 'returncode', None),
            "args": e.args
        }
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_17_subparser_add_parser_positional_args():
    """O05: Subparser creation handles positional arguments correctly"""
    from django.core.management.base import CommandParser
    
    # Create parent parser
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparsers and create subparser with positional name
    subparsers = parent.add_subparsers()
    child = subparsers.add_parser("test_cmd")
    
    # Check basic functionality
    return {
        "child_prog": getattr(child, 'prog', None),
        "child_name": "test_cmd" if hasattr(child, 'prog') and "test_cmd" in child.prog else "not_found"
    }

def probe_18_subparser_error_cli_mode_help_integration():
    """O04: CommandParser subparsers integrate with help system correctly in CLI mode"""
    from django.core.management.base import CommandParser
    
    # Create parent parser for CLI use
    parent = CommandParser(missing_args_message="test", called_from_command_line=True)
    
    # Add subparser with help text
    subparsers = parent.add_subparsers(required=True)
    child = subparsers.add_parser("test", help="test command help")
    child.add_argument("required_arg", help="required argument")
    
    # Check if help is accessible
    old_stdout = sys.stdout
    captured_stdout = io.StringIO()
    sys.stdout = captured_stdout
    
    try:
        child.print_help()
        sys.stdout = old_stdout
        output = captured_stdout.getvalue()
        return {"has_help_output": len(output.strip()) > 0, "output_length": len(output)}
    except Exception as e:
        sys.stdout = old_stdout
        return f"exception:{type(e).__name__}"

def probe_19_subparser_inheritance_consistency():
    """O01: All subparsers created from same parent inherit consistently"""
    from django.core.management.base import CommandParser
    
    # Create parent parser
    parent = CommandParser(missing_args_message="consistent", called_from_command_line=True)
    
    # Create multiple subparsers
    subparsers = parent.add_subparsers()
    child1 = subparsers.add_parser("one")
    child2 = subparsers.add_parser("two")
    
    # Check consistency
    return {
        "child1_missing": getattr(child1, 'missing_args_message', None),
        "child2_missing": getattr(child2, 'missing_args_message', None),
        "child1_cli": getattr(child1, 'called_from_command_line', None),
        "child2_cli": getattr(child2, 'called_from_command_line', None),
        "consistent": (getattr(child1, 'missing_args_message', None) == getattr(child2, 'missing_args_message', None) and
                      getattr(child1, 'called_from_command_line', None) == getattr(child2, 'called_from_command_line', None))
    }

def probe_20_subparser_error_programmatic_mode_nested():
    """O03: CommandParser nested subparsers raise CommandError correctly in programmatic mode"""
    from django.core.management.base import CommandParser, CommandError
    
    # Create parent parser for programmatic use
    parent = CommandParser(missing_args_message="test", called_from_command_line=False)
    
    # Add nested subparsers
    subparsers1 = parent.add_subparsers()
    child1 = subparsers1.add_parser("level1")
    subparsers2 = child1.add_subparsers()
    child2 = subparsers2.add_parser("level2")
    child2.add_argument("required", required=True)
    
    # Try to parse without required argument at deepest level
    try:
        child2.parse_args([])
        return "no_exception"
    except CommandError as e:
        return {"message": str(e), "type": type(e).__name__}
    except Exception as e:
        return f"other_exception:{type(e).__name__}"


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
