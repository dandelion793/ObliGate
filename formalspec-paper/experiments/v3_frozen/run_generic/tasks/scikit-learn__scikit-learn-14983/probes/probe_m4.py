def probe_01_repeated_kfold_default_repr():
    """O01: __repr__ method in sklearn/model_selection/_split.py for RepeatedKFold class should return 'RepeatedKFold(n_splits=5, n_repeats=10, random_state=None)' when called on a default instance"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold())


def probe_02_repeated_stratified_kfold_default_repr():
    """O02: __repr__ method in sklearn/model_selection/_split.py for RepeatedStratifiedKFold class should return 'RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=None)' when called on a default instance"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold())


def probe_03_repeated_kfold_custom_params_repr():
    """O03: __repr__ method in sklearn/model_selection/_split.py for RepeatedKFold class should show the actual parameter values when called on an instance with non-default parameters"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=3, n_repeats=5, random_state=42))


def probe_04_repeated_stratified_kfold_custom_params_repr():
    """O04: __repr__ method in sklearn/model_selection/_split.py for RepeatedStratifiedKFold class should show the actual parameter values when called on an instance with non-default parameters"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=3, n_repeats=5, random_state=42))


def probe_05_repeated_kfold_none_random_state_repr():
    """O03: __repr__ method for RepeatedKFold with explicit None random_state"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=2, n_repeats=1, random_state=None))


def probe_06_repeated_stratified_kfold_none_random_state_repr():
    """O04: __repr__ method for RepeatedStratifiedKFold with explicit None random_state"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=2, n_repeats=1, random_state=None))


def probe_07_repeated_kfold_zero_repeats_repr():
    """O03: __repr__ method for RepeatedKFold with edge case n_repeats=0"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=5, n_repeats=0, random_state=None))


def probe_08_repeated_stratified_kfold_zero_repeats_repr():
    """O04: __repr__ method for RepeatedStratifiedKFold with edge case n_repeats=0"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=5, n_repeats=0, random_state=None))


def probe_09_kfold_preserve_repr():
    """PRESERVE: KFold's __repr__ behavior must be preserved"""
    from sklearn.model_selection import KFold
    return repr(KFold())


def probe_10_stratified_kfold_preserve_repr():
    """PRESERVE: StratifiedKFold's __repr__ behavior must be preserved"""
    from sklearn.model_selection import StratifiedKFold
    return repr(StratifiedKFold())


def probe_11_shuffle_split_preserve_repr():
    """PRESERVE: ShuffleSplit's __repr__ behavior must be preserved"""
    from sklearn.model_selection import ShuffleSplit
    return repr(ShuffleSplit())


def probe_12_leave_one_out_preserve_repr():
    """PRESERVE: LeaveOneOut's __repr__ behavior must be preserved"""
    from sklearn.model_selection import LeaveOneOut
    return repr(LeaveOneOut())


def probe_13_repeated_kfold_n_splits_1_repr():
    """O03: __repr__ method for RepeatedKFold with minimal n_splits=2 (since 1 is invalid)"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=2, n_repeats=1, random_state=123))


def probe_14_repeated_stratified_kfold_n_splits_1_repr():
    """O04: __repr__ method for RepeatedStratifiedKFold with minimal n_splits=2"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=2, n_repeats=1, random_state=123))


def probe_15_repeated_kfold_no_shuffle_param():
    """O03: Verify RepeatedKFold doesn't have shuffle param in repr (it shouldn't)"""
    from sklearn.model_selection import RepeatedKFold
    rkf = RepeatedKFold(n_splits=4, n_repeats=3, random_state=42)
    return repr(rkf)


def probe_16_repeated_stratified_kfold_no_shuffle_param():
    """O04: Verify RepeatedStratifiedKFold doesn't have shuffle param in repr (it shouldn't)"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    rskf = RepeatedStratifiedKFold(n_splits=4, n_repeats=3, random_state=42)
    return repr(rskf)


def probe_17_repeated_kfold_string_random_state_repr():
    """O03: __repr__ method for RepeatedKFold with string random_state (should be handled as-is)"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=5, n_repeats=2, random_state="test"))


def probe_18_repeated_stratified_kfold_string_random_state_repr():
    """O04: __repr__ method for RepeatedStratifiedKFold with string random_state"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=5, n_repeats=2, random_state="test"))


def probe_19_repeated_kfold_negative_repeats_repr():
    """O03: __repr__ method for RepeatedKFold with negative n_repeats (should still format correctly)"""
    from sklearn.model_selection import RepeatedKFold
    return repr(RepeatedKFold(n_splits=5, n_repeats=-1, random_state=None))


def probe_20_repeated_stratified_kfold_negative_repeats_repr():
    """O04: __repr__ method for RepeatedStratifiedKFold with negative n_repeats"""
    from sklearn.model_selection import RepeatedStratifiedKFold
    return repr(RepeatedStratifiedKFold(n_splits=5, n_repeats=-1, random_state=None))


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
