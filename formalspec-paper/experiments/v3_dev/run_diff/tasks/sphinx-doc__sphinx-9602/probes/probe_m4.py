import ast
import warnings
from sphinx.domains.python import type_to_xref, _parse_annotation
from sphinx.environment import BuildEnvironment
from sphinx.util.nodes import NodeMatcher
from docutils import nodes
from sphinx import addnodes


def probe_01_literal_true():
    """O03: Nitpick warning should not be triggered for Literal[True] when nitpicky mode is enabled.
    O01: type_to_xref should use 'obj' reference type for Literal[True] values.
    O03 [A vs B vs C vs D]: Different patches handle Literal[True] differently in type_to_xref and _parse_annotation."""
    # Test type_to_xref directly with 'True' - this is what gets called for Literal[True] values
    # in the current unchanged code, it would use 'class' reftype which causes nitpick warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('True')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_02_literal_false():
    """O03: Nitpick warning should not be triggered for Literal[False] when nitpicky mode is enabled.
    O01: type_to_xref should use 'obj' reference type for Literal[False] values.
    O03 [A vs B vs C vs D]: Different patches handle Literal[False] differently."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('False')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_03_literal_none():
    """O03: Nitpick warning should not be triggered for Literal[None] when nitpicky mode is enabled.
    O01: type_to_xref should use 'obj' reference type for Literal[None] values.
    O03 [A vs B vs C vs D]: Different patches handle Literal[None] differently."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('None')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_04_literal_string():
    """O03: Nitpick warning should not be triggered for Literal['string'] when nitpicky mode is enabled.
    O01: type_to_xref should use 'obj' reference type for Literal['string'] values.
    O03 [A vs B vs C vs D]: Different patches handle Literal['string'] differently."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref("'string'")
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_05_literal_int():
    """O03: Nitpick warning should not be triggered for Literal[42] when nitpicky mode is enabled.
    O01: type_to_xref should use 'obj' reference type for Literal[42] values.
    O03 [A vs B vs C vs D]: Different patches handle Literal[42] differently."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('42')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_06_literal_class():
    """O02: type_to_xref should preserve existing behavior for classes (not Literal values).
    PRESERVE: Class references should still use 'class' reftype."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('str')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_07_literal_module():
    """O02: type_to_xref should preserve existing behavior for modules (not Literal values).
    PRESERVE: Module references should still use 'class' reftype."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('os.path')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_08_literal_typing_literal():
    """O04: The fix should handle Literal values from both typing.Literal and typing_extensions.Literal.
    O03 [A vs B vs C vs D]: Different patches handle qualified Literal references differently."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('typing.Literal')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_09_parse_literal_true_annotation():
    """O03: Nitpick warning should not be triggered for Literal[True] annotation parsing.
    O05: The fix should not change the displayed text/formatting of Literal annotations.
    O03 [A vs B vs C vs D]: Different patches handle parsing of Literal[True] annotations differently."""
    # Create a minimal environment for _parse_annotation
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('Literal[True]', env)
        # Count pending_xref nodes and their reftypes
        xref_count = 0
        obj_reftypes = 0
        class_reftypes = 0
        for node in result:
            if isinstance(node, addnodes.pending_xref):
                xref_count += 1
                if node.get('reftype') == 'obj':
                    obj_reftypes += 1
                elif node.get('reftype') == 'class':
                    class_reftypes += 1
        return {
            'xref_count': xref_count,
            'obj_reftypes': obj_reftypes,
            'class_reftypes': class_reftypes,
            'node_types': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_10_parse_literal_string_annotation():
    """O03: Nitpick warning should not be triggered for Literal['hello'] annotation parsing.
    O05: The fix should not change the displayed text/formatting of Literal annotations.
    O03 [A vs B vs C vs D]: Different patches handle parsing of Literal['hello'] annotations differently."""
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation("Literal['hello']", env)
        xref_count = 0
        obj_reftypes = 0
        class_reftypes = 0
        for node in result:
            if isinstance(node, addnodes.pending_xref):
                xref_count += 1
                if node.get('reftype') == 'obj':
                    obj_reftypes += 1
                elif node.get('reftype') == 'class':
                    class_reftypes += 1
        return {
            'xref_count': xref_count,
            'obj_reftypes': obj_reftypes,
            'class_reftypes': class_reftypes,
            'node_types': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_11_parse_regular_class_annotation():
    """O02: _parse_annotation should preserve existing behavior for regular class annotations.
    PRESERVE: Regular class annotations should still work as before."""
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('str', env)
        xref_count = 0
        obj_reftypes = 0
        class_reftypes = 0
        for node in result:
            if isinstance(node, addnodes.pending_xref):
                xref_count += 1
                if node.get('reftype') == 'obj':
                    obj_reftypes += 1
                elif node.get('reftype') == 'class':
                    class_reftypes += 1
        return {
            'xref_count': xref_count,
            'obj_reftypes': obj_reftypes,
            'class_reftypes': class_reftypes,
            'node_types': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_12_parse_literal_none_annotation():
    """O03: Nitpick warning should not be triggered for Literal[None] annotation parsing.
    O03 [A vs B vs C vs D]: Different patches handle parsing of Literal[None] annotations differently."""
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('Literal[None]', env)
        xref_count = 0
        obj_reftypes = 0
        class_reftypes = 0
        for node in result:
            if isinstance(node, addnodes.pending_xref):
                xref_count += 1
                if node.get('reftype') == 'obj':
                    obj_reftypes += 1
                elif node.get('reftype') == 'class':
                    class_reftypes += 1
        return {
            'xref_count': xref_count,
            'obj_reftypes': obj_reftypes,
            'class_reftypes': class_reftypes,
            'node_types': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_13_parse_literal_multiple_values():
    """O03: Nitpick warning should not be triggered for Literal[True, False, None] annotation parsing.
    O03 [A vs B vs C vs D]: Different patches handle parsing of multi-value Literal annotations differently."""
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('Literal[True, False, None]', env)
        xref_count = 0
        obj_reftypes = 0
        class_reftypes = 0
        for node in result:
            if isinstance(node, addnodes.pending_xref):
                xref_count += 1
                if node.get('reftype') == 'obj':
                    obj_reftypes += 1
                elif node.get('reftype') == 'class':
                    class_reftypes += 1
        return {
            'xref_count': xref_count,
            'obj_reftypes': obj_reftypes,
            'class_reftypes': class_reftypes,
            'node_types': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_14_parse_literal_nested():
    """O03: Nitpick warning should not be triggered for nested Literal annotations like Literal[Literal[True]].
    O03 [A vs B vs C vs D]: Different patches handle nested Literal annotations differently."""
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('Literal[Literal[True]]', env)
        xref_count = 0
        obj_reftypes = 0
        class_reftypes = 0
        for node in result:
            if isinstance(node, addnodes.pending_xref):
                xref_count += 1
                if node.get('reftype') == 'obj':
                    obj_reftypes += 1
                elif node.get('reftype') == 'class':
                    class_reftypes += 1
        return {
            'xref_count': xref_count,
            'obj_reftypes': obj_reftypes,
            'class_reftypes': class_reftypes,
            'node_types': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_15_type_to_xref_empty_string():
    """PRESERVE: type_to_xref should handle empty string gracefully without crashing."""
    try:
        xref = type_to_xref('')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_16_type_to_xref_ellipsis():
    """PRESERVE: type_to_xref should handle Ellipsis correctly."""
    try:
        xref = type_to_xref('...')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_17_parse_annotation_syntax_error():
    """PRESERVE: _parse_annotation should handle syntax errors gracefully by falling back."""
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'test'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('invalid syntax [', env)
        # Should fall back to type_to_xref path
        return {'fallback_used': True, 'result_length': len(result)}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_18_literal_float():
    """O03: Nitpick warning should not be triggered for Literal[3.14] when nitpicky mode is enabled.
    O03 [A vs B vs C vs D]: Different patches handle Literal[3.14] differently."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('3.14')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_19_literal_negative_number():
    """O03: Nitpick warning should not be triggered for Literal[-1] when nitpicky mode is enabled.
    O03 [C vs D]: Patch C specifically handles unary operators for negative numbers."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('-1')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


def probe_20_literal_complex():
    """O03: Nitpick warning should not be triggered for Literal[1+2j] when nitpicky mode is enabled.
    O03 [D]: Patch D handles complex numbers explicitly."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        xref = type_to_xref('1+2j')
        reftype = xref.get('reftype', '')
        return {'reftype': reftype, 'warnings': len(w)}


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
