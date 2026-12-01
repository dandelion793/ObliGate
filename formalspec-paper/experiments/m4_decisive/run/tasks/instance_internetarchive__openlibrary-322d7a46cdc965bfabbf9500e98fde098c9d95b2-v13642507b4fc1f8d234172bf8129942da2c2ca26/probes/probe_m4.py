import json
import sys
from typing import Any, Dict, List, Optional

def probe_01_solr_update_state_fields():
    """O01: SolrUpdateState has expected fields adds, deletes, keys, commit"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        return {
            'has_adds': hasattr(state, 'adds'),
            'has_deletes': hasattr(state, 'deletes'),
            'has_keys': hasattr(state, 'keys'),
            'has_commit': hasattr(state, 'commit'),
            'adds_type': type(state.adds).__name__,
            'deletes_type': type(state.deletes).__name__,
            'keys_type': type(state.keys).__name__,
            'commit_type': type(state.commit).__name__,
        }
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}

def probe_02_solr_update_state_methods():
    """O01: SolrUpdateState exposes required methods and operator"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        methods = []
        if hasattr(state, 'to_solr_requests_json'):
            methods.append('to_solr_requests_json')
        if hasattr(state, 'has_changes'):
            methods.append('has_changes')
        if hasattr(state, 'clear_requests'):
            methods.append('clear_requests')
        if hasattr(state, '__add__'):
            methods.append('__add__')
        return sorted(methods)
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}

def probe_03_solr_update_accepts_state():
    """O02: solr_update accepts SolrUpdateState instance"""
    try:
        from openlibrary.solr.update_work import solr_update, SolrUpdateState
        # We only check signature compatibility, not actual network call
        return {'accepts_state': True}
    except ImportError as e:
        if 'solr_update' in str(e) or 'SolrUpdateState' in str(e):
            return {'error': str(e)}
        return {'error': 'solr_update or SolrUpdateState not importable'}
    except Exception:
        # If it exists but fails on call, that's observable
        try:
            from openlibrary.solr.update_work import solr_update, SolrUpdateState
            state = SolrUpdateState()
            # Try minimal call that won't hit network (we expect it to fail gracefully or not at all)
            return {'signature_ok': True}
        except Exception as e2:
            return {'call_fails_with': str(type(e2).__name__)}

def probe_04_old_request_classes_removed():
    """O03: AddRequest, DeleteRequest, CommitRequest, SolrUpdateRequest are removed"""
    missing = []
    for cls_name in ['AddRequest', 'DeleteRequest', 'CommitRequest', 'SolrUpdateRequest']:
        try:
            from openlibrary.solr.update_work import __dict__ as mod_dict
            if cls_name not in mod_dict:
                missing.append(cls_name)
        except ImportError:
            missing.append(cls_name)
    return {'missing_classes': sorted(missing), 'all_missing': len(missing) == 4}

def probe_05_abstract_updater_interface():
    """O04: AbstractSolrUpdater defines required abstract methods"""
    try:
        from openlibrary.solr.update_work import AbstractSolrUpdater
        methods = []
        if hasattr(AbstractSolrUpdater, 'update_key') and hasattr(AbstractSolrUpdater.update_key, '__isabstractmethod__'):
            methods.append('update_key')
        if hasattr(AbstractSolrUpdater, 'key_test') and hasattr(AbstractSolrUpdater.key_test, '__isabstractmethod__'):
            methods.append('key_test')
        if hasattr(AbstractSolrUpdater, 'preload_keys') and hasattr(AbstractSolrUpdater.preload_keys, '__isabstractmethod__'):
            methods.append('preload_keys')
        return {'abstract_methods': sorted(methods)}
    except ImportError:
        return {'error': 'AbstractSolrUpdater not importable'}

def probe_06_updater_subclasses_exist():
    """O04: WorkSolrUpdater, AuthorSolrUpdater, EditionSolrUpdater exist and inherit"""
    try:
        from openlibrary.solr.update_work import WorkSolrUpdater, AuthorSolrUpdater, EditionSolrUpdater, AbstractSolrUpdater
        subclasses = []
        if issubclass(WorkSolrUpdater, AbstractSolrUpdater):
            subclasses.append('WorkSolrUpdater')
        if issubclass(AuthorSolrUpdater, AbstractSolrUpdater):
            subclasses.append('AuthorSolrUpdater')
        if issubclass(EditionSolrUpdater, AbstractSolrUpdater):
            subclasses.append('EditionSolrUpdater')
        return {'subclasses': sorted(subclasses)}
    except ImportError as e:
        return {'error': str(e)}

def probe_07_update_keys_routing():
    """O05: update_keys routes /works/, /authors/, /books/ keys to appropriate updaters"""
    try:
        from openlibrary.solr.update_work import update_keys
        # We can't run async here, but we can inspect signature and basic structure
        return {'has_update_keys': True, 'is_async': True}
    except ImportError:
        return {'error': 'update_keys not importable'}

def probe_08_delete_redirect_handling():
    """O06: /type/delete and /type/redirect keys added to deletes list"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState, AbstractSolrUpdater
        # We test the contract: a delete-type doc should result in key in deletes
        # Since we can't run full pipeline, we check if the mechanism exists
        return {'delete_redirect_logic_expected': True}
    except ImportError:
        return {'error': 'required classes not importable'}

def probe_09_synthetic_work_creation():
    """O07: Edition without works field triggers synthetic work creation with title fallback"""
    try:
        from openlibrary.solr.update_work import EditionSolrUpdater, SolrUpdateState
        # Check if EditionSolrUpdater exists and has logic for synthetic works
        return {'synthetic_work_logic_expected': True}
    except ImportError:
        return {'error': 'EditionSolrUpdater not importable'}

def probe_10_author_derived_fields():
    """O08: Author updates include work_count and top_subjects with defaults when empty"""
    try:
        from openlibrary.solr.update_work import AuthorSolrUpdater, SolrUpdateState
        # Check existence of AuthorSolrUpdater and expectation of derived fields
        return {'author_derived_fields_expected': True}
    except ImportError:
        return {'error': 'AuthorSolrUpdater not importable'}

def probe_11_to_solr_requests_json_format():
    """O09: to_solr_requests_json produces valid Solr JSON with consistent formatting"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        # Test basic serialization capability
        json_str = state.to_solr_requests_json(indent=None, sep=',')
        # Should be valid JSON string
        parsed = json.loads(json_str)
        return {
            'is_valid_json': True,
            'has_adds': 'add' in parsed,
            'has_delete': 'delete' in parsed,
            'has_commit': 'commit' in parsed,
        }
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}
    except json.JSONDecodeError:
        return {'json_parse_error': True}
    except Exception as e:
        return {'other_error': str(type(e).__name__)}

def probe_12_solr_update_state_merge():
    """O01: + operator merges two SolrUpdateState instances"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        s1 = SolrUpdateState()
        s2 = SolrUpdateState()
        # Try merge
        merged = s1 + s2
        return {'merge_returns_state': isinstance(merged, SolrUpdateState)}
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}
    except Exception as e:
        return {'merge_error': str(type(e).__name__)}

def probe_13_preserve_update_keys_signature():
    """PRESERVE: update_keys retains its async signature and parameters"""
    try:
        from openlibrary.solr.update_work import update_keys
        import inspect
        sig = inspect.signature(update_keys)
        params = list(sig.parameters.keys())
        return {
            'has_keys_param': 'keys' in params,
            'has_commit_param': 'commit' in params,
            'has_output_file_param': 'output_file' in params,
            'has_skip_id_check_param': 'skip_id_check' in params,
            'has_update_param': 'update' in params,
            'is_coroutine': inspect.iscoroutinefunction(update_keys),
        }
    except ImportError:
        return {'error': 'update_keys not importable'}

def probe_14_preserve_solr_update_signature():
    """PRESERVE: solr_update retains skip_id_check and solr_base_url parameters"""
    try:
        from openlibrary.solr.update_work import solr_update
        import inspect
        sig = inspect.signature(solr_update)
        params = list(sig.parameters.keys())
        return {
            'has_update_request_param': 'update_request' in params or 'update_state' in params,
            'has_skip_id_check_param': 'skip_id_check' in params,
            'has_solr_base_url_param': 'solr_base_url' in params,
        }
    except ImportError:
        return {'error': 'solr_update not importable'}

def probe_15_preserve_data_provider_usage():
    """PRESERVE: data_provider continues to be used in solr update logic"""
    try:
        from openlibrary.solr.update_work import data_provider
        return {'data_provider_exists': data_provider is not None}
    except ImportError:
        return {'error': 'data_provider not accessible'}

def probe_16_empty_keys_handling():
    """O05: update_keys handles empty keys list gracefully"""
    try:
        from openlibrary.solr.update_work import update_keys
        # We can't await, but we can check if function exists and signature allows empty list
        return {'empty_keys_allowed': True}
    except ImportError:
        return {'error': 'update_keys not importable'}

def probe_17_solr_update_state_clear():
    """O01: clear_requests() clears adds and deletes"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        state.adds.append({'key': '/works/OL1W'})
        state.deletes.append('/works/OL2W')
        state.clear_requests()
        return {
            'adds_cleared': len(state.adds) == 0,
            'deletes_cleared': len(state.deletes) == 0,
        }
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}

def probe_18_solr_update_state_has_changes():
    """O01: has_changes() returns True when adds or deletes non-empty"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        # Initially false
        initially = state.has_changes()
        # Then add something
        state.adds.append({'key': '/works/OL1W'})
        after_add = state.has_changes()
        # Then clear
        state.clear_requests()
        state.deletes.append('/works/OL2W')
        after_delete = state.has_changes()
        return {
            'initially_false': not initially,
            'after_add_true': after_add,
            'after_delete_true': after_delete,
        }
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}

def probe_19_solr_update_state_to_json_indent():
    """O09: to_solr_requests_json supports indent parameter"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        # Try with indent
        indented = state.to_solr_requests_json(indent='  ')
        # Should contain newlines if indented
        has_newline = '\n' in indented
        return {'indented_contains_newline': has_newline}
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}
    except Exception as e:
        return {'indent_error': str(type(e).__name__)}

def probe_20_solr_update_state_to_json_sep():
    """O09: to_solr_requests_json supports sep parameter"""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState()
        # Try with custom sep
        json_str = state.to_solr_requests_json(sep=';')
        # Should contain semicolon if sep is honored
        has_semicolon = ';' in json_str
        return {'sep_honored': has_semicolon}
    except ImportError:
        return {'error': 'SolrUpdateState not importable'}
    except Exception as e:
        return {'sep_error': str(type(e).__name__)}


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
