import argparse
import io
import sys
from unittest.mock import patch

def probe_01_subparser_error_formatting():
    """O01: When a subparser is missing a required argument, observe whether the error is a CommandError with 'Error: ' prefix or a standard argparse usage message.
    This tests the core behavior change: subparsers should inherit called_from_command_line to control error formatting.
    """
    # Create a CommandParser that would be used in a management command
    from django.core.management.base import CommandParser
    
    # Simulate called_from_command_line=True (CLI context)
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("required_arg", type=str)
    
    # Capture stderr to observe the output
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stderr = captured
    
    try:
        # This should trigger the missing required argument error
        parser.parse_args(["test"])
        return "no_error"
    except SystemExit as e:
        # argparse calls sys.exit() on error, so we need to catch it
        # The exit code and stderr content tell us what happened
        stderr_content = captured.getvalue()
        sys.stderr = old_stderr
        if "usage:" in stderr_content and "required_arg" in stderr_content:
            return "argparse_usage"
        elif "Error:" in stderr_content:
            return "command_error_prefix"
        else:
            return f"other_systemexit_{e.code}"
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_02_no_subparsers_behavior():
    """PRESERVE: CommandParser without subparsers should behave identically to unchanged code.
    O02: Verify existing commands without subparsers continue to work.
    """
    from django.core.management.base import CommandParser
    
    # Create parser without subparsers
    parser = CommandParser(called_from_command_line=True)
    parser.add_argument("positional", type=str)
    
    # Test normal parsing works
    try:
        args = parser.parse_args(["value"])
        return {"positional": args.positional}
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_03_programmatic_call_error():
    """O03: When called programmatically (called_from_command_line=False), missing subparser args should raise CommandError with 'Error: ' prefix.
    O03 [A vs C vs D]: Different patches may handle the programmatic case differently.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=False)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("required_arg", type=str)
    
    try:
        parser.parse_args(["test"])
        return "no_error"
    except Exception as e:
        if hasattr(e, 'args') and len(e.args) > 0 and isinstance(e.args[0], str):
            if e.args[0].startswith("Error: "):
                return "command_error_with_prefix"
            elif "usage:" in e.args[0]:
                return "argparse_usage_in_programmatic"
        return f"other_exception_{type(e).__name__}"

def probe_04_cli_call_error():
    """O04: When called from CLI (called_from_command_line=True), missing subparser args should show argparse usage message, not CommandError.
    O04 [A vs C vs D]: Different patches may handle CLI vs programmatic differently.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("required_arg", type=str)
    
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stderr = captured
    
    try:
        parser.parse_args(["test"])
        return "no_error"
    except SystemExit as e:
        stderr_content = captured.getvalue()
        sys.stderr = old_stderr
        if "usage:" in stderr_content and "required_arg" in stderr_content:
            return "argparse_usage"
        elif "Error:" in stderr_content:
            return "command_error_prefix_in_cli"
        else:
            return "no_usage_message"
    except Exception as e:
        sys.stderr = old_stderr
        return f"other_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_05_subparser_inheritance():
    """O01: Verify subparsers actually inherit the CommandParser class and its attributes.
    O01 [A vs B vs C vs D]: Different patches use different mechanisms to propagate attributes.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True, missing_args_message="test_msg")
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    
    # Check if subparser is instance of CommandParser
    from django.core.management.base import CommandParser
    is_command_parser = isinstance(subparser, CommandParser)
    
    # Check if attributes are inherited
    has_called_attr = hasattr(subparser, 'called_from_command_line')
    has_missing_attr = hasattr(subparser, 'missing_args_message')
    
    if is_command_parser and has_called_attr and has_missing_attr:
        return {
            "is_command_parser": True,
            "called_from_command_line": getattr(subparser, 'called_from_command_line', None),
            "missing_args_message": getattr(subparser, 'missing_args_message', None)
        }
    else:
        return {
            "is_command_parser": is_command_parser,
            "has_called_attr": has_called_attr,
            "has_missing_attr": has_missing_attr
        }

def probe_06_subparser_add_parser_kwargs():
    """O01: Test that add_parser() accepts and uses the inherited attributes correctly.
    O01 [C]: Patch C wraps add_parser differently than A/B/D.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=False, missing_args_message="custom_msg")
    subparsers = parser.add_subparsers(required=True)
    
    # Try to create subparser with explicit kwargs - should not override parent values
    subparser = subparsers.add_parser("test", called_from_command_line=True)
    
    # Check what value was actually set
    return {
        "subparser_called_from_command_line": getattr(subparser, 'called_from_command_line', None),
        "subparser_missing_args_message": getattr(subparser, 'missing_args_message', None)
    }

def probe_07_nested_subparsers():
    """O05: Test backward compatibility with nested subparsers (subparsers of subparsers).
    O05 [A vs B vs C vs D]: Different patches may handle deep nesting differently.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    top_subparsers = parser.add_subparsers(required=True)
    level1 = top_subparsers.add_parser("level1")
    level1_subparsers = level1.add_subparsers(required=True)
    level2 = level1_subparsers.add_parser("level2")
    level2.add_argument("arg")
    
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stderr = captured
    
    try:
        parser.parse_args(["level1", "level2"])
        return "no_error"
    except SystemExit as e:
        stderr_content = captured.getvalue()
        sys.stderr = old_stderr
        if "usage:" in stderr_content and "arg" in stderr_content:
            return "nested_usage_works"
        else:
            return "nested_usage_fails"
    except Exception as e:
        sys.stderr = old_stderr
        return f"nested_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_08_subparser_with_custom_parser_class():
    """O01: Test behavior when custom parser_class is specified to add_subparsers.
    O01 [A vs B vs D]: Patches A/B/D handle parser_class parameter, while C does not.
    """
    from django.core.management.base import CommandParser
    import argparse
    
    # Create a custom parser class that's not CommandParser
    class CustomParser(argparse.ArgumentParser):
        pass
    
    parser = CommandParser(called_from_command_line=True)
    # Try to use custom parser class - should not break
    try:
        subparsers = parser.add_subparsers(parser_class=CustomParser, required=True)
        subparser = subparsers.add_parser("test")
        # Check if subparser is our custom class
        is_custom = isinstance(subparser, CustomParser)
        return {"is_custom_parser": is_custom, "type": type(subparser).__name__}
    except Exception as e:
        return f"custom_parser_exception_{type(e).__name__}"

def probe_09_subparser_missing_args_message():
    """O01: Test that missing_args_message is properly inherited by subparsers.
    O01 [C]: Patch C explicitly handles missing_args_message, others focus on called_from_command_line.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(
        called_from_command_line=True, 
        missing_args_message="CUSTOM MISSING ARGS MESSAGE"
    )
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("required_arg", nargs="?")  # Make it optional for testing
    
    # Check if the subparser has the right missing_args_message
    return {
        "parent_missing_msg": parser.missing_args_message,
        "subparser_missing_msg": getattr(subparser, 'missing_args_message', None),
        "subparser_has_attr": hasattr(subparser, 'missing_args_message')
    }

def probe_10_subparser_error_method():
    """O01: Verify subparsers use the correct error() method implementation.
    O01 [A vs B vs C vs D]: Different inheritance mechanisms affect method resolution.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    
    # Check if subparser's error method is the CommandParser version
    error_method = getattr(subparser, 'error', None)
    if error_method is None:
        return "no_error_method"
    
    # Check if it's bound to CommandParser instance
    if hasattr(error_method, '__func__'):
        func_name = error_method.__func__.__name__ if hasattr(error_method.__func__, '__name__') else str(error_method.__func__)
        return {"error_method_name": func_name, "is_bound": True}
    else:
        return {"error_method_name": str(error_method), "is_bound": False}

def probe_11_subparser_add_subparsers_return():
    """PRESERVE: add_subparsers() should return an _SubParsersAction instance as expected.
    O05: Backward compatibility requires the return type to be unchanged.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser()
    subparsers = parser.add_subparsers()
    
    # Check return type
    from argparse import _SubParsersAction
    is_subparsers_action = isinstance(subparsers, _SubParsersAction)
    
    return {
        "is_subparsers_action": is_subparsers_action,
        "type_name": type(subparsers).__name__
    }

def probe_12_subparser_required_flag():
    """O01: Test that required=True flag on add_subparsers works correctly with inheritance.
    O01 [A vs B vs C vs D]: Different patches may interfere with required flag handling.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    # Add subparsers with required=True
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stderr = captured
    
    try:
        # This should fail because no subcommand is provided
        parser.parse_args([])
        return "no_error_on_missing_subcommand"
    except SystemExit as e:
        stderr_content = captured.getvalue()
        sys.stderr = old_stderr
        if "usage:" in stderr_content and "{test}" in stderr_content:
            return "required_subparsers_works"
        else:
            return "required_subparsers_fails"
    except Exception as e:
        sys.stderr = old_stderr
        return f"required_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_13_subparser_with_no_called_from_command_line():
    """PRESERVE: CommandParser should work when called_from_command_line is not provided.
    O02: Verify existing behavior is preserved when attribute is None.
    """
    from django.core.management.base import CommandParser
    
    # Create parser without called_from_command_line (should default to None)
    parser = CommandParser()
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("arg")
    
    # Check if subparser inherits None correctly
    return {
        "parent_called_from_cli": getattr(parser, 'called_from_command_line', 'MISSING'),
        "subparser_called_from_cli": getattr(subparser, 'called_from_command_line', 'MISSING')
    }

def probe_14_subparser_error_handling_during_parse():
    """O04: Test that super().error() is called in CLI context, not CommandError.
    O04 [A vs C vs D]: Different patches may affect the error handling flow.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("arg")
    
    # Monkey patch error method to observe what gets called
    original_error = parser.error
    error_calls = []
    
    def tracking_error(self, message):
        error_calls.append(("parser", message))
        return original_error(message)
    
    # We can't easily patch the subparser's error method directly since it's created dynamically,
    # so we test the overall behavior instead
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stderr = captured
    
    try:
        parser.parse_args(["test"])
        return "no_error"
    except SystemExit as e:
        stderr_content = captured.getvalue()
        sys.stderr = old_stderr
        # Look for evidence of argparse's standard error format
        if "usage:" in stderr_content and "error:" in stderr_content.lower():
            return "argparse_standard_error"
        else:
            return "non_standard_error_format"
    except Exception as e:
        sys.stderr = old_stderr
        return f"unexpected_exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_15_subparser_inheritance_chain():
    """O01: Verify the inheritance chain is preserved correctly.
    O01 [A vs B vs D]: Patches A/B/D create subclasses, C uses wrapping.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    
    # Check MRO (Method Resolution Order)
    mro_names = [cls.__name__ for cls in type(subparser).__mro__]
    
    return {
        "mro": mro_names,
        "is_command_parser_subclass": issubclass(type(subparser), CommandParser),
        "direct_type": type(subparser).__name__
    }

def probe_16_subparser_add_parser_with_kwargs():
    """O01: Test that add_parser() with explicit kwargs doesn't break inheritance.
    O01 [C]: Patch C's wrapping approach may handle kwargs differently.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=False, missing_args_message="parent_msg")
    subparsers = parser.add_subparsers(required=True)
    
    # Add subparser with some kwargs
    subparser = subparsers.add_parser("test", help="test help", add_help=True)
    
    return {
        "subparser_called_from_cli": getattr(subparser, 'called_from_command_line', None),
        "subparser_missing_msg": getattr(subparser, 'missing_args_message', None),
        "subparser_help": getattr(subparser, 'help', None)
    }

def probe_17_subparser_error_message_content():
    """O01: Examine the exact error message content for missing arguments.
    O01 [A vs C vs D]: Different patches may produce different error messages.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers(required=True)
    subparser = subparsers.add_parser("test")
    subparser.add_argument("required_arg", type=str)
    
    old_stderr = sys.stderr
    captured = io.StringIO()
    sys.stderr = captured
    
    try:
        parser.parse_args(["test"])
        return "no_error"
    except SystemExit as e:
        stderr_content = captured.getvalue()
        sys.stderr = old_stderr
        # Extract the error part (after the last colon or newline)
        lines = stderr_content.strip().split('\n')
        error_line = ""
        for line in reversed(lines):
            if line.strip() and not line.strip().startswith('usage:') and not line.strip().startswith('  '):
                error_line = line.strip()
                break
        
        return {
            "full_stderr": stderr_content.strip(),
            "error_line": error_line,
            "contains_usage": "usage:" in stderr_content,
            "contains_required": "required" in stderr_content.lower()
        }
    except Exception as e:
        sys.stderr = old_stderr
        return f"exception_{type(e).__name__}"
    finally:
        sys.stderr = old_stderr

def probe_18_subparser_without_required_flag():
    """PRESERVE: Test subparsers without required=True flag still work.
    O05: Backward compatibility with optional subparsers.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    subparsers = parser.add_subparsers()  # No required=True
    subparser = subparsers.add_parser("test")
    subparser.add_argument("arg")
    
    # Should parse successfully with no subcommand
    try:
        args = parser.parse_args([])
        return {"parsed_args": str(args)}
    except Exception as e:
        return f"optional_subparsers_exception_{type(e).__name__}"

def probe_19_subparser_add_subparsers_no_kwargs():
    """O01: Test add_subparsers() with no kwargs works correctly.
    O01 [A vs B vs C vs D]: Different patches handle default kwargs differently.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    # Call add_subparsers with no kwargs
    subparsers = parser.add_subparsers()
    
    # Check if we can still add parsers
    try:
        subparser = subparsers.add_parser("test")
        return {
            "subparser_created": True,
            "subparser_type": type(subparser).__name__,
            "has_called_from_cli": hasattr(subparser, 'called_from_command_line')
        }
    except Exception as e:
        return f"add_subparsers_no_kwargs_exception_{type(e).__name__}"

def probe_20_subparser_error_during_init():
    """O01: Test that subparser creation doesn't raise errors during initialization.
    O01 [A vs B vs D]: Subclass creation approaches may have different failure modes.
    """
    from django.core.management.base import CommandParser
    
    parser = CommandParser(called_from_command_line=True)
    
    try:
        subparsers = parser.add_subparsers()
        # This should not raise an exception
        return "add_subparsers_success"
    except Exception as e:
        return f"add_subparsers_exception_{type(e).__name__}"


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
