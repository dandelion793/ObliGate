import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn import set_config
from sklearn.pipeline import make_union
from sklearn.utils._set_output import _wrap_in_pandas_container


def probe_01_aggregating_transformer_pandas_output():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set"""
    # Create test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    # Set pandas output
    set_config(transform_output="pandas")
    
    # Try to create and fit FeatureUnion - this should not raise ValueError about length mismatch
    try:
        union = make_union(MyTransformer())
        result = union.fit_transform(data)
        # Return type and shape info
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "len": len(result) if hasattr(result, "__len__") else None,
            "is_dataframe": isinstance(result, pd.DataFrame),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_02_non_aggregating_transformer_pandas_output():
    """O03: FeatureUnion should preserve existing behavior for non-aggregating transformers when transform_output='pandas' is set"""
    # Create test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class IdentityTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X  # Returns same shape as input

    # Set pandas output
    set_config(transform_output="pandas")
    
    try:
        union = make_union(IdentityTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "input_len": len(data),
            "output_len": len(result) if hasattr(result, "__len__") else None,
            "same_length": len(data) == len(result) if hasattr(result, "__len__") else None,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_03_default_output_behavior_preserved():
    """PRESERVE: FeatureUnion should preserve existing behavior for all transformers when transform_output='default' is set"""
    # Create test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    # Set default output
    set_config(transform_output="default")
    
    try:
        union = make_union(MyTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "is_array_like": hasattr(result, "__array__") or hasattr(result, "shape"),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_04_wrap_in_pandas_container_index_mismatch():
    """O02: _wrap_in_pandas_container should not attempt to set index when data_to_wrap has different length than original input's index"""
    # Test the problematic case: Series with different length than index
    pd = __import__('pandas')
    # Create a Series with 5 elements (aggregated result)
    aggregated_series = pd.Series([50, 60, 70, 80], index=pd.Index(['2020-01-01', '2020-01-02', '2020-01-03', '2020-01-04']))
    
    # Original input index has 96 elements (from hourly data 2020-01-01 to 2020-01-05)
    original_index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    
    try:
        # This should not raise ValueError about length mismatch
        result = _wrap_in_pandas_container(
            data_to_wrap=aggregated_series,
            columns=None,
            index=original_index
        )
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "index_length": len(result.index) if hasattr(result, "index") else None,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_05_wrap_in_pandas_container_same_length():
    """O05: The fix should not break existing pandas output functionality for transformers that return data with the same shape as input"""
    pd = __import__('pandas')
    # Create array with same length as index
    data_array = [1, 2, 3, 4]
    original_index = pd.Index(['a', 'b', 'c', 'd'])
    
    try:
        result = _wrap_in_pandas_container(
            data_to_wrap=data_array,
            columns=None,
            index=original_index
        )
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "index_matches": list(result.index) == list(original_index),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_06_feature_union_multiple_transformers():
    """O01: FeatureUnion should handle multiple aggregating transformers with pandas output"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class SumTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    class CountTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).count()

    set_config(transform_output="pandas")
    
    try:
        union = make_union(SumTransformer(), CountTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "n_columns": len(result.columns) if hasattr(result, "columns") else None,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_07_feature_union_mixed_transformers():
    """O03: FeatureUnion should handle mixed aggregating and non-aggregating transformers with pandas output"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class SumTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    class IdentityTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X

    set_config(transform_output="pandas")
    
    try:
        union = make_union(SumTransformer(), IdentityTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_08_empty_input_aggregating():
    """O01: FeatureUnion with aggregating transformer should handle empty input with pandas output"""
    # Empty DataFrame
    data = pd.DataFrame(columns=["value", "date"])
    
    class EmptyAggregator(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            if len(X) == 0:
                return pd.Series([], dtype=float)
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    
    try:
        union = make_union(EmptyAggregator())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "len": len(result) if hasattr(result, "__len__") else None,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_09_feature_union_single_column_pandas():
    """O05: FeatureUnion should work with single column input and pandas output"""
    data = pd.DataFrame({"value": [1, 2, 3, 4, 5]})
    
    class SingleColumnTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"] * 2

    set_config(transform_output="pandas")
    
    try:
        union = make_union(SingleColumnTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "columns": list(result.columns) if hasattr(result, "columns") else None,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_10_wrap_in_pandas_container_dataframe_input():
    """O05: _wrap_in_pandas_container should handle DataFrame input correctly"""
    pd = __import__('pandas')
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    original_index = pd.Index(["x", "y"])
    
    try:
        result = _wrap_in_pandas_container(
            data_to_wrap=df,
            columns=None,
            index=original_index
        )
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "index_matches": list(result.index) == list(original_index),
            "columns_match": list(result.columns) == list(df.columns),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_11_feature_union_numpy_output_still_works():
    """PRESERVE: FeatureUnion should preserve existing behavior for numpy output"""
    import numpy as np
    
    # Create numpy array input
    data = np.array([[1, 2], [3, 4], [5, 6]])
    
    class NumpyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X * 2

    set_config(transform_output="default")
    
    try:
        union = make_union(NumpyTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "is_numpy": isinstance(result, np.ndarray),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_12_feature_union_with_get_feature_names_out():
    """O03: FeatureUnion should work with transformers that have get_feature_names_out when using pandas output"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class NamedTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

        def get_feature_names_out(self, input_features=None):
            return ["aggregated_value"]

    set_config(transform_output="pandas")
    
    try:
        union = make_union(NamedTransformer())
        result = union.fit_transform(data)
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "columns": list(result.columns) if hasattr(result, "columns") else None,
            "has_columns": hasattr(result, "columns") and len(result.columns) > 0,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_13_feature_union_error_message_content():
    """O02: Verify the specific error message that occurs in the buggy case"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    
    try:
        union = make_union(MyTransformer())
        union.fit_transform(data)
        return {"error_occurred": False}
    except ValueError as e:
        return {
            "error_type": "ValueError",
            "message": str(e),
            "contains_length_mismatch": "Length mismatch" in str(e),
            "contains_expected_has": "Expected axis has" in str(e)
        }
    except Exception as e:
        return {
            "error_type": type(e).__name__,
            "message": str(e),
            "contains_length_mismatch": False
        }


def probe_14_feature_union_transform_only():
    """PRESERVE: FeatureUnion should preserve behavior of transform method (not just fit_transform)"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class IdentityTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X

    set_config(transform_output="pandas")
    
    try:
        union = make_union(IdentityTransformer())
        union.fit(data)  # Fit first
        result = union.transform(data)  # Then transform
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


def probe_15_wrap_in_pandas_container_none_index():
    """O02: _wrap_in_pandas_container should handle None index gracefully"""
    pd = __import__('pandas')
    data_array = [1, 2, 3, 4]
    
    try:
        result = _wrap_in_pandas_container(
            data_to_wrap=data_array,
            columns=None,
            index=None
        )
        return {
            "type": type(result).__name__,
            "shape": getattr(result, "shape", None),
            "has_index": hasattr(result, "index") and result.index is not None,
            "success": True
        }
    except Exception as e:
        return {
            "type": type(e).__name__,
            "message": str(e),
            "success": False
        }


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
