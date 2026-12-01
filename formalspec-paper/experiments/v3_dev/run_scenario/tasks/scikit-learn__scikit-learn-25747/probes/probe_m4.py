import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn import set_config
from sklearn.pipeline import make_union
import tempfile
import os


def probe_01_pandas_transform_fails():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    
    This probe reproduces the failing case from the change request where FeatureUnion
    with a transformer returning aggregated data (fewer rows) fails when transform_output='pandas'.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    return make_union(MyTransformer()).fit_transform(data)


def probe_02_default_transform_works():
    """PRESERVE: FeatureUnion works with default transform output for aggregating transformers.
    
    This probe reproduces the working case from the change request where FeatureUnion
    with the same transformer works fine when transform_output='default'.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="default")
    return make_union(MyTransformer()).fit_transform(data)


def probe_03_non_aggregating_pandas_works():
    """O03: FeatureUnion should preserve existing behavior for non-aggregating transformers when transform_output='pandas'.
    
    This probe tests a non-aggregating transformer (returns same number of rows as input)
    with transform_output='pandas' to ensure it still works correctly.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class NonAggregatingTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            # Return same shape as input (non-aggregating)
            return X.copy()

    set_config(transform_output="pandas")
    return make_union(NonAggregatingTransformer()).fit_transform(data)


def probe_04_default_transform_preserved():
    """O04: FeatureUnion should preserve existing behavior for all transformers when transform_output='default'.
    
    This probe ensures that setting transform_output='default' continues to work for both
    aggregating and non-aggregating transformers.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="default")
    return make_union(MyTransformer()).fit_transform(data)


def probe_05_pandas_non_aggregating_series():
    """O05: Fix should not break existing pandas output functionality for transformers that return data with same shape.
    
    This probe tests a transformer that returns a pandas Series with same length as input.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class SeriesTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            # Return pandas Series with same length as input
            return X["value"]

    set_config(transform_output="pandas")
    return make_union(SeriesTransformer()).fit_transform(data)


def probe_06_pandas_dataframe_same_shape():
    """O05: Fix should not break existing pandas output functionality for transformers that return data with same shape.
    
    This probe tests a transformer that returns a pandas DataFrame with same shape as input.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class DataFrameTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            # Return pandas DataFrame with same shape as input
            return X[["value"]]

    set_config(transform_output="pandas")
    return make_union(DataFrameTransformer()).fit_transform(data)


def probe_07_mixed_transformers_pandas():
    """O01: FeatureUnion should handle mixed aggregating and non-aggregating transformers with transform_output='pandas'.
    
    This probe tests FeatureUnion with both aggregating and non-aggregating transformers
    when transform_output='pandas' is set.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class AggregatingTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            return X["value"].groupby(X["date"]).sum()

    class NonAggregatingTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            return X[["value"]]

    set_config(transform_output="pandas")
    return make_union(AggregatingTransformer(), NonAggregatingTransformer()).fit_transform(data)


def probe_08_pandas_transform_output_configured():
    """O02: _wrap_in_pandas_container should not attempt to set index when data_to_wrap has different length than original input's index.
    
    This probe specifically tests the scenario that causes the ValueError in the bug report,
    which occurs in _wrap_in_pandas_container when trying to assign an index of different length.
    The probe will either succeed (fixed) or raise the ValueError (unfixed).
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    return make_union(MyTransformer()).fit_transform(data)


def probe_09_default_with_aggregating_transformer():
    """PRESERVE: Default transform output must continue to work with aggregating transformers.
    
    This probe ensures the baseline working case remains functional.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="default")
    return make_union(MyTransformer()).fit_transform(data)


def probe_10_pandas_with_simple_aggregation():
    """O01: FeatureUnion should handle simple aggregation cases with pandas output.
    
    This probe uses a simpler aggregation scenario to test the core issue.
    """
    data = pd.DataFrame({"value": [1, 2, 3, 4], "group": ["A", "A", "B", "B"]})

    class SimpleAggregator(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            return X["value"].groupby(X["group"]).sum()

    set_config(transform_output="pandas")
    return make_union(SimpleAggregator()).fit_transform(data)


def probe_11_pandas_with_multiple_columns_aggregation():
    """O01: FeatureUnion should handle aggregation that returns multiple columns with pandas output.
    
    This probe tests aggregation that returns a DataFrame instead of Series.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date
    data["category"] = ["A", "B", "C", "D"] * 24

    class MultiColumnAggregator(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.DataFrame:
            # Group by date and return multiple aggregations
            return X.groupby("date").agg({"value": ["sum", "mean"]})

    set_config(transform_output="pandas")
    return make_union(MultiColumnAggregator()).fit_transform(data)


def probe_12_pandas_transform_output_via_set_output():
    """O03: FeatureUnion should preserve behavior when using set_output method instead of global config.
    
    This probe tests the alternative way to configure transform output via the set_output method.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            return X["value"].groupby(X["date"]).sum()

    union = make_union(MyTransformer())
    union.set_output(transform="pandas")
    return union.fit_transform(data)


def probe_13_default_via_set_output():
    """PRESERVE: FeatureUnion should preserve default behavior when using set_output method.
    
    This probe ensures the set_output method with "default" works correctly.
    """
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X: pd.DataFrame, y=None, **kwargs):
            return self

        def transform(self, X: pd.DataFrame, y=None) -> pd.Series:
            return X["value"].groupby(X["date"]).sum()

    union = make_union(MyTransformer())
    union.set_output(transform="default")
    return union.fit_transform(data)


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
