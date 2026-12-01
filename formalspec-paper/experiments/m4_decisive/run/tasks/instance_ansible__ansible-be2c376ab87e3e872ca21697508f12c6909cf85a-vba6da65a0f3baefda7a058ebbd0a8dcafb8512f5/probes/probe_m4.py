import os
import tempfile
from ansible.cli.doc import RoleMixin


def probe_01_has_build_doc_method():
    """O01: _build_doc method exists on RoleMixin class"""
    return hasattr(RoleMixin, '_build_doc')


def probe_02_build_doc_signature():
    """O01: _build_doc accepts role, collection, path, argspec, and entry_point parameters"""
    import inspect
    sig = inspect.signature(RoleMixin._build_doc)
    params = list(sig.parameters.keys())
    return params


def probe_03_build_doc_returns_tuple():
    """O01: _build_doc returns a tuple of (fqcn, doc)"""
    # Create minimal mock instance
    mixin = RoleMixin()
    # Use minimal valid inputs to trigger return structure
    try:
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec={}, entry_point=None)
        return type(result).__name__ == 'tuple' and len(result) == 2
    except AttributeError:
        return False
    except Exception:
        return False


def probe_04_build_doc_fqcn_no_collection():
    """O01: _build_doc returns fqcn as '<role>' when collection is empty/None"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='myrole', collection='', path='/tmp', argspec={}, entry_point=None)
        fqcn, _ = result
        return fqcn == 'myrole'
    except AttributeError:
        return None
    except Exception:
        return False


def probe_05_build_doc_fqcn_with_collection():
    """O01: _build_doc returns fqcn as '<collection>.<role>' when collection is provided"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='myrole', collection='myns.mycoll', path='/tmp', argspec={}, entry_point=None)
        fqcn, _ = result
        return fqcn == 'myns.mycoll.myrole'
    except AttributeError:
        return None
    except Exception:
        return False


def probe_06_build_doc_doc_structure_keys():
    """O01: _build_doc returns doc dict with required keys: 'path', 'collection', 'entry_points'"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec={'main': {}}, entry_point=None)
        _, doc = result
        if doc is None:
            return {'has_keys': False, 'doc_is_none': True}
        return {
            'has_path': 'path' in doc,
            'has_collection': 'collection' in doc,
            'has_entry_points': 'entry_points' in doc,
            'keys': list(doc.keys()) if isinstance(doc, dict) else type(doc).__name__
        }
    except AttributeError:
        return None
    except Exception:
        return False


def probe_07_build_doc_entry_points_filtering():
    """O01: _build_doc filters entry_points by entry_point parameter; returns (fqcn, None) when no match"""
    mixin = RoleMixin()
    try:
        # argspec has 'main' but we filter for 'alternate'
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec={'main': {}}, entry_point='alternate')
        fqcn, doc = result
        return {'fqcn': fqcn, 'doc_is_none': doc is None}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_08_build_doc_entry_points_inclusion():
    """O01: _build_doc includes only matching entry points in doc['entry_points'] when filtering"""
    mixin = RoleMixin()
    try:
        argspec = {'main': {'short_description': 'main desc'}, 'alternate': {'short_description': 'alt desc'}}
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec=argspec, entry_point='main')
        _, doc = result
        if doc is None:
            return {'entry_points_keys': None, 'doc_is_none': True}
        return {'entry_points_keys': list(doc.get('entry_points', {}).keys())}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_09_build_doc_entry_points_full_spec():
    """O01: _build_doc stores full entry spec (not just short_description) in doc['entry_points']"""
    mixin = RoleMixin()
    try:
        spec = {'short_description': 'test', 'options': {'opt1': {}}}
        argspec = {'main': spec}
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec=argspec, entry_point='main')
        _, doc = result
        if doc is None or 'entry_points' not in doc:
            return {'entry_points_content': None}
        ep = doc['entry_points'].get('main')
        return {'has_options': isinstance(ep, dict) and 'options' in ep, 'full_spec_keys': list(ep.keys()) if isinstance(ep, dict) else type(ep).__name__}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_10_build_doc_path_unchanged():
    """O01: _build_doc carries through 'path' value unchanged into doc['path']"""
    mixin = RoleMixin()
    try:
        test_path = '/opt/ansible/roles/myrole'
        result = mixin._build_doc(role='test', collection='', path=test_path, argspec={'main': {}}, entry_point=None)
        _, doc = result
        if doc is None:
            return {'path_value': None}
        return {'path_value': doc.get('path')}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_11_build_doc_collection_unchanged():
    """O01: _build_doc carries through 'collection' value unchanged into doc['collection']"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='test', collection='my.ns.coll', path='/tmp', argspec={'main': {}}, entry_point=None)
        _, doc = result
        if doc is None:
            return {'collection_value': None}
        return {'collection_value': doc.get('collection')}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_12_build_doc_empty_argspec():
    """O01: _build_doc handles empty argspec dict gracefully"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec={}, entry_point=None)
        fqcn, doc = result
        return {'fqcn': fqcn, 'doc_entry_points_count': len(doc.get('entry_points', {})) if doc else 0}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_13_build_doc_none_collection():
    """PRESERVE: _build_doc accepts None for collection parameter and treats it as empty string"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='test', collection=None, path='/tmp', argspec={'main': {}}, entry_point=None)
        fqcn, doc = result
        return {'fqcn': fqcn, 'collection_in_doc': doc.get('collection') if doc else None}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_14_build_doc_no_mutation():
    """PRESERVE: _build_doc does not mutate input argspec dictionary"""
    mixin = RoleMixin()
    try:
        original = {'main': {'key': 'value'}}
        copy = {'main': {'key': 'value'}}
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec=copy, entry_point=None)
        # Check if original remains unchanged
        return {'original_unchanged': original == {'main': {'key': 'value'}}}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_15_build_doc_entry_point_none_means_all():
    """PRESERVE: When entry_point is None, all entry points are included"""
    mixin = RoleMixin()
    try:
        argspec = {'main': {}, 'setup': {}, 'teardown': {}}
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec=argspec, entry_point=None)
        _, doc = result
        if doc is None:
            return {'all_included': False}
        return {'entry_points_count': len(doc.get('entry_points', {}))}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_16_build_doc_no_side_effects():
    """PRESERVE: _build_doc does not modify global state or class attributes"""
    mixin = RoleMixin()
    # Capture initial state of known mutable class attributes (none exist in current RoleMixin, so check basic attrs)
    try:
        before_attrs = [attr for attr in dir(mixin) if not attr.startswith('_') or attr in ('ROLE_ARGSPEC_FILE',)]
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec={'main': {}}, entry_point=None)
        after_attrs = [attr for attr in dir(mixin) if not attr.startswith('_') or attr in ('ROLE_ARGSPEC_FILE',)]
        return {'attrs_unchanged': before_attrs == after_attrs}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_17_build_doc_fqcn_unicode_safe():
    """O01: _build_doc handles unicode role/collection names safely"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role=' rôle ', collection='mý.ns.cöll', path='/tmp', argspec={'main': {}}, entry_point=None)
        fqcn, _ = result
        return {'fqcn_contains_unicode': 'rôle' in fqcn or 'mý' in fqcn}
    except AttributeError:
        return None
    except Exception:
        return False


def probe_18_build_doc_argspec_none():
    """O01: _build_doc handles None argspec gracefully (should not crash)"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='test', collection='', path='/tmp', argspec=None, entry_point=None)
        return {'result_type': type(result).__name__}
    except TypeError as e:
        return {'raises_type_error': True, 'message': str(e)}
    except AttributeError:
        return None
    except Exception as e:
        return {'raises_other': True, 'type': type(e).__name__}


def probe_19_build_doc_path_none():
    """O01: _build_doc handles None path gracefully"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role='test', collection='', path=None, argspec={'main': {}}, entry_point=None)
        _, doc = result
        return {'path_in_doc': doc.get('path') if doc else None}
    except AttributeError:
        return None
    except Exception as e:
        return {'raises': type(e).__name__}


def probe_20_build_doc_role_none():
    """O01: _build_doc handles None role gracefully"""
    mixin = RoleMixin()
    try:
        result = mixin._build_doc(role=None, collection='', path='/tmp', argspec={'main': {}}, entry_point=None)
        fqcn, _ = result
        return {'fqcn': fqcn}
    except TypeError as e:
        return {'raises_type_error': True}
    except AttributeError:
        return None
    except Exception as e:
        return {'raises_other': type(e).__name__}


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
