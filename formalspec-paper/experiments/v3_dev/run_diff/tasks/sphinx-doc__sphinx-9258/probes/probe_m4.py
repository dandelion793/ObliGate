"""
PROBES for union type support using | (pipe) syntax.

These probes observe behavior differences between patches and unchanged code
for the Python domain's type parsing, specifically around union types.
Each probe exercises a concrete scenario through public APIs and returns
observable results without assertions.
"""

def probe_01_union_type_basic():
    """O01: type_to_xref handles union type strings containing | by splitting on | and creating separate cross-reference nodes for each type like 'bytes | str'
    
    This tests the core functionality using the public type_to_xref function
    with a simple union type string.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock environment
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Call type_to_xref with union type
    result = type_to_xref('bytes | str', env)
    
    # Return observable properties: the text content and structure
    # We'll check if it contains the pipe character and both types
    if hasattr(result, 'children'):
        children_text = []
        for child in result.children:
            if hasattr(child, 'astext'):
                children_text.append(child.astext())
            elif hasattr(child, 'rawsource'):
                children_text.append(child.rawsource)
            else:
                children_text.append(str(child))
        return {'children_text': children_text, 'has_pipe': '|' in ''.join(children_text)}
    else:
        return {'astext': result.astext() if hasattr(result, 'astext') else str(result)}


def probe_02_single_type_preserved():
    """PRESERVE: type_to_xref preserves existing behavior for single types (e.g., 'str', 'int')
    
    Tests that basic single type handling remains unchanged.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('str', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_03_none_type_preserved():
    """O03: type_to_xref preserves existing behavior for None type handling
    
    Tests that 'None' is handled correctly and consistently.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('None', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_04_compound_type_preserved():
    """PRESERVE: type_to_xref preserves existing behavior for compound types without |
    
    Tests complex type like 'List[str]' that should not be split on |.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('List[str]', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_05_union_with_whitespace():
    """O01 [A vs B vs C vs D]: type_to_xref handles union types with varying whitespace around |
    
    Tests 'bytes|str', 'bytes | str', 'bytes  |  str' to see how different patches handle spacing.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Test different whitespace variants
    results = {}
    for test_str in ['bytes|str', 'bytes | str', 'bytes  |  str']:
        result = type_to_xref(test_str, env)
        if hasattr(result, 'astext'):
            results[test_str] = result.astext()
        else:
            results[test_str] = str(result)
    
    return results


def probe_06_nested_union():
    """O01 [A vs B vs C vs D]: type_to_xref handles nested union types like 'bytes | str | int'
    
    Tests multi-part unions to see if all parts are handled correctly.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('bytes | str | int', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_07_union_with_none():
    """O01 [A vs B vs C vs D]: type_to_xref handles union with None like 'str | None'
    
    Tests interaction between union syntax and None handling requirement.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('str | None', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_08_union_in_docstring_field():
    """O04: Python domain's type parsing supports | syntax for union types in :type: docstring fields
    
    Tests the actual docstring field processing path using PyTypedField.
    """
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Create a PyTypedField instance
    field = PyTypedField('parameter', label='Parameters', 
                        names=('param',), typerolename='class', typenames=('paramtype',))
    
    # Try to make xref for union type - this exercises the make_xrefs method
    try:
        result = field.make_xrefs('class', 'py', 'bytes | str', env=env)
        # Return count and text of results
        if hasattr(result, '__len__'):
            texts = []
            for item in result:
                if hasattr(item, 'astext'):
                    texts.append(item.astext())
                else:
                    texts.append(str(item))
            return {'count': len(result), 'texts': texts}
        return {'result': str(result)}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_09_union_with_builtin_types():
    """O05: type parsing works with built-in types like 'int | float | bool'
    
    Tests union of multiple built-in types to verify cross-reference functionality.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('int | float | bool', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_10_union_with_complex_types():
    """O01 [A vs B vs C vs D]: type_to_xref handles union with complex types like 'List[str] | Dict[str, int]'
    
    Tests union of parameterized types to see if parsing handles nested structures correctly.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('List[str] | Dict[str, int]', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_11_empty_union():
    """O01 [A vs B vs C vs D]: type_to_xref handles edge case of empty union like '| str' or 'str |'
    
    Tests error handling or robustness for malformed union syntax.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    results = {}
    for test_str in ['| str', 'str |', ' | ', 'str||int']:
        try:
            result = type_to_xref(test_str, env)
            if hasattr(result, 'astext'):
                results[test_str] = result.astext()
            else:
                results[test_str] = str(result)
        except Exception as e:
            results[test_str] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_12_union_with_special_chars():
    """O01 [A vs B vs C vs D]: type_to_xref handles union with special characters like 'str | "quoted"'
    
    Tests interaction with quoted strings and other special syntax.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Test various special cases
    results = {}
    for test_str in ['str | "quoted"', "str | 'single'", 'str | None | ...']:
        try:
            result = type_to_xref(test_str, env)
            if hasattr(result, 'astext'):
                results[test_str] = result.astext()
            else:
                results[test_str] = str(result)
        except Exception as e:
            results[test_str] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_13_no_break_existing_docs():
    """O06: change does not break existing documentation that uses current type specification syntax
    
    Tests that standard single types still work exactly as before.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Test several common existing patterns
    test_cases = ['str', 'int', 'float', 'bool', 'None', 'list', 'dict', 'tuple']
    results = {}
    for test_str in test_cases:
        try:
            result = type_to_xref(test_str, env)
            if hasattr(result, 'astext'):
                results[test_str] = result.astext()
            else:
                results[test_str] = str(result)
        except Exception as e:
            results[test_str] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_14_union_in_napoleon_context():
    """O04 [A vs others]: Napoleon extension handles union types in docstrings
    
    Tests the napoleon extension's type conversion which may use different paths.
    """
    from sphinx.ext.napoleon.docstring import _convert_type_spec
    
    # Test basic conversion
    try:
        result = _convert_type_spec('bytes | str')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_union_with_or_keyword():
    """O01 [A vs B vs C vs D]: type_to_xref handles union with 'or' keyword alongside | like 'str | int or float'
    
    Tests interaction between old 'or' syntax and new | syntax.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    results = {}
    for test_str in ['str | int or float', 'str or int | float', 'str | int | float or None']:
        try:
            result = type_to_xref(test_str, env)
            if hasattr(result, 'astext'):
                results[test_str] = result.astext()
            else:
                results[test_str] = str(result)
        except Exception as e:
            results[test_str] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_16_union_cross_reference_behavior():
    """O05 [A vs B vs C vs D]: type parsing works with cross-references to classes and built-in types
    
    Tests that union types create proper cross-reference nodes for both built-ins and user classes.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': 'TestClass'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Test mixed built-in and class references
    result = type_to_xref('str | TestClass | bytes', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_17_union_with_module_qualification():
    """O01 [A vs B vs C vs D]: type_to_xref handles module-qualified union types like 'builtins.str | typing.List'
    
    Tests union with fully qualified names.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    result = type_to_xref('builtins.str | typing.List', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_18_union_with_generic_types():
    """O01 [A vs B vs C vs D]: type_to_xref handles generic union types like 'List[int] | Set[str]'
    
    Tests nested generic types in unions.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('List[int] | Set[str]', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


def probe_19_union_edge_case_multiple_pipes():
    """O01 [A vs B vs C vs D]: type_to_xref handles edge case with multiple consecutive pipes like 'str || int'
    
    Tests robustness for malformed input with repeated pipes.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    results = {}
    for test_str in ['str || int', 'str | | int', ' | str | int | ']:
        try:
            result = type_to_xref(test_str, env)
            if hasattr(result, 'astext'):
                results[test_str] = result.astext()
            else:
                results[test_str] = str(result)
        except Exception as e:
            results[test_str] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_20_union_with_ellipsis():
    """O01 [A vs B vs C vs D]: type_to_xref handles union with ellipsis like 'str | ...'
    
    Tests special case of ellipsis in unions.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    result = type_to_xref('str | ...', env)
    
    if hasattr(result, 'astext'):
        return result.astext()
    return str(result)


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
