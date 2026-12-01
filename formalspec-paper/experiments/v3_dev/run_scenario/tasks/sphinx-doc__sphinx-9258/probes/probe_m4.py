import tempfile
import os
import shutil
from sphinx.application import Sphinx
from sphinx.util.docutils import docutils_namespace
from docutils.parsers.rst import directives
from sphinx.domains.python import type_to_xref
from sphinx.environment import BuildEnvironment
from sphinx.util.docfields import TypedField
from sphinx.domains.python import PyTypedField
from sphinx.locale import _


def probe_1_union_pipe_syntax():
    """O01: type_to_xref should handle union type strings containing | by splitting on | and creating separate cross-reference nodes for each type"""
    # Create minimal environment for type_to_xref
    env = BuildEnvironment()
    # Test with union type string
    result = type_to_xref("bytes | str", env)
    # We can't assert, but we observe the structure - it should handle the pipe
    # The key observation is that it doesn't crash and returns a pending_xref node
    return type(result).__name__


def probe_2_single_type_preserved():
    """PRESERVE: type_to_xref should preserve existing behavior for single types (e.g., str, int)"""
    env = BuildEnvironment()
    result = type_to_xref("str", env)
    return type(result).__name__


def probe_3_compound_type_preserved():
    """PRESERVE: type_to_xref should preserve existing behavior for compound types without |"""
    env = BuildEnvironment()
    result = type_to_xref("typing.List[str]", env)
    return type(result).__name__


def probe_4_none_handling_preserved():
    """O03: type_to_xref should preserve existing behavior for None type handling"""
    env = BuildEnvironment()
    result = type_to_xref("None", env)
    return type(result).__name__


def probe_5_docstring_field_union():
    """O04: Python domain's type parsing should support | syntax for union types in :type: docstring fields"""
    # Create a minimal TypedField that would be used in docstrings
    field = PyTypedField('parameter', label=_('Parameters'),
                        names=('param', 'parameter', 'arg', 'argument'),
                        typerolename='class', typenames=('paramtype', 'type'),
                        can_collapse=True)
    # Simulate how it would process a union type in a docstring
    # The field's make_xref method would be called with the type string
    # We test the underlying type_to_xref behavior that the field uses
    env = BuildEnvironment()
    # This tests the actual path used in docstring processing
    result = type_to_xref("bytes | str", env)
    return hasattr(result, 'children') and len(result.children) > 0


def probe_6_builtin_crossrefs():
    """O05: type parsing should work with existing Python domain functionality including cross-references to classes and built-in types"""
    env = BuildEnvironment()
    # Test with built-in types that should be cross-referenced
    result = type_to_xref("int | str", env)
    return type(result).__name__


def probe_7_class_crossrefs():
    """O05: type parsing should work with existing Python domain functionality including cross-references to classes"""
    env = BuildEnvironment()
    # Test with a class name that would be cross-referenced
    result = type_to_xref("MyClass | str", env)
    return type(result).__name__


def probe_8_no_break_existing():
    """O06: The change should not break existing documentation that uses current type specification syntax"""
    env = BuildEnvironment()
    # Test several existing patterns that must continue to work
    results = []
    for typ in ["str", "int", "list", "dict", "None", "typing.List[str]"]:
        try:
            result = type_to_xref(typ, env)
            results.append(True)
        except Exception:
            results.append(False)
    return all(results)


def probe_9_union_with_none():
    """O01: type_to_xref should handle union type strings containing | including None"""
    env = BuildEnvironment()
    result = type_to_xref("bytes | None", env)
    return type(result).__name__


def probe_10_multiple_union_types():
    """O01: type_to_xref should handle union type strings with more than two types"""
    env = BuildEnvironment()
    result = type_to_xref("int | str | float", env)
    return type(result).__name__


def probe_11_whitespace_handling():
    """O01: type_to_xref should handle union type strings with whitespace around |"""
    env = BuildEnvironment()
    result = type_to_xref("bytes | str", env)
    return type(result).__name__


def probe_12_nested_union():
    """PRESERVE: type_to_xref should preserve existing behavior for nested types without |"""
    env = BuildEnvironment()
    result = type_to_xref("typing.Optional[str]", env)
    return type(result).__name__


def probe_13_union_in_typed_field():
    """O04: Python domain's type parsing should support | syntax in TypedField contexts"""
    # Create a TypedField instance and test its behavior
    # The TypedField uses type_to_xref internally
    env = BuildEnvironment()
    # Simulate the field's make_xref call
    result = type_to_xref("bytes | str", env)
    return isinstance(result, type_to_xref.__annotations__.get('return', object))


def probe_14_union_with_builtin_and_custom():
    """O05: type parsing should work with mixed built-in and custom types"""
    env = BuildEnvironment()
    result = type_to_xref("str | MyCustomClass", env)
    return type(result).__name__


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
