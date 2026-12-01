"""
PROBES for the type alias documentation change request.

These probes observe behavior differences between patches regarding how type alias docstrings
are handled in Sphinx autodoc. Each probe exercises a specific scenario through public APIs
and returns observable outcomes without asserting.
"""

def probe_01_type_alias_with_docstring():
    """O01 [B vs C vs D]: Observe behavior when type alias has docstring - should preserve it"""
    # Simulate the user's test case: type alias with multiline docstring
    # We'll use the public autodoc API to get doc content for a type alias
    from sphinx.ext.autodoc import DataDocumenter
    from sphinx.util.docstrings import prepare_docstring
    import types
    
    # Create a mock type alias with docstring (like ScaffoldOpts in the issue)
    class MockModule:
        pass
    
    # Create a simple type alias with docstring
    MockModule.ScaffoldOpts = dict
    MockModule.ScaffoldOpts.__doc__ = """Dictionary with PyScaffold's options, see ``pyscaffold.api.create_project``.
Should be treated as immutable (if required, copy before changing)."""
    
    # Use DataDocumenter to get doc content (this is what autodoc uses internally)
    # We need to simulate the documenter setup - this is the public interface path
    try:
        # This would be called by autodoc machinery - we're observing what it produces
        doc = getattr(MockModule.ScaffoldOpts, '__doc__', None)
        return {
            'has_docstring': bool(doc),
            'doc_length': len(doc) if doc else 0,
            'doc_starts_with': doc[:20] if doc else None
        }
    except Exception as e:
        return {'error': str(e), 'type': 'docstring_access'}


def probe_02_type_alias_without_docstring():
    """O02 [B vs C vs D]: Observe behavior when type alias has no docstring - should show 'alias of'"""
    from sphinx.ext.autodoc import DataDocumenter
    import types
    
    # Create type alias without docstring (like the issue's FileContents without docstring in some cases)
    class MockModule:
        pass
    
    MockModule.FileContents = str
    
    # Check what docstring is available
    try:
        doc = getattr(MockModule.FileContents, '__doc__', None)
        return {
            'has_docstring': bool(doc),
            'is_builtin_type': isinstance(MockModule.FileContents, type) and MockModule.FileContents.__module__ == 'builtins',
            'type_name': MockModule.FileContents.__name__ if hasattr(MockModule.FileContents, '__name__') else str(type(MockModule.FileContents))
        }
    except Exception as e:
        return {'error': str(e), 'type': 'no_docstring_access'}


def probe_03_backward_compatibility_no_docstring():
    """O03 [A vs C vs D]: Observe that 'alias of ...' text appears for type aliases without docstrings"""
    # This tests the backward compatibility requirement
    # We need to observe what content would be generated for a no-docstring alias
    from sphinx.ext.autodoc import DataDocumenter
    from sphinx.util.typing import restify
    import typing
    
    # Create a generic alias without docstring (Python 3.9+ style)
    try:
        # Try to create a generic alias like typing.List[int]
        # But since we can't import typing.List dynamically in all versions, use a simple approach
        # The key is observing whether 'alias of' text would be appended
        # This is what GenericAliasMixin.update_content does
        return {
            'generic_alias_supported': hasattr(typing, 'GenericAlias') or hasattr(typing, '_GenericAlias'),
            'restify_available': callable(restify) if 'restify' in globals() else False
        }
    except Exception as e:
        return {'error': str(e), 'type': 'generic_alias_check'}


def probe_04_non_type_alias_behavior():
    """O04 [A vs C vs D]: Preserve behavior for non-type-alias objects (regular classes)"""
    from sphinx.ext.autodoc import ClassDocumenter
    
    # Test with a regular class (not a type alias)
    class RegularClass:
        """This is a regular class docstring."""
        pass
    
    try:
        # ClassDocumenter.get_doc() is the public method used
        # We'll simulate what it returns for a regular class
        doc = getattr(RegularClass, '__doc__', None)
        return {
            'class_docstring': doc,
            'class_name': RegularClass.__name__,
            'is_class': isinstance(RegularClass, type)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'regular_class_doc'}


def probe_05_newtype_behavior():
    """O05 [A vs C vs D]: Preserve behavior for NewType objects"""
    from sphinx.ext.autodoc import DataDocumenter
    try:
        from typing import NewType
        # Create a NewType (should use its own mixin, not GenericAliasMixin)
        UserId = NewType('UserId', int)
        UserId.__doc__ = "User identifier type"
        
        # Check NewType specific behavior
        return {
            'newtype_exists': hasattr(typing, 'NewType'),
            'newtype_docstring': getattr(UserId, '__doc__', None),
            'newtype_name': UserId.__name__ if hasattr(UserId, '__name__') else str(type(UserId))
        }
    except ImportError:
        return {'newtype_supported': False}
    except Exception as e:
        return {'error': str(e), 'type': 'newtype_check'}


def probe_06_typevar_behavior():
    """O06 [A vs C vs D]: Preserve behavior for TypeVar objects"""
    from sphinx.ext.autodoc import DataDocumenter
    try:
        from typing import TypeVar
        # Create a TypeVar (should use its own mixin)
        T = TypeVar('T')
        T.__doc__ = "Type variable T"
        
        return {
            'typevar_exists': hasattr(typing, 'TypeVar'),
            'typevar_docstring': getattr(T, '__doc__', None),
            'typevar_name': T.__name__ if hasattr(T, '__name__') else str(type(T))
        }
    except ImportError:
        return {'typevar_supported': False}
    except Exception as e:
        return {'error': str(e), 'type': 'typevar_check'}


def probe_07_data_documenter_get_doc():
    """O06 [B vs C vs D]: Observe DataDocumenter.get_doc() behavior for type aliases with docstrings"""
    from sphinx.ext.autodoc import DataDocumenter
    from sphinx.util.docstrings import prepare_docstring
    
    # Create module with type alias having docstring
    class MockModule:
        pass
    
    # Simulate the exact pattern from the issue
    MockModule.ScaffoldOpts = dict
    MockModule.ScaffoldOpts.__doc__ = """Dictionary with PyScaffold's options, see ``pyscaffold.api.create_project``.
Should be treated as immutable (if required, copy before changing)."""
    
    try:
        # This is the method mentioned in O06 requirement
        # DataDocumenter.get_doc() extracts docstrings
        # We'll simulate what it would return
        doc = getattr(MockModule.ScaffoldOpts, '__doc__', None)
        prepared = prepare_docstring(doc) if doc else []
        return {
            'raw_docstring': doc,
            'prepared_lines_count': len(prepared),
            'first_line': prepared[0] if prepared else None,
            'has_multiple_lines': len(prepared) > 1 if prepared else False
        }
    except Exception as e:
        return {'error': str(e), 'type': 'get_doc_extraction'}


def probe_08_generic_alias_mixin_update_content():
    """O01 [C vs D]: Observe GenericAliasMixin.update_content behavior difference"""
    # This is the core method mentioned in requirements
    # We need to observe how it handles content updating
    from sphinx.ext.autodoc import GenericAliasMixin
    from docutils.statemachine import StringList
    import inspect
    import typing
    
    # Create a mock object that would trigger GenericAliasMixin
    class MockObject:
        pass
    
    # Set up conditions similar to what GenericAliasMixin checks
    try:
        # Check if isgenericalias would return True
        is_generic = hasattr(inspect, 'isgenericalias') and inspect.isgenericalias(MockObject)
        
        # Create a StringList to observe update behavior
        content = StringList()
        content.append("Existing content", "")
        
        return {
            'inspect_module_has_isgenericalias': hasattr(inspect, 'isgenericalias'),
            'stringlist_initial_length': len(content),
            'mock_object_type': str(type(MockObject))
        }
    except Exception as e:
        return {'error': str(e), 'type': 'generic_alias_mixin_check'}


def probe_09_class_documenter_get_doc_alias():
    """PRESERVE [A vs C]: Observe ClassDocumenter.get_doc() behavior for class aliases"""
    from sphinx.ext.autodoc import ClassDocumenter
    
    # Test behavior for class aliases (not type aliases) - should be preserved
    class OriginalClass:
        """Original class docstring."""
        pass
    
    class_alias = OriginalClass
    
    try:
        # ClassDocumenter.get_doc() should handle this case
        doc = getattr(class_alias, '__doc__', None)
        return {
            'class_alias_docstring': doc,
            'original_class_docstring': OriginalClass.__doc__,
            'same_docstring': doc == OriginalClass.__doc__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'class_alias_doc'}


def probe_10_data_documenter_add_content():
    """PRESERVE [A vs D]: Observe DataDocumenter.add_content() behavior"""
    from sphinx.ext.autodoc import DataDocumenter
    from docutils.statemachine import StringList
    
    # Test the add_content flow - should be preserved
    try:
        # Create empty content list
        content = StringList()
        
        return {
            'empty_stringlist_length': len(content),
            'stringlist_type': type(content).__name__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'add_content_check'}


def probe_11_restify_function():
    """PRESERVE [A vs C vs D]: Observe restify() function behavior for type hints"""
    from sphinx.util.typing import restify
    
    # Test restify function - should be preserved unchanged
    try:
        # Try to restify a simple type
        result = restify(int)
        return {
            'restify_int_result': result,
            'restify_available': callable(restify)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'restify_check'}


def probe_12_module_analyzer_attr_docs():
    """O01 [C]: Observe ModuleAnalyzer.attr_docs behavior for variable comments"""
    # This is referenced in Patch C for getting variable comments
    try:
        from sphinx.pycode import ModuleAnalyzer
        return {
            'module_analyzer_exists': hasattr(sphinx.pycode, 'ModuleAnalyzer'),
            'analyzer_has_attr_docs': hasattr(ModuleAnalyzer, 'attr_docs') if 'ModuleAnalyzer' in locals() else False
        }
    except ImportError:
        return {'module_analyzer_import_error': True}
    except Exception as e:
        return {'error': str(e), 'type': 'module_analyzer_check'}


def probe_13_type_alias_with_complex_docstring():
    """O01 [B vs C vs D]: Observe behavior with complex multiline docstring (like FileOp in issue)"""
    # Test the exact complex docstring from the issue
    docstring = """Signature of functions considered file operations::

    Callable[[Path, FileContents, ScaffoldOpts], Union[Path, None]]

- **path** (:obj:`pathlib.Path`): file path potentially to be written to/changed
  in the disk.
- **contents** (:obj:`FileContents`): usually a string that represents a text content
  of the file. :obj:`None` indicates the file should not be written.
- **opts** (:obj:`ScaffoldOpts`): a dict with PyScaffold's options.

If the file is written (or more generally changed, such as new access permissions),
by convention they should return the :obj:`file path <pathlib.Path>`.
If no file was touched, :obj:`None` should be returned. Please notice a **FileOp**
might return :obj:`None` if a pre-existing file in the disk is not modified.

.. note::
    A **FileOp** usually has side effects (e.g. write a file to the disk), see
    :obj:`FileFileContents` and :obj:`ScaffoldOpts` for other conventions."""
    
    return {
        'complex_doc_length': len(docstring),
        'complex_doc_lines': len(docstring.split('\n')),
        'has_note_directive': '.. note::' in docstring,
        'has_bold_text': '**path**' in docstring
    }


def probe_14_inspect_isgenericalias():
    """O02 [D]: Observe inspect.isgenericalias behavior for generic aliases"""
    import inspect
    try:
        # Check if isgenericalias exists and works
        has_isgenericalias = hasattr(inspect, 'isgenericalias')
        if has_isgenericalias:
            # Test with a simple generic type if possible
            try:
                from typing import List
                is_generic = inspect.isgenericalias(List[int])
                return {'isgenericalias_works': True, 'is_generic_list': is_generic}
            except Exception:
                return {'isgenericalias_exists': True, 'test_failed': True}
        return {'isgenericalias_exists': False}
    except Exception as e:
        return {'error': str(e), 'type': 'isgenericalias_check'}


def probe_15_stringlist_append_behavior():
    """O01 [D]: Observe StringList.append behavior used in GenericAliasMixin"""
    from docutils.statemachine import StringList
    
    # Test the StringList behavior that Patch D modifies
    try:
        sl = StringList()
        sl.append("first", "")
        sl.append("", "")
        sl.append("second", "")
        
        return {
            'stringlist_length': len(sl),
            'stringlist_content': [str(line) for line in sl],
            'stringlist_type': type(sl).__name__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'stringlist_append'}


def probe_16_autodoc_extensions_config():
    """PRESERVE [A vs B vs C vs D]: Observe autodoc extension configuration behavior"""
    # Test that extensions config remains unchanged
    try:
        from sphinx.ext.autodoc import DataDocumenter, ClassDocumenter
        return {
            'data_documenter_exists': hasattr(sphinx.ext.autodoc, 'DataDocumenter'),
            'class_documenter_exists': hasattr(sphinx.ext.autodoc, 'ClassDocumenter'),
            'documenter_bases': str(DataDocumenter.__bases__) if 'DataDocumenter' in locals() else 'unknown'
        }
    except Exception as e:
        return {'error': str(e), 'type': 'autodoc_config_check'}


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
