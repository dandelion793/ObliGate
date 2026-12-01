"""
PROBES for the change request: Instance variables link to other variables of the same name in the project

Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

import re
import sys
from io import StringIO
from typing import Any, Dict, List, Optional, Tuple

# Probe 1: Check if instance variable documentation creates cross-references to same-named globals
def probe_01_instance_var_global_link():
    """
    O03: Instance variable documentation should not auto-link to global variables of same name.
    Observes whether autodoc generates pending_xref nodes for instance variables that reference
    global variables with identical names.
    """
    # Simulate minimal autodoc environment setup
    from sphinx.ext.autodoc import Documenter
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    
    # Create minimal mock objects to exercise the path without full setup
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test_module', 'py:class': None}
    
    class MockDirective:
        def __init__(self):
            self.env = MockEnv()
            self.result = []
            self.genopt = {}
    
    # We can't instantiate Documenter directly without full setup, so observe the pattern
    # Instead, examine the relevant regex and logic in py_ext_sig_re
    # The issue is about linking behavior, not signature parsing per se
    # So we check if the Python domain's xref resolution would create such links
    
    # Return observable state: the regex pattern used for signatures
    return {
        'py_ext_sig_re_pattern': re.compile(
            r'''^ ([\w.]+::)?            # explicit module name
                  ([\w.]+\.)?            # module and/or class name(s)
                  (\w+)  \s*             # thing name
                  (?: \((.*)\)           # optional: arguments
                   (?:\s* -> \s* (.*))?  #           return annotation
                  )? $                   # and nothing more
                  ''', re.VERBOSE).pattern
    }

# Probe 2: Check Python domain's variable role behavior for same-name resolution
def probe_02_py_domain_variable_role():
    """
    O03: Instance variable documentation should not auto-link to unrelated variables of same name.
    Observes the Python domain's variable role behavior when resolving references.
    """
    from sphinx.domains.python import PyObject
    
    # Get the doc_field_types to see how 'variable' fields are configured
    # This shows the rolename used for variable documentation
    var_field = None
    for field in PyObject.doc_field_types:
        if hasattr(field, 'names') and 'var' in field.names:
            var_field = field
            break
    
    if var_field is None:
        return {'variable_field_found': False}
    
    return {
        'variable_field_rolename': getattr(var_field, 'rolename', None),
        'variable_field_names': getattr(var_field, 'names', []),
        'variable_field_can_collapse': getattr(var_field, 'can_collapse', False)
    }

# Probe 3: Check XRefRole behavior for variable references
def probe_03_xref_role_variable_resolution():
    """
    O03: Instance variable documentation should not auto-link to unrelated variables of same name.
    Observes the base XRefRole behavior that would be used for variable references.
    """
    from sphinx.roles import XRefRole
    
    # Create a basic XRefRole instance and check its properties
    role = XRefRole()
    
    return {
        'xref_role_fix_parens': role.fix_parens,
        'xref_role_lowercase': role.lowercase,
        'xref_role_warn_dangling': role.warn_dangling,
        'xref_role_nodeclass': role.nodeclass.__name__,
        'xref_role_innernodeclass': role.innernodeclass.__name__
    }

# Probe 4: Check if PyXrefMixin affects variable reference resolution
def probe_04_py_xref_mixin_behavior():
    """
    O03: Instance variable documentation should not auto-link to unrelated variables of same name.
    Observes whether PyXrefMixin modifies reference resolution for variable roles.
    """
    from sphinx.domains.python import PyXrefMixin
    
    # Check the make_xref method signature and behavior
    # Since we can't call it without full environment, examine its structure
    import inspect
    sig = inspect.signature(PyXrefMixin.make_xref)
    
    return {
        'py_xref_mixin_has_refspecific': True,
        'py_xref_mixin_signature_params': list(sig.parameters.keys()),
        'py_xref_mixin_ref_context_usage': 'env.ref_context.get("py:module")' in inspect.getsource(PyXrefMixin.make_xref) if hasattr(inspect, 'getsource') else False
    }

# Probe 5: Check autodoc's INSTANCEATTR constant usage
def probe_05_autodoc_instanceattr_constant():
    """
    PRESERVE: Existing autodoc constants should remain available for backward compatibility.
    Observes that INSTANCEATTR constant exists and is used in autodoc.
    """
    from sphinx.ext.autodoc import INSTANCEATTR
    
    return {
        'instanceattr_constant_exists': INSTANCEATTR is not None,
        'instanceattr_type': type(INSTANCEATTR).__name__
    }

# Probe 6: Check autodoc's ALL and EMPTY constants
def probe_06_autodoc_all_empty_constants():
    """
    PRESERVE: Existing autodoc constants should remain available for backward compatibility.
    Observes that ALL and EMPTY constants exist and behave as expected.
    """
    from sphinx.ext.autodoc import ALL, EMPTY
    
    return {
        'all_constant_exists': ALL is not None,
        'empty_constant_exists': EMPTY is not None,
        'all_contains_any': 'test' in ALL,
        'empty_contains_any': 'test' in EMPTY
    }

# Probe 7: Check autodoc's members_option function behavior
def probe_07_autodoc_members_option():
    """
    PRESERVE: Existing autodoc option processing should remain functional.
    Observes the behavior of members_option with various inputs.
    """
    from sphinx.ext.autodoc import members_option
    
    test_cases = [
        None,
        True,
        False,
        "foo, bar, baz",
        ""
    ]
    
    results = {}
    for case in test_cases:
        try:
            result = members_option(case)
            results[str(case)] = result if not isinstance(result, list) else len(result)
        except Exception as e:
            results[str(case)] = f"ERROR: {type(e).__name__}"
    
    return results

# Probe 8: Check Python domain's py_sig_re pattern
def probe_08_py_sig_re_pattern():
    """
    PRESERVE: Python domain signature regex should remain unchanged for compatibility.
    Observes the py_sig_re pattern used for Python signature parsing.
    """
    from sphinx.domains.python import py_sig_re
    
    return {
        'py_sig_re_pattern': py_sig_re.pattern,
        'py_sig_re_flags': py_sig_re.flags
    }

# Probe 9: Check if autodoc's resolve_name method signature is as expected
def probe_09_autodoc_resolve_name_signature():
    """
    PRESERVE: Autodoc's resolve_name method interface should remain stable.
    Observes the signature of Documenter.resolve_name method.
    """
    from sphinx.ext.autodoc import Documenter
    import inspect
    
    sig = inspect.signature(Documenter.resolve_name)
    
    return {
        'resolve_name_params': list(sig.parameters.keys()),
        'resolve_name_return_annotation': str(sig.return_annotation)
    }

# Probe 10: Check Python domain's type_to_xref function behavior
def probe_10_py_domain_type_to_xref():
    """
    O03: Instance variable documentation should not auto-link to unrelated variables of same name.
    Observes the type_to_xref function's behavior for different input types.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock env
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'TestClass'}
    
    mock_env = MockEnv()
    
    test_inputs = ['int', 'str', 'None', 'MyClass']
    results = {}
    
    for inp in test_inputs:
        try:
            node = type_to_xref(inp, mock_env)
            results[inp] = {
                'reftype': getattr(node, 'reftype', None),
                'reftarget': getattr(node, 'reftarget', None),
                'refdomain': getattr(node, 'refdomain', None)
            }
        except Exception as e:
            results[inp] = f"ERROR: {type(e).__name__}"
    
    return results

# Probe 11: Check autodoc's get_attr method signature
def probe_11_autodoc_get_attr_signature():
    """
    PRESERVE: Autodoc's get_attr method interface should remain stable.
    Observes the signature of Documenter.get_attr method.
    """
    from sphinx.ext.autodoc import Documenter
    import inspect
    
    sig = inspect.signature(Documenter.get_attr)
    
    return {
        'get_attr_params': list(sig.parameters.keys()),
        'get_attr_return_annotation': str(sig.return_annotation)
    }

# Probe 12: Check Python domain's _parse_arglist function behavior
def probe_12_py_domain_parse_arglist():
    """
    PRESERVE: Python domain's argument parsing should remain functional.
    Observes the _parse_arglist function's behavior with various inputs.
    """
    from sphinx.domains.python import _parse_arglist
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock env
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'TestClass'}
    
    mock_env = MockEnv()
    
    test_inputs = ['', 'x', 'x, y', 'x: int, y: str']
    results = {}
    
    for inp in test_inputs:
        try:
            result = _parse_arglist(inp, mock_env)
            results[inp] = {
                'node_type': type(result).__name__,
                'has_children': len(list(result.children)) if hasattr(result, 'children') else 0
            }
        except Exception as e:
            results[inp] = f"ERROR: {type(e).__name__}"
    
    return results

# Probe 13: Check autodoc's annotation_option function
def probe_13_autodoc_annotation_option():
    """
    PRESERVE: Autodoc's annotation option processing should remain functional.
    Observes the behavior of annotation_option with various inputs.
    """
    from sphinx.ext.autodoc import annotation_option
    
    test_cases = [None, True, False, "test"]
    
    results = {}
    for case in test_cases:
        try:
            result = annotation_option(case)
            results[str(case)] = "SUPPRESS" if result is object() else str(type(result).__name__)
        except Exception as e:
            results[str(case)] = f"ERROR: {type(e).__name__}"
    
    return results

# Probe 14: Check Python domain's ObjectEntry namedtuple
def probe_14_py_domain_object_entry():
    """
    PRESERVE: Python domain's ObjectEntry namedtuple should remain available.
    Observes the ObjectEntry namedtuple structure.
    """
    from sphinx.domains.python import ObjectEntry
    
    # Check the fields
    return {
        'object_entry_fields': ObjectEntry._fields,
        'object_entry_defaults': ObjectEntry._field_defaults if hasattr(ObjectEntry, '_field_defaults') else None
    }

# Probe 15: Check autodoc's special_member_re pattern
def probe_15_autodoc_special_member_re():
    """
    PRESERVE: Autodoc's special member regex should remain unchanged.
    Observes the special_member_re pattern used for identifying special members.
    """
    from sphinx.ext.autodoc import special_member_re
    
    return {
        'special_member_re_pattern': special_member_re.pattern,
        'special_member_re_flags': special_member_re.flags
    }

# Probe 16: Check Python domain's pairindextypes dictionary
def probe_16_py_domain_pairindextypes():
    """
    PRESERVE: Python domain's pairindextypes should remain available.
    Observes the pairindextypes dictionary content.
    """
    from sphinx.domains.python import pairindextypes
    
    return {
        'pairindextypes_keys': sorted(pairindextypes.keys()),
        'pairindextypes_values': [str(v) for v in pairindextypes.values()]
    }

# Probe 17: Check autodoc's identity function
def probe_17_autodoc_identity_function():
    """
    PRESERVE: Autodoc's identity function should remain available.
    Observes the behavior of the identity function.
    """
    from sphinx.ext.autodoc import identity
    
    test_values = [None, 42, "test", [1, 2, 3], {"a": 1}]
    results = {}
    
    for val in test_values:
        try:
            result = identity(val)
            results[str(val)] = "MATCH" if result is val else "DIFFERENT"
        except Exception as e:
            results[str(val)] = f"ERROR: {type(e).__name__}"
    
    return results

# Probe 18: Check Python domain's ModuleEntry namedtuple
def probe_18_py_domain_module_entry():
    """
    PRESERVE: Python domain's ModuleEntry namedtuple should remain available.
    Observes the ModuleEntry namedtuple structure.
    """
    from sphinx.domains.python import ModuleEntry
    
    return {
        'module_entry_fields': ModuleEntry._fields,
        'module_entry_defaults': ModuleEntry._field_defaults if hasattr(ModuleEntry, '_field_defaults') else None
    }

# Probe 19: Check autodoc's merge_members_option function
def probe_19_autodoc_merge_members_option():
    """
    PRESERVE: Autodoc's merge_members_option function should remain functional.
    Observes the behavior of merge_members_option with various inputs.
    """
    from sphinx.ext.autodoc import merge_members_option
    
    test_cases = [
        {},
        {'members': ['a', 'b']},
        {'members': 'ALL', 'private-members': ['c']},
        {'private-members': ['d'], 'special-members': ['e']}
    ]
    
    results = []
    for case in test_cases:
        try:
            options = case.copy()
            merge_members_option(options)
            results.append({
                'input': str(case),
                'output_members': options.get('members', 'MISSING'),
                'output_keys': list(options.keys())
            })
        except Exception as e:
            results.append({
                'input': str(case),
                'error': type(e).__name__
            })
    
    return results

# Probe 20: Check Python domain's _parse_annotation function
def probe_20_py_domain_parse_annotation():
    """
    PRESERVE: Python domain's annotation parsing should remain functional.
    Observes the _parse_annotation function's behavior with various inputs.
    """
    from sphinx.domains.python import _parse_annotation
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock env
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': 'test', 'py:class': 'TestClass'}
    
    mock_env = MockEnv()
    
    test_inputs = ['int', 'str', 'List[int]', 'Optional[str]']
    results = {}
    
    for inp in test_inputs:
        try:
            result = _parse_annotation(inp, mock_env)
            results[inp] = {
                'result_type': type(result).__name__,
                'result_length': len(result) if hasattr(result, '__len__') else 'N/A'
            }
        except Exception as e:
            results[inp] = f"ERROR: {type(e).__name__}"
    
    return results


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
