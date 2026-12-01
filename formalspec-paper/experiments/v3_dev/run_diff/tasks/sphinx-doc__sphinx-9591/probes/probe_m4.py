def probe_01_property_type_annotation_crossref():
    """O01: Property return type annotation should be cross-referenced when autodoc_typehints != 'none'.
    O04: Cross-references should link to documented classes using same mechanism as other cross-referenced types.
    [A vs B vs D]: These patches modify PyProperty to use _parse_annotation for type rendering, while C does not.
    """
    from sphinx.domains.python import PyProperty, _parse_annotation
    from sphinx.environment import BuildEnvironment
    from sphinx.util.docutils import SphinxDirective
    from docutils.statemachine import StringList
    from docutils import nodes
    
    # Mock minimal environment and directive
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    # Test with 'Point' type - should produce pending_xref nodes for cross-referencing
    try:
        result = _parse_annotation('Point', env)
        # Check if result contains pending_xref nodes (cross-reference capability)
        has_pending_xref = any(isinstance(node, nodes.pending_xref) for node in result)
        return {'has_pending_xref': has_pending_xref, 'node_count': len(result)}
    except Exception as e:
        return {'error': str(e), 'type': 'parse_annotation'}


def probe_02_property_directive_header_type_processing():
    """O02: PropertyDocumenter.add_directive_header should use same type annotation processing logic as MethodDocumenter.
    [C]: This patch changes PropertyDocumenter to use restify() instead of stringify_typehint().
    A/B/D do not touch PropertyDocumenter.add_directive_header.
    """
    from sphinx.ext.autodoc import PropertyDocumenter
    from sphinx.util.typing import restify, stringify_typehint
    
    # Get the method that processes return annotations
    # In unchanged code, it uses stringify_typehint; patch C changes to restify
    # We can't call add_directive_header directly without full setup, but we can check behavior differences
    # between restify and stringify_typehint on a sample type
    sample_type = 'Point'
    
    try:
        restify_result = restify(sample_type)
        stringify_result = stringify_typehint(sample_type)
        return {
            'restify_result': restify_result,
            'stringify_result': stringify_result,
            'are_equal': restify_result == stringify_result,
            'restify_contains_point': 'Point' in restify_result if isinstance(restify_result, str) else False
        }
    except Exception as e:
        return {'error': str(e), 'type': 'type_processing_comparison'}


def probe_03_autodoc_typehints_none_preservation():
    """PRESERVE: Existing behavior must be preserved when autodoc_typehints is 'none'.
    O03: Behavior preserved for autodoc_typehints='none' or no return annotation.
    [C]: Patch C changes PropertyDocumenter to use restify, but should still respect autodoc_typehints setting.
    """
    from sphinx.ext.autodoc import PropertyDocumenter
    from sphinx.util.typing import restify, stringify_typehint
    
    # Test that when autodoc_typehints is 'none', no type processing occurs
    # We can't run full documenter without environment, so test the underlying functions' behavior
    # with None/empty inputs that would occur in that path
    try:
        # Test with empty annotation (should not crash)
        restify_empty = restify(None)
        stringify_empty = stringify_typehint(None)
        return {
            'restify_none': restify_empty,
            'stringify_none': stringify_empty,
            'both_handle_none': restify_empty is not None and stringify_empty is not None
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_handling'}


def probe_04_property_type_annotation_with_optional():
    """O01: Property return type annotation should be cross-referenced.
    [A vs B vs D]: These patches use _parse_annotation which handles Optional[Point] correctly.
    C does not change property type annotation handling.
    """
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test Optional[Point] - should handle generics
        result = _parse_annotation('Optional[Point]', env)
        text_nodes = [n for n in result if hasattr(n, 'astext')]
        return {
            'node_count': len(result),
            'text_content': [n.astext() if hasattr(n, 'astext') else str(type(n)) for n in result],
            'contains_point_ref': any('Point' in (n.astext() if hasattr(n, 'astext') else str(n)) for n in result)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'optional_annotation'}


def probe_05_property_type_annotation_invalid_syntax():
    """O05: Should not break existing behavior for invalid type annotations; error handling same as current code.
    [A vs B vs D]: These patches use _parse_annotation which has its own error handling (returns type_to_xref).
    C does not change this path.
    """
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test invalid syntax - should fall back gracefully
        result = _parse_annotation('Point<', env)  # Invalid syntax
        return {
            'result_type': type(result).__name__,
            'result_length': len(result) if hasattr(result, '__len__') else None,
            'fallback_used': len(result) == 1 and 'Point<' in str(result[0]) if hasattr(result, '__getitem__') else False
        }
    except Exception as e:
        return {'error': str(e), 'type': 'invalid_syntax_handling'}


def probe_06_method_documenter_vs_property_documenter():
    """O02: PropertyDocumenter should use same type annotation processing logic as MethodDocumenter.
    Compare how MethodDocumenter currently handles types vs what PropertyDocumenter does.
    [C]: Patch C makes PropertyDocumenter use restify like MethodDocumenter likely does.
    """
    from sphinx.ext.autodoc import MethodDocumenter, PropertyDocumenter
    from sphinx.util.typing import restify, stringify_typehint
    
    # MethodDocumenter in current code uses restify for type hints (based on similar patterns in other documenters)
    # PropertyDocumenter currently uses stringify_typehint (before patch C)
    sample_type = 'List[Point]'
    
    try:
        method_style = restify(sample_type)
        property_style_before_c = stringify_typehint(sample_type)
        property_style_after_c = restify(sample_type)  # What patch C would do
        
        return {
            'method_restify': method_style,
            'property_stringify': property_style_before_c,
            'property_restify': property_style_after_c,
            'method_vs_property_diff': method_style != property_style_before_c,
            'c_patch_effective': property_style_after_c == method_style
        }
    except Exception as e:
        return {'error': str(e), 'type': 'method_vs_property_comparison'}


def probe_07_property_type_annotation_nested_class():
    """O04: Cross-references should link to documented classes using same mechanism.
    [A vs B vs D]: These patches use _parse_annotation which supports nested classes like module.Point.
    """
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test fully qualified name
        result = _parse_annotation('mymodule.Point', env)
        return {
            'node_count': len(result),
            'has_module_dot': any('mymodule.Point' in (n.astext() if hasattr(n, 'astext') else str(n)) for n in result),
            'nodes': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(e), 'type': 'nested_class_annotation'}


def probe_08_property_type_annotation_union():
    """O01: Property return type annotation should be cross-referenced.
    [A vs B vs D]: These patches use _parse_annotation which handles Union types.
    """
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test Union[Point, None]
        result = _parse_annotation('Union[Point, None]', env)
        return {
            'node_count': len(result),
            'contains_point': any('Point' in (n.astext() if hasattr(n, 'astext') else str(n)) for n in result),
            'contains_none': any('None' in (n.astext() if hasattr(n, 'astext') else str(n)) for n in result)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'union_annotation'}


def probe_09_property_documenter_no_return_annotation():
    """PRESERVE: Existing behavior must be preserved when no return annotation is present.
    O03: Behavior preserved for cases with no return annotation.
    [C]: Patch C changes the processing but should skip when no annotation exists.
    """
    from sphinx.ext.autodoc import PropertyDocumenter
    from inspect import Parameter
    
    # Test behavior when signature.return_annotation is Parameter.empty
    # This should not attempt type processing
    try:
        # Simulate the condition where no return annotation exists
        from sphinx.util.typing import restify, stringify_typehint
        # Check that both functions handle empty annotation safely
        restify_empty = restify(Parameter.empty)
        stringify_empty = stringify_typehint(Parameter.empty)
        return {
            'restify_empty_handled': restify_empty is not None,
            'stringify_empty_handled': stringify_empty is not None,
            'both_safe': restify_empty is not None and stringify_empty is not None
        }
    except Exception as e:
        return {'error': str(e), 'type': 'no_annotation_handling'}


def probe_10_property_type_annotation_builtin_types():
    """O04: Cross-references should link to documented classes using same mechanism.
    Built-in types like 'int', 'str' should not be cross-referenced (should use 'obj' role).
    [A vs B vs D]: _parse_annotation handles built-ins differently than user-defined classes.
    """
    from sphinx.domains.python import _parse_annotation, type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test built-in type
        result_int = _parse_annotation('int', env)
        result_str = _parse_annotation('str', env)
        
        # Check if they use obj role (not class role) for built-ins
        int_nodes = [n for n in result_int if hasattr(n, 'attributes') and 'reftype' in n.attributes]
        str_nodes = [n for n in result_str if hasattr(n, 'attributes') and 'reftype' in n.attributes]
        
        return {
            'int_node_count': len(result_int),
            'str_node_count': len(result_str),
            'int_has_reftype': len(int_nodes) > 0,
            'str_has_reftype': len(str_nodes) > 0
        }
    except Exception as e:
        return {'error': str(e), 'type': 'builtin_type_handling'}


def probe_11_property_type_annotation_none_literal():
    """O05: Should not break existing behavior for properties with invalid type annotations.
    'None' is special-cased in type_to_xref to use 'obj' role.
    [A vs B vs D]: These patches go through type_to_xref which handles 'None' specially.
    """
    from sphinx.domains.python import _parse_annotation, type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test 'None' literal
        result = _parse_annotation('None', env)
        return {
            'node_count': len(result),
            'nodes': [type(n).__name__ for n in result],
            'contains_text': any(hasattr(n, 'astext') for n in result)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_literal_handling'}


def probe_12_property_type_annotation_complex_generic():
    """O01: Property return type annotation should be cross-referenced.
    [A vs B vs D]: These patches use _parse_annotation which handles complex generics.
    """
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': None}
            class MockConfig:
                python_use_unqualified_type_names = False
            self.config = MockConfig()
    
    env = MockEnv()
    
    try:
        # Test complex generic: Dict[str, List[Point]]
        result = _parse_annotation('Dict[str, List[Point]]', env)
        return {
            'node_count': len(result),
            'contains_point': any('Point' in (n.astext() if hasattr(n, 'astext') else str(n)) for n in result),
            'structure': [type(n).__name__ for n in result]
        }
    except Exception as e:
        return {'error': str(e), 'type': 'complex_generic_annotation'}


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
