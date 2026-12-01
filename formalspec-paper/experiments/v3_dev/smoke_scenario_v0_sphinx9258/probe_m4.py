"""
PROBES for union type support using | (vertical bar/pipe)
Each probe exercises one obligation from the change request.
Probes observe behavior without asserting; they return user-visible outcomes.
"""

def probe_01_union_type_parsing():
    """O01: type_to_xref should handle union type strings containing | by splitting on | and creating separate cross-reference nodes"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock environment
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Call type_to_xref with union type - this should not crash and should produce a pending_xref node
    result = type_to_xref("bytes | str", env)
    
    # Return the type and text content to observe behavior
    # We can't inspect internal structure deeply, but we can check basic properties
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
        'children_count': len(list(result.children)) if hasattr(result, 'children') else 0,
    }


def probe_02_single_type_preservation():
    """PRESERVE: type_to_xref should preserve existing behavior for single types (e.g., str, int)"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test single built-in type
    result = type_to_xref("str", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_03_none_type_preservation():
    """O03: type_to_xref should preserve existing behavior for None type handling"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test None type - should use 'obj' reftype, not 'class'
    result = type_to_xref("None", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_04_compound_type_preservation():
    """PRESERVE: type_to_xref should preserve existing behavior for compound types without |"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test compound type like List[str]
    result = type_to_xref("List[str]", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_05_docstring_field_processing():
    """O04: Python domain's type parsing should support | syntax for union types in :type: docstring fields"""
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Create a PyTypedField instance and test its make_xref method with union type
    field = PyTypedField('parameter', label='Parameters', names=('param',), typerolename='class', typenames=('paramtype',))
    
    # This simulates what happens when processing :type: text in docstrings
    try:
        result = field.make_xref('class', 'py', 'bytes | str', env=env)
        return {
            'type': type(result).__name__,
            'reftarget': getattr(result, 'reftarget', None),
            'reftype': getattr(result, 'reftype', None),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_06_cross_reference_functionality():
    """O05: Type parsing should work with existing Python domain functionality including cross-references to classes and built-in types"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test union with built-in types and a class-like name
    result = type_to_xref("int | str | MyCustomClass", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_07_existing_syntax_preservation():
    """O06: The change should not break existing documentation that uses current type specification syntax"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test various existing syntax patterns that should continue to work
    results = {}
    for typ in ["str", "int", "float", "list", "dict", "None", "typing.List[str]"]:
        try:
            result = type_to_xref(typ, env)
            results[typ] = {
                'type': type(result).__name__,
                'reftarget': getattr(result, 'reftarget', None),
                'reftype': getattr(result, 'reftype', None),
            }
        except Exception as e:
            results[typ] = {'error': str(e)}
    
    return results


def probe_08_union_with_none():
    """O01: type_to_xref should handle union type strings containing | including None"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test union with None: bytes | None
    result = type_to_xref("bytes | None", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_09_multiple_union_types():
    """O01: type_to_xref should handle union type strings with multiple types separated by |"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test union with three types
    result = type_to_xref("int | str | float", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_10_nested_union_types():
    """PRESERVE: type_to_xref should preserve behavior for nested types that don't use |"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test nested type without | - should work as before
    result = type_to_xref("Dict[str, List[int]]", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_11_union_with_module_qualification():
    """O05: Type parsing should work with module-qualified names in unions"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test union with module-qualified names
    result = type_to_xref("os.PathLike | pathlib.Path", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_12_empty_union_handling():
    """O01: type_to_xref should handle edge cases like empty or malformed union strings gracefully"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test various edge cases
    results = {}
    for typ in ["", " | ", "bytes||str", "|str", "bytes|"]:
        try:
            result = type_to_xref(typ, env)
            results[typ] = {
                'type': type(result).__name__,
                'reftarget': getattr(result, 'reftarget', None),
                'reftype': getattr(result, 'reftype', None),
            }
        except Exception as e:
            results[typ] = {'error': str(e)}
    
    return results


def probe_13_union_with_special_forms():
    """O05: Type parsing should work with special forms like Optional in unions"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test union that includes Optional-like pattern
    result = type_to_xref("str | None", env)
    
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
    }


def probe_14_union_in_typed_field():
    """O04: The Python domain's type parsing should support | syntax for union types in :type: docstring fields"""
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    
    # Test the typed field's make_xref with union type - this is what happens in :type: fields
    field = PyTypedField('variable', label='Variables', names=('var',), typerolename='class', typenames=('vartype',))
    
    try:
        result = field.make_xref('class', 'py', 'bytes | str', env=env)
        return {
            'type': type(result).__name__,
            'reftarget': getattr(result, 'reftarget', None),
            'reftype': getattr(result, 'reftype', None),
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
