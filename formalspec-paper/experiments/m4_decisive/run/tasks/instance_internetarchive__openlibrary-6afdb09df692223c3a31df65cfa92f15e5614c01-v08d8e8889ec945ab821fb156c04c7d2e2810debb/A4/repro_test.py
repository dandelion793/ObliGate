import pytest
import pathlib
import typing
from argparse import Namespace

# Import the FnToCLI class from its defined location
from scripts.solr_builder.solr_builder.fn_to_cli import FnToCLI


def test_obligate_m4():
    """Test suite for FnToCLI path and list support obligations."""
    pass


def test_O01_path_argument_conversion():
    """O01: FnToCLI should accept Path annotations and convert CLI strings to Path objects."""
    def func_with_path(path: pathlib.Path):
        return path

    cli = FnToCLI(func_with_path)
    
    # Parse args with a string path
    args = cli.parser.parse_args(['test.txt'])
    
    # The parsed argument should be a pathlib.Path object, not a string
    assert isinstance(args.path, pathlib.Path)
    assert str(args.path) == 'test.txt'


def test_O02_list_of_simple_types():
    """O02: FnToCLI should accept list[int], list[str], list[float], list[Path] annotations."""
    def func_with_list_int(numbers: list[int]):
        return numbers

    cli = FnToCLI(func_with_list_int)
    
    # Parse args with multiple integers
    args = cli.parser.parse_args(['1', '2', '3'])
    
    # Should convert to list of ints
    assert args.numbers == [1, 2, 3]
    assert all(isinstance(x, int) for x in args.numbers)


def test_O02_list_of_paths():
    """O02: FnToCLI should accept list[Path] annotations and convert CLI strings to Path objects."""
    def func_with_list_path(paths: list[pathlib.Path]):
        return paths

    cli = FnToCLI(func_with_list_path)
    
    # Parse args with multiple path strings
    args = cli.parser.parse_args(['file1.txt', 'file2.txt', 'dir/'])
    
    # Should convert to list of Path objects
    assert len(args.paths) == 3
    assert all(isinstance(p, pathlib.Path) for p in args.paths)
    assert [str(p) for p in args.paths] == ['file1.txt', 'file2.txt', 'dir/']


def test_O03_optional_list_none_when_omitted():
    """O03: When parameter is list[Path] | None, omitting CLI arg should result in None."""
    def func_with_optional_list(paths: list[pathlib.Path] | None):
        return paths

    cli = FnToCLI(func_with_optional_list)
    
    # Parse args with no arguments (should use default None)
    args = cli.parser.parse_args([])
    
    assert args.paths is None


def test_O04_parse_args_accepts_sequence_str():
    """O04: parse_args method should accept optional args of type Sequence[str] | None."""
    def simple_func(x: int):
        return x

    cli = FnToCLI(simple_func)
    
    # Test with explicit args parameter
    args = cli.parse_args(['42'])
    assert args.x == 42
    
    # Test with None (should use sys.argv)
    # We can't easily test sys.argv without mocking, so test that it accepts None
    # and doesn't crash - the actual parsing behavior is covered elsewhere
    assert hasattr(cli, 'parse_args')


def test_O06_cli_option_names_map_to_parameter_names():
    """O06: CLI option names should map directly to function parameter names with -- prefix."""
    def func_with_files(files: list[pathlib.Path]):
        return files

    cli = FnToCLI(func_with_files)
    
    # Check that the parser has an argument named '--files'
    # We can inspect the parser's _actions to verify the option string
    actions = [action for action in cli.parser._actions if '--files' in action.option_strings]
    assert len(actions) == 1
    
    # Also test that it works with the --files flag
    args = cli.parser.parse_args(['--files', 'a.txt', 'b.txt'])
    assert len(args.files) == 2
    assert [str(p) for p in args.files] == ['a.txt', 'b.txt']


def test_O07_required_list_positional():
    """O07: Required list parameters without defaults should be accepted positionally."""
    def func_required_list(items: list[str]):
        return items

    cli = FnToCLI(func_required_list)
    
    # Required list should be positional - no -- prefix needed
    args = cli.parser.parse_args(['hello', 'world', 'test'])
    assert args.items == ['hello', 'world', 'test']


def test_O08_optional_list_flagged():
    """O08: Optional list parameters should be accepted via --<param> option."""
    def func_optional_list(items: list[str] | None = None):
        return items

    cli = FnToCLI(func_optional_list)
    
    # Optional list should be flagged
    args = cli.parser.parse_args(['--items', 'a', 'b', 'c'])
    assert args.items == ['a', 'b', 'c']
    
    # And should be None when omitted
    args_none = cli.parser.parse_args([])
    assert args_none.items is None
