import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn import set_config
from sklearn.pipeline import make_union


def probe_01_pandas_transform_output_error():
    """O01: FeatureUnion fails with pandas transform output when transformer returns Series"""
    # Set up the test case from the bug report
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    # This should fail with ValueError about length mismatch
    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {"success": True, "type": type(result).__name__, "shape": getattr(result, "shape", None)}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_02_default_transform_output_works():
    """PRESERVE: FeatureUnion works with default transform output when transformer returns Series"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="default")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {"success": True, "type": type(result).__name__, "shape": getattr(result, "shape", None)}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_03_transformer_returns_dataframe():
    """O02: FeatureUnion handles transformer that returns DataFrame with pandas output"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            # Return a DataFrame instead of Series
            grouped = X["value"].groupby(X["date"]).sum()
            return pd.DataFrame({"sum_value": grouped})

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "columns": list(result.columns) if hasattr(result, "columns") else None,
            "index_len": len(result.index) if hasattr(result, "index") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_04_empty_dataframe_input():
    """O03: FeatureUnion behavior with empty DataFrame input and pandas transform output"""
    # Empty DataFrame with same structure
    data = pd.DataFrame(columns=["value", "date"])

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            if len(X) == 0:
                return pd.Series([], dtype="float64")
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "is_empty": len(result) == 0 if hasattr(result, "__len__") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_05_single_group_result():
    """O04: FeatureUnion with pandas output when transformer returns single-element Series"""
    # Data with only one date group
    index = pd.date_range(start="2020-01-01", end="2020-01-01", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "values": result.values.tolist() if hasattr(result, "values") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_06_multiple_transformers():
    """O05: FeatureUnion with multiple transformers and pandas transform output"""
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
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "columns": list(result.columns) if hasattr(result, "columns") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_07_transformer_returns_numpy_array():
    """PRESERVE: FeatureUnion with pandas output when transformer returns numpy array"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            # Return numpy array instead of Series
            return X["value"].groupby(X["date"]).sum().values

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "dtype": str(result.dtype) if hasattr(result, "dtype") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_08_transformer_returns_scalar():
    """O06: FeatureUnion with pandas output when transformer returns scalar"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            # Return scalar
            return X["value"].sum()

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "values": result.values.tolist() if hasattr(result, "values") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_09_feature_union_with_passthrough():
    """O07: FeatureUnion with passthrough and pandas transform output"""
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
        # Use make_union with passthrough (which should be handled by FeatureUnion)
        from sklearn.pipeline import FeatureUnion
        # Note: make_union is just a wrapper around FeatureUnion
        result = FeatureUnion([("transformer", MyTransformer()), ("passthrough", "passthrough")]).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None)
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_10_get_feature_names_out_available():
    """O08: FeatureUnion behavior when transformer has get_feature_names_out"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

        def get_feature_names_out(self, input_features=None):
            return ["grouped_sum"]

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "columns": list(result.columns) if hasattr(result, "columns") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_11_transformer_returns_series_with_name():
    """O09: FeatureUnion with pandas output when transformer returns named Series"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            series = X["value"].groupby(X["date"]).sum()
            series.name = "summed_values"
            return series

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "columns": list(result.columns) if hasattr(result, "columns") else None,
            "name": getattr(result, "name", None) if hasattr(result, "name") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_12_nested_pipeline_with_pandas_output():
    """PRESERVE: Pipeline containing FeatureUnion with pandas output works correctly"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    from sklearn.pipeline import Pipeline
    
    set_config(transform_output="pandas")
    try:
        # Create pipeline with FeatureUnion inside
        pipeline = Pipeline([
            ("union", make_union(MyTransformer()))
        ])
        result = pipeline.fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None)
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_13_transformer_returns_multiindex_series():
    """O10: FeatureUnion with pandas output when transformer returns MultiIndex Series"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date
    data["hour"] = index.hour

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            # Group by multiple levels
            return X["value"].groupby([X["date"], X["hour"]]).sum()

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "index_type": type(result.index).__name__ if hasattr(result, "index") else None,
            "nlevels": result.index.nlevels if hasattr(result.index, "nlevels") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_14_feature_union_set_output_method():
    """O11: FeatureUnion.set_output method behavior with pandas output"""
    index = pd.date_range(start="2020-01-01", end="2020-01-05", inclusive="left", freq="H")
    data = pd.DataFrame(index=index, data=[10] * len(index), columns=["value"])
    data["date"] = index.date

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            return X["value"].groupby(X["date"]).sum()

    from sklearn.pipeline import FeatureUnion
    
    # Test set_output method directly
    union = FeatureUnion([("transformer", MyTransformer())])
    union.set_output(transform="pandas")
    
    try:
        result = union.fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None)
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


def probe_15_transformer_returns_empty_series():
    """O12: FeatureUnion with pandas output when transformer returns empty Series"""
    # Empty data
    data = pd.DataFrame(columns=["value", "date"])

    class MyTransformer(BaseEstimator, TransformerMixin):
        def fit(self, X, y=None, **kwargs):
            return self

        def transform(self, X, y=None):
            if len(X) == 0:
                return pd.Series([], dtype="float64", name="empty_sum")
            return X["value"].groupby(X["date"]).sum()

    set_config(transform_output="pandas")
    try:
        result = make_union(MyTransformer()).fit_transform(data)
        return {
            "success": True, 
            "type": type(result).__name__, 
            "shape": getattr(result, "shape", None),
            "is_empty": len(result) == 0 if hasattr(result, "__len__") else None
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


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
