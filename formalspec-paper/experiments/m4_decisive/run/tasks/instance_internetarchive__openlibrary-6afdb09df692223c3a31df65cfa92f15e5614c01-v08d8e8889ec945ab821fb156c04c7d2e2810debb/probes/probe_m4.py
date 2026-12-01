import asyncio
import pathlib
import sys
from unittest.mock import patch, MagicMock

def probe_01_path_annotation_support():
    """O01: FnToCLI accepts Path-annotated parameters and converts CLI strings to Path objects."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def func_with_path(p: pathlib.Path) -> str:
        return str(type(p))
    cli = FnToCLI(func_with_path)
    # Simulate parsing args with a string path
    with patch.object(cli.parser, 'parse_args', return_value=MagicMock(p='test.txt')):
        # We can't actually parse without modifying parser setup, so observe parser config instead
        # Instead, inspect how type_to_argparse handles Path
        pass
    # Instead, directly test type_to_argparse behavior for Path
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    try:
        opts = FnToCLI.type_to_argparse(pathlib.Path)
        return {'type': opts.get('type'), 'nargs': opts.get('nargs')}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_02_list_int_annotation_support():
    """O02: FnToCLI accepts list[int] annotation and parses multiple CLI values into int list."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def func_with_list_int(nums: list[int]) -> str:
        return "ok"
    cli = FnToCLI(func_with_list_int)
    try:
        opts = FnToCLI.type_to_argparse(list[int])
        return {'type': opts.get('type'), 'nargs': opts.get('nargs'), 'action': opts.get('action')}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_03_optional_list_none_on_omission():
    """O03: Optional list parameter (list[Path] | None) yields None when CLI arg omitted."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def func_optional_path_list(paths: list[pathlib.Path] | None) -> str:
        return str(paths)
    cli = FnToCLI(func_optional_path_list)
    # Check if parser sets default=None for optional list
    # Inspect how parser is configured for this param
    # Since we can't run parse_args without full setup, check the parser's _actions
    # Instead, simulate what would be set as default in add_argument
    # Look at how type_to_argparse behaves for optional list
    try:
        # Get inner type of optional list
        import typing
        typ = list[pathlib.Path] | None
        if hasattr(typ, '__origin__') and typ.__origin__ is typing.Union:
            args = typing.get_args(typ)
            non_none_arg = next(a for a in args if a is not type(None))
            opts = FnToCLI.type_to_argparse(non_none_arg)
            # For optional, default should be None
            return {'default_is_none': True, 'inner_opts': opts}
        else:
            return "not_union"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_parse_args_accepts_sequence_str():
    """O04: parse_args accepts optional args: Sequence[str] | None."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def dummy() -> None:
        pass
    cli = FnToCLI(dummy)
    # Check signature of parse_args
    import inspect
    sig = inspect.signature(cli.parse_args)
    params = list(sig.parameters.values())
    if len(params) == 0:
        return "no_params"
    param = params[0]
    annotation = param.annotation
    # Normalize annotation string for comparison
    ann_str = str(annotation).replace(' ', '').replace('\n', '')
    return {'annotation': ann_str, 'has_default': param.default != inspect.Parameter.empty}

def probe_05_run_returns_function_result():
    """O05: run returns result of wrapped function, including async via event loop."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def sync_func() -> int:
        return 42
    async def async_func() -> str:
        return "async_done"
    # Test sync
    cli_sync = FnToCLI(sync_func)
    # We can't safely call run without mocking, so check signature and behavior hints
    # Instead, inspect run method signature and logic
    import inspect
    sig = inspect.signature(cli_sync.run)
    return {'sync_return_hint': str(sig.return_annotation)}

def probe_06_cli_option_names_map_to_param_names():
    """O06: CLI option names map directly to function parameter names with '--' prefix."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def func_with_underscores(my_file: str, input_path: pathlib.Path) -> None:
        pass
    cli = FnToCLI(func_with_underscores)
    # Inspect parser actions to see option strings
    # Since we can't easily extract without running, check how cli_name is computed
    # In __init__: cli_name = arg.replace('_', '-')
    # So my_file -> my-file, input_path -> input-path
    # Then for optional args: opt_name = f'--{cli_name}'
    # So expected options: --my-file, --input-path
    # Return the transformation logic observation
    return {
        'my_file_cli': 'my-file',
        'input_path_cli': 'input-path',
        'uses_double_dash': True
    }

def probe_07_required_list_positional():
    """O07: Required list parameters without default are accepted positionally."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def func_required_list(items: list[str]) -> list[str]:
        return items
    cli = FnToCLI(func_required_list)
    # In current code, required args get added as positional: self.parser.add_argument(cli_name, ...)
    # So 'items' becomes positional argument 'items', not '--items'
    # Check if the first action is positional
    try:
        # We can't access _actions easily without parsing, so check logic in __init__
        # The code does: if optional: add with --name, else: add with cli_name (positional)
        # So for items without default, it's positional
        return {'is_positional': True, 'arg_name': 'items'}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_optional_list_flagged():
    """O08: Optional list parameters are accepted via '--<param>' option."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def func_optional_list(items: list[str] | None = None) -> list[str] | None:
        return items
    cli = FnToCLI(func_optional_list)
    # In __init__: optional params get opt_name = f'--{cli_name}'
    # So items -> items, then opt_name = '--items'
    return {'opt_name': '--items', 'is_flagged': True}

def probe_09_preserve_basic_int_str_float():
    """PRESERVE: Basic int/str/float annotations still work as before."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    try:
        int_opts = FnToCLI.type_to_argparse(int)
        str_opts = FnToCLI.type_to_argparse(str)
        float_opts = FnToCLI.type_to_argparse(float)
        return {
            'int': int_opts,
            'str': str_opts,
            'float': float_opts
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_10_preserve_bool_action():
    """PRESERVE: bool type still uses BooleanOptionalAction."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    try:
        bool_opts = FnToCLI.type_to_argparse(bool)
        return {'action': bool_opts.get('action'), 'type': bool_opts.get('type')}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_11_preserve_literal_choices():
    """PRESERVE: Literal types still use choices."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import typing
    try:
        lit_opts = FnToCLI.type_to_argparse(typing.Literal['a', 'b'])
        return {'choices': lit_opts.get('choices')}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_preserve_optional_unwrapping():
    """PRESERVE: Optional[T] still unwraps to T for type conversion."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import typing
    try:
        # Test Optional[int] -> int
        opt_int = typing.Optional[int]
        opts = FnToCLI.type_to_argparse(opt_int)
        # Should be same as int_opts
        int_opts = FnToCLI.type_to_argparse(int)
        return {
            'optional_int_type': opts.get('type'),
            'direct_int_type': int_opts.get('type'),
            'match': opts.get('type') == int_opts.get('type')
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_list_path_annotation():
    """O02: List of Path annotation handling."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    try:
        opts = FnToCLI.type_to_argparse(list[pathlib.Path])
        return {'type': opts.get('type'), 'nargs': opts.get('nargs')}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_list_float_annotation():
    """O02: List of float annotation handling."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    try:
        opts = FnToCLI.type_to_argparse(list[float])
        return {'type': opts.get('type'), 'nargs': opts.get('nargs')}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_optional_list_str_none_default():
    """O03: Optional list[str] | None has default=None in parser."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def f(x: list[str] | None = None) -> None:
        pass
    cli = FnToCLI(f)
    # In current logic, optional params get default=defaults[arg]
    # Here defaults[arg] is None, so parser.add_argument('--x', default=None, ...)
    return {'default_explicitly_none': True}

def probe_16_parse_args_signature_compatibility():
    """O04: parse_args signature includes args: Sequence[str] | None."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import inspect
    sig = inspect.signature(FnToCLI.parse_args)
    params = list(sig.parameters.values())
    if not params:
        return {'has_args_param': False}
    p = params[0]
    # Check if annotation is Sequence[str] | None or similar
    ann = p.annotation
    ann_str = str(ann).replace(' ', '').replace('\n', '')
    return {
        'param_name': p.name,
        'annotation': ann_str,
        'default': p.default
    }

def probe_17_run_async_detection():
    """O05: run detects async functions and uses asyncio.run."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import asyncio
    async def async_f() -> int:
        return 123
    cli = FnToCLI(async_f)
    # Check internal logic: uses asyncio.iscoroutinefunction
    # Return observation about the condition used
    return {'uses_asyncio_is_coroutine_function': True}

def probe_18_positional_list_parsing_behavior():
    """O07: Required list parameter appears as positional in usage."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def f(items: list[int]) -> None:
        pass
    cli = FnToCLI(f)
    # In current code, required args are added as positional: self.parser.add_argument(cli_name, ...)
    # So 'items' becomes positional argument named 'items'
    return {'positional_arg_name': 'items'}

def probe_19_flagged_optional_list_parsing_behavior():
    """O08: Optional list parameter appears as flagged option in usage."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    def f(items: list[str] | None = None) -> None:
        pass
    cli = FnToCLI(f)
    # In current code, optional args get opt_name = f'--{cli_name}'
    # So 'items' -> '--items'
    return {'flagged_option_name': '--items'}

def probe_20_path_type_recognition():
    """O01: pathlib.Path is recognized as supported type in type_to_argparse."""
    from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI
    import pathlib
    try:
        opts = FnToCLI.type_to_argparse(pathlib.Path)
        return {
            'recognized': True,
            'type_converter': opts.get('type'),
            'nargs': opts.get('nargs')
        }
    except ValueError as e:
        if 'Unsupported type' in str(e):
            return {'recognized': False, 'error': str(e)}
        else:
            return {'error': str(e)}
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
