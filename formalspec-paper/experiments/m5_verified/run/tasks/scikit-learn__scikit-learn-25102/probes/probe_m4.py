import numpy as np
import warnings

def probe_01_float16_category_preservation():
    """PRESERVE: Original behavior - float16 and category dtypes are converted to float64 in pandas output"""
    # Import inside function to avoid dependency issues
    import pandas as pd
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype({
        "petal width (cm)": np.float16,
        "petal length (cm)": np.float16,
    })
    X["cat"] = y.astype("category")
    
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    
    # Return dtypes as a dict for deterministic comparison
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}

def probe_02_original_input_dtypes():
    """O01: Observe original input dtypes before transformation"""
    import pandas as pd
    from sklearn.datasets import load_iris
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype({
        "petal width (cm)": np.float16,
        "petal length (cm)": np.float16,
    })
    X["cat"] = y.astype("category")
    
    return {col: str(dtype) for col, dtype in X.dtypes.items()}

def probe_03_dataframe_input_with_mixed_dtypes():
    """O02: Observe behavior with mixed dtypes including categorical, float16, and object"""
    import pandas as pd
    import numpy as np
    
    # Create synthetic data with various dtypes
    X = pd.DataFrame({
        "float16_col": np.array([1.0, 2.0, 3.0], dtype=np.float16),
        "category_col": pd.Categorical(["a", "b", "a"]),
        "object_col": ["x", "y", "z"],
        "int64_col": [1, 2, 3]
    })
    y = np.array([0, 1, 0])
    
    # We'll use a simple transformer that doesn't change values
    from sklearn.preprocessing import StandardScaler
    
    # Since StandardScaler doesn't support categorical, use a dummy transformer
    class DummyTransformer:
        def fit(self, X, y=None):
            self.n_features_in_ = X.shape[1]
            return self
        
        def transform(self, X):
            return X.values[:, :2]  # Return first two columns as ndarray
        
        def get_feature_names_out(self, input_features=None):
            if input_features is None:
                return np.array(["col0", "col1"])
            return np.array(input_features[:2])
    
    transformer = DummyTransformer()
    transformer.set_output(transform="pandas")
    
    # Simulate the wrapping behavior manually
    from sklearn.utils._set_output import _wrap_data_with_container
    
    # This will be the raw output before wrapping
    raw_output = transformer.transform(X)
    
    # Wrap with container using original input
    wrapped = _wrap_data_with_container("transform", raw_output, X, transformer)
    
    if hasattr(wrapped, 'dtypes'):
        return {col: str(dtype) for col, dtype in wrapped.dtypes.items()}
    return type(wrapped).__name__

def probe_04_wrap_in_pandas_container_signature():
    """O03: Observe current signature of _wrap_in_pandas_container"""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import inspect
    
    sig = inspect.signature(_wrap_in_pandas_container)
    params = list(sig.parameters.keys())
    return params

def probe_05_wrap_data_with_container_signature():
    """O04: Observe current signature of _wrap_data_with_container"""
    from sklearn.utils._set_output import _wrap_data_with_container
    import inspect
    
    sig = inspect.signature(_wrap_data_with_container)
    params = list(sig.parameters.keys())
    return params

def probe_06_set_output_method_signature():
    """PRESERVE: Original set_output method signature"""
    from sklearn.utils._set_output import _SetOutputMixin
    import inspect
    
    sig = inspect.signature(_SetOutputMixin.set_output)
    params = list(sig.parameters.keys())
    return params

def probe_07_get_output_config_signature():
    """PRESERVE: Original _get_output_config signature"""
    from sklearn.utils._set_output import _get_output_config
    import inspect
    
    sig = inspect.signature(_get_output_config)
    params = list(sig.parameters.keys())
    return params

def probe_08_wrap_in_pandas_container_with_dataframe_input():
    """O05: Observe _wrap_in_pandas_container behavior when input is already DataFrame"""
    import pandas as pd
    import numpy as np
    
    # Create DataFrame with mixed dtypes
    X_df = pd.DataFrame({
        "float16_col": np.array([1.0, 2.0], dtype=np.float16),
        "category_col": pd.Categorical(["a", "b"]),
        "int_col": [1, 2]
    })
    
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    # Call with existing DataFrame - should preserve dtypes if unchanged
    result = _wrap_in_pandas_container(
        data_to_wrap=X_df,
        columns=None,
        index=None
    )
    
    return {col: str(dtype) for col, dtype in result.dtypes.items()}

def probe_09_wrap_in_pandas_container_with_ndarray_input():
    """O06: Observe _wrap_in_pandas_container behavior when input is ndarray"""
    import numpy as np
    import pandas as pd
    
    # Create ndarray input
    X_array = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float16)
    
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    # Call with ndarray - should create new DataFrame with default dtypes
    result = _wrap_in_pandas_container(
        data_to_wrap=X_array,
        columns=["col0", "col1"],
        index=[0, 1]
    )
    
    return {col: str(dtype) for col, dtype in result.dtypes.items()}

def probe_10_selector_with_pandas_output_and_categorical():
    """O07: Observe SelectKBest behavior with categorical target and pandas output"""
    import pandas as pd
    import numpy as np
    from sklearn.datasets import make_classification
    from sklearn.feature_selection import SelectKBest, chi2
    
    # Create simple classification data
    X, y = make_classification(n_samples=10, n_features=3, n_informative=2, 
                              n_redundant=0, random_state=42)
    X_df = pd.DataFrame(X, columns=["f0", "f1", "f2"])
    y_cat = pd.Categorical(y)
    
    # Convert some columns to specific dtypes
    X_df["f0"] = X_df["f0"].astype(np.float16)
    
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    
    # Fit and transform
    X_out = selector.fit_transform(X_df, y_cat)
    
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}

def probe_11_empty_dataframe_input():
    """O08: Observe behavior with empty DataFrame input"""
    import pandas as pd
    import numpy as np
    
    # Empty DataFrame with mixed dtypes
    X_empty = pd.DataFrame({
        "float16_col": pd.Series([], dtype=np.float16),
        "category_col": pd.Series([], dtype="category"),
        "object_col": pd.Series([], dtype="object")
    })
    
    y_empty = np.array([])
    
    from sklearn.feature_selection import SelectKBest, chi2
    
    selector = SelectKBest(chi2, k=1)
    selector.set_output(transform="pandas")
    
    # This might raise an error, which is an observation
    X_out = selector.fit_transform(X_empty, y_empty)
    
    return {col: str(dtype) for col, dtype in X_out.dtypes.items()}

def probe_12_sparse_input_error():
    """PRESERVE: Original behavior - sparse input raises ValueError"""
    import numpy as np
    from scipy.sparse import csr_matrix
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    X_sparse = csr_matrix(np.array([[1, 0], [0, 1]]))
    
    try:
        _wrap_in_pandas_container(X_sparse, columns=["a", "b"])
        return "no_error"
    except ValueError as e:
        return str(e)

def probe_13_column_names_preservation():
    """O09: Observe column names preservation in _wrap_in_pandas_container"""
    import pandas as pd
    import numpy as np
    
    X_df = pd.DataFrame({
        "float16_col": np.array([1.0, 2.0], dtype=np.float16),
        "category_col": pd.Categorical(["a", "b"])
    })
    
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    # Wrap with same columns
    result = _wrap_in_pandas_container(
        data_to_wrap=X_df,
        columns=["float16_col", "category_col"]
    )
    
    return list(result.columns)

def probe_14_index_preservation():
    """O10: Observe index preservation behavior"""
    import pandas as pd
    import numpy as np
    
    X_df = pd.DataFrame({
        "col1": [1, 2, 3],
        "col2": [4, 5, 6]
    }, index=["a", "b", "c"])
    
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    result = _wrap_in_pandas_container(
        data_to_wrap=X_df,
        columns=["col1", "col2"],
        index=["x", "y", "z"]
    )
    
    return list(result.index)

def probe_15_callable_columns():
    """O11: Observe callable columns behavior"""
    import pandas as pd
    import numpy as np
    
    X_df = pd.DataFrame({
        "col1": [1, 2],
        "col2": [3, 4]
    })
    
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    def get_columns():
        return ["new_col1", "new_col2"]
    
    result = _wrap_in_pandas_container(
        data_to_wrap=X_df,
        columns=get_columns
    )
    
    return list(result.columns)

def probe_16_callable_columns_error():
    """O12: Observe callable columns error handling"""
    import pandas as pd
    import numpy as np
    
    X_df = pd.DataFrame({
        "col1": [1, 2],
        "col2": [3, 4]
    })
    
    from sklearn.utils._set_output import _wrap_in_pandas_container
    
    def get_columns():
        raise ValueError("No columns")
    
    result = _wrap_in_pandas_container(
        data_to_wrap=X_df,
        columns=get_columns
    )
    
    return list(result.columns)

def probe_17_global_config_effect():
    """PRESERVE: Original global config behavior"""
    from sklearn._config import get_config
    from sklearn.utils._set_output import _get_output_config
    
    # Get current global config
    global_config = get_config()["transform_output"]
    
    # Get output config without estimator
    config = _get_output_config("transform")
    
    return {"global_config": global_config, "output_config": config["dense"]}

def probe_18_estimator_config_override():
    """O13: Observe estimator-specific config override"""
    from sklearn.utils._set_output import _SetOutputMixin
    import numpy as np
    
    class TestEstimator(_SetOutputMixin):
        def fit(self, X, y=None):
            self.n_features_in_ = X.shape[1]
            return self
        
        def transform(self, X, y=None):
            return X
        
        def get_feature_names_out(self, input_features=None):
            return np.array([f"X{i}" for i in range(self.n_features_in_)])
    
    est = TestEstimator().fit(np.array([[1, 2, 3]]))
    est.set_output(transform="pandas")
    
    from sklearn.utils._set_output import _get_output_config
    config = _get_output_config("transform", est)
    
    return config["dense"]

def probe_19_auto_wrap_disabled():
    """PRESERVE: Behavior when auto_wrap_output_keys is None"""
    from sklearn.utils._set_output import _SetOutputMixin
    
    class TestEstimator(_SetOutputMixin, auto_wrap_output_keys=None):
        def transform(self, X, y=None):
            return X
    
    est = TestEstimator()
    
    # Should not have set_output method
    has_set_output = hasattr(est, "set_output")
    
    return has_set_output

def probe_20_transformer_without_get_feature_names_out():
    """PRESERVE: Behavior for transformers without get_feature_names_out"""
    from sklearn.utils._set_output import _SetOutputMixin
    
    class TestEstimator(_SetOutputMixin):
        def transform(self, X, y=None):
            return X
    
    est = TestEstimator()
    
    # Should not have set_output method
    has_set_output = hasattr(est, "set_output")
    
    return has_set_output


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
