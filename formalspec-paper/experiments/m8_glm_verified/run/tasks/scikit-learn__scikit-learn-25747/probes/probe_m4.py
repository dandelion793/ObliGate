"""Behaviour probes for the FeatureUnion pandas output aggregation bug fix."""


def probe_01_wrap_df_longer_index():
    """O01: _wrap_in_pandas_container should not override index when provided index is longer than DataFrame rows."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    longer_index = list(range(10))
    result = _wrap_in_pandas_container(df, columns=None, index=longer_index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_02_wrap_df_shorter_index():
    """O01: _wrap_in_pandas_container should not override index when provided index is shorter than DataFrame rows."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    shorter_index = list(range(2))
    result = _wrap_in_pandas_container(df, columns=None, index=shorter_index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_03_wrap_df_same_length_index():
    """O02: _wrap_in_pandas_container should override index when provided index has same length as DataFrame rows."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    same_length_index = [10, 20, 30]
    result = _wrap_in_pandas_container(df, columns=None, index=same_length_index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_04_wrap_df_same_length_custom_index():
    """O02: _wrap_in_pandas_container should override custom index when provided index has same length."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3]}, index=[100, 200, 300])
    same_length_index = [10, 20, 30]
    result = _wrap_in_pandas_container(df, columns=None, index=same_length_index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_05_union_fit_transform_pandas_agg():
    """O03: FeatureUnion.fit_transform should not raise ValueError with pandas output and aggregating transformer."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class AggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X["value"].groupby(X["group"]).sum().to_frame()

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="pandas")
    try:
        result = make_union(AggTransformer()).fit_transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape), "index": result.index.tolist()}
    finally:
        set_config(transform_output="default")


def probe_06_union_transform_pandas_agg():
    """O04: FeatureUnion.transform should not raise ValueError with pandas output and aggregating transformer."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class AggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X["value"].groupby(X["group"]).sum().to_frame()

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="pandas")
    try:
        union = make_union(AggTransformer())
        union.fit(data)
        result = union.transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape), "index": result.index.tolist()}
    finally:
        set_config(transform_output="default")


def probe_07_union_default_agg():
    """O05: FeatureUnion with default output and aggregating transformer should continue to work."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class AggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X["value"].groupby(X["group"]).sum().to_frame()

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="default")
    try:
        result = make_union(AggTransformer()).fit_transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape)}
    finally:
        set_config(transform_output="default")


def probe_08_wrap_ndarray_same_index():
    """PRESERVE: _wrap_in_pandas_container with ndarray input and matching index should create DataFrame."""
    import numpy as np
    from sklearn.utils._set_output import _wrap_in_pandas_container

    arr = np.array([[1, 2], [3, 4], [5, 6]])
    index = [10, 20, 30]
    columns = ["a", "b"]
    result = _wrap_in_pandas_container(arr, columns=columns, index=index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist(), "columns": list(result.columns)}


def probe_09_wrap_df_none_index():
    """PRESERVE: _wrap_in_pandas_container with None index should not change DataFrame index."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3]}, index=[100, 200, 300])
    result = _wrap_in_pandas_container(df, columns=None, index=None)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_10_wrap_df_with_columns():
    """PRESERVE: _wrap_in_pandas_container with columns should rename DataFrame columns."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    result = _wrap_in_pandas_container(df, columns=["x", "y"], index=None)
    return {"columns": list(result.columns), "values_x": result["x"].tolist()}


def probe_11_union_pandas_non_agg():
    """PRESERVE: FeatureUnion with pandas output and non-aggregating transformer should work."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class NonAggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X[["value"]]

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="pandas")
    try:
        result = make_union(NonAggTransformer()).fit_transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape), "index": result.index.tolist()}
    finally:
        set_config(transform_output="default")


def probe_12_wrap_df_custom_index_different_length():
    """O01: _wrap_in_pandas_container should retain custom index when provided index has different length."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [1, 2, 3]}, index=["x", "y", "z"])
    longer_index = list(range(10))
    result = _wrap_in_pandas_container(df, columns=None, index=longer_index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_13_wrap_df_empty_different_index():
    """O01: _wrap_in_pandas_container with empty DataFrame and non-empty index should retain empty index."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": []})
    non_empty_index = [1, 2, 3]
    result = _wrap_in_pandas_container(df, columns=None, index=non_empty_index)
    return {"index": result.index.tolist(), "shape": list(result.shape)}


def probe_14_wrap_df_one_row_same_index():
    """O02: _wrap_in_pandas_container with single-row DataFrame and matching index should override."""
    import pandas as pd
    from sklearn.utils._set_output import _wrap_in_pandas_container

    df = pd.DataFrame({"a": [42]})
    same_length_index = [99]
    result = _wrap_in_pandas_container(df, columns=None, index=same_length_index)
    return {"index": result.index.tolist(), "values_a": result["a"].tolist()}


def probe_15_union_default_non_agg():
    """PRESERVE: FeatureUnion with default output and non-aggregating transformer should work."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class NonAggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X[["value"]]

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="default")
    try:
        result = make_union(NonAggTransformer()).fit_transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape)}
    finally:
        set_config(transform_output="default")


def probe_16_union_fit_transform_pandas_agg_mean():
    """O03: FeatureUnion.fit_transform with pandas output and mean aggregating transformer."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class MeanAggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X[["value"]].groupby(X["group"]).mean()

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="pandas")
    try:
        result = make_union(MeanAggTransformer()).fit_transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape), "values": result.iloc[:, 0].tolist()}
    finally:
        set_config(transform_output="default")


def probe_17_union_transform_pandas_agg_mean():
    """O04: FeatureUnion.transform with pandas output and mean aggregating transformer."""
    import pandas as pd
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn import set_config
    from sklearn.pipeline import make_union

    class MeanAggTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None):
            return self
        def transform(self, X):
            return X[["value"]].groupby(X["group"]).mean()

    data = pd.DataFrame({
        "group": ["A", "A", "B", "B", "C", "C"],
        "value": [1, 2, 3, 4, 5, 6]
    })

    set_config(transform_output="pandas")
    try:
        union = make_union(MeanAggTransformer())
        union.fit(data)
        result = union.transform(data)
        return {"type": type(result).__name__, "shape": list(result.shape), "values": result.iloc[:, 0].tolist()}
    finally:
        set_config(transform_output="default")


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
