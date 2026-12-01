"""
PROBES for the instance variable cross-reference fix.

Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
They exercise specific scenarios to distinguish patches that behave differently.
"""

import re
import sys
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_attribute_documenter_no_crossref():
    """O01: AttributeDocumenter should not create cross-references to other variables with same name when documenting instance attributes."""
    # Import inside function to avoid early failure if module doesn't exist yet
    from sphinx.ext.autodoc import AttributeDocumenter
    
    # Create minimal mock environment to instantiate documenter
    mock_directive = MagicMock()
    mock_directive.env = MagicMock()
    mock_directive.env.config = MagicMock()
    mock_directive.genopt = {}
    mock_directive.result = []
    
    # Try to instantiate - this should not fail even if functionality is incomplete
    try:
        doc = AttributeDocumenter(mock_directive, "test")
        # Check if it has the expected attributes/methods
        has_can_document_member = hasattr(doc, 'can_document_member')
        return {'has_can_document_member': has_can_document_member}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_02_instance_attribute_documenter_no_crossref():
    """O02: InstanceAttributeDocumenter should not create cross-references to other variables with same name when documenting instance attributes."""
    # Import inside function
    try:
        from sphinx.ext.autodoc.deprecated import InstanceAttributeDocumenter
        # Create minimal mock environment
        mock_directive = MagicMock()
        mock_directive.env = MagicMock()
        mock_directive.env.config = MagicMock()
        mock_directive.genopt = {}
        mock_directive.result = []
        
        doc = InstanceAttributeDocumenter(mock_directive, "test")
        return {'instantiated': True}
    except ImportError:
        return {'import_error': 'InstanceAttributeDocumenter not found'}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_03_explicit_references_preserved():
    """O03: Instance attribute documentation should preserve existing behavior for explicit references (e.g., :const:`somename`)."""
    # Test that explicit roles still work by checking if the role machinery exists
    try:
        from sphinx.roles import XRefRole
        # Check if XRefRole is available and can be instantiated
        role = XRefRole()
        return {'xref_role_available': True, 'role_type': type(role).__name__}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_04_non_instance_attributes_unchanged():
    """O04: The change should not affect documentation of non-instance attributes (module-level variables, class attributes, etc.)."""
    # Check if module-level variable documentation would be affected by testing basic availability
    try:
        from sphinx.domains.python import PyObject
        # Check if PyObject exists and has expected attributes
        obj = PyObject
        return {'pyobject_exists': True, 'doc_field_types_len': len(obj.doc_field_types)}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_05_other_object_types_unchanged():
    """O05: The change should not break existing autodoc functionality for other object types (functions, classes, methods, etc.)."""
    # Check if basic documenter classes exist
    try:
        from sphinx.ext.autodoc import Documenter, FunctionDocumenter, ClassDocumenter
        return {
            'documenter_exists': True,
            'function_documenter_exists': hasattr(sys.modules['sphinx.ext.autodoc'], 'FunctionDocumenter'),
            'class_documenter_exists': hasattr(sys.modules['sphinx.ext.autodoc'], 'ClassDocumenter')
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_06_instance_attributes_no_autolinking():
    """O06: Instance attributes should be documented without automatic linking to any other variables regardless of name matches."""
    # Check if the autodoc module has the INSTANCEATTR constant which indicates instance attribute handling
    try:
        from sphinx.ext.autodoc import INSTANCEATTR
        return {'instanceattr_constant': True}
    except ImportError:
        return {'instanceattr_missing': True}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_07_attribute_documenter_can_document_member():
    """O01: Check can_document_member behavior for instance attributes."""
    from sphinx.ext.autodoc import AttributeDocumenter
    
    # Test with typical instance attribute scenario
    try:
        # Mock a simple object that could be an instance attribute
        class MockObj:
            pass
        
        result = AttributeDocumenter.can_document_member(MockObj(), 'attr_name', True, None)
        return {'can_document_member_result': result}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_08_instance_attribute_documenter_can_document_member():
    """O02: Check can_document_member behavior for InstanceAttributeDocumenter."""
    try:
        from sphinx.ext.autodoc.deprecated import InstanceAttributeDocumenter
        # Mock a simple object
        class MockObj:
            pass
        
        result = InstanceAttributeDocumenter.can_document_member(MockObj(), 'attr_name', True, None)
        return {'can_document_member_result': result}
    except ImportError:
        return {'not_available': True}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_09_py_domain_xref_handling():
    """PRESERVE: Python domain's xref handling should remain functional for non-instance cases."""
    try:
        from sphinx.domains.python import type_to_xref
        # Test basic functionality
        node = type_to_xref('str')
        return {'type_to_xref_returns_node': hasattr(node, 'tagname')}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_10_xref_role_basic_functionality():
    """PRESERVE: XRefRole should continue to work for standard cross-references."""
    try:
        from sphinx.roles import XRefRole
        role = XRefRole()
        # Test basic method existence
        has_process_link = hasattr(role, 'process_link')
        return {'has_process_link': has_process_link}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_11_py_object_doc_field_types():
    """PRESERVE: PyObject doc_field_types should remain unchanged."""
    try:
        from sphinx.domains.python import PyObject
        # Check the variable field type is present
        var_fields = [f for f in PyObject.doc_field_types if hasattr(f, 'names') and 'var' in f.names]
        return {'var_field_count': len(var_fields)}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_12_autodoc_option_parsers():
    """PRESERVE: Autodoc option parsers should remain functional."""
    try:
        from sphinx.ext.autodoc import members_option, exclude_members_option
        # Test basic parsing
        result1 = members_option(True)
        result2 = exclude_members_option(None)
        return {'members_option_all': str(result1), 'exclude_option_empty': str(result2)}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_13_attribute_documenter_objtype():
    """O01: AttributeDocumenter objtype should be 'attribute'."""
    from sphinx.ext.autodoc import AttributeDocumenter
    return {'objtype': AttributeDocumenter.objtype}

def probe_14_instance_attribute_documenter_objtype():
    """O02: InstanceAttributeDocumenter objtype should be 'instanceattribute'."""
    try:
        from sphinx.ext.autodoc.deprecated import InstanceAttributeDocumenter
        return {'objtype': InstanceAttributeDocumenter.objtype}
    except ImportError:
        return {'not_available': True}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_15_py_sig_re_compiled():
    """PRESERVE: Python signature regex should remain compiled and functional."""
    try:
        from sphinx.domains.python import py_sig_re
        # Test regex compilation
        match = py_sig_re.match('some_func()')
        return {'py_sig_re_works': match is not None}
    except Exception as e:
        return {'error': str(type(e).__name__)}

def probe_16_autodoc_identity_function():
    """PRESERVE: Identity function should remain available."""
    from sphinx.ext.autodoc import identity
    result = identity("test")
    return {'identity_result': result}

def probe_17_py_ext_sig_re_compiled():
    """PRESERVE: Extended signature regex should remain compiled and functional."""
    from sphinx.ext.autodoc import py_ext_sig_re
    match = py_ext_sig_re.match('module::some_func()')
    return {'py_ext_sig_re_works': match is not None}

def probe_18_suppress_constant():
    """PRESERVE: SUPPRESS constant should remain available."""
    from sphinx.ext.autodoc import SUPPRESS
    return {'suppress_is_object': isinstance(SUPPRESS, object)}

def probe_19_all_constant():
    """PRESERVE: ALL constant should remain available."""
    from sphinx.ext.autodoc import ALL
    return {'all_is_all': hasattr(ALL, '__contains__')}

def probe_20_empty_constant():
    """PRESERVE: EMPTY constant should remain available."""
    from sphinx.ext.autodoc import EMPTY
    return {'empty_is_empty': hasattr(EMPTY, '__contains__')}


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
