"""
PROBES for cross-references in property's type annotations.

Each probe observes behavior without asserting. Probes are run on unchanged code
and each patch to distinguish behavioral differences.
"""

import re
import warnings
from typing import Any, Dict, List, Optional, Tuple

# We'll import sphinx modules inside each probe function to avoid dependency issues


def probe_01_property_type_annotation_parsing():
    """O03: Property method signature with -> Point return annotation should be parsed correctly."""
    # Import inside function to avoid top-level dependencies
    from sphinx.ext.autodoc import py_ext_sig_re
    
    # Test the regex parsing of property signature with return annotation
    sig = "end -> Point"
    match = py_ext_sig_re.match(sig)
    if match:
        explicit_modname, path, base, args, retann = match.groups()
        return {
            'base': base,
            'args': args,
            'retann': retann,
            'has_retann': retann is not None and retann.strip() != ''
        }
    return {'match': False}


def probe_02_python_domain_type_to_xref():
    """O03: type_to_xref should handle 'Point' as a class reference."""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    from sphinx.application import Sphinx
    
    # Create minimal mock environment context
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    xref_node = type_to_xref('Point', env)
    
    # Extract observable properties
    return {
        'reftype': getattr(xref_node, 'reftype', None),
        'reftarget': getattr(xref_node, 'reftarget', None),
        'refdomain': getattr(xref_node, 'refdomain', None),
        'children_count': len(list(xref_node.children)) if hasattr(xref_node, 'children') else 0
    }


def probe_03_parse_annotation_point_type():
    """O03: _parse_annotation should convert 'Point' to cross-reference nodes."""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    try:
        nodes_list = _parse_annotation('Point', env)
        return {
            'node_count': len(nodes_list),
            'first_node_type': type(nodes_list[0]).__name__ if nodes_list else None,
            'has_pending_xref': any('pending_xref' in str(type(n)) for n in nodes_list)
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_04_property_docstring_processing():
    """PRESERVE: Property docstrings should be processed normally without affecting cross-references."""
    from sphinx.ext.autodoc import cut_lines
    
    # Test that cut_lines works on property docstrings
    lines = ["Square's end position (bottom-right corner).", ""]
    app = None
    what = 'property'
    name = 'Square.end'
    obj = None
    options = None
    
    # Create a mock lines list that we can modify
    test_lines = lines.copy()
    try:
        # This should not raise exception and should preserve content structure
        cut_lines(0, 0, what='property')(app, what, name, obj, options, test_lines)
        return {
            'lines_after_processing': test_lines,
            'line_count': len(test_lines),
            'preserved_content': bool(test_lines and test_lines[0].strip())
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_05_autodoc_property_documenter():
    """O03: Property documenter should extract return annotation from @property methods."""
    from sphinx.ext.autodoc import py_ext_sig_re
    
    # Test parsing of property method signature
    sig = "@property\ndef end(self) -> Point:"
    # Simplified test - check if regex can handle common patterns
    # Try variations that might appear in autodoc processing
    test_cases = [
        "end -> Point",
        "end(self) -> Point",
        "end() -> Point",
        "end -> Optional[Point]"
    ]
    
    results = []
    for case in test_cases:
        match = py_ext_sig_re.match(case)
        if match:
            _, _, base, args, retann = match.groups()
            results.append({
                'input': case,
                'base': base,
                'retann': retann.strip() if retann else None,
                'parsed': True
            })
        else:
            results.append({'input': case, 'parsed': False})
    
    return {'parsing_results': results}


def probe_06_python_domain_parse_arglist():
    """O03: _parse_arglist should handle return annotations in signatures."""
    from sphinx.domains.python import _parse_arglist
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    try:
        # Test with a signature that has return annotation
        params = _parse_arglist('self) -> Point', env)
        return {
            'paramlist_type': type(params).__name__,
            'has_children': len(list(params.children)) > 0 if hasattr(params, 'children') else False,
            'child_types': [type(c).__name__ for c in params.children] if hasattr(params, 'children') else []
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_07_property_annotation_in_class_context():
    """O03: Property type annotation should be processed in class context with proper module/class scope."""
    from sphinx.domains.python import type_to_xref
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': 'Square'}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    try:
        xref_node = type_to_xref('Point', env)
        return {
            'ref_context_module': env.ref_context.get('py:module'),
            'ref_context_class': env.ref_context.get('py:class'),
            'reftarget': getattr(xref_node, 'reftarget', None),
            'has_conditions': any('pending_xref_condition' in str(type(c)) for c in xref_node.children) if hasattr(xref_node, 'children') else False
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_08_module_analyzer_property_annotations():
    """PRESERVE: ModuleAnalyzer should find property annotations in source code."""
    from sphinx.pycode import ModuleAnalyzer
    import io
    
    # Create minimal test source with property annotation
    source_code = '''
class Square:
    @property
    def end(self) -> Point:
        pass
'''
    
    try:
        analyzer = ModuleAnalyzer.for_string(source_code, 'test_module')
        analyzer.analyze()
        # Check if annotations were found
        annotations = getattr(analyzer, 'annotations', {})
        return {
            'annotations_found': len(annotations) > 0,
            'annotation_keys': list(annotations.keys()),
            'annotation_values': list(annotations.values())
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_09_python_domain_unqualified_names():
    """O03: python_use_unqualified_type_names should affect how Point is rendered."""
    from sphinx.domains.python import type_to_xref
    
    class MockEnvQualified:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    class MockEnvQualifiedFalse:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        env_true = MockEnvQualified()
        env_false = MockEnvQualifiedFalse()
        
        xref_true = type_to_xref('test_module.Point', env_true)
        xref_false = type_to_xref('test_module.Point', env_false)
        
        return {
            'unqualified_enabled': env_true.config.python_use_unqualified_type_names,
            'unqualified_disabled': env_false.config.python_use_unqualified_type_names,
            'xref_true_children_count': len(list(xref_true.children)) if hasattr(xref_true, 'children') else 0,
            'xref_false_children_count': len(list(xref_false.children)) if hasattr(xref_false, 'children') else 0
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_10_property_with_optional_annotation():
    """O03: Property with Optional[Point] annotation should be handled."""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    try:
        nodes_list = _parse_annotation('Optional[Point]', env)
        return {
            'node_count': len(nodes_list),
            'contains_brackets': any('[' in str(n) or ']' in str(n) for n in nodes_list),
            'has_point_ref': any('Point' in str(n) for n in nodes_list)
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_11_autodoc_signature_extraction():
    """PRESERVE: Autodoc should extract signatures from property methods correctly."""
    from sphinx.ext.autodoc import py_ext_sig_re
    
    # Test various property signature formats that should be handled
    test_signatures = [
        "end -> Point",
        "end(self) -> Point",
        "end() -> Point",
        "end: Point",  # attribute style
        "end: Optional[Point]"
    ]
    
    results = []
    for sig in test_signatures:
        match = py_ext_sig_re.match(sig)
        if match:
            explicit_modname, path, base, args, retann = match.groups()
            results.append({
                'signature': sig,
                'base': base,
                'retann': retann.strip() if retann else None,
                'success': True
            })
        else:
            results.append({'signature': sig, 'success': False})
    
    return {'signature_parsing': results}


def probe_12_python_domain_parse_annotation_syntax_error():
    """O03: _parse_annotation should fall back gracefully on syntax errors."""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    try:
        # Test with invalid syntax that should trigger fallback
        nodes_list = _parse_annotation('Point<invalid>', env)
        return {
            'fallback_used': True,
            'node_count': len(nodes_list),
            'first_node_type': type(nodes_list[0]).__name__ if nodes_list else None
        }
    except Exception as e:
        # If it raises, that's also an observation
        return {'error_raised': str(type(e).__name__)}


def probe_13_property_inheritance_context():
    """O03: Property in inherited class should maintain correct cross-reference context."""
    from sphinx.domains.python import type_to_xref
    
    class MockEnv:
        def __init__(self, module_name, class_name):
            self.ref_context = {'py:module': module_name, 'py:class': class_name}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    try:
        # Test in different contexts
        env_square = MockEnv('test_module', 'Square')
        env_rectangle = MockEnv('test_module', 'Rectangle')
        
        xref_square = type_to_xref('Point', env_square)
        xref_rectangle = type_to_xref('Point', env_rectangle)
        
        return {
            'square_context_class': env_square.ref_context.get('py:class'),
            'rectangle_context_class': env_rectangle.ref_context.get('py:class'),
            'square_xref_target': getattr(xref_square, 'reftarget', None),
            'rectangle_xref_target': getattr(xref_rectangle, 'reftarget', None)
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_14_autodoc_property_return_annotation_extraction():
    """O03: Autodoc should extract return annotation from property methods."""
    from sphinx.ext.autodoc import py_ext_sig_re
    
    # Test the exact pattern used in autodoc for property methods
    # In practice, autodoc might generate signatures like "end() -> Point" for properties
    test_patterns = [
        "end() -> Point",
        "end -> Point",
        "end(self) -> Point",
        "end: Point"
    ]
    
    results = []
    for pattern in test_patterns:
        match = py_ext_sig_re.match(pattern)
        if match:
            _, _, base, args, retann = match.groups()
            results.append({
                'pattern': pattern,
                'base_name': base,
                'return_annotation': retann.strip() if retann else None,
                'has_return_annotation': bool(retann and retann.strip())
            })
        else:
            results.append({'pattern': pattern, 'match_failed': True})
    
    return {'property_signature_extraction': results}


def probe_15_python_domain_nested_type_annotation():
    """O03: Nested type annotations like List[Point] should be handled."""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    try:
        nodes_list = _parse_annotation('List[Point]', env)
        return {
            'node_count': len(nodes_list),
            'contains_list_bracket': any('[' in str(n) or ']' in str(n) for n in nodes_list),
            'contains_point': any('Point' in str(n) for n in nodes_list)
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_16_autodoc_property_with_no_annotation():
    """PRESERVE: Property without type annotation should not break processing."""
    from sphinx.ext.autodoc import py_ext_sig_re
    
    # Test property without return annotation
    test_cases = [
        "end",
        "end()",
        "end(self)"
    ]
    
    results = []
    for case in test_cases:
        match = py_ext_sig_re.match(case)
        if match:
            _, _, base, args, retann = match.groups()
            results.append({
                'case': case,
                'base': base,
                'retann': retann,
                'has_retann': retann is not None
            })
        else:
            results.append({'case': case, 'match_failed': True})
    
    return {'no_annotation_cases': results}


def probe_17_python_domain_type_to_xref_none_handling():
    """PRESERVE: type_to_xref should handle 'None' correctly as special case."""
    from sphinx.domains.python import type_to_xref
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        xref_none = type_to_xref('None', env)
        xref_point = type_to_xref('Point', env)
        
        return {
            'none_reftype': getattr(xref_none, 'reftype', None),
            'point_reftype': getattr(xref_point, 'reftype', None),
            'none_target': getattr(xref_none, 'reftarget', None),
            'point_target': getattr(xref_point, 'reftarget', None)
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_18_property_docstring_separation():
    """PRESERVE: Docstring separation should work for property docstrings."""
    from sphinx.util.docstrings import prepare_docstring
    
    # Test docstring preparation on property docstring
    docstring = """Square's end position (bottom-right corner)."""
    
    try:
        prepared = prepare_docstring(docstring)
        return {
            'prepared_lines': prepared,
            'line_count': len(prepared),
            'first_line': prepared[0] if prepared else None,
            'ends_with_empty': prepared[-1] == '' if prepared else False
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_19_autodoc_property_signature_parsing_edge_cases():
    """O03: Edge cases in property signature parsing should be handled consistently."""
    from sphinx.ext.autodoc import py_ext_sig_re
    
    # Test edge cases that might break parsing
    edge_cases = [
        "end -> Point | None",
        "end() -> Optional[Point]",
        "end -> 'Point'",  # quoted
        "end -> typing.Optional[Point]"
    ]
    
    results = []
    for case in edge_cases:
        match = py_ext_sig_re.match(case)
        if match:
            _, _, base, args, retann = match.groups()
            results.append({
                'case': case,
                'base': base,
                'retann': retann.strip() if retann else None,
                'success': True
            })
        else:
            results.append({'case': case, 'success': False})
    
    return {'edge_case_parsing': results}


def probe_20_python_domain_annotation_parsing_ast_fallback():
    """O03: _parse_annotation should use AST parsing when possible, fallback to text."""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
            self.config = Config({'python_use_unqualified_type_names': False})
    
    env = MockEnv()
    try:
        # Test with valid Python syntax
        nodes_valid = _parse_annotation('Point', env)
        
        # Test with invalid syntax that should trigger fallback
        nodes_invalid = _parse_annotation('Point<invalid>', env)
        
        return {
            'valid_nodes_count': len(nodes_valid),
            'invalid_nodes_count': len(nodes_invalid),
            'both_use_same_method': type(nodes_valid) == type(nodes_invalid)
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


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
