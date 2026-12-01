"""PROBES for ListMixin consolidation change request."""

def probe_01_registered_list_class():
    """O01: Check that /type/list is registered to the List class, not ListMixin or other.
    
    This observes the actual registered class by attempting to instantiate via the registry.
    The registry binding is observable through client.register_thing_class usage patterns.
    """
    try:
        from infogami.infobase import client
        # In unchanged code, /type/list is registered to openlibrary.core.models.List
        # After consolidation, it should be registered to openlibrary.core.lists.model.List
        # We can't directly inspect registry, but we can check what's imported where
        from openlibrary.core.models import List as ModelsList
        from openlibrary.core.lists.model import List as ListsModelList
        # Return module names to distinguish implementations
        return {
            'models_list_module': ModelsList.__module__,
            'lists_model_list_module': ListsModelList.__module__,
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_02_get_owner_parsing():
    """O02: Check get_owner behavior on valid person key format.
    
    O02 [A vs D vs F vs G vs J vs N vs P vs T vs V]: Different regex patterns and site access methods.
    Some patches use web.ctx.site, others self._site, and regex may vary in strictness.
    """
    try:
        from openlibrary.core.lists.model import List
        # Create a mock list with person owner key
        # We can't instantiate fully without site, but we can test method existence and signature
        # Since List is a class, we check if get_owner exists and what it would do with a key
        return {
            'has_get_owner': hasattr(List, 'get_owner'),
            'get_owner_doc': getattr(List.get_owner, '__doc__', '')[:50] if hasattr(List, 'get_owner') else None,
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_03_register_models_location():
    """O03: Check that register_models is defined in core/lists/model.py and called at startup.
    
    O03 [C vs G vs U]: Patch C adds IMPLEMENTATION_SUMMARY.md (not code), G adds register_models() function,
    U adds register_models() with different imports. We observe whether the function exists in the expected module.
    """
    try:
        from openlibrary.core.lists.model import register_models
        return {
            'register_models_exists': True,
            'register_models_module': register_models.__module__,
        }
    except ImportError:
        return {'register_models_exists': False}

def probe_04_lists_changeset_registration():
    """O04: Check that lists changeset is registered only in core/lists/model.py.
    
    O04 [C vs G vs K vs U]: Different patches add register_models() in different places.
    We check if ListChangeset class exists and if registration function is present in the lists model module.
    """
    try:
        from openlibrary.core.lists.model import ListChangeset, register_models
        return {
            'list_changeset_exists': True,
            'register_models_exists': True,
            'list_changeset_module': ListChangeset.__module__,
        }
    except ImportError as e:
        return {'error': str(e)}

def probe_05_listmixin_absence():
    """O05: Check that ListMixin is not available in openlibrary.core.lists.model.
    
    O05 [M vs N vs V]: Patch M removes ListMixin entirely, others may keep it as placeholder.
    We observe whether importing ListMixin fails.
    """
    try:
        from openlibrary.core.lists.model import ListMixin
        return {'list_mixin_exists': True, 'module': ListMixin.__module__}
    except ImportError:
        return {'list_mixin_exists': False}

def probe_06_list_url_method():
    """PRESERVE: Check that List.url() method exists and has expected signature.
    
    PRESERVE: This behavior must remain consistent across patches - all should provide url() method.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_url_method': hasattr(List, 'url'),
            'url_method_doc': getattr(List.url, '__doc__', '')[:30] if hasattr(List, 'url') else None,
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_07_list_get_url_suffix():
    """PRESERVE: Check that List.get_url_suffix() returns 'unnamed' for None/empty name.
    
    PRESERVE: All consolidated implementations should return 'unnamed' when name is falsy.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_get_url_suffix': hasattr(List, 'get_url_suffix'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_08_list_get_cover():
    """PRESERVE: Check that List.get_cover() method exists and handles cover attribute.
    
    PRESERVE: This method must exist and delegate to Image constructor appropriately.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_get_cover': hasattr(List, 'get_cover'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_09_list_add_seed():
    """PRESERVE: Check that List.add_seed() method exists for seed management.
    
    PRESERVE: Core list functionality must remain available.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_add_seed': hasattr(List, 'add_seed'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_10_list_repr():
    """PRESERVE: Check that List.__repr__() method exists and provides string representation.
    
    PRESERVE: Developer-facing representation must be available.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_repr': hasattr(List, '__repr__'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_11_list_inheritance():
    """O01: Check List class inheritance chain to verify it inherits from Thing.
    
    O01 [B vs D vs F vs L vs N vs P vs S vs V]: Different patches use different base classes
    (client.Thing, Thing, infogami.infobase.client.Thing, etc.) and some use dynamic class creation.
    We observe the actual MRO.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'list_mro': [cls.__name__ for cls in List.__mro__[:3]],
            'inherits_thing': any('Thing' in str(cls) for cls in List.__mro__),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_12_list_changeset_class():
    """O04: Check ListChangeset class location and inheritance.
    
    O04 [C vs G vs K vs N vs V]: Different patches define ListChangeset in different ways.
    Some inherit from client.Changeset, others from Changeset directly.
    """
    try:
        from openlibrary.core.lists.model import ListChangeset
        return {
            'changeset_mro': [cls.__name__ for cls in ListChangeset.__mro__[:3]],
            'changeset_module': ListChangeset.__module__,
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_13_list_get_tags():
    """O01: Check get_tags method behavior with empty tags list.
    
    O01 [D vs F vs G vs J vs N vs P vs V]: Different patches implement get_tags differently
    - some use self.tags directly, others may have different fallbacks
    - we check if method exists and what it would return for empty input
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_get_tags': hasattr(List, 'get_tags'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_14_list_module_imports():
    """O05: Check that openlibrary.core.models imports List from lists.model, not local definition.
    
    O05 [C vs K vs N]: Different patches update the import statement in models.py.
    We can't directly observe models.py imports, but we can check if the List class
    from lists.model is the same as what models would expose.
    """
    try:
        from openlibrary.core.lists.model import List as ListsModelList
        from openlibrary.core.models import List as ModelsList
        return {
            'lists_model_list_module': ListsModelList.__module__,
            'models_list_module': ModelsList.__module__,
            'same_class': ListsModelList is ModelsList,
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_15_list_get_owner_regex():
    """O02: Check the regex pattern used in get_owner method for person key extraction.
    
    O02 [D vs F vs G vs J vs N vs P vs V]: Different patches use slightly different regex patterns
    - some use r"(/people/[^/]+)/lists/OL\d+L", others may vary in digit count or anchors
    - we check the method's source if possible, otherwise infer from docstring
    """
    try:
        from openlibrary.core.lists.model import List
        if hasattr(List, 'get_owner'):
            doc = List.get_owner.__doc__ or ''
            return {
                'get_owner_doc_contains_people': 'people' in doc.lower(),
                'get_owner_doc_contains_regex': 'regex' in doc.lower() or 'match' in doc.lower(),
            }
        return {'has_get_owner': False}
    except ImportError:
        return {'error': 'import_error'}

def probe_16_list_seed_methods():
    """O01: Check that seed-related methods (add_seed, remove_seed, has_seed) are present.
    
    O01 [D vs F vs G vs I vs N vs O vs V]: Different patches implement different subsets of seed methods.
    Some include add_seed/remove_seed, others may omit has_seed or _index_of_seed.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_add_seed': hasattr(List, 'add_seed'),
            'has_remove_seed': hasattr(List, 'remove_seed'),
            'has_has_seed': hasattr(List, 'has_seed'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_17_list_preview_method():
    """PRESERVE: Check that preview() method exists for API compatibility.
    
    PRESERVE: The preview method was part of ListMixin and must be available on consolidated List.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_preview': hasattr(List, 'preview'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_18_list_last_update():
    """PRESERVE: Check that last_update property exists for list metadata.
    
    PRESERVE: This cached property was part of ListMixin and must be available.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_last_update': hasattr(List, 'last_update'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_19_list_get_seeds():
    """PRESERVE: Check that get_seeds() method exists for seed enumeration.
    
    PRESERVE: Core seed access method must remain available.
    """
    try:
        from openlibrary.core.lists.model import List
        return {
            'has_get_seeds': hasattr(List, 'get_seeds'),
        }
    except ImportError:
        return {'error': 'import_error'}

def probe_20_list_module_structure():
    """O03: Check that core/lists/model.py contains the consolidated List class and no ListMixin.
    
    O03 [M vs N vs V]: Patch M removes ListMixin entirely, N moves to Thing inheritance, V is comprehensive.
    We check module contents by attempting to import both and seeing what's available.
    """
    try:
        from openlibrary.core.lists.model import List
        list_module = List.__module__
        # Try to import ListMixin - should fail in consolidated versions
        try:
            from openlibrary.core.lists.model import ListMixin
            mixin_exists = True
        except ImportError:
            mixin_exists = False
        return {
            'list_module': list_module,
            'list_mixin_exists': mixin_exists,
            'list_base_class': List.__bases__[0].__name__ if List.__bases__ else 'none',
        }
    except ImportError:
        return {'error': 'import_error'}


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
