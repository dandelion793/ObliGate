"""
PROBES for union type support using | syntax.

Each probe observes behavior without asserting. Probes are run on unchanged code
and all patches to distinguish behavioral differences.
"""

def probe_01_union_two_builtin_types():
    """O01: type_to_xref handles union type strings containing | by splitting and creating separate xref nodes for bytes | str"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    # Create minimal mock environment
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # Call type_to_xref with union type
    result = type_to_xref('bytes | str', env)
    
    # Observe the result structure - we expect it to be a pending_xref node
    # Since we can't easily inspect internal node structure without full setup,
    # we observe the text content that would be rendered
    return str(result)


def probe_02_union_three_types():
    """O01: type_to_xref handles union with three types like int | str | float"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('int | str | float', env)
    return str(result)


def probe_03_union_with_none():
    """O03: type_to_xref preserves existing behavior for None type handling in unions"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # Test None alone
    result_none = type_to_xref('None', env)
    # Test None in union
    result_union_none = type_to_xref('str | None', env)
    
    return {
        'none_alone': str(result_none),
        'none_in_union': str(result_union_none)
    }


def probe_04_single_builtin_type():
    """O02: type_to_xref preserves existing behavior for single types like str"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('str', env)
    return str(result)


def probe_05_single_compound_type():
    """O02: type_to_xref preserves existing behavior for compound types without | like typing.List[str]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('typing.List[str]', env)
    return str(result)


def probe_06_union_with_compound_types():
    """O05: type parsing works with compound types in unions like list[int] | dict[str, int]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('list[int] | dict[str, int]', env)
    return str(result)


def probe_07_union_with_dots():
    """O05: type parsing works with dotted names in unions like module.Class | builtins.str"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('module.Class | builtins.str', env)
    return str(result)


def probe_08_empty_string():
    """PRESERVE: type_to_xref handles empty string input as before"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('', env)
    return str(result)


def probe_09_whitespace_only():
    """PRESERVE: type_to_xref handles whitespace-only input as before"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('   ', env)
    return str(result)


def probe_10_union_with_spaces():
    """O01: type_to_xref handles union with spaces around | like 'bytes | str'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('bytes | str', env)
    return str(result)


def probe_11_union_with_parentheses():
    """O04: Python domain's type parsing supports | syntax in :type: docstring fields"""
    # This tests the integration point where type_to_xref is used in docstring processing
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    # Create a minimal typed field instance
    field = PyTypedField('parameter', label='Parameters',
                        names=('param',), typerolename='class', typenames=('paramtype',))
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # Simulate how make_xref would be called with union type
    try:
        # Try to call make_xref with union type
        result = field.make_xref('class', 'py', 'bytes | str', env=env)
        return str(result)
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_union_edge_case():
    """O01: type_to_xref handles edge case union like 'None | str'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('None | str', env)
    return str(result)


def probe_13_union_nested_brackets():
    """O05: type parsing works with nested brackets in unions like 'list[int] | dict[str, list[bool]]'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('list[int] | dict[str, list[bool]]', env)
    return str(result)


def probe_14_union_with_pipe_in_name():
    """PRESERVE: type_to_xref doesn't split on | when it's part of a name like 'MyClass|Subclass'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # This should be treated as a single type name, not a union
    result = type_to_xref('MyClass|Subclass', env)
    return str(result)


def probe_15_union_multiple_pipes():
    """O01: type_to_xref handles multiple | characters like 'a | b | c | d'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('a | b | c | d', env)
    return str(result)


def probe_16_union_with_special_chars():
    """O05: type parsing works with special characters in union types like 'str | int | None'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('str | int | None', env)
    return str(result)


def probe_17_union_empty_left():
    """O01: type_to_xref handles edge case with empty left side like '| str'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('| str', env)
    return str(result)


def probe_18_union_empty_right():
    """O01: type_to_xref handles edge case with empty right side like 'str |'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('str |', env)
    return str(result)


def probe_19_union_only_pipe():
    """O01: type_to_xref handles edge case with only pipe like '|'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('|', env)
    return str(result)


def probe_20_union_with_quotes():
    """O05: type parsing works with quoted strings in unions like '"str" | "int"'"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    result = type_to_xref('"str" | "int"', env)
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
