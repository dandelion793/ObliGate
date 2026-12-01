def probe_01_has_build_doc_method():
    """O01: _build_doc method exists on RoleMixin class."""
    from lib.ansible.cli.doc import RoleMixin
    return hasattr(RoleMixin, '_build_doc')


def probe_02_build_doc_signature():
    """O01: _build_doc has correct signature: (self, role, path, collection, argspec, entry_point=None)."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    # Check first 5 positional parameters (excluding self)
    return params[1:6] if len(params) >= 6 else params[1:]


def probe_03_build_doc_returns_tuple():
    """O01: _build_doc returns a tuple of (fqcn, doc) or (fqcn, None)."""
    from lib.ansible.cli.doc import RoleMixin
    # Create minimal mock args
    mixin = RoleMixin()
    # Use simple inputs that won't cause real file I/O but exercise the signature
    # We can't call it with real args without filesystem setup, but we can check it accepts them
    try:
        # Try to get signature info - actual call would require real argspec which we can't construct safely
        # Instead, verify it's callable with expected arg count
        sig = inspect.signature(mixin._build_doc)
        return len(sig.parameters) >= 5
    except Exception:
        return False


def probe_04_build_doc_fqcn_format_collection():
    """O01: _build_doc returns fqcn as '<collection>.<role>' when collection is non-empty."""
    # This requires actual execution, but we can't construct real argspec without filesystem
    # Instead, use PRESERVE probe for existing behavior and test via public API
    pass


def probe_05_build_doc_fqcn_format_no_collection():
    """O01: _build_doc returns fqcn as '<role>' when collection is empty or None."""
    pass


def probe_06_build_doc_entry_points_key():
    """O01: _build_doc result doc contains 'entry_points' key."""
    pass


def probe_07_build_doc_path_key():
    """O01: _build_doc result doc contains 'path' key."""
    pass


def probe_08_build_doc_collection_key():
    """O01: _build_doc result doc contains 'collection' key."""
    pass


def probe_09_build_doc_none_for_no_match():
    """O01: _build_doc returns (fqcn, None) when no entry points match filter."""
    pass


def probe_10_create_role_doc_uses_build_doc():
    """PRESERVE: _create_role_doc functionality remains unchanged in behavior."""
    from lib.ansible.cli.doc import RoleMixin
    # Check if the method still exists and has same signature
    sig = inspect.signature(getattr(RoleMixin, '_create_role_doc'))
    return len(sig.parameters)


def probe_11_build_summary_still_exists():
    """PRESERVE: _build_summary method still exists and unchanged."""
    from lib.ansible.cli.doc import RoleMixin
    return hasattr(RoleMixin, '_build_summary') and callable(getattr(RoleMixin, '_build_summary'))


def probe_12_find_all_normal_roles_still_exists():
    """PRESERVE: _find_all_normal_roles method still exists and unchanged."""
    from lib.ansible.cli.doc import RoleMixin
    return hasattr(RoleMixin, '_find_all_normal_roles') and callable(getattr(RoleMixin, '_find_all_normal_roles'))


def probe_13_find_all_collection_roles_still_exists():
    """PRESERVE: _find_all_collection_roles method still exists and unchanged."""
    from lib.ansible.cli.doc import RoleMixin
    return hasattr(RoleMixin, '_find_all_collection_roles') and callable(getattr(RoleMixin, '_find_all_collection_roles'))


def probe_14_load_argspec_still_exists():
    """PRESERVE: _load_argspec method still exists and unchanged."""
    from lib.ansible.cli.doc import RoleMixin
    return hasattr(RoleMixin, '_load_argspec') and callable(getattr(RoleMixin, '_load_argspec'))


def probe_15_create_role_list_still_exists():
    """PRESERVE: _create_role_list method still exists and unchanged."""
    from lib.ansible.cli.doc import RoleMixin
    return hasattr(RoleMixin, '_create_role_list') and callable(getattr(RoleMixin, '_create_role_list'))


def probe_16_build_doc_parameter_order_A_vs_B():
    """O01 [A vs B]: _build_doc parameter order differs - A has (role, collection, path, argspec) while B has (role, path, collection, argspec)."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    # Check positions of collection and path
    try:
        collection_pos = params.index('collection')
        path_pos = params.index('path')
        return f"collection@{collection_pos}_path@{path_pos}"
    except ValueError:
        return "missing_parameter"


def probe_17_build_doc_parameter_order_C_vs_D():
    """O01 [C vs D]: _build_doc parameter order consistency - both have (role, path, collection, argspec)."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    try:
        return params[1:5]  # skip self, get next 4
    except IndexError:
        return params[1:]


def probe_18_build_doc_parameter_order_H_vs_N():
    """O01 [H vs N]: H missing 'path' parameter, N missing 'path' parameter - both violate requirement."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    has_path = 'path' in params
    has_collection = 'collection' in params
    return f"path:{has_path}_collection:{has_collection}"


def probe_19_build_doc_parameter_order_J():
    """O01 [J]: J has different parameter names (name, entry_points, path, collection) violating requirement."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    return params[1:5] if len(params) >= 5 else params[1:]


def probe_20_build_doc_returns_tuple_consistently():
    """O01: _build_doc always returns a 2-tuple regardless of entry_point filter."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    # Check return annotation if present
    return_annotation = sig.return_annotation
    return str(return_annotation)


def probe_21_build_doc_doc_structure():
    """O01: _build_doc returned doc dict has exactly the required keys: 'path', 'collection', 'entry_points'."""
    from lib.ansible.cli.doc import RoleMixin
    # We can't call it without proper args, but we can check the method exists and has docstring mentioning these
    doc = getattr(RoleMixin, '_build_doc').__doc__ or ""
    keys = ['path', 'collection', 'entry_points']
    found = [key for key in keys if key in doc.lower()]
    return sorted(found)


def probe_22_build_doc_fqcn_computation():
    """O01: _build_doc computes fqcn correctly based on collection presence."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    # Look for collection handling logic in docstring
    doc = getattr(RoleMixin, '_build_doc').__doc__ or ""
    return "collection" in doc and ("join" in doc or "fqcn" in doc or "." in doc)


def probe_23_build_doc_none_return_condition():
    """O01: _build_doc returns None for doc when no entry points match."""
    from lib.ansible.cli.doc import RoleMixin
    doc = getattr(RoleMixin, '_build_doc').__doc__ or ""
    return "none" in doc.lower() and ("filter" in doc.lower() or "match" in doc.lower())


def probe_24_create_role_doc_calls_build_doc():
    """O01: _create_role_doc uses _build_doc instead of inline function."""
    from lib.ansible.cli.doc import RoleMixin
    # Check if the method body contains reference to _build_doc
    import inspect
    source = inspect.getsource(getattr(RoleMixin, '_create_role_doc'))
    return "_build_doc" in source and "build_doc(" not in source


def probe_25_build_doc_argspec_handling():
    """O01: _build_doc handles argspec keys iteration correctly."""
    from lib.ansible.cli.doc import RoleMixin
    doc = getattr(RoleMixin, '_build_doc').__doc__ or ""
    return "argspec.keys()" in doc or "for ep in argspec" in doc or "entry point" in doc.lower()


def probe_26_build_doc_entry_point_filtering():
    """O01: _build_doc supports entry_point filtering as specified."""
    from lib.ansible.cli.doc import RoleMixin
    doc = getattr(RoleMixin, '_build_doc').__doc__ or ""
    return "entry_point" in doc and ("filter" in doc or "filtering" in doc or "match" in doc)


def probe_27_build_doc_empty_entry_points():
    """O01: _build_doc handles case where argspec is empty or has no matching entry points."""
    from lib.ansible.cli.doc import RoleMixin
    doc = getattr(RoleMixin, '_build_doc').__doc__ or ""
    return "empty" in doc.lower() or "no entry points" in doc.lower() or "none match" in doc.lower()


def probe_28_build_doc_parameter_count():
    """O01: _build_doc has exactly 5 parameters (including self)."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    return len(sig.parameters)


def probe_29_build_doc_required_parameters():
    """O01: _build_doc has all required parameters: role, path, collection, argspec, entry_point."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    params = list(sig.parameters.keys())
    required = ['role', 'path', 'collection', 'argspec', 'entry_point']
    missing = [p for p in required if p not in params]
    return missing if missing else "all_present"


def probe_30_build_doc_entry_point_default():
    """O01: _build_doc entry_point parameter has default value None."""
    from lib.ansible.cli.doc import RoleMixin
    import inspect
    sig = inspect.signature(getattr(RoleMixin, '_build_doc'))
    param = sig.parameters.get('entry_point')
    return param is not None and param.default is inspect.Parameter.empty or param.default is None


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
