import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn import set_config
from sklearn.pipeline import make_union


def probe_01_aggregate_series_pandas_output():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    O02: _wrap_in_pandas_container should not attempt to set index when data_to_wrap has different length than original input's index.
    O05: Fix should not break existing pandas output functionality for transformers that return data with same shape as input.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()  # Returns Series with fewer elements

    # Test with pandas output - this should not raise ValueError about length mismatch
    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        # Return type and shape info
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape}
        elif hasattr(result, 'index') and hasattr(result, 'columns'):
            return {'type': type(result).__name__, 'n_rows': len(result), 'n_cols': len(result.columns) if hasattr(result, 'columns') else 0}
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        # Reset config
        set_config(transform_output="default")


def probe_02_aggregate_dataframe_pandas_output():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    O02: _wrap_in_pandas_container should not attempt to set index when data_to_wrap has different length than original input's index.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            # Return DataFrame with fewer rows (aggregated)
            grouped = X.groupby("date")["value"].sum()
            return pd.DataFrame({'sum_value': grouped})

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape}
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_03_non_aggregate_pandas_output():
    """O03: FeatureUnion should preserve existing behavior for non-aggregating transformers when transform_output='pandas' is set.
    O05: Fix should not break existing pandas output functionality for transformers that return data with same shape as input.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])

    class IdentityTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X.copy()  # Same shape as input

    set_config(transform_output="pandas")
    try:
        result = make_union(IdentityTransformer()).fit_transform(data)
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape, 'same_shape': len(result) == len(data)}
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_04_default_output_unchanged():
    """O04: FeatureUnion should preserve existing behavior for all transformers when transform_output='default' is set.
    PRESERVE: This tests that default behavior remains unchanged.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    # Test with default output - should work in all cases
    set_config(transform_output="default")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape}
        else:
            return {'type': type(result).__name__, 'len': len(result)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_05_mixed_transformers_pandas():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    O03: FeatureUnion should preserve existing behavior for non-aggregating transformers when transform_output='pandas' is set.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class AggregateTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    class IdentityTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X.copy()

    set_config(transform_output="pandas")
    try:
        result = make_union(AggregateTransformer(), IdentityTransformer()).fit_transform(data)
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape}
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_06_series_vs_dataframe_input():
    """O02: _wrap_in_pandas_container should not attempt to set index when data_to_wrap has different length than original input's index.
    Tests behavior difference between patches when data_to_wrap is a Series vs DataFrame.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class SeriesTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()  # Returns Series

    class DataFrameTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            grouped = X.groupby("date")["value"].sum()
            return pd.DataFrame({'sum_value': grouped})  # Returns DataFrame

    set_config(transform_output="pandas")
    try:
        # Test Series transformer
        series_result = make_union(SeriesTransformer()).fit_transform(data)
        # Test DataFrame transformer
        df_result = make_union(DataFrameTransformer()).fit_transform(data)
        
        series_info = {'type': type(series_result).__name__}
        if hasattr(series_result, 'shape'):
            series_info['shape'] = series_result.shape
        if hasattr(series_result, 'index'):
            series_info['index_len'] = len(series_result.index)
            
        df_info = {'type': type(df_result).__name__}
        if hasattr(df_result, 'shape'):
            df_info['shape'] = df_result.shape
        if hasattr(df_result, 'index'):
            df_info['index_len'] = len(df_result.index)
            
        return {'series': series_info, 'dataframe': df_info}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_07_empty_input_pandas():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    Edge case: empty input.
    """
    # Empty DataFrame
    data = pd.DataFrame(columns=["value", "date"])

    class EmptyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            if len(X) == 0:
                return pd.Series(dtype=float)
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    try:
        result = make_union(EmptyTransformer()).fit_transform(data)
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape}
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_08_index_preservation_identity():
    """PRESERVE: Non-aggregating transformers should preserve index when transform_output='pandas' is set.
    Tests that identity transformers maintain the original index.
    """
    # Set up test data with specific index
    index = pd.date_range(start="2020-01-01", periods=5, freq="D")
    data = pd.DataFrame(index=index, data=[[1], [2], [3], [4], [5]], columns=["value"])

    class IdentityTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X.copy()

    set_config(transform_output="pandas")
    try:
        result = make_union(IdentityTransformer()).fit_transform(data)
        if hasattr(result, 'index') and hasattr(data, 'index'):
            return {
                'input_index_type': type(data.index).__name__,
                'output_index_type': type(result.index).__name__,
                'indices_equal': result.index.equals(data.index),
                'input_len': len(data.index),
                'output_len': len(result.index)
            }
        else:
            return {'has_index': hasattr(result, 'index')}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_09_aggregate_with_columns_pandas():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    Tests behavior when get_feature_names_out is implemented.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class AggregateTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

        def get_feature_names_out(self, input_features=None):
            return ["aggregated_sum"]

    set_config(transform_output="pandas")
    try:
        result = make_union(AggregateTransformer()).fit_transform(data)
        if hasattr(result, 'columns') and hasattr(result, 'index'):
            return {
                'type': type(result).__name__,
                'n_columns': len(result.columns),
                'n_rows': len(result),
                'columns': list(result.columns) if hasattr(result.columns, '__iter__') else None
            }
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_10_multiple_aggregate_transformers():
    """O01: FeatureUnion should handle transformers that return aggregated data when transform_output='pandas' is set.
    Tests multiple aggregating transformers together.
    """
    # Set up test data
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
        result = make_union(SumTransformer(), CountTransformer()).fit_transform(data)
        if hasattr(result, 'shape'):
            return {'type': type(result).__name__, 'shape': result.shape}
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_11_numpy_output_still_works():
    """PRESERVE: Default numpy output should continue to work unchanged.
    Tests that the fix doesn't break the default behavior.
    """
    # Set up test data
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum().values  # Return numpy array

    # Default output (numpy)
    set_config(transform_output="default")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {'type': type(result).__name__, 'shape': getattr(result, 'shape', 'no_shape')}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        set_config(transform_output="default")


def probe_12_sparse_data_handling():
    """PRESERVE: Sparse data handling should remain unchanged.
    Tests that sparse data still raises appropriate error.
    """
    from scipy import sparse
    import numpy as np
    
    # Create sparse matrix
    sparse_data = sparse.csr_matrix(np.eye(5))
    
    class SparseTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X  # Return sparse matrix

    set_config(transform_output="pandas")
    try:
        result = make_union(SparseTransformer()).fit_transform(sparse_data)
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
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
