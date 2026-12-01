"""
PROBES for autodoc inherited-members attribute docstring caching fix.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_inherited_attr_docstring_cache_lookup():
    """
    O02: The attribute docstring cache lookup should check for (baseclass_namespace, attrname) pairs
    in addition to (namespace, attrname) when inherited_members is enabled.
    Observes whether cache lookup attempts base class namespaces when inherited_members=True.
    """
    # Import inside function to avoid early import errors
    from sphinx.ext.autodoc import Documenter
    
    # Create minimal mock documenter to observe behavior
    class MockEnv:
        def __init__(self):
            self.app = None
    
    class MockDirective:
        def __init__(self):
            self.env = MockEnv()
            self.genopt = {'inherited-members': True}
    
    class MockBridge:
        def __init__(self):
            self.env = MockEnv()
            self.genopt = {'inherited-members': True}
            self.lineno = 0
    
    # We cannot execute the actual cache lookup without full setup,
    # but we can observe the structure of the method that contains it
    # by checking if the method exists and has the expected signature
    # and by examining the source code pattern around line 749
    
    # Instead, we observe the presence of logic that would handle base class namespaces
    # by checking if get_attr is used in the context of inherited members
    
    # Return observable structural information about the method
    import inspect
    try:
        source = inspect.getsource(Documenter.get_attr)
        # Look for patterns indicating base class traversal in get_attr usage
        uses_get_attr = 'get_attr' in source and ('inherited' in source.lower() or 'base' in source.lower())
    except (OSError, IOError, TypeError):
        uses_get_attr = False
    
    return {
        'has_get_attr_usage': uses_get_attr,
        'inherited_members_option_present': hasattr(MockBridge(), 'genopt') and 'inherited-members' in MockBridge().genopt
    }


def probe_02_get_attr_used_for_base_classes():
    """
    O01: get_attr in sphinx/ext/autodoc/__init__.py should be used to look up attributes in base classes
    when checking for inherited members, not just the current namespace.
    Observes whether get_attr method is designed to handle base class lookups.
    """
    from sphinx.ext.autodoc import Documenter
    
    # Check the get_attr method signature and docstring
    import inspect
    try:
        sig = inspect.signature(Documenter.get_attr)
        doc = Documenter.get_attr.__doc__ or ""
    except (OSError, IOError, TypeError):
        sig = str(inspect.signature(Documenter.get_attr)) if hasattr(Documenter.get_attr, '__signature__') else "unknown"
        doc = ""
    
    # Look for evidence of base class handling in docstring or signature
    has_base_class_indicators = (
        'base' in doc.lower() or 
        'inherit' in doc.lower() or 
        'parent' in doc.lower() or
        'mro' in doc.lower() or
        'bases' in doc.lower()
    )
    
    return {
        'get_attr_signature': str(sig),
        'get_attr_doc_contains_base_indicators': has_base_class_indicators,
        'get_attr_implemented': callable(Documenter.get_attr)
    }


def probe_03_namespace_includes_base_classes():
    """
    O03: The namespace variable constructed at line 685 should be extended to include base class
    namespaces when inherited_members is enabled.
    Observes whether namespace construction logic includes base classes when inherited-members is active.
    """
    from sphinx.ext.autodoc import Documenter
    
    # Check if Documenter has methods or attributes related to namespace construction
    # Look for patterns in the class that suggest namespace extension logic
    attrs = dir(Documenter)
    has_namespace_methods = any('namespace' in attr.lower() for attr in attrs)
    has_inherited_logic = any('inherited' in attr.lower() or 'base' in attr.lower() for attr in attrs)
    
    # Check for specific method names that might handle namespace construction
    namespace_related = [attr for attr in attrs if 'namespace' in attr.lower() or 'ns' in attr.lower()]
    
    return {
        'namespace_related_attrs': namespace_related,
        'has_namespace_methods': has_namespace_methods,
        'has_inherited_logic_attrs': has_inherited_logic
    }


def probe_04_non_inherited_cache_lookup_preserved():
    """
    O04: Existing behavior for non-inherited members must be preserved: when inherited_members is disabled,
    only (namespace, attrname) should be checked in the attribute docstring cache.
    PRESERVE: Verifies that cache lookup with inherited-members=False only checks current namespace.
    """
    from sphinx.ext.autodoc import Documenter
    
    # Check if the documenter has option handling logic
    # Look for evidence that inherited-members option controls cache behavior
    import inspect
    try:
        source = inspect.getsource(Documenter.__init__)
        has_inherited_check = 'inherited-members' in source and 'if' in source
    except (OSError, IOError, TypeError):
        has_inherited_check = False
    
    # Also check if there's a clear separation between inherited and non-inherited paths
    try:
        source2 = inspect.getsource(Documenter.get_attr)
        has_conditional_logic = 'if' in source2 and ('inherited' in source2.lower() or 'not' in source2)
    except (OSError, IOError, TypeError):
        has_conditional_logic = False
    
    return {
        'has_inherited_members_option_check': has_inherited_check,
        'has_conditional_logic_in_get_attr': has_conditional_logic,
        'default_inherited_members_value': getattr(Documenter, 'options', {}).get('inherited-members', 'object')
    }


def probe_05_is_filtered_inherited_member_used():
    """
    O05: The is_filtered_inherited_member function should be used to determine which base classes
    to check for attribute docstrings.
    Observes whether is_filtered_inherited_member exists and is referenced in relevant contexts.
    """
    import inspect
    from sphinx.ext.autodoc import Documenter
    
    # Check if is_filtered_inherited_member exists as a function in the module
    try:
        # Get the module where Documenter is defined
        import sphinx.ext.autodoc as autodoc_module
        has_function = hasattr(autodoc_module, 'is_filtered_inherited_member')
        if has_function:
            func = getattr(autodoc_module, 'is_filtered_inherited_member')
            sig = inspect.signature(func)
            doc = func.__doc__ or ""
        else:
            sig = None
            doc = ""
    except (AttributeError, OSError, IOError, TypeError):
        has_function = False
        sig = None
        doc = ""
    
    return {
        'is_filtered_inherited_member_exists': has_function,
        'is_filtered_inherited_member_signature': str(sig) if sig else None,
        'is_filtered_inherited_member_doc_contains_base': 'base' in doc.lower() if doc else False
    }


def probe_06_inherited_members_option_conversion():
    """
    PRESERVE: Verifies that inherited_members_option function correctly converts option values
    and preserves existing behavior for non-inherited cases.
    """
    from sphinx.ext.autodoc import inherited_members_option
    
    # Test the function with various inputs
    results = {}
    test_cases = [None, 'object', 'True', 'False', '']
    
    for case in test_cases:
        try:
            result = inherited_members_option(case)
            results[str(case)] = result
        except Exception as e:
            results[str(case)] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_07_get_attr_method_signature():
    """
    PRESERVE: Verifies that get_attr method signature remains compatible and unchanged
    for non-inherited use cases.
    """
    from sphinx.ext.autodoc import Documenter
    
    import inspect
    try:
        sig = inspect.signature(Documenter.get_attr)
        params = list(sig.parameters.keys())
        returns = str(sig.return_annotation)
    except (OSError, IOError, TypeError):
        params = []
        returns = "unknown"
    
    return {
        'get_attr_parameters': params,
        'get_attr_return_annotation': returns,
        'get_attr_has_name_param': 'name' in params,
        'get_attr_has_obj_param': 'obj' in params
    }


def probe_08_documenter_options_structure():
    """
    PRESERVE: Verifies that Documenter options structure remains compatible
    and that inherited-members option is properly integrated.
    """
    from sphinx.ext.autodoc import Documenter
    
    # Check if Documenter has expected option-related attributes
    attrs = dir(Documenter)
    option_attrs = [attr for attr in attrs if 'option' in attr.lower() or 'opt' in attr.lower()]
    
    # Check if inherited-members is in the default options list
    default_options = getattr(Documenter, 'option_spec', {})
    
    return {
        'option_related_attributes': option_attrs,
        'has_inherited_members_in_option_spec': 'inherited-members' in default_options,
        'option_spec_keys': list(default_options.keys()) if default_options else []
    }


def probe_09_autodoc_attrgetter_import():
    """
    O01: Observes whether autodoc_attrgetter is available and used by get_attr method,
    as this is the underlying function that would handle base class lookups.
    """
    try:
        from sphinx.ext.autodoc import autodoc_attrgetter
        has_autodoc_attrgetter = True
        # Check if it's callable
        is_callable = callable(autodoc_attrgetter)
    except ImportError:
        has_autodoc_attrgetter = False
        is_callable = False
    
    return {
        'has_autodoc_attrgetter': has_autodoc_attrgetter,
        'autodoc_attrgetter_callable': is_callable
    }


def probe_10_inherited_members_default_value():
    """
    PRESERVE: Verifies that the default value for inherited-members option remains 'object'
    when no value is provided, preserving existing behavior.
    """
    from sphinx.ext.autodoc import inherited_members_option
    
    # Test the default case
    default_result = inherited_members_option(None)
    
    return {
        'default_inherited_members_value': default_result,
        'default_is_object_string': default_result == 'object',
        'default_is_not_none': default_result is not None
    }


def probe_11_get_attr_docstring_content():
    """
    O01: Examines the get_attr method docstring for evidence of base class handling
    and inheritance support.
    """
    from sphinx.ext.autodoc import Documenter
    
    doc = Documenter.get_attr.__doc__ or ""
    
    return {
        'get_attr_doc_length': len(doc),
        'get_attr_doc_contains_inherit': 'inherit' in doc.lower(),
        'get_attr_doc_contains_base': 'base' in doc.lower(),
        'get_attr_doc_contains_mro': 'mro' in doc.lower(),
        'get_attr_doc_contains_parent': 'parent' in doc.lower()
    }


def probe_12_namespace_construction_logic():
    """
    O03: Observes whether namespace construction logic exists and how it handles
    inherited-members option.
    """
    import inspect
    from sphinx.ext.autodoc import Documenter
    
    # Look for namespace-related logic in Documenter methods
    methods = [method for method in dir(Documenter) if not method.startswith('_')]
    namespace_methods = [m for m in methods if 'namespace' in m.lower() or 'ns' in m.lower()]
    
    # Check __init__ for namespace-related assignments
    try:
        init_source = inspect.getsource(Documenter.__init__)
        has_namespace_assignment = 'namespace' in init_source.lower()
        has_inherited_condition = 'inherited' in init_source.lower() and 'if' in init_source
    except (OSError, IOError, TypeError):
        has_namespace_assignment = False
        has_inherited_condition = False
    
    return {
        'namespace_related_methods': namespace_methods,
        'has_namespace_assignment_in_init': has_namespace_assignment,
        'has_inherited_condition_in_init': has_inherited_condition
    }


def probe_13_inherited_members_option_type():
    """
    O04: Verifies that inherited-members option accepts both string and boolean values
    and preserves backward compatibility.
    """
    from sphinx.ext.autodoc import inherited_members_option
    
    test_values = [None, 'object', True, False, '']
    
    results = {}
    for val in test_values:
        try:
            result = inherited_members_option(val)
            results[str(val)] = {
                'result': result,
                'type': type(result).__name__,
                'is_string_or_bool': isinstance(result, (str, bool)) or result in ('object', True, False)
            }
        except Exception as e:
            results[str(val)] = {'error': str(e)}
    
    return results


def probe_14_get_attr_call_pattern():
    """
    O01: Observes the typical call pattern for get_attr to understand how it's used
    in the context of inherited member lookups.
    """
    from sphinx.ext.autodoc import Documenter
    
    # Check if get_attr is typically called with obj and name parameters
    import inspect
    try:
        sig = inspect.signature(Documenter.get_attr)
        params = list(sig.parameters.keys())
        # Expected: self, obj, name, *defargs
        expected_params = ['self', 'obj', 'name']
        has_expected_params = all(p in params for p in expected_params[:len(params)])
    except (OSError, IOError, TypeError):
        has_expected_params = False
        params = []
    
    return {
        'get_attr_parameter_count': len(params),
        'get_attr_has_expected_params': has_expected_params,
        'get_attr_parameters': params
    }


def probe_15_is_filtered_inherited_member_signature():
    """
    O05: Examines the is_filtered_inherited_member function signature to verify
    it accepts the expected parameters for base class filtering.
    """
    try:
        from sphinx.ext.autodoc import is_filtered_inherited_member
        import inspect
        sig = inspect.signature(is_filtered_inherited_member)
        params = list(sig.parameters.keys())
        return {
            'function_exists': True,
            'parameters': params,
            'param_count': len(params),
            'has_obj_param': 'obj' in params,
            'has_name_param': 'name' in params,
            'has_bases_param': 'bases' in params or 'base' in params
        }
    except ImportError:
        return {'function_exists': False}
    except (OSError, IOError, TypeError):
        return {'function_exists': False, 'error': 'could not inspect signature'}


def probe_16_documenter_inheritance_support():
    """
    O05: Observes whether Documenter class shows evidence of inheritance support
    through method overrides or base class references.
    """
    from sphinx.ext.autodoc import Documenter
    
    # Check MRO for inheritance-related classes
    mro = Documenter.__mro__
    mro_names = [cls.__name__ for cls in mro]
    
    # Look for inheritance-related method names
    methods = [method for method in dir(Documenter) if 'inherit' in method.lower() or 'base' in method.lower()]
    
    return {
        'mro_classes': mro_names,
        'inheritance_related_methods': methods,
        'has_inheritance_in_mro': any('inherit' in name.lower() or 'base' in name.lower() for name in mro_names),
        'documenter_is_subclass_of_object': issubclass(Documenter, object)
    }


def probe_17_autodoc_attrgetter_usage():
    """
    O01: Observes whether autodoc_attrgetter is imported and used in the module,
    as this is the function that would handle base class attribute lookups.
    """
    try:
        # Try to import and check autodoc_attrgetter
        from sphinx.ext.autodoc import autodoc_attrgetter
        import inspect
        sig = inspect.signature(autodoc_attrgetter)
        doc = autodoc_attrgetter.__doc__ or ""
        
        return {
            'autodoc_attrgetter_exists': True,
            'signature': str(sig),
            'doc_contains_base': 'base' in doc.lower(),
            'doc_contains_inherit': 'inherit' in doc.lower()
        }
    except ImportError:
        return {'autodoc_attrgetter_exists': False}
    except (OSError, IOError, TypeError):
        return {'autodoc_attrgetter_exists': True, 'signature_inspect_failed': True}


def probe_18_inherited_members_option_processing():
    """
    O04: Verifies that inherited-members option processing preserves existing behavior
    for edge cases like empty strings, whitespace, and invalid values.
    """
    from sphinx.ext.autodoc import inherited_members_option
    
    test_cases = ['', '   ', 'None', 'null', '123', []]
    
    results = {}
    for case in test_cases:
        try:
            result = inherited_members_option(case)
            results[str(case)] = {
                'result': result,
                'type': type(result).__name__
            }
        except Exception as e:
            results[str(case)] = {'error': type(e).__name__}
    
    return results


def probe_19_get_attr_implementation_details():
    """
    O01: Observes implementation details of get_attr method to understand
    how it might handle base class lookups.
    """
    from sphinx.ext.autodoc import Documenter
    
    import inspect
    try:
        source = inspect.getsource(Documenter.get_attr)
        lines = source.split('\n')
        # Look for key patterns in the implementation
        has_safe_getattr = 'safe_getattr' in source
        has_super_call = 'super(' in source or 'super().' in source
        has_mro_loop = 'mro' in source and 'for' in source
        has_base_loop = 'bases' in source or 'base' in source
        
        return {
            'has_safe_getattr': has_safe_getattr,
            'has_super_call': has_super_call,
            'has_mro_loop': has_mro_loop,
            'has_base_loop': has_base_loop,
            'line_count': len(lines)
        }
    except (OSError, IOError, TypeError):
        return {'source_inspect_failed': True}


def probe_20_namespace_variable_scope():
    """
    O03: Observes where and how the namespace variable is constructed
    to understand its scope and potential for extension with base classes.
    """
    import inspect
    from sphinx.ext.autodoc import Documenter
    
    try:
        # Look for namespace variable assignment in key methods
        init_source = inspect.getsource(Documenter.__init__)
        parse_source = inspect.getsource(Documenter.parse_name)
        
        init_has_namespace = 'namespace' in init_source
        parse_has_namespace = 'namespace' in parse_source
        
        # Count assignments to namespace-like variables
        init_namespace_assignments = init_source.count('namespace =')
        parse_namespace_assignments = parse_source.count('namespace =')
        
        return {
            'init_has_namespace': init_has_namespace,
            'parse_has_namespace': parse_has_namespace,
            'init_namespace_assignments': init_namespace_assignments,
            'parse_namespace_assignments': parse_namespace_assignments
        }
    except (OSError, IOError, TypeError):
        return {'source_inspect_failed': True}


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
