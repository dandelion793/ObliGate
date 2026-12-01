import json
import sys
from typing import Any, Dict, List, Optional

def probe_01_class_exists():
    """O01: SolrUpdateState class is defined and instantiable."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        instance = SolrUpdateState()
        return {'has_adds': hasattr(instance, 'adds'), 'has_deletes': hasattr(instance, 'deletes')}
    except ImportError:
        return {'error': 'SolrUpdateState not found'}
    except Exception as e:
        return {'error': str(e)}

def probe_02_to_solr_requests_json_signature():
    """O01: to_solr_requests_json accepts indent and sep parameters."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        instance = SolrUpdateState()
        # Test signature by calling with parameters
        result1 = instance.to_solr_requests_json(indent=None)
        result2 = instance.to_solr_requests_json(sep=';')
        return {'result1_type': type(result1).__name__, 'result2_type': type(result2).__name__}
    except Exception as e:
        return {'error': str(e)}

def probe_03_has_changes_empty():
    """O01: has_changes returns False for empty state."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        instance = SolrUpdateState()
        return {'has_changes': instance.has_changes()}
    except Exception as e:
        return {'error': str(e)}

def probe_04_clear_requests_resets():
    """O01: clear_requests clears adds and deletes."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        instance = SolrUpdateState(adds=[{'key': '/works/OL1W'}], deletes=['/works/OL2W'])
        instance.clear_requests()
        return {'adds_len': len(instance.adds), 'deletes_len': len(instance.deletes)}
    except Exception as e:
        return {'error': str(e)}

def probe_05_add_operator_merge():
    """O01: + operator merges two SolrUpdateState instances."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        s1 = SolrUpdateState(adds=[{'key': '/works/OL1W'}], deletes=['/works/OL2W'])
        s2 = SolrUpdateState(adds=[{'key': '/authors/OL1A'}], deletes=['/authors/OL2A'])
        merged = s1 + s2
        return {
            'merged_adds_len': len(merged.adds),
            'merged_deletes_len': len(merged.deletes),
            'merged_commit': merged.commit
        }
    except Exception as e:
        return {'error': str(e)}

def probe_06_solr_update_accepts_state():
    """O02: solr_update accepts SolrUpdateState instance."""
    try:
        from openlibrary.solr.update_work import solr_update, SolrUpdateState
        # We can't actually send to Solr, but we can check if it accepts the type
        # Try to call with minimal state - expect either success or type error
        state = SolrUpdateState()
        # If function exists and accepts state, this won't raise TypeError for wrong arg type
        sig = getattr(solr_update, '__annotations__', {})
        has_state_param = 'update_request' in sig or 'req' in sig or len(sig) > 0
        return {'has_state_param': has_state_param, 'state_type': type(state).__name__}
    except ImportError:
        return {'error': 'solr_update or SolrUpdateState not found'}
    except Exception as e:
        return {'error': str(e)}

def probe_07_legacy_classes_removed():
    """O03: Legacy request classes are removed or deprecated."""
    try:
        from openlibrary.solr.update_work import AddRequest, DeleteRequest, CommitRequest, SolrUpdateRequest
        # If they exist, check if they're marked as deprecated or have different signatures
        # But existence alone doesn't mean they're not removed - check if they're still used
        return {'AddRequest_exists': True, 'DeleteRequest_exists': True}
    except ImportError as e:
        # This is expected if they're removed
        missing = str(e).split()[-1].strip("'")
        return {'missing': missing}
    except Exception as e:
        return {'error': str(e)}

def probe_08_abstract_updater_defined():
    """O04: AbstractSolrUpdater is defined with required methods."""
    try:
        from openlibrary.solr.update_work import AbstractSolrUpdater
        # Check if it's an ABC and has the required abstract methods
        methods = []
        if hasattr(AbstractSolrUpdater, 'key_test'):
            methods.append('key_test')
        if hasattr(AbstractSolrUpdater, 'preload_keys'):
            methods.append('preload_keys')
        if hasattr(AbstractSolrUpdater, 'update_key'):
            methods.append('update_key')
        return {'methods': methods, 'is_abc': hasattr(AbstractSolrUpdater, '__abstractmethods__')}
    except ImportError:
        return {'error': 'AbstractSolrUpdater not found'}
    except Exception as e:
        return {'error': str(e)}

def probe_09_update_keys_routing():
    """O05: update_keys routes keys by prefix to appropriate updaters."""
    try:
        from openlibrary.solr.update_work import update_keys
        # We can't run async here, but we can check if function exists and signature
        sig = getattr(update_keys, '__annotations__', {})
        return {'has_keys_param': 'keys' in sig or len(sig) > 0, 'is_async': True}
    except ImportError:
        return {'error': 'update_keys not found'}
    except Exception as e:
        return {'error': str(e)}

def probe_10_delete_type_handling():
    """O06: /type/delete documents add key to deletes list."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        # Create a state that would represent delete handling
        # Since we can't run the full pipeline, test the state structure
        state = SolrUpdateState(deletes=['/works/OL1W', '/authors/OL1A'])
        return {'deletes_count': len(state.deletes), 'sample_delete': state.deletes[0] if state.deletes else None}
    except Exception as e:
        return {'error': str(e)}

def probe_11_synthetic_work_creation():
    """O07: Edition without works field creates synthetic work."""
    try:
        from openlibrary.solr.update_work import EditionSolrUpdater, SolrUpdateState
        # Check if EditionSolrUpdater exists and has expected attributes
        if hasattr(EditionSolrUpdater, 'update_key'):
            return {'has_update_key': True}
        return {'has_update_key': False}
    except ImportError:
        return {'error': 'EditionSolrUpdater not found'}
    except Exception as e:
        return {'error': str(e)}

def probe_12_author_derived_fields():
    """O08: Author updates include work_count and top_subjects fields."""
    try:
        from openlibrary.solr.update_work import AuthorSolrUpdater
        # Check if AuthorSolrUpdater exists and has expected attributes
        attrs = []
        if hasattr(AuthorSolrUpdater, 'work_count'):
            attrs.append('work_count')
        if hasattr(AuthorSolrUpdater, 'top_subjects'):
            attrs.append('top_subjects')
        return {'derived_fields': attrs}
    except ImportError:
        return {'error': 'AuthorSolrUpdater not found'}
    except Exception as e:
        return {'error': str(e)}

def probe_13_to_solr_requests_json_format():
    """O09: to_solr_requests_json produces valid Solr JSON with consistent ordering."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState(adds=[{'key': '/works/OL1W', 'title': 'Test'}], deletes=['/works/OL2W'])
        json_str = state.to_solr_requests_json()
        # Parse to verify it's valid JSON
        parsed = json.loads(json_str)
        return {'is_valid_json': True, 'json_keys': list(parsed.keys()) if isinstance(parsed, dict) else []}
    except json.JSONDecodeError as e:
        return {'is_valid_json': False, 'error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_14_preserve_solr_update_function():
    """PRESERVE: solr_update function still exists and is callable."""
    try:
        from openlibrary.solr.update_work import solr_update
        return {'exists': True, 'callable': callable(solr_update)}
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def probe_15_preserve_update_keys_function():
    """PRESERVE: update_keys function still exists and is callable."""
    try:
        from openlibrary.solr.update_work import update_keys
        return {'exists': True, 'callable': callable(update_keys)}
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def probe_16_preserve_data_provider_import():
    """PRESERVE: DataProvider import still works."""
    try:
        from openlibrary.solr.data_provider import DataProvider
        return {'exists': True, 'type': type(DataProvider).__name__}
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def probe_17_preserve_solr_document_type():
    """PRESERVE: SolrDocument type is still available."""
    try:
        from openlibrary.solr.solr_types import SolrDocument
        return {'exists': True, 'type': type(SolrDocument).__name__}
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def probe_18_to_solr_requests_json_indentation():
    """O09 [A vs B vs D vs T]: to_solr_requests_json handles indentation correctly."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState(adds=[{'key': '/works/OL1W'}])
        # Test with indent parameter
        indented = state.to_solr_requests_json(indent='  ')
        compact = state.to_solr_requests_json(indent=None)
        return {
            'indented_contains_newline': '\n' in indented,
            'compact_no_newline': '\n' not in compact,
            'indented_length': len(indented),
            'compact_length': len(compact)
        }
    except Exception as e:
        return {'error': str(e)}

def probe_19_to_solr_requests_json_separator():
    """O09 [C vs F vs M vs T]: to_solr_requests_json uses separator correctly."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        state = SolrUpdateState(adds=[{'key': '/works/OL1W'}], deletes=['/works/OL2W'])
        # Test with different separators
        comma_sep = state.to_solr_requests_json(sep=',')
        semicolon_sep = state.to_solr_requests_json(sep=';')
        return {
            'comma_contains_comma': ',' in comma_sep,
            'semicolon_contains_semicolon': ';' in semicolon_sep,
            'comma_length': len(comma_sep),
            'semicolon_length': len(semicolon_sep)
        }
    except Exception as e:
        return {'error': str(e)}

def probe_20_solr_update_state_init_defaults():
    """O01 [A vs C vs G vs J vs M vs T]: SolrUpdateState __init__ default commit behavior."""
    try:
        from openlibrary.solr.update_work import SolrUpdateState
        # Test default commit value
        s1 = SolrUpdateState()
        s2 = SolrUpdateState(commit=True)
        s3 = SolrUpdateState(commit=False)
        return {
            'default_commit': s1.commit,
            'explicit_true': s2.commit,
            'explicit_false': s3.commit
        }
    except Exception as e:
        return {'error': str(e)}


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
