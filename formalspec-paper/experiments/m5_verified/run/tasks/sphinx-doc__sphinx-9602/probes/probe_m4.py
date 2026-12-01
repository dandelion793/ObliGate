"""
PROBES for the Literal annotation nitpick issue.

Each probe observes behavior without asserting. Probes are run on unchanged code
and each patch to distinguish behavioral differences.
"""

def probe_01_literal_true_annotation():
    """O03: Literal[True] in type annotation should not trigger nitpick warning as py:class"""
    # Import inside function to avoid import errors if modules don't exist yet
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    # Create minimal mock environment
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # Parse Literal[True] annotation
    try:
        result = _parse_annotation("Literal[True]", env)
        # Return the types of nodes generated - we care about whether it creates class refs
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_02_literal_false_annotation():
    """O03: Literal[False] in type annotation should not trigger nitpick warning as py:class"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[False]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_03_literal_string_annotation():
    """O03: Literal['value'] in type annotation should not trigger nitpick warning as py:class"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal['test']", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_04_literal_int_annotation():
    """O03: Literal[42] in type annotation should not trigger nitpick warning as py:class"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[42]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_05_literal_multiple_values():
    """O03: Literal[True, False] in type annotation should not trigger nitpick warning as py:class"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[True, False]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_06_literal_nested_in_union():
    """O03: Union[Literal[True], str] should handle Literal correctly without nitpick errors"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Union[Literal[True], str]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_07_literal_with_module_prefix():
    """O03: typing.Literal[True] should be handled correctly (not treated as class)"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("typing.Literal[True]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_08_literal_none_annotation():
    """O03: Literal[None] should not trigger nitpick warning as py:class"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[None]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_09_literal_empty_brackets():
    """PRESERVE: Empty Literal[] should be handled gracefully (existing behavior)"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_10_literal_invalid_syntax():
    """PRESERVE: Invalid literal syntax should raise SyntaxError (existing behavior)"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[", env)
        return {"success": True, "result_length": len(result)}
    except SyntaxError as e:
        return {"error": "SyntaxError", "message": str(e)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_11_literal_with_complex_expression():
    """PRESERVE: Complex expressions in Literal should be handled as strings (existing behavior)"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[1 + 2]", env)
        node_types = [type(node).__name__ for node in result]
        return {"node_types": node_types, "result_length": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_12_literal_in_function_signature():
    """O03: Literal used in function signature parsing should not cause nitpick issues"""
    # Test the full path through autodoc and python domain
    from sphinx.domains.python import _parse_arglist
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        # Simulate parsing a function signature with Literal annotation
        result = _parse_arglist("x: Literal[True]", env)
        # Check if result contains pending_xref nodes with reftype='class'
        xref_nodes = []
        for node in result.traverse():
            if hasattr(node, 'reftype'):
                xref_nodes.append({"reftype": node.reftype, "reftarget": getattr(node, 'reftarget', '')})
        return {"xref_nodes": xref_nodes, "result_type": type(result).__name__}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_13_literal_with_dot_notation():
    """O03: typing.Literal[True] should be parsed without creating class references for True"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("typing.Literal[True]", env)
        # Look for pending_xref nodes with reftype='class' that target 'True'
        class_refs_to_true = 0
        for node in result:
            if hasattr(node, 'reftype') and node.reftype == 'class':
                if hasattr(node, 'reftarget') and node.reftarget == 'True':
                    class_refs_to_true += 1
        return {"class_refs_to_true": class_refs_to_true, "total_nodes": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_14_literal_boolean_values():
    """O03: Literal[True] and Literal[False] should be treated identically"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        true_result = _parse_annotation("Literal[True]", env)
        false_result = _parse_annotation("Literal[False]", env)
        
        true_class_refs = sum(1 for node in true_result if hasattr(node, 'reftype') and node.reftype == 'class')
        false_class_refs = sum(1 for node in false_result if hasattr(node, 'reftype') and node.reftype == 'class')
        
        return {
            "true_class_refs": true_class_refs,
            "false_class_refs": false_class_refs,
            "true_length": len(true_result),
            "false_length": len(false_result)
        }
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_15_literal_string_quoted():
    """O03: Literal['string'] with quoted string should not create class references"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal['hello']", env)
        class_refs = sum(1 for node in result if hasattr(node, 'reftype') and node.reftype == 'class')
        return {"class_refs": class_refs, "total_nodes": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_16_literal_nested_subscript():
    """O03: Nested subscripts like Literal[Literal[True]] should be handled"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[Literal[True]]", env)
        class_refs = sum(1 for node in result if hasattr(node, 'reftype') and node.reftype == 'class')
        return {"class_refs": class_refs, "total_nodes": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_17_literal_with_ellipsis():
    """O03: Literal[...] should not create class references"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[...]", env)
        class_refs = sum(1 for node in result if hasattr(node, 'reftype') and node.reftype == 'class')
        return {"class_refs": class_refs, "total_nodes": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_18_literal_mixed_types():
    """O03: Literal with mixed types like Literal[1, 'a', True] should be handled"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[1, 'a', True]", env)
        class_refs = sum(1 for node in result if hasattr(node, 'reftype') and node.reftype == 'class')
        return {"class_refs": class_refs, "total_nodes": len(result)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_19_literal_in_return_annotation():
    """O03: Literal in return annotation should not trigger nitpick warnings"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        result = _parse_annotation("Literal[True]", env)
        # Check if any Text nodes contain 'True' and are wrapped in type_to_xref
        text_nodes = [node for node in result if isinstance(node, str) or hasattr(node, 'astext')]
        return {"result_length": len(result), "text_nodes_count": len(text_nodes)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


def probe_20_literal_with_backslash_escape():
    """PRESERVE: Escaped brackets in annotations should be handled gracefully"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    try:
        # This should fail with SyntaxError but not with nitpick-related errors
        result = _parse_annotation(r"Literal\[True\]", env)
        return {"success": True, "result_length": len(result)}
    except SyntaxError as e:
        return {"error": "SyntaxError", "message": str(e)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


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
