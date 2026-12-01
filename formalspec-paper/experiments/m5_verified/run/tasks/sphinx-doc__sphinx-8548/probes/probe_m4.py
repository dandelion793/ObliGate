"""
PROBES for autodoc inherited-members attribute docstring caching fix.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_inherited_attr_docstring_lookup():
    """PRESERVE: Verify that autodoc's docstring lookup mechanism exists and is callable"""
    from sphinx.ext.autodoc import getdoc
    # This is a basic smoke test that the function exists and can be imported
    # We don't call it with real objects since we need to avoid side effects
    return callable(getdoc)


def probe_02_inherited_members_option_default():
    """PRESERVE: Verify inherited-members option defaults to 'object'"""
    from sphinx.ext.autodoc import inherited_members_option
    result = inherited_members_option(None)
    return result


def probe_03_inherited_members_option_custom():
    """PRESERVE: Verify inherited-members option accepts custom values"""
    from sphinx.ext.autodoc import inherited_members_option
    result = inherited_members_option('BaseClass')
    return result


def probe_04_autodoc_attrgetter_exists():
    """PRESERVE: Verify autodoc_attrgetter function exists in module namespace"""
    # Check if the function is available (it's referenced in Documenter.get_attr)
    import sphinx.ext.autodoc
    return hasattr(sphinx.ext.autodoc, 'autodoc_attrgetter')


def probe_05_documenter_get_attr_signature():
    """PRESERVE: Verify Documenter.get_attr has expected signature"""
    from sphinx.ext.autodoc import Documenter
    import inspect
    sig = inspect.signature(Documenter.get_attr)
    params = list(sig.parameters.keys())
    return params


def probe_06_inherited_attr_search_key_structure():
    """O03: Verify current docstring cache search key uses (namespace, attrname) tuple"""
    # The issue states: "autodoc searches for a cached docstring using (namespace, attrname) as search-key"
    # We'll check if the pattern appears in the source by looking for relevant patterns
    import sphinx.ext.autodoc
    import inspect
    source = inspect.getsource(sphinx.ext.autodoc.Documenter.get_attr)
    # Look for patterns that suggest namespace/attrname usage in caching
    # Since we can't execute the actual cache logic without setup, we look for evidence of the pattern
    return {
        'has_namespace_attr_pattern': 'namespace' in source and 'attrname' in source,
        'has_tuple_pattern': '(' in source and 'namespace' in source and 'attrname' in source
    }


def probe_07_inherited_attr_baseclass_check_absence():
    """O03: Verify current implementation does NOT check for baseclass-namespace in docstring lookup"""
    # The issue states: "doesn't check for baseclass-namespace"
    import sphinx.ext.autodoc
    import inspect
    source = inspect.getsource(sphinx.ext.autodoc.Documenter.get_attr)
    # Look for absence of baseclass/inheritance-related terms in the get_attr method
    return {
        'has_baseclass_check': 'baseclass' in source or 'baseclass' in source.lower() or 'mro' in source or 'bases' in source,
        'has_inheritance_check': 'inherit' in source or 'inherited' in source or 'mro' in source or 'getattr' in source and 'super' in source
    }


def probe_08_documenter_class_members_method_exists():
    """PRESERVE: Verify Documenter has get_object_members method"""
    from sphinx.ext.autodoc import Documenter
    return hasattr(Documenter, 'get_object_members') and callable(getattr(Documenter, 'get_object_members'))


def probe_09_autodoc_importer_functions_exist():
    """PRESERVE: Verify autodoc importer functions exist"""
    from sphinx.ext.autodoc.importer import get_class_members, get_module_members, get_object_members
    return {
        'get_class_members': callable(get_class_members),
        'get_module_members': callable(get_module_members),
        'get_object_members': callable(get_object_members)
    }


def probe_10_inherited_members_option_type():
    """PRESERVE: Verify inherited_members_option returns expected types"""
    from sphinx.ext.autodoc import inherited_members_option
    default_result = inherited_members_option(None)
    custom_result = inherited_members_option(['A', 'B'])
    return {
        'default_type': type(default_result).__name__,
        'custom_type': type(custom_result).__name__,
        'default_value': default_result
    }


def probe_11_documenter_init_attributes():
    """PRESERVE: Verify Documenter.__init__ sets expected attributes"""
    from sphinx.ext.autodoc import Documenter
    # We can't instantiate without proper environment, but we can check signature
    import inspect
    sig = inspect.signature(Documenter.__init__)
    params = list(sig.parameters.keys())
    return params


def probe_12_inherited_attr_docstring_cache_location():
    """O03: Verify docstring cache location doesn't include baseclass namespace"""
    # Look for caching mechanism in the source - check for cache-related patterns
    import sphinx.ext.autodoc
    import inspect
    # Search for cache-related terms in the module
    module_source = inspect.getsource(sphinx.ext.autodoc)
    cache_terms = ['cache', 'cached', 'memoize', 'lru_cache']
    found_terms = [term for term in cache_terms if term in module_source.lower()]
    # Also check for namespace-related caching patterns
    namespace_cache_patterns = ['namespace' in module_source and 'cache' in module_source,
                               'attrname' in module_source and 'cache' in module_source]
    return {
        'cache_terms_found': found_terms,
        'namespace_cache_patterns': namespace_cache_patterns
    }


def probe_13_documenter_can_document_member_signature():
    """PRESERVE: Verify can_document_member has expected signature"""
    from sphinx.ext.autodoc import Documenter
    import inspect
    sig = inspect.signature(Documenter.can_document_member)
    params = list(sig.parameters.keys())
    return params


def probe_14_autodoc_option_spec_structure():
    """PRESERVE: Verify autodoc option spec structure"""
    from sphinx.ext.autodoc import Documenter
    return {
        'option_spec_keys': list(Documenter.option_spec.keys()),
        'option_spec_values': [callable(v) for v in Documenter.option_spec.values()]
    }


def probe_15_inherited_members_option_none_handling():
    """O03: Verify inherited-members option handling of None input"""
    from sphinx.ext.autodoc import inherited_members_option
    # The issue mentions the default behavior when None is passed
    result = inherited_members_option(None)
    return result


def probe_16_documenter_get_attr_docstring_call():
    """O03: Verify get_attr method signature suggests docstring retrieval pattern"""
    from sphinx.ext.autodoc import Documenter
    import inspect
    sig = inspect.signature(Documenter.get_attr)
    # Check if the method signature suggests it's used for docstring retrieval
    # The issue is about docstring caching, so we look for docstring-related parameters
    return str(sig)


def probe_17_autodoc_module_analyzer_usage():
    """PRESERVE: Verify ModuleAnalyzer is used in autodoc"""
    from sphinx.ext.autodoc import Documenter
    # Check if analyzer attribute is used in the class
    import inspect
    source = inspect.getsource(Documenter.__init__)
    return 'analyzer' in source and 'ModuleAnalyzer' in source


def probe_18_inherited_members_option_string_input():
    """O03: Verify inherited-members option handles string input correctly"""
    from sphinx.ext.autodoc import inherited_members_option
    result = inherited_members_option('BaseClass')
    return {
        'input': 'BaseClass',
        'result': result,
        'type': type(result).__name__
    }


def probe_19_documenter_resolve_name_signature():
    """PRESERVE: Verify resolve_name has expected signature"""
    from sphinx.ext.autodoc import Documenter
    import inspect
    sig = inspect.signature(Documenter.resolve_name)
    params = list(sig.parameters.keys())
    return params


def probe_20_autodoc_safe_getattr_usage():
    """PRESERVE: Verify safe_getattr is imported and available"""
    from sphinx.ext.autodoc import safe_getattr
    return callable(safe_getattr)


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
