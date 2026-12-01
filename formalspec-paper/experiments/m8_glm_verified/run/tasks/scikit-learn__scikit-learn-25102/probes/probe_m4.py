"""
Behaviour probes for the dtype-preservation change request.
Each probe observes; it never asserts.
"""

def probe_01_wrap_dtypes_kwarg():
    """O01: _wrap_in_pandas_container accepts new optional keyword argument dtypes (default None)."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import numpy as np
    data = np.array([[1.0, 2.0], [3.0, 4.0]])
    result = _wrap_in_pandas_container(data, columns=["a", "b"], dtypes=None)
    return list(result.dtypes.astype(str))


def probe_02_wrap_dtypes_applied():
    """O02: When dtypes is not None, _wrap_in_pandas_container calls .astype(dtypes) on the resulting DataFrame."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import numpy as np
    import pandas as pd
    data = np.array([[1.0, 2.0], [3.0, 4.0]])
    dtypes = pd.Series({"a": np.float16, "b": np.float32})
    result = _wrap_in_pandas_container(data, columns=["a", "b"], dtypes=dtypes)
    return list(result.dtypes.astype(str))


def probe_03_wrap_dtypes_none_unchanged():
    """O03: When dtypes is None, _wrap_in_pandas_container behaves exactly as before (no dtype conversion)."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import numpy as np
    data = np.array([[1.0, 2.0], [3.0, 4.0]])
    result_no_dtypes = _wrap_in_pandas_container(data, columns=["a", "b"])
    result_with_none = _wrap_in_pandas_container(data, columns=["a", "b"], dtypes=None)
    return {
        "no_dtypes": list(result_no_dtypes.dtypes.astype(str)),
        "with_none": list(result_with_none.dtypes.astype(str)),
    }


def probe_04_preserve_dtypes_df_input():
    """O04: _wrap_data_with_container extracts dtypes from original_input DataFrame when dtype preservation is configured."""
    import numpy as np
    import pandas as pd
    from sklearn.feature_selection import SelectKBest, chi2
    X = pd.DataFrame({
        "a": np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float16),
        "b": np.array([4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float32),
        "c": np.array([7.0, 8.0, 9.0, 10.0, 11.0], dtype=np.float64),
    })
    y = np.array([0, 1, 0, 1, 0])
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas", dtypes="preserve")
    X_out = selector.fit_transform(X, y)
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}


def probe_05_non_df_input_no_dtypes():
    """O05: _wrap_data_with_container only extracts dtypes when original_input is a DataFrame; numpy input yields default dtypes."""
    import numpy as np
    from sklearn.feature_selection import SelectKBest, chi2
    X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0], [9.0, 10.0]])
    y = np.array([0, 1, 0, 1, 0])
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas", dtypes="preserve")
    X_out = selector.fit_transform(X, y)
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}


def probe_06_set_output_dtypes_kwarg():
    """O06: set_output on _SetOutputMixin accepts new keyword argument dtypes."""
    from sklearn.feature_selection import SelectKBest, chi2
    selector = SelectKBest(chi2, k=2)
    result = selector.set_output(transform="pandas", dtypes="preserve")
    return str(type(result).__name__)


def probe_07_output_config_stores_dtypes():
    """O07: When set_output is called with dtypes='preserve', _sklearn_output_config stores the setting."""
    from sklearn.feature_selection import SelectKBest, chi2
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas", dtypes="preserve")
    config = getattr(selector, "_sklearn_output_config", {})
    return dict(config)


def probe_08_get_output_config_includes_dtypes():
    """O08: _get_output_config includes the dtype preservation setting in its returned dict."""
    from sklearn.utils._set_output import _get_output_config
    from sklearn.feature_selection import SelectKBest, chi2
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas", dtypes="preserve")
    config = _get_output_config("transform", selector)
    return dict(config)


def probe_09_set_config_dtypes():
    """O09: set_config accepts a new keyword argument for configuring dtype preservation globally."""
    from sklearn import set_config, get_config
    set_config(transform_output_dtypes="preserve")
    val = get_config().get("transform_output_dtypes", "KEY_MISSING")
    return val


def probe_10_config_context_dtypes():
    """O10: config_context accepts the same new keyword argument as set_config for dtype preservation."""
    from sklearn import config_context, get_config
    with config_context(transform_output_dtypes="preserve"):
        val = get_config().get("transform_output_dtypes", "KEY_MISSING")
    return val


def probe_11_get_config_dtypes_key():
    """O11: get_config returns the dtype preservation setting from the current configuration."""
    from sklearn import get_config
    config = get_config()
    return "transform_output_dtypes" in config


def probe_12_preserve_categorical_float16():
    """O12: When dtype preservation is enabled, float16 and categorical dtypes are preserved for matching columns."""
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest, chi2
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype({"petal width (cm)": np.float16, "petal length (cm)": np.float16})
    X["cat"] = y.astype("category")
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas", dtypes="preserve")
    X_out = selector.fit_transform(X, y)
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}


def probe_13_default_no_preserve():
    """O13: When dtype preservation is not enabled (default), existing behavior remains unchanged (float64 default)."""
    import numpy as np
    import pandas as pd
    from sklearn.feature_selection import SelectKBest, chi2
    X = pd.DataFrame({
        "a": np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float16),
        "b": np.array([4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float16),
    })
    y = np.array([0, 1, 0, 1, 0])
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}


def probe_14_default_transform_ignores_dtypes():
    """O14: When set_output(transform='default'), dtype preservation has no effect regardless of dtypes setting."""
    import numpy as np
    import pandas as pd
    from sklearn.feature_selection import SelectKBest, chi2
    X = pd.DataFrame({
        "a": np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float16),
        "b": np.array([4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float16),
    })
    y = np.array([0, 1, 0, 1, 0])
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="default", dtypes="preserve")
    X_out = selector.fit_transform(X, y)
    return str(type(X_out).__name__)


def probe_15_safe_set_output_dtypes():
    """O15: _safe_set_output passes through the dtypes parameter when calling estimator.set_output."""
    from sklearn.utils._set_output import _safe_set_output
    from sklearn.feature_selection import SelectKBest, chi2
    selector = SelectKBest(chi2, k=2)
    _safe_set_output(selector, transform="pandas", dtypes="preserve")
    config = getattr(selector, "_sklearn_output_config", {})
    return dict(config)


def probe_16_new_columns_default_dtypes():
    """O16: When output has columns not in original input's dtypes, those retain default dtypes."""
    import numpy as np
    import pandas as pd
    from sklearn.decomposition import PCA
    X = pd.DataFrame({
        "a": np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float16),
        "b": np.array([4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float16),
    })
    pca = PCA(n_components=2)
    pca.set_output(transform="pandas", dtypes="preserve")
    X_out = pca.fit_transform(X)
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}


def probe_17_preserve_wrap_no_dtypes():
    """PRESERVE: _wrap_in_pandas_container without dtypes argument still produces float64 columns from numpy input."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import numpy as np
    data = np.array([[1.0, 2.0], [3.0, 4.0]])
    result = _wrap_in_pandas_container(data, columns=["a", "b"])
    return list(result.dtypes.astype(str))


def probe_18_preserve_set_output_pandas():
    """PRESERVE: set_output(transform='pandas') without dtypes still produces DataFrame with default float64 dtypes."""
    import numpy as np
    import pandas as pd
    from sklearn.feature_selection import SelectKBest, chi2
    X = pd.DataFrame({
        "a": np.array([1.0, 2.0, 3.0, 4.0, 5.0], dtype=np.float16),
        "b": np.array([4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float16),
    })
    y = np.array([0, 1, 0, 1, 0])
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    return {"type": str(type(X_out).__name__), "dtypes": {col: str(dtype) for col, dtype in X_out.dtypes.items()}}


def probe_19_preserve_get_config_keys():
    """PRESERVE: get_config still returns all existing configuration keys after the change."""
    from sklearn import get_config
    config = get_config()
    existing_keys = [
        "assume_finite", "working_memory", "print_changed_only",
        "display", "transform_output",
    ]
    return {k: (k in config) for k in existing_keys}


def probe_20_preserve_default_transform():
    """PRESERVE: Default transform output is still a numpy ndarray when no output config is set."""
    import numpy as np
    from sklearn.feature_selection import SelectKBest, chi2
    X = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0], [9.0, 10.0]])
    y = np.array([0, 1, 0, 1, 0])
    selector = SelectKBest(chi2, k=2)
    X_out = selector.fit_transform(X, y)
    return str(type(X_out).__name__)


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
