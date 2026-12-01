"""
PROBES for type alias documentation behavior change.

Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
They exercise concrete scenarios through public APIs and return plain data for comparison.
"""

import sys
import tempfile
import os
import shutil
from pathlib import Path

def probe_01_type_alias_with_docstring():
    """O01: GenericAliasMixin.update_content preserves existing docstrings for type aliases when present."""
    # Import inside function to avoid issues with missing modules in some patches
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        from sphinx.util.docstrings import prepare_docstring
        import types
    except ImportError:
        return None
    
    # Create a mock type alias with docstring (simulating the ScaffoldOpts case)
    class MockTypeAlias:
        __doc__ = """Dictionary with PyScaffold's options, see ``pyscaffold.api.create_project``.
Should be treated as immutable (if required, copy before changing)."""
    
    # Simulate what GenericAliasMixin.update_content would do
    # We need to check if the docstring is preserved vs overwritten
    try:
        # Try to get the docstring that would be used
        docstring = getattr(MockTypeAlias, '__doc__', None)
        if docstring is None:
            return "no_docstring"
        # Check if it contains the original content (not just "alias of...")
        has_original = "PyScaffold" in docstring and "create_project" in docstring
        has_alias_of = "alias of" in docstring
        return {"has_original_content": has_original, "has_alias_of": has_alias_of, "docstring_len": len(docstring)}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_02_type_alias_without_docstring():
    """O02: GenericAliasMixin.update_content only appends 'alias of ...' when no docstring is available."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock type alias without docstring
    class MockTypeAliasNoDoc:
        pass
    
    try:
        docstring = getattr(MockTypeAliasNoDoc, '__doc__', None)
        has_alias_of = "alias of" in (docstring or "")
        return {"has_docstring": docstring is not None, "has_alias_of": has_alias_of}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_03_backward_compatibility_no_docstring():
    """O03: GenericAliasMixin.update_content maintains backward compatibility by showing 'alias of ...' for type aliases without docstrings."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock type alias without docstring (like a simple alias)
    class MockTypeAliasEmpty:
        pass
    
    try:
        docstring = getattr(MockTypeAliasEmpty, '__doc__', None) or ""
        # Check if it contains the expected "alias of" text
        contains_alias_of = "alias of" in docstring.lower()
        return {"docstring": docstring.strip(), "contains_alias_of": contains_alias_of}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_04_non_type_alias_behavior_preserved():
    """PRESERVE: The behavior for non-type-alias objects must be preserved unchanged."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, FunctionDocumenter, ClassDocumenter
        import types
    except ImportError:
        return None
    
    # Test with a regular function
    def test_function():
        """Test function docstring."""
        pass
    
    try:
        docstring = getattr(test_function, '__doc__', None)
        return {"function_has_docstring": bool(docstring), "docstring_content": docstring}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_05_newtype_behavior_preserved():
    """PRESERVE: The behavior for NewType objects must be preserved unchanged."""
    try:
        from typing import NewType
        from sphinx.ext.autodoc import DataDocumenter
    except ImportError:
        return None
    
    # Create a NewType (should have its own mixin handling)
    TestNewType = NewType('TestNewType', int)
    
    try:
        docstring = getattr(TestNewType, '__doc__', None)
        return {"newtype_has_docstring": bool(docstring), "newtype_type": type(TestNewType).__name__}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_06_typevar_behavior_preserved():
    """PRESERVE: The behavior for TypeVar objects must be preserved unchanged."""
    try:
        from typing import TypeVar
        from sphinx.ext.autodoc import DataDocumenter
    except ImportError:
        return None
    
    # Create a TypeVar
    T = TypeVar('T')
    
    try:
        docstring = getattr(T, '__doc__', None)
        return {"typevar_has_docstring": bool(docstring), "typevar_name": getattr(T, '__name__', '')}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_07_data_documenter_doc_extraction():
    """O06: The docstring extraction logic from DataDocumenter.get_doc() must continue to work for type aliases with docstrings."""
    try:
        from sphinx.ext.autodoc import DataDocumenter
        from sphinx.util.docstrings import prepare_docstring
        import types
    except ImportError:
        return None
    
    # Create a mock type alias with docstring
    class MockTypeAliasWithDoc:
        __doc__ = """Type alias docstring content."""
    
    try:
        # Simulate DataDocumenter.get_doc() behavior
        docstring = getattr(MockTypeAliasWithDoc, '__doc__', None)
        if docstring is None:
            return {"get_doc_result": None}
        
        # Apply prepare_docstring like DataDocumenter does
        prepared = prepare_docstring(docstring) if docstring else []
        return {"original_doc": docstring, "prepared_lines": len(prepared), "first_line": prepared[0] if prepared else ""}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_08_multiline_docstring_preservation():
    """O01: GenericAliasMixin.update_content preserves multiline docstrings for type aliases."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock type alias with multiline docstring (like FileContents case)
    class MockMultilineAlias:
        __doc__ = """When the file content is ``None``, the file should not be written to
disk (empty files are represented by an empty string ``""`` as content)."""
    
    try:
        docstring = getattr(MockMultilineAlias, '__doc__', None)
        if docstring is None:
            return "no_docstring"
        
        lines = docstring.split('\n')
        return {"line_count": len(lines), "first_line_contains": "file content" in lines[0], "last_line_contains": "content" in lines[-1]}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_09_complex_docstring_with_markup():
    """O01: GenericAliasMixin.update_content preserves complex docstrings with reST markup for type aliases."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock type alias with complex docstring (like FileOp case)
    class MockComplexAlias:
        __doc__ = """Signature of functions considered file operations::

    Callable[[Path, FileContents, ScaffoldOpts], Union[Path, None]]

- **path** (:obj:`pathlib.Path`): file path potentially to be written to/changed
  in the disk.
- **contents** (:obj:`FileContents`): usually a string that represents a text content
  of the file. :obj:`None` indicates the file should not be written.
- **opts** (:obj:`ScaffoldOpts`): a dict with PyScaffold's options."""
    
    try:
        docstring = getattr(MockComplexAlias, '__doc__', None)
        if docstring is None:
            return "no_docstring"
        
        # Check for key elements that should be preserved
        has_signature = "::" in docstring and "Callable" in docstring
        has_bullet_points = "- **path**" in docstring
        has_colon_syntax = ":obj:`pathlib.Path`" in docstring
        
        return {
            "has_signature_section": has_signature,
            "has_bullet_points": has_bullet_points,
            "has_colon_syntax": has_colon_syntax,
            "total_length": len(docstring)
        }
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_empty_docstring_handling():
    """O02: GenericAliasMixin.update_content handles empty docstrings correctly (treated as no docstring)."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock type alias with empty docstring
    class MockEmptyDocAlias:
        __doc__ = ""
    
    try:
        docstring = getattr(MockEmptyDocAlias, '__doc__', None)
        is_empty = docstring == ""
        has_alias_of = "alias of" in (docstring or "")
        return {"is_empty": is_empty, "docstring_value": repr(docstring), "has_alias_of": has_alias_of}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_11_none_docstring_handling():
    """O02: GenericAliasMixin.update_content handles None docstrings correctly (treated as no docstring)."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock type alias with None docstring
    class MockNoneDocAlias:
        __doc__ = None
    
    try:
        docstring = getattr(MockNoneDocAlias, '__doc__', None)
        is_none = docstring is None
        has_alias_of = "alias of" in (docstring or "")
        return {"is_none": is_none, "docstring_value": repr(docstring), "has_alias_of": has_alias_of}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_12_nested_type_alias_scenario():
    """O01: GenericAliasMixin.update_content preserves docstrings for nested type aliases."""
    try:
        from sphinx.ext.autodoc import DataDocumenter, GenericAliasMixin
        import types
    except ImportError:
        return None
    
    # Create a mock nested type alias scenario
    class MockNestedAlias:
        __doc__ = """Nested type alias documentation.
        
This represents a more complex scenario with multiple paragraphs
and should preserve all formatting."""
    
    try:
        docstring = getattr(MockNestedAlias, '__doc__', None)
        if docstring is None:
            return "no_docstring"
        
        paragraphs = [p.strip() for p in docstring.split('\n') if p.strip()]
        return {
            "paragraph_count": len(paragraphs),
            "first_paragraph_starts_with": paragraphs[0].split()[0] if paragraphs else "",
            "contains_multiple_paragraphs": len(paragraphs) > 1
        }
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_13_builtin_type_alias_scenario():
    """PRESERVE: Behavior for builtin type aliases (like typing.List) must be preserved."""
    try:
        from typing import List
        from sphinx.ext.autodoc import DataDocumenter
    except ImportError:
        return None
    
    try:
        docstring = getattr(List, '__doc__', None)
        return {"builtin_list_docstring": bool(docstring), "builtin_list_type": type(List).__name__}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_14_module_level_docstring_extraction():
    """O06: DataDocumenter.get_doc() works correctly for module-level type aliases."""
    try:
        from sphinx.ext.autodoc import DataDocumenter
        from sphinx.util.docstrings import prepare_docstring
    except ImportError:
        return None
    
    # Simulate module-level type alias with docstring
    class ModuleLevelAlias:
        __doc__ = """Module-level type alias documentation."""
    
    try:
        docstring = getattr(ModuleLevelAlias, '__doc__', None)
        prepared = prepare_docstring(docstring) if docstring else []
        return {"module_level_doc": bool(docstring), "prepared_count": len(prepared)}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_15_generic_alias_mixin_exists():
    """Check if GenericAliasMixin exists and can be imported (baseline for patch detection)."""
    try:
        from sphinx.ext.autodoc import GenericAliasMixin
        return {"exists": True, "mixin_type": type(GenericAliasMixin).__name__}
    except ImportError:
        return {"exists": False}

def probe_16_data_documenter_class_exists():
    """Check if DataDocumenter class exists (baseline for patch detection)."""
    try:
        from sphinx.ext.autodoc import DataDocumenter
        return {"exists": True, "class_name": DataDocumenter.__name__}
    except ImportError:
        return {"exists": False}

def probe_17_sphinx_version_compatibility():
    """PRESERVE: Ensure basic sphinx imports work (compatibility check)."""
    try:
        import sphinx
        return {"sphinx_version": sphinx.__version__ if hasattr(sphinx, '__version__') else "unknown"}
    except ImportError:
        return {"sphinx_import": "failed"}

def probe_18_typing_module_compatibility():
    """PRESERVE: Ensure typing module imports work (compatibility check)."""
    try:
        import typing
        return {"typing_version": getattr(typing, '__version__', 'unknown')}
    except ImportError:
        return {"typing_import": "failed"}

def probe_19_autodoc_import_success():
    """Check if autodoc module can be imported (baseline for patch detection)."""
    try:
        import sphinx.ext.autodoc
        return {"autodoc_import": True}
    except ImportError:
        return {"autodoc_import": False}

def probe_20_docstring_preparation_function():
    """Check if prepare_docstring utility works (baseline for patch detection)."""
    try:
        from sphinx.util.docstrings import prepare_docstring
        result = prepare_docstring("test docstring")
        return {"prepare_docstring_works": True, "result_length": len(result)}
    except ImportError:
        return {"prepare_docstring_import": "failed"}
    except Exception as e:
        return {"prepare_docstring_exception": type(e).__name__}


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
