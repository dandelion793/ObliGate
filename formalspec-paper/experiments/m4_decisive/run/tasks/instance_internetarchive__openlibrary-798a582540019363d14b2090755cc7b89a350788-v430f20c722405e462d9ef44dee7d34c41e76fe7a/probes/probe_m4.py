"""PROBES for ListMixin consolidation change request."""

import sys
from unittest.mock import patch, MagicMock

def probe_01_list_class_registered():
    """O01: The `List` class must serve as the registered implementation for the `/type/list` thing."""
    try:
        from openlibrary.core.lists.model import List
        from infogami.infobase.client import Thing
        # Check inheritance
        if not issubclass(List, Thing):
            return {"inherits_from_Thing": False}
        # Check module location
        return {
            "module": List.__module__,
            "inherits_from_Thing": issubclass(List, Thing),
            "has_get_owner": hasattr(List, 'get_owner'),
            "has_add_seed": hasattr(List, 'add_seed'),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_02_get_owner_person_key():
    """O02: The `get_owner` method of a `List` must return the corresponding `/people/<name>` user object when the list key follows the format `/people/<name>/lists/OL…L`."""
    try:
        from openlibrary.core.lists.model import List
        # Mock a List instance with a person-keyed list
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/people/john_doe/lists/OL1L', 'name': 'My List'})
        # We can't construct real User without site, so observe behavior
        owner = mock_list.get_owner()
        return {
            "key": mock_list.key,
            "get_owner_returns": type(owner).__name__ if owner else None,
            "has_owner_method": hasattr(mock_list, 'get_owner'),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_03_register_models_called_at_startup():
    """O03: At application startup, the `/type/list` thing and the `lists` changeset must be registered from the core lists model module."""
    try:
        from openlibrary.core.lists.model import register_models
        # Check if function exists and is callable
        return {
            "register_models_exists": callable(register_models),
            "register_models_module": register_models.__module__,
        }
    except ImportError:
        return {"error": "register_models_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_04_lists_changeset_registered_only_once():
    """O04: The `lists` changeset must be registered only within the core lists model module."""
    try:
        # Look for registration calls in known modules
        import openlibrary.core.lists.model
        import openlibrary.core.models
        import openlibrary.plugins.upstream.models
        import openlibrary.plugins.openlibrary.lists

        # Count occurrences of 'lists' in register_models calls or direct registrations
        # We'll check module source for patterns (simplified heuristic)
        model_source = openlibrary.core.lists.model.__file__
        core_models_source = openlibrary.core.models.__file__
        upstream_models_source = openlibrary.plugins.upstream.models.__file__
        lists_plugin_source = openlibrary.plugins.openlibrary.lists.__file__

        # In practice, we'd scan source, but here we simulate by checking imports and attributes
        has_register_in_model = hasattr(openlibrary.core.lists.model, 'register_models')
        has_register_in_core = hasattr(openlibrary.core.models, 'register_models')
        has_register_in_upstream = hasattr(openlibrary.plugins.upstream.models, 'register_models')
        has_register_in_lists = hasattr(openlibrary.plugins.openlibrary.lists, 'register_models')

        return {
            "lists_model_has_register": has_register_in_model,
            "core_models_has_register": has_register_in_core,
            "upstream_models_has_register": has_register_in_upstream,
            "lists_plugin_has_register": has_register_in_lists,
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_05_listmixin_removed():
    """O05: The legacy `ListMixin` must be fully removed."""
    try:
        from openlibrary.core.lists.model import ListMixin
        return {"ListMixin_still_exists": True}
    except ImportError:
        return {"ListMixin_still_exists": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_06_list_url_method_exists():
    """PRESERVE: `url` method exists on List and returns string."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test'})
        url_result = mock_list.url()
        return {
            "url_method_exists": hasattr(mock_list, 'url'),
            "url_result_type": type(url_result).__name__,
            "url_is_string": isinstance(url_result, str),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_07_list_get_url_suffix_exists():
    """PRESERVE: `get_url_suffix` method exists on List and returns string."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test List'})
        suffix = mock_list.get_url_suffix()
        return {
            "get_url_suffix_method_exists": hasattr(mock_list, 'get_url_suffix'),
            "suffix_type": type(suffix).__name__,
            "suffix_is_string": isinstance(suffix, str),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_08_list_get_cover_exists():
    """PRESERVE: `get_cover` method exists on List."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test'})
        cover = mock_list.get_cover()
        return {
            "get_cover_method_exists": hasattr(mock_list, 'get_cover'),
            "cover_result": type(cover).__name__ if cover else "None",
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_09_list_get_tags_exists():
    """PRESERVE: `get_tags` method exists on List."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test', 'tags': []})
        tags = mock_list.get_tags()
        return {
            "get_tags_method_exists": hasattr(mock_list, 'get_tags'),
            "tags_result_type": type(tags).__name__,
            "tags_is_list": isinstance(tags, list),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_10_list_add_seed_exists():
    """PRESERVE: `add_seed` method exists on List."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test', 'seeds': []})
        result = mock_list.add_seed({'key': '/books/OL1M'})
        return {
            "add_seed_method_exists": hasattr(mock_list, 'add_seed'),
            "add_seed_returns_bool": isinstance(result, bool),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_11_list_remove_seed_exists():
    """PRESERVE: `remove_seed` method exists on List."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test', 'seeds': [{'key': '/books/OL1M'}]})
        result = mock_list.remove_seed({'key': '/books/OL1M'})
        return {
            "remove_seed_method_exists": hasattr(mock_list, 'remove_seed'),
            "remove_seed_returns_bool": isinstance(result, bool),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_12_list_repr_exists():
    """PRESERVE: `__repr__` method exists on List and returns string."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Test'})
        repr_str = repr(mock_list)
        return {
            "repr_method_exists": hasattr(mock_list, '__repr__'),
            "repr_result_type": type(repr_str).__name__,
            "repr_is_string": isinstance(repr_str, str),
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_13_listchangeset_class_exists():
    """O01: `ListChangeset` class must exist in core lists model."""
    try:
        from openlibrary.core.lists.model import ListChangeset
        return {
            "ListChangeset_exists": True,
            "ListChangeset_module": ListChangeset.__module__,
            "inherits_from_Changeset": hasattr(ListChangeset, '__bases__') and any('Changeset' in str(b) for b in ListChangeset.__bases__),
        }
    except ImportError:
        return {"ListChangeset_exists": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_14_listchangeset_get_added_seed_exists():
    """O01: `ListChangeset.get_added_seed` method exists."""
    try:
        from openlibrary.core.lists.model import ListChangeset
        # Mock minimal instance
        mock_changeset = ListChangeset(MagicMock(), MagicMock())
        return {
            "get_added_seed_method_exists": hasattr(mock_changeset, 'get_added_seed'),
        }
    except ImportError:
        return {"error": "ListChangeset_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_15_listchangeset_get_removed_seed_exists():
    """O01: `ListChangeset.get_removed_seed` method exists."""
    try:
        from openlibrary.core.lists.model import ListChangeset
        mock_changeset = ListChangeset(MagicMock(), MagicMock())
        return {
            "get_removed_seed_method_exists": hasattr(mock_changeset, 'get_removed_seed'),
        }
    except ImportError:
        return {"error": "ListChangeset_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_16_listchangeset_get_list_exists():
    """O01: `ListChangeset.get_list` method exists."""
    try:
        from openlibrary.core.lists.model import ListChangeset
        mock_changeset = ListChangeset(MagicMock(), MagicMock())
        return {
            "get_list_method_exists": hasattr(mock_changeset, 'get_list'),
        }
    except ImportError:
        return {"error": "ListChangeset_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_17_listchangeset_get_seed_exists():
    """O01: `ListChangeset.get_seed` method exists."""
    try:
        from openlibrary.core.lists.model import ListChangeset
        mock_changeset = ListChangeset(MagicMock(), MagicMock())
        return {
            "get_seed_method_exists": hasattr(mock_changeset, 'get_seed'),
        }
    except ImportError:
        return {"error": "ListChangeset_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_18_list_get_owner_edge_case_empty_key():
    """O02: `get_owner` handles empty/invalid key gracefully."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '', 'name': 'Empty Key'})
        owner = mock_list.get_owner()
        return {
            "key": mock_list.key,
            "get_owner_result": None if owner is None else "non_none",
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_19_list_get_owner_edge_case_no_people_prefix():
    """O02: `get_owner` handles non-person keys (e.g., global lists)."""
    try:
        from openlibrary.core.lists.model import List
        mock_site = MagicMock()
        mock_list = List(mock_site, {'key': '/lists/OL1L', 'name': 'Global List'})
        owner = mock_list.get_owner()
        return {
            "key": mock_list.key,
            "get_owner_result": None if owner is None else "non_none",
        }
    except ImportError:
        return {"error": "List_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_20_register_models_side_effects():
    """O03: `register_models` performs registration without exceptions."""
    try:
        from openlibrary.core.lists.model import register_models
        # Capture what happens during registration (mock side effects)
        with patch('openlibrary.core.lists.model.register_thing_type') as mock_reg_type, \
             patch('openlibrary.core.lists.model.register_changeset_type') as mock_reg_changeset:
            register_models()
            return {
                "register_thing_type_called": mock_reg_type.called,
                "register_changeset_type_called": mock_reg_changeset.called,
            }
    except ImportError:
        return {"error": "register_models_not_importable"}
    except Exception as e:
        return {"error": str(type(e).__name__)}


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
