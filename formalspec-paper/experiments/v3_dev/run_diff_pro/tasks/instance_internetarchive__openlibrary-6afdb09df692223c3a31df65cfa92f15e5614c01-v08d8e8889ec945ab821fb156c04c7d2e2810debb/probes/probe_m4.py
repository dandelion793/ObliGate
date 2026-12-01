import sys
import pathlib
import typing
from argparse import ArgumentParser, Namespace

def probe_01_path_type_support():
    """O01: FnToCLI should accept functions with Path annotations and convert CLI strings to Path objects.
    Tests basic Path parameter parsing.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def func_with_path(p: pathlib.Path):
        return str(p)
    
    cli = FnToCLI(func_with_path)
    # Parse args with a string path - should convert to Path object
    args = cli.parse_args(['test.txt'])
    return {'p': str(args.p)}

def probe_02_typed_list_support():
    """O02: FnToCLI should accept list[int] and parse multiple CLI values into Python list of ints.
    Tests required list parameter parsing positionally.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def func_with_list(nums: list[int]):
        return nums
    
    cli = FnToCLI(func_with_list)
    # Required list should be positional
    args = cli.parse_args(['1', '2', '3'])
    return {'nums': args.nums}

def probe_03_optional_list_none():
    """O03: When parameter is list[Path] | None, omitting CLI argument should result in None.
    Tests optional list behavior when not provided.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import typing
    
    def func_with_optional_list(files: typing.Optional[list[pathlib.Path]] = None):
        return files
    
    cli = FnToCLI(func_with_optional_list)
    # No --files argument provided
    args = cli.parse_args([])
    return {'files': args.files}

def probe_04_parse_args_with_args_param():
    """O04: parse_args should accept optional args parameter of type Sequence[str] | None.
    Tests that parse_args can be called with explicit arguments.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def simple_func(x: int):
        return x
    
    cli = FnToCLI(simple_func)
    # Call parse_args with explicit args
    args = cli.parse_args(['42'])
    return {'x': args.x}

def probe_05_run_returns_result():
    """O05: run method should return the result of the wrapped function.
    Tests that run() returns the function's return value, not None.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def return_value(x: int):
        return x * 2
    
    cli = FnToCLI(return_value)
    # Use default args (should use sys.argv, but we'll set up minimal test)
    # Since we can't control sys.argv easily, test with parse_args first then run
    cli.parse_args(['5'])
    result = cli.run()
    return {'result': result}

def probe_06_cli_option_names_map_to_params():
    """O06: CLI option names should map directly to function parameter names with -- prefix.
    Tests that parameter 'input_file' becomes '--input-file'.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def func_with_underscore(input_file: str):
        return input_file
    
    cli = FnToCLI(func_with_underscore)
    # Check parser usage to see if --input-file is present
    usage = cli.parser.format_usage()
    return {'has_input_file_flag': '--input-file' in usage}

def probe_07_required_list_positional():
    """O07: Required list parameters without defaults should be accepted positionally.
    Tests that list[int] without default is positional, not flagged.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def required_list_func(items: list[int]):
        return items
    
    cli = FnToCLI(required_list_func)
    # Should accept positionally: script.py 1 2 3
    args = cli.parse_args(['1', '2', '3'])
    return {'items': args.items}

def probe_08_optional_list_flagged():
    """O08: Optional list parameters should be accepted via --<param> option.
    Tests that list[str] with default is flagged, not positional.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def optional_list_func(items: list[str] = None):
        return items
    
    cli = FnToCLI(optional_list_func)
    # Should require --items flag
    args = cli.parse_args(['--items', 'a', 'b'])
    return {'items': args.items}

def probe_09_path_in_optional_list():
    """O01,O02,O03: Test Path in optional list: list[Path] | None should convert strings to Paths and be None when omitted.
    Tests interaction between Path support and optional list behavior.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import typing
    
    def func_with_path_list(paths: typing.Optional[list[pathlib.Path]] = None):
        return paths
    
    cli = FnToCLI(func_with_path_list)
    # With --paths flag
    args_with = cli.parse_args(['--paths', 'file1.txt', 'file2.txt'])
    # Without --paths flag
    args_without = cli.parse_args([])
    return {
        'with_paths': [str(p) for p in args_with.paths] if args_with.paths else None,
        'without_paths': args_without.paths
    }

def probe_10_mixed_required_optional_lists():
    """O07,O08: Test behavior with both required and optional list parameters.
    Tests how the parser handles multiple list parameters.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def mixed_lists_func(required: list[int], optional: list[str] = None):
        return {'required': required, 'optional': optional}
    
    cli = FnToCLI(mixed_lists_func)
    # Required list positional, optional list flagged
    try:
        args = cli.parse_args(['1', '2', '--optional', 'a', 'b'])
        return {
            'required': args.required,
            'optional': args.optional
        }
    except SystemExit:
        # Some implementations might fail here due to nargs conflicts
        return {'error': 'parse_error'}

def probe_11_float_list_parsing():
    """O02: Test list[float] parsing to ensure element type conversion works.
    Tests that float list elements are properly converted.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def float_list_func(numbers: list[float]):
        return numbers
    
    cli = FnToCLI(float_list_func)
    args = cli.parse_args(['1.5', '2.7', '3.0'])
    return {'numbers': args.numbers}

def probe_12_path_list_parsing():
    """O01,O02: Test list[Path] parsing to ensure Path conversion works for list elements.
    Tests that each string in list is converted to Path.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def path_list_func(paths: list[pathlib.Path]):
        return [str(p) for p in paths]
    
    cli = FnToCLI(path_list_func)
    args = cli.parse_args(['file1.txt', 'file2.txt'])
    return {'paths': args.paths}

def probe_13_preserve_basic_int_string():
    """PRESERVE: Basic int and str parameter parsing should remain unchanged.
    Tests that existing functionality still works.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def basic_func(x: int, y: str):
        return {'x': x, 'y': y}
    
    cli = FnToCLI(basic_func)
    args = cli.parse_args(['42', 'hello'])
    return {'x': args.x, 'y': args.y}

def probe_14_preserve_bool_support():
    """PRESERVE: Bool parameter parsing with BooleanOptionalAction should remain unchanged.
    Tests that existing bool support still works.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def bool_func(flag: bool = False):
        return flag
    
    cli = FnToCLI(bool_func)
    # Test --flag and --no-flag
    args_true = cli.parse_args(['--flag'])
    args_false = cli.parse_args(['--no-flag'])
    return {'flag_true': args_true.flag, 'flag_false': args_false.flag}

def probe_15_preserve_literal_support():
    """PRESERVE: Literal type parsing should remain unchanged.
    Tests that existing Literal support still works.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import typing
    
    def literal_func(color: typing.Literal['red', 'blue']):
        return color
    
    cli = FnToCLI(literal_func)
    args = cli.parse_args(['--color', 'red'])
    return {'color': args.color}

def probe_16_preserve_async_support():
    """PRESERVE: Async function support should remain unchanged.
    Tests that async functions can still be run.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import asyncio
    
    async def async_func(x: int):
        return x * 2
    
    cli = FnToCLI(async_func)
    # This will run the event loop, but we just need to verify it doesn't crash
    # We'll use a simple sync call to test the setup
    try:
        cli.parse_args(['5'])
        # Don't actually run since it would block, just check setup works
        return {'setup': 'ok'}
    except Exception as e:
        return {'error': str(e)}

def probe_17_optional_list_empty_vs_none():
    """O03: Test difference between empty list [] and None for optional lists.
    Some patches may convert empty lists to None, others may keep [].
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import typing
    
    def optional_list_func(items: typing.Optional[list[str]] = None):
        return items
    
    cli = FnToCLI(optional_list_func)
    # Test with --items but no values (some patches handle this as None, others as [])
    try:
        args_empty = cli.parse_args(['--items'])
        return {'empty_items': args_empty.items}
    except Exception as e:
        return {'error': str(e)}

def probe_18_required_list_with_default_behavior():
    """O07: Test required list behavior when default is present but type annotation suggests required.
    Tests edge case where annotation is list[int] but default exists.
    """
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    
    def func_with_default(items: list[int] = None):
        return items
    
    cli = FnToCLI(func_with_default)
    # Should this be positional or flagged? Different patches handle this differently
    try:
        args = cli.parse_args(['1', '2', '3'])
        return {'items': args.items, 'positional': True}
    except SystemExit:
        # Try flagged version
        try:
            args = cli.parse_args(['--items', '1', '2', '3'])
            return {'items': args.items, 'flagged': True}
        except Exception as e:
            return {'error': str(e)}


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
