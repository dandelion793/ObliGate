import sys
import tempfile
import os
from unittest.mock import Mock, patch

def probe_01_genindex_warning_suppressed():
    """O01: resolve method should not emit warning for 'genindex' when html_use_index=True"""
    # Import inside function to avoid early import errors
    from sphinx.environment.adapters.toctree import TocTree
    
    # Mock environment with html_use_index=True
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = True
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    # Create TocTree adapter
    toctree = TocTree(env)
    
    # Try to resolve genindex - should not warn and should return valid result
    try:
        result = toctree.resolve('genindex', 'index', 1)
        # Return whether result is non-None (indicating successful resolution)
        return result is not None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_02_modindex_warning_suppressed():
    """O01: resolve method should not emit warning for 'modindex' when html_use_modindex=True"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = True
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('modindex', 'index', 1)
        return result is not None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_03_search_warning_suppressed():
    """O01: resolve method should not emit warning for 'search' when html_search=True"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = True
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('search', 'index', 1)
        return result is not None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_04_genindex_not_enabled_warning():
    """O03: resolve method should preserve existing behavior for non-special docs (genindex disabled)"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('genindex', 'index', 1)
        # Should return None or raise exception when disabled
        return result is None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_05_nonexistent_doc_warning():
    """O03: resolve method should trigger warning for truly nonexistent document"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('nonexistent_doc', 'index', 1)
        return result is None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_06_existing_doc_resolves():
    """PRESERVE: resolve method should successfully resolve existing documents"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True, 'existing_doc': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('existing_doc', 'index', 1)
        return result is not None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_07_empty_ref_handling():
    """O03: resolve method should handle empty string reference appropriately"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('', 'index', 1)
        return result is None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_08_none_ref_handling():
    """O03: resolve method should handle None reference appropriately"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve(None, 'index', 1)
        return result is None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_09_genindex_in_toc_tree():
    """O02: resolve method should include 'genindex' in TOC tree when enabled"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = True
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('genindex', 'index', 1)
        # Check if result has expected structure for special documents
        if hasattr(result, 'docname'):
            return result.docname == 'genindex'
        elif isinstance(result, dict) and 'docname' in result:
            return result['docname'] == 'genindex'
        else:
            return str(type(result))
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_modindex_in_toc_tree():
    """O02: resolve method should include 'modindex' in TOC tree when enabled"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = True
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('modindex', 'index', 1)
        if hasattr(result, 'docname'):
            return result.docname == 'modindex'
        elif isinstance(result, dict) and 'docname' in result:
            return result['docname'] == 'modindex'
        else:
            return str(type(result))
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_11_search_in_toc_tree():
    """O02: resolve method should include 'search' in TOC tree when enabled"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = True
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        result = toctree.resolve('search', 'index', 1)
        if hasattr(result, 'docname'):
            return result.docname == 'search'
        elif isinstance(result, dict) and 'docname' in result:
            return result['docname'] == 'search'
        else:
            return str(type(result))
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_12_all_special_docs_enabled():
    """O04: all three special documents should be valid when their respective features are enabled"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = True
    env.config.html_use_modindex = True
    env.config.html_search = True
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    results = {}
    for doc in ['genindex', 'modindex', 'search']:
        try:
            result = toctree.resolve(doc, 'index', 1)
            results[doc] = result is not None
        except Exception as e:
            results[doc] = f"exception: {type(e).__name__}"
    
    return results

def probe_13_mixed_enabled_disabled():
    """O04: mixed enabled/disabled states should work correctly"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = True
    env.config.html_use_modindex = False
    env.config.html_search = True
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    results = {}
    for doc in ['genindex', 'modindex', 'search']:
        try:
            result = toctree.resolve(doc, 'index', 1)
            results[doc] = result is not None
        except Exception as e:
            results[doc] = f"exception: {type(e).__name__}"
    
    return results

def probe_14_case_sensitivity():
    """O03: resolve method should preserve case sensitivity for regular documents"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True, 'MyDocument': True}
    
    toctree = TocTree(env)
    
    try:
        # Should resolve exact match
        exact_result = toctree.resolve('MyDocument', 'index', 1)
        # Should not resolve case-insensitive match
        case_result = toctree.resolve('mydocument', 'index', 1)
        return {
            'exact_match': exact_result is not None,
            'case_insensitive': case_result is None
        }
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_15_whitespace_handling():
    """O03: resolve method should handle whitespace in references appropriately"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        # Test various whitespace cases
        results = {}
        for ref in [' genindex ', '\tmodindex\n', '  search  ']:
            try:
                result = toctree.resolve(ref, 'index', 1)
                results[ref.strip()] = result is None
            except Exception:
                results[ref.strip()] = True
        return results
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_16_backward_compatibility_existing():
    """PRESERVE: existing toctree directives that work correctly must continue to work"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True, 'chapter1': True, 'chapter2': True}
    
    toctree = TocTree(env)
    
    try:
        # Test normal document resolution
        chapter1_result = toctree.resolve('chapter1', 'index', 1)
        chapter2_result = toctree.resolve('chapter2', 'index', 1)
        return {
            'chapter1_resolves': chapter1_result is not None,
            'chapter2_resolves': chapter2_result is not None
        }
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_17_backward_compatibility_missing():
    """PRESERVE: existing behavior for missing documents should remain unchanged"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = False
    env.config.html_use_modindex = False
    env.config.html_search = False
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        # This should fail as before
        result = toctree.resolve('missing_doc', 'index', 1)
        return result is None
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_18_special_docs_case_insensitive():
    """O04: special documents should be case-insensitive in matching"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = True
    env.config.html_use_modindex = True
    env.config.html_search = True
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        # Test case variations of special documents
        results = {}
        for ref in ['GENINDEX', 'GenIndex', 'MODINDEX', 'ModIndex', 'SEARCH', 'Search']:
            try:
                result = toctree.resolve(ref, 'index', 1)
                results[ref] = result is not None
            except Exception:
                results[ref] = False
        return results
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_19_empty_config_handling():
    """O03: resolve method should handle missing config attributes gracefully"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    # Don't set any html_* config attributes
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        # Should not crash when config attributes are missing
        result = toctree.resolve('genindex', 'index', 1)
        return result is None
    except AttributeError:
        return "config_attribute_missing"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_20_multiple_references():
    """O02: resolve method should handle multiple special document references"""
    from sphinx.environment.adapters.toctree import TocTree
    
    env = Mock()
    env.config = Mock()
    env.config.html_use_index = True
    env.config.html_use_modindex = True
    env.config.html_search = True
    env.found_docs = {'index': True}
    
    toctree = TocTree(env)
    
    try:
        # Simulate processing multiple references in sequence
        refs = ['genindex', 'modindex', 'search', 'genindex']
        results = []
        for ref in refs:
            result = toctree.resolve(ref, 'index', 1)
            results.append(result is not None)
        return results
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
