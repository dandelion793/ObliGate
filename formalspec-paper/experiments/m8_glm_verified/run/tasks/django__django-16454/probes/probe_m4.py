def probe_01_inherits_called_from_cmd_line_true():
    """O01: CommandParser subparser inherits called_from_command_line=True"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True)
    sub = parser.add_subparsers().add_parser('sub')
    return sub.called_from_command_line

def probe_02_inherits_called_from_cmd_line_false():
    """O01: CommandParser subparser inherits called_from_command_line=False"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=False)
    sub = parser.add_subparsers().add_parser('sub')
    return sub.called_from_command_line

def probe_03_inherits_missing_args_message():
    """O04: CommandParser subparser inherits missing_args_message"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message="Custom missing")
    sub = parser.add_subparsers().add_parser('sub')
    return sub.missing_args_message

def probe_04_inherits_missing_args_message_none():
    """O04: CommandParser subparser inherits missing_args_message=None"""
    from django.core.management.base import CommandParser
    parser = CommandParser(missing_args_message=None)
    sub = parser.add_subparsers().add_parser('sub')
    return sub.missing_args_message

def probe_05_subparser_missing_arg_cmd_line_true():
    """O02: Subparser missing required arg with called_from_command_line=True raises SystemExit"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True)
    sub = parser.add_subparsers().add_parser('sub')
    sub.add_argument('name')
    parser.parse_args(['sub'])

def probe_06_subparser_missing_arg_cmd_line_false():
    """O03: Subparser missing required arg with called_from_command_line=False raises CommandError"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=False)
    sub = parser.add_subparsers().add_parser('sub')
    sub.add_argument('name')
    parser.parse_args(['sub'])

def probe_07_top_level_missing_arg_cmd_line_true():
    """O05: Top-level parser missing required arg with called_from_command_line=True raises SystemExit"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True)
    parser.add_argument('name')
    parser.parse_args([])

def probe_08_top_level_missing_arg_cmd_line_false():
    """O05: Top-level parser missing required arg with called_from_command_line=False raises CommandError"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=False)
    parser.add_argument('name')
    parser.parse_args([])

def probe_09_add_subparsers_kwargs_passthrough():
    """O06: add_subparsers passes through standard parameters like dest and required"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    action = parser.add_subparsers(dest='subcmd', required=True, title='subs', description='desc', help='h', metavar='m')
    return (action.dest, action.required, action.title, action.help, action.metavar)

def probe_10_subparser_valid_args():
    """PRESERVE: Subparser parses valid arguments correctly"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    sub = parser.add_subparsers().add_parser('sub')
    sub.add_argument('name')
    options = parser.parse_args(['sub', 'myname'])
    return options.name

def probe_11_top_level_valid_args():
    """PRESERVE: Top-level parser parses valid arguments correctly"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    parser.add_argument('name')
    options = parser.parse_args(['myname'])
    return options.name

def probe_12_subparser_missing_arg_cmd_line_none():
    """O03: Subparser missing required arg with called_from_command_line=None raises CommandError"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=None)
    sub = parser.add_subparsers().add_parser('sub')
    sub.add_argument('name')
    parser.parse_args(['sub'])

def probe_13_nested_subparser_inherits():
    """O01: Nested subparser inherits called_from_command_line and missing_args_message"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True, missing_args_message="Missing!")
    sub1 = parser.add_subparsers().add_parser('sub1')
    sub2 = sub1.add_subparsers().add_parser('sub2')
    return (sub2.called_from_command_line, sub2.missing_args_message)

def probe_14_top_level_missing_args_message_cmd_line_true():
    """O05: Top-level parser missing_args_message with called_from_command_line=True raises SystemExit"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=True, missing_args_message="Custom missing")
    parser.add_argument('name')
    parser.parse_args(None)

def probe_15_top_level_missing_args_message_cmd_line_false():
    """O05: Top-level parser missing_args_message with called_from_command_line=False raises CommandError"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=False, missing_args_message="Custom missing")
    parser.add_argument('name')
    parser.parse_args(None)

def probe_16_subparser_missing_args_message_empty_args():
    """O04: Subparser missing_args_message with called_from_command_line=False raises CommandError"""
    from django.core.management.base import CommandParser
    parser = CommandParser(called_from_command_line=False, missing_args_message="Custom missing")
    sub = parser.add_subparsers().add_parser('sub')
    sub.add_argument('name')
    sub.parse_args([])

def probe_17_add_subparsers_default_kwargs():
    """O06: add_subparsers with default parameters works correctly"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    action = parser.add_subparsers()
    return action.dest

def probe_18_add_parser_kwargs():
    """PRESERVE: add_parser passes through kwargs like help and description"""
    from django.core.management.base import CommandParser
    parser = CommandParser()
    sub = parser.add_subparsers().add_parser('sub', help='sub help', description='sub desc')
    return (sub.description, sub.prog)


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
