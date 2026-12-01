import ast
import sys
from typing import Any, List, Optional

def probe_01_literal_true_xref_type():
    """O01: type_to_xref should use 'obj' reftype for Literal[True]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock environment
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('True', env)
    return node.get('reftype')

def probe_02_literal_false_xref_type():
    """O01: type_to_xref should use 'obj' reftype for Literal[False]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('False', env)
    return node.get('reftype')

def probe_03_literal_none_xref_type():
    """O01: type_to_xref should use 'obj' reftype for Literal[None]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('None', env)
    return node.get('reftype')

def probe_04_literal_string_xref_type():
    """O01: type_to_xref should use 'obj' reftype for Literal['string']"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref("'string'", env)
    return node.get('reftype')

def probe_05_literal_int_xref_type():
    """O01: type_to_xref should use 'obj' reftype for Literal[42]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('42', env)
    return node.get('reftype')

def probe_06_class_xref_type():
    """O02: type_to_xref should preserve 'class' reftype for regular classes"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('str', env)
    return node.get('reftype')

def probe_07_module_xref_type():
    """O02: type_to_xref should preserve 'class' reftype for modules"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('os.path', env)
    return node.get('reftype')

def probe_08_builtin_xref_type():
    """O02: type_to_xref should preserve 'class' reftype for builtins"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('int', env)
    return node.get('reftype')

def probe_09_parse_annotation_literal_true():
    """O03: _parse_annotation should not trigger nitpick warning for Literal[True]"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('Literal[True]', env)
        # Check if any pending_xref nodes have reftype='class' for literal values
        xref_nodes = []
        def collect_xrefs(node):
            if hasattr(node, 'traverse'):
                for child in node.traverse():
                    if hasattr(child, 'get') and child.get('reftype') == 'class':
                        if hasattr(child, 'astext'):
                            text = child.astext()
                            if text in ['True', 'False', 'None']:
                                xref_nodes.append(text)
        # Since result is a list of nodes, we need to check each
        for node in result:
            if hasattr(node, 'get') and node.get('reftype') == 'class':
                if hasattr(node, 'astext'):
                    text = node.astext()
                    if text in ['True', 'False', 'None']:
                        xref_nodes.append(text)
            elif hasattr(node, 'traverse'):
                for child in node.traverse():
                    if hasattr(child, 'get') and child.get('reftype') == 'class':
                        if hasattr(child, 'astext'):
                            text = child.astext()
                            if text in ['True', 'False', 'None']:
                                xref_nodes.append(text)
        return xref_nodes
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_parse_annotation_literal_string():
    """O03: _parse_annotation should not trigger nitpick warning for Literal['hello']"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation("Literal['hello']", env)
        # Check for class refs to string literals
        xref_nodes = []
        for node in result:
            if hasattr(node, 'get') and node.get('reftype') == 'class':
                if hasattr(node, 'astext'):
                    text = node.astext()
                    if "'" in text or '"' in text:
                        xref_nodes.append(text)
            elif hasattr(node, 'traverse'):
                for child in node.traverse():
                    if hasattr(child, 'get') and child.get('reftype') == 'class':
                        if hasattr(child, 'astext'):
                            text = child.astext()
                            if "'" in text or '"' in text:
                                xref_nodes.append(text)
        return xref_nodes
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_11_parse_annotation_typing_literal():
    """O04: _parse_annotation should handle typing.Literal correctly"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('typing.Literal[True]', env)
        # Look for the literal value node
        literal_values = []
        for node in result:
            if hasattr(node, 'astext'):
                text = node.astext()
                if text == 'True':
                    literal_values.append('True')
            elif hasattr(node, 'traverse'):
                for child in node.traverse():
                    if hasattr(child, 'astext'):
                        text = child.astext()
                        if text == 'True':
                            literal_values.append('True')
        return literal_values
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_12_parse_annotation_typing_extensions_literal():
    """O04: _parse_annotation should handle typing_extensions.Literal correctly"""
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    try:
        result = _parse_annotation('typing_extensions.Literal[False]', env)
        # Look for the literal value node
        literal_values = []
        for node in result:
            if hasattr(node, 'astext'):
                text = node.astext()
                if text == 'False':
                    literal_values.append('False')
            elif hasattr(node, 'traverse'):
                for child in node.traverse():
                    if hasattr(child, 'astext'):
                        text = child.astext()
                        if text == 'False':
                            literal_values.append('False')
        return literal_values
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_13_display_text_unchanged():
    """PRESERVE: type_to_xref should not change displayed text for Literal annotations"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('Literal[True]', env)
    # Get the text content - should be 'Literal[True]'
    if hasattr(node, 'astext'):
        return node.astext()
    else:
        # Try to get from children
        texts = []
        if hasattr(node, 'children'):
            for child in node.children:
                if hasattr(child, 'astext'):
                    texts.append(child.astext())
                elif isinstance(child, str):
                    texts.append(child)
        return ''.join(texts)

def probe_14_display_text_unchanged_string():
    """PRESERVE: type_to_xref should not change displayed text for string literals"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref("Literal['test']", env)
    if hasattr(node, 'astext'):
        return node.astext()
    else:
        texts = []
        if hasattr(node, 'children'):
            for child in node.children:
                if hasattr(child, 'astext'):
                    texts.append(child.astext())
        return ''.join(texts)

def probe_15_no_nitpick_for_literal_true():
    """O03: nitpick should not warn for Literal[True] when nitpicky mode enabled"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {
                'python_use_unqualified_type_names': False,
                'nitpicky': True
            })()
    
    env = MockEnv()
    # The key observation is that type_to_xref returns 'obj' reftype for literals
    # which won't trigger nitpick warnings (only 'class' reftype does)
    node = type_to_xref('True', env)
    return node.get('reftype')

def probe_16_no_nitpick_for_literal_none():
    """O03: nitpick should not warn for Literal[None] when nitpicky mode enabled"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {
                'python_use_unqualified_type_names': False,
                'nitpicky': True
            })()
    
    env = MockEnv()
    node = type_to_xref('None', env)
    return node.get('reftype')

def probe_17_literal_with_complex_expression():
    """O01: type_to_xref should handle complex literal expressions like Literal[1, 2, 3]"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    # Test with comma-separated literals - should still use 'obj' for individual values
    node = type_to_xref('1', env)
    return node.get('reftype')

def probe_18_literal_with_ellipsis():
    """O01: type_to_xref should handle Ellipsis in Literal contexts"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('...', env)
    return node.get('reftype')

def probe_19_preserve_existing_behavior_for_classes():
    """PRESERVE: type_to_xref should maintain existing behavior for non-literal classes"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('List[int]', env)
    return node.get('reftype')

def probe_20_preserve_existing_behavior_for_modules():
    """PRESERVE: type_to_xref should maintain existing behavior for module references"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    env = MockEnv()
    node = type_to_xref('sys', env)
    return node.get('reftype')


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
