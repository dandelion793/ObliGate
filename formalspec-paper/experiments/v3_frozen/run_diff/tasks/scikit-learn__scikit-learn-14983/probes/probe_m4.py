def probe_01_default_rkf():
    """O01: RepeatedKFold() default __repr__ string"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold())

def probe_02_default_rskf():
    """O02: RepeatedStratifiedKFold() default __repr__ string"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold())

def probe_03_custom_rkf():
    """O03: RepeatedKFold with custom parameters __repr__ string"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=3, n_repeats=5, random_state=42))

def probe_04_custom_rskf():
    """O04: RepeatedStratifiedKFold with custom parameters __repr__ string"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=4, n_repeats=2, random_state=123))

def probe_05_rkf_n_splits_none():
    """O03: RepeatedKFold with n_splits=None (edge case)"""
    from sklearn.model_selection import RepeatedKFold
    # This should not happen in practice but tests parameter handling
    try:
        rkf = RepeatedKFold(n_splits=None, n_repeats=1, random_state=None)
        return repr(rkf)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_rskf_random_state_none():
    """O04: RepeatedStratifiedKFold with random_state=None (default behavior)"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=3, n_repeats=2, random_state=None))

def probe_07_kfold_unchanged():
    """PRESERVE: KFold __repr__ should remain unchanged"""
    from sklearn.model_selection import KFold
    return repr(KFold())

def probe_08_stratifiedkfold_unchanged():
    """PRESERVE: StratifiedKFold __repr__ should remain unchanged"""
    from sklearn.model_selection import StratifiedKFold
    return repr(StratifiedKFold())

def probe_09_leaveoneout_unchanged():
    """PRESERVE: LeaveOneOut __repr__ should remain unchanged"""
    from sklearn.model_selection import LeaveOneOut
    return repr(LeaveOneOut())

def probe_10_shuffle_split_unchanged():
    """PRESERVE: ShuffleSplit __repr__ should remain unchanged"""
    from sklearn.model_selection import ShuffleSplit
    return repr(ShuffleSplit())

def probe_11_rkf_cvargs_access():
    """O03 [B vs C vs D]: Check if cvargs parameters are accessible in __repr__"""
    from sklearn.model_selection import RepeatedKFold
    rkf = RepeatedKFold(n_splits=7, n_repeats=3, random_state=99)
    # Try to access cvargs directly if possible, otherwise just test repr
    try:
        # This will fail if cvargs is not an attribute, but we want to observe the behavior
        if hasattr(rkf, 'cvargs') and 'n_splits' in rkf.cvargs:
            return f"cvargs_present_and_has_n_splits_{rkf.cvargs['n_splits']}"
        else:
            return "cvargs_missing_or_no_n_splits"
    except Exception:
        return "cvargs_access_error"

def probe_12_rskf_inheritance():
    """O02 [A vs B vs C vs D]: Check inheritance chain affects __repr__"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    rskf = RepeatedStratifiedKFold()
    # Check if it inherits from BaseCrossValidator which has __repr__
    base_repr = getattr(rskf.__class__.__bases__[0], '__repr__', None)
    if base_repr is not None:
        return "inherits_base_repr"
    else:
        return "no_base_repr_inheritance"

def probe_13_rkf_n_repeats_zero():
    """O03: RepeatedKFold with n_repeats=0 (boundary value)"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=5, n_repeats=0, random_state=None))

def probe_14_rskf_random_state_int():
    """O04: RepeatedStratifiedKFold with random_state=int (not None)"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=2, n_repeats=1, random_state=42))

def probe_15_rkf_shuffle_parameter():
    """O03 [D]: Check if shuffle parameter appears in __repr__ (should not)"""
    from sklearn.model_selection import RepeatedKFold
    # The requirement says only n_splits, n_repeats, random_state should appear
    rkf = RepeatedKFold(n_splits=5, n_repeats=10, random_state=None)
    return repr(rkf)

def probe_16_rskf_cvargs_keys():
    """O04 [B vs C]: Check how cvargs keys are handled in __repr__"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    rskf = RepeatedStratifiedKFold(n_splits=3, n_repeats=2, random_state=123)
    try:
        # Try to inspect what keys are available
        if hasattr(rskf, 'cvargs'):
            keys = list(rskf.cvargs.keys())
            return f"cvargs_keys_{keys}"
        else:
            return "no_cvargs_attr"
    except Exception:
        return "cvargs_inspect_error"

def probe_17_kfold_params_order():
    """PRESERVE: KFold parameter order in __repr__ (should be consistent)"""
    from sklearn.model_selection import KFold
    return repr(KFold(n_splits=3, shuffle=True, random_state=42))

def probe_18_rkf_getattr_n_splits():
    """O03 [A]: Check if n_splits is directly accessible as instance attribute"""
    from sklearn.model_selection import RepeatedKFold
    rkf = RepeatedKFold(n_splits=8, n_repeats=4, random_state=7)
    try:
        n_splits_val = getattr(rkf, 'n_splits', 'MISSING')
        return f"n_splits_attr_{n_splits_val}"
    except Exception:
        return "n_splits_getattr_error"

def probe_19_rskf_getattr_n_repeats():
    """O04 [A]: Check if n_repeats is directly accessible as instance attribute"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    rskf = RepeatedStratifiedKFold(n_splits=6, n_repeats=3, random_state=5)
    try:
        n_repeats_val = getattr(rskf, 'n_repeats', 'MISSING')
        return f"n_repeats_attr_{n_repeats_val}"
    except Exception:
        return "n_repeats_getattr_error"

def probe_20_rkf_random_state_none_string():
    """O01 [C vs D]: Check representation of None for random_state"""
    from sklearn.model_selection import RepeatedKFold
    rkf = RepeatedKFold()
    return repr(rkf)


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
