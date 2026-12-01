"""
PROBES for union types specification using | (vertical bar/pipe)
Each probe observes; it never asserts.
"""

import ast
import sys
from typing import Any, Dict, List, Optional

def probe_01_union_in_google_docstring() -> Dict[str, Any]:
    """O01: Support union types specification using | in Google-style docstrings
    
    Tests parsing of ':type text: bytes | str' in GoogleDocstring
    """
    try:
        from sphinx.ext.napoleon.docstring import GoogleDocstring
        from sphinx.config import Config
        from sphinx.application import Sphinx
        
        # Create minimal config and app objects
        config = Config()
        app = Sphinx('', '', '', '', 'html')
        app.config = config
        
        docstring_lines = [
            "Bar",
            "",
            ":param text: a text",
            ":type text: bytes | str"
        ]
        
        # Try to create GoogleDocstring instance
        docstring = GoogleDocstring(docstring_lines, config, app, 'function', 'foo', None, {})
        result_lines = docstring.lines()
        
        # Return observed behavior - whether the type line was processed
        type_line_found = any('bytes | str' in line or 'bytes|str' in line for line in result_lines)
        return {
            'has_type_line': type_line_found,
            'result_lines_count': len(result_lines),
            'lines_containing_pipe': [line for line in result_lines if '|' in line]
        }
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_02_union_in_numpy_docstring() -> Dict[str, Any]:
    """O01: Support union types specification using | in NumPy-style docstrings
    
    Tests parsing of 'text : bytes | str' in NumpyDocstring
    """
    try:
        from sphinx.ext.napoleon.docstring import NumpyDocstring
        from sphinx.config import Config
        from sphinx.application import Sphinx
        
        config = Config()
        app = Sphinx('', '', '', '', 'html')
        app.config = config
        
        docstring_lines = [
            "Bar",
            "",
            "Parameters",
            "----------",
            "text : bytes | str",
            "    a text"
        ]
        
        docstring = NumpyDocstring(docstring_lines, config, app, 'function', 'foo', None, {})
        result_lines = docstring.lines()
        
        return {
            'result_lines_count': len(result_lines),
            'pipe_in_result': any('|' in line for line in result_lines),
            'lines_with_bytes_str': [line for line in result_lines if 'bytes' in line and 'str' in line]
        }
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_03_union_annotation_parsing() -> Dict[str, Any]:
    """O01: Support union types in annotation parsing via _parse_annotation
    
    Tests direct call to _parse_annotation with 'bytes | str'
    """
    try:
        from sphinx.domains.python import _parse_annotation
        from sphinx.environment import BuildEnvironment
        
        # Create minimal env object
        class MockEnv:
            def __init__(self):
                self.ref_context = {'py:module': 'test', 'py:class': None}
            @property
            def config(self):
                return MockConfig()
        
        class MockConfig:
            python_use_unqualified_type_names = True
        
        env = MockEnv()
        
        result = _parse_annotation('bytes | str', env)
        
        # Convert result to observable data
        if hasattr(result, '__iter__') and not isinstance(result, (str, bytes)):
            result_list = []
            for node in result:
                if hasattr(node, 'astext'):
                    result_list.append(node.astext())
                elif hasattr(node, 'rawsource'):
                    result_list.append(str(node.rawsource))
                else:
                    result_list.append(str(node))
            return {'parsed_nodes': result_list, 'node_count': len(result_list)}
        else:
            return {'parsed_result': str(result), 'type': type(result).__name__}
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_04_union_ast_parsing() -> Dict[str, Any]:
    """O01: Support union types in AST parsing via ast_parse
    
    Tests whether 'bytes | str' can be parsed as valid Python AST
    """
    try:
        from sphinx.pycode.ast import parse as ast_parse
        from sphinx.domains.python import _parse_annotation
        
        # Test basic AST parsing of union expression
        try:
            tree = ast_parse('bytes | str')
            # Check if it's a BinOp with BitOr
            is_binop = isinstance(tree.body[0].value, ast.BinOp) if hasattr(tree, 'body') else False
            op_type = type(tree.body[0].value.op).__name__ if is_binop else None
            return {
                'ast_parsed': True,
                'is_binop': is_binop,
                'op_type': op_type,
                'tree_repr': repr(tree)
            }
        except SyntaxError:
            return {'ast_parsed': False, 'syntax_error': True}
    except ImportError:
        return {'error': 'sphinx.pycode.ast not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_05_union_in_type_to_xref() -> Dict[str, Any]:
    """O01: Support union types in type_to_xref conversion
    
    Tests conversion of 'bytes | str' to cross-reference nodes
    """
    try:
        from sphinx.domains.python import type_to_xref
        from sphinx.environment import BuildEnvironment
        
        class MockEnv:
            def __init__(self):
                self.ref_context = {'py:module': 'test', 'py:class': None}
            @property
            def config(self):
                return MockConfig()
        
        class MockConfig:
            python_use_unqualified_type_names = True
        
        env = MockEnv()
        
        result = type_to_xref('bytes | str', env)
        
        return {
            'result_type': type(result).__name__,
            'has_children': hasattr(result, 'children') and len(result.children()) > 0,
            'text_content': getattr(result, 'astext', lambda: '')()
        }
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_06_union_in_restify() -> Dict[str, Any]:
    """O01: Support union types in restify function
    
    Tests restify('bytes | str') conversion to reST
    """
    try:
        from sphinx.util.typing import restify
        
        # Try to restify union string
        result = restify('bytes | str')
        
        return {
            'restified': result,
            'contains_pipe': '|' in result,
            'contains_bytes': 'bytes' in result,
            'contains_str': 'str' in result
        }
    except ImportError:
        return {'error': 'sphinx.util.typing not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_07_union_in_stringify() -> Dict[str, Any]:
    """O01: Support union types in stringify function
    
    Tests stringify('bytes | str') conversion to string representation
    """
    try:
        from sphinx.util.typing import stringify
        
        result = stringify('bytes | str')
        
        return {
            'stringified': result,
            'original_input': 'bytes | str',
            'length': len(result),
            'pipe_in_output': '|' in result
        }
    except ImportError:
        return {'error': 'sphinx.util.typing not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_08_empty_union() -> Dict[str, Any]:
    """O01: Edge case - empty union specification
    
    Tests behavior with malformed union like '| str' or 'bytes |'
    """
    try:
        from sphinx.domains.python import _parse_annotation
        from sphinx.environment import BuildEnvironment
        
        class MockEnv:
            def __init__(self):
                self.ref_context = {'py:module': 'test', 'py:class': None}
            @property
            def config(self):
                return MockConfig()
        
        class MockConfig:
            python_use_unqualified_type_names = True
        
        env = MockEnv()
        
        results = {}
        for test_input in ['| str', 'bytes |', ' | ', '']:
            try:
                result = _parse_annotation(test_input, env)
                results[test_input] = {'success': True, 'result_type': type(result).__name__}
            except Exception as e:
                results[test_input] = {'success': False, 'error': str(e)}
        
        return {'test_cases': results}
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_09_nested_union() -> Dict[str, Any]:
    """O01: Edge case - nested union types
    
    Tests behavior with 'bytes | str | int' and '(bytes | str) | int'
    """
    try:
        from sphinx.domains.python import _parse_annotation
        from sphinx.environment import BuildEnvironment
        
        class MockEnv:
            def __init__(self):
                self.ref_context = {'py:module': 'test', 'py:class': None}
            @property
            def config(self):
                return MockConfig()
        
        class MockConfig:
            python_use_unqualified_type_names = True
        
        env = MockEnv()
        
        results = {}
        for test_input in ['bytes | str | int', 'List[bytes | str]', 'Dict[str, bytes | str]']:
            try:
                result = _parse_annotation(test_input, env)
                results[test_input] = {
                    'success': True, 
                    'node_count': len(result) if hasattr(result, '__len__') else 1
                }
            except Exception as e:
                results[test_input] = {'success': False, 'error': str(e)}
        
        return {'test_cases': results}
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_10_union_with_none() -> Dict[str, Any]:
    """O01: Edge case - union with None (Optional pattern)
    
    Tests behavior with 'bytes | None' and 'str | None'
    """
    try:
        from sphinx.util.typing import restify, stringify
        
        results = {}
        for test_input in ['bytes | None', 'str | None', 'int | None | str']:
            try:
                rest_result = restify(test_input)
                string_result = stringify(test_input)
                results[test_input] = {
                    'restify_success': True,
                    'stringify_success': True,
                    'restify_result': rest_result,
                    'stringify_result': string_result
                }
            except Exception as e:
                results[test_input] = {'success': False, 'error': str(e)}
        
        return {'test_cases': results}
    except ImportError:
        return {'error': 'sphinx.util.typing not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_11_preserve_basic_types() -> Dict[str, Any]:
    """PRESERVE: Basic type parsing should remain unchanged
    
    Tests that simple types like 'str', 'int', 'list' still work as before
    """
    try:
        from sphinx.domains.python import _parse_annotation
        from sphinx.environment import BuildEnvironment
        
        class MockEnv:
            def __init__(self):
                self.ref_context = {'py:module': 'test', 'py:class': None}
            @property
            def config(self):
                return MockConfig()
        
        class MockConfig:
            python_use_unqualified_type_names = True
        
        env = MockEnv()
        
        basic_types = ['str', 'int', 'list', 'dict', 'None']
        results = {}
        for t in basic_types:
            try:
                result = _parse_annotation(t, env)
                results[t] = {'success': True, 'node_count': len(result) if hasattr(result, '__len__') else 1}
            except Exception as e:
                results[t] = {'success': False, 'error': str(e)}
        
        return {'basic_types': results}
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_12_preserve_complex_types() -> Dict[str, Any]:
    """PRESERVE: Complex type parsing should remain unchanged
    
    Tests that complex types like 'List[str]', 'Dict[str, int]' still work
    """
    try:
        from sphinx.domains.python import _parse_annotation
        from sphinx.environment import BuildEnvironment
        
        class MockEnv:
            def __init__(self):
                self.ref_context = {'py:module': 'test', 'py:class': None}
            @property
            def config(self):
                return MockConfig()
        
        class MockConfig:
            python_use_unqualified_type_names = True
        
        env = MockEnv()
        
        complex_types = ['List[str]', 'Dict[str, int]', 'Optional[str]', 'Union[str, int]']
        results = {}
        for t in complex_types:
            try:
                result = _parse_annotation(t, env)
                results[t] = {'success': True, 'node_count': len(result) if hasattr(result, '__len__') else 1}
            except Exception as e:
                results[t] = {'success': False, 'error': str(e)}
        
        return {'complex_types': results}
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_13_preserve_google_param_parsing() -> Dict[str, Any]:
    """PRESERVE: Google-style param parsing should remain unchanged
    
    Tests that standard ':param name: description' without type works
    """
    try:
        from sphinx.ext.napoleon.docstring import GoogleDocstring
        from sphinx.config import Config
        from sphinx.application import Sphinx
        
        config = Config()
        app = Sphinx('', '', '', '', 'html')
        app.config = config
        
        docstring_lines = [
            "Bar",
            "",
            ":param text: a text"
        ]
        
        docstring = GoogleDocstring(docstring_lines, config, app, 'function', 'foo', None, {})
        result_lines = docstring.lines()
        
        return {
            'param_only_parsed': any(':param text:' in line for line in result_lines),
            'result_lines_count': len(result_lines),
            'no_type_in_result': all('type' not in line.lower() for line in result_lines)
        }
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_14_union_in_pytypedfield() -> Dict[str, Any]:
    """O01: Support union types in PyTypedField processing
    
    Tests whether PyTypedField can handle union type strings
    """
    try:
        from sphinx.domains.python import PyTypedField
        
        # Create a PyTypedField instance
        field = PyTypedField(
            'parameter', 
            label='Parameters',
            names=('param', 'parameter'),
            typerolename='class',
            typenames=('paramtype',)
        )
        
        # Test basic field attributes
        return {
            'field_created': True,
            'field_name': field.name,
            'field_label': field.label,
            'has_typerolename': hasattr(field, 'typerolename'),
            'typerolename': getattr(field, 'typerolename', None)
        }
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_15_union_in_napoleon_config() -> Dict[str, Any]:
    """O01: Napoleon configuration should support union types
    
    Tests that napoleon configuration values are accessible
    """
    try:
        from sphinx.ext.napoleon import Config
        
        config = Config()
        
        # Check if config has expected attributes
        return {
            'config_has_attr_annotations': hasattr(config, 'napoleon_attr_annotations'),
            'config_has_preprocess_types': hasattr(config, 'napoleon_preprocess_types'),
            'attr_annotations_default': getattr(config, 'napoleon_attr_annotations', None),
            'preprocess_types_default': getattr(config, 'napoleon_preprocess_types', None)
        }
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_16_union_in_setup_function() -> Dict[str, Any]:
    """O01: Setup function should handle union types in extension registration
    
    Tests basic setup function structure
    """
    try:
        from sphinx.ext.napoleon import setup
        from sphinx.application import Sphinx
        
        # Create minimal app object
        app = Sphinx('', '', '', '', 'html')
        
        # Call setup with minimal args
        result = setup(app)
        
        return {
            'setup_called': True,
            'result_keys': list(result.keys()) if isinstance(result, dict) else [],
            'has_version': 'version' in result if isinstance(result, dict) else False,
            'has_parallel_safe': 'parallel_read_safe' in result if isinstance(result, dict) else False
        }
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_17_union_in_process_docstring() -> Dict[str, Any]:
    """O01: _process_docstring should handle union types in docstring processing
    
    Tests basic _process_docstring function signature
    """
    try:
        from sphinx.ext.napoleon import _process_docstring
        from sphinx.application import Sphinx
        
        # Create minimal objects
        app = Sphinx('', '', '', '', 'html')
        app.config = type('Config', (), {'napoleon_google_docstring': True, 'napoleon_numpy_docstring': False})()
        
        lines = ['"""docstring"""']
        
        # Call with minimal args
        try:
            _process_docstring(app, 'function', 'test', None, {}, lines)
            return {'process_called': True, 'lines_modified': len(lines) > 0}
        except Exception as e:
            return {'process_called': False, 'error': str(e)}
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_18_union_in_pyxrefmixin() -> Dict[str, Any]:
    """O01: PyXrefMixin should support union types in cross-referencing
    
    Tests PyXrefMixin basic functionality
    """
    try:
        from sphinx.domains.python import PyXrefMixin
        
        # Create a simple class that inherits from PyXrefMixin
        class TestClass(PyXrefMixin):
            pass
        
        instance = TestClass()
        
        return {
            'mixin_inherited': True,
            'has_make_xref': hasattr(instance, 'make_xref'),
            'has_make_xrefs': hasattr(instance, 'make_xrefs')
        }
    except ImportError:
        return {'error': 'sphinx.domains.python not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_19_union_in_field_list() -> Dict[str, Any]:
    """O01: Field list processing should handle union types
    
    Tests basic field list item regex behavior
    """
    try:
        from sphinx.util.docstrings import field_list_item_re
        
        # Test the field list regex with various inputs
        test_strings = [':param text:', ':type text: bytes | str', ':returns: bytes | str']
        matches = []
        for s in test_strings:
            match = field_list_item_re.match(s)
            matches.append({
                'string': s,
                'matched': bool(match),
                'groups': match.groups() if match else None
            })
        
        return {'field_regex_tests': matches}
    except ImportError:
        return {'error': 'sphinx.util.docstrings not available'}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_20_union_in_type_aliases() -> Dict[str, Any]:
    """O01: Type aliases configuration should work with union types
    
    Tests napoleon_type_aliases configuration option
    """
    try:
        from sphinx.ext.napoleon import Config
        
        config = Config()
        
        # Test setting type aliases
        config.napoleon_type_aliases = {'Text': 'bytes | str', 'Number': 'int | float'}
        
        return {
            'type_aliases_set': True,
            'aliases_count': len(config.napoleon_type_aliases) if config.napoleon_type_aliases else 0,
            'first_alias_key': list(config.napoleon_type_aliases.keys())[0] if config.napoleon_type_aliases else None,
            'first_alias_value': list(config.napoleon_type_aliases.values())[0] if config.napoleon_type_aliases else None
        }
    except ImportError:
        return {'error': 'sphinx.ext.napoleon not available'}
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
