import numpy as np
from sklearn.datasets import load_iris
from sklearn.feature_selection import SelectKBest
from sklearn.feature_selection import chi2
import tempfile
import os


def probe_01_selectkbest_float16_category():
    """O01: _wrap_in_pandas_container should accept dtypes parameter and use astype when not None and data_to_wrap is not DataFrame; _wrap_data_with_container should pass dtypes from original_input when dtype preservation enabled; _SetOutputMixin.set_output should accept dtypes parameter; when dtypes='preserve' is passed, _wrap_data_with_container should extract dtypes from original_input.dtypes for DataFrame inputs."""
    from sklearn.utils._set_output import _wrap_in_pandas_container, _wrap_data_with_container
    from sklearn.utils._set_output import _SetOutputMixin
    
    # Test the core functions directly as described in O01
    pd = __import__('pandas')
    
    # Create test data: numpy array (not DataFrame) to test astype behavior
    data_to_wrap = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float16)
    columns = ['col1', 'col2']
    
    # With dtypes=None (current behavior)
    df_none = _wrap_in_pandas_container(data_to_wrap, columns=columns, index=None)
    
    # With dtypes specified (new behavior)
    dtypes = {'col1': np.float16, 'col2': np.float16}
    df_dtypes = _wrap_in_pandas_container(data_to_wrap, columns=columns, index=None, dtypes=dtypes)
    
    # Return the dtypes of the resulting DataFrames for comparison
    return {
        'dtypes_none': str(df_none.dtypes.to_dict()),
        'dtypes_specified': str(df_dtypes.dtypes.to_dict())
    }


def probe_02_selectkbest_preserve_dataframe_dtypes():
    """PRESERVE: For DataFrame inputs, _wrap_in_pandas_container should preserve existing dtypes without modification (current behavior already does this)."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import pandas as pd
    
    # Create DataFrame with mixed dtypes
    df = pd.DataFrame({
        'petal length (cm)': [1.0, 2.0, 3.0],
        'cat': [0, 1, 2]
    })
    df = df.astype({
        'petal length (cm)': np.float16,
        'cat': 'category'
    })
    
    # Wrap with _wrap_in_pandas_container (should preserve dtypes)
    result_df = _wrap_in_pandas_container(
        data_to_wrap=df,
        columns=['petal length (cm)', 'cat'],
        index=None
    )
    
    # Return the dtypes to verify they are preserved
    return str(result_df.dtypes.to_dict())


def probe_03_selectkbest_full_scenario():
    """O01: Full scenario from change request - SelectKBest with float16 and category dtypes."""
    # Import inside function as required
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype(
        {
            "petal width (cm)": np.float16,
            "petal length (cm)": np.float16,
        }
    )
    X["cat"] = y.astype("category")
    
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    
    # Return the dtypes as shown in the example output
    return str(X_out.dtypes.to_dict())


def probe_04_selectkbest_preserve_mode():
    """O01: When dtypes='preserve' is passed to set_output, dtypes should be preserved."""
    # Import inside function as required
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype(
        {
            "petal width (cm)": np.float16,
            "petal length (cm)": np.float16,
        }
    )
    X["cat"] = y.astype("category")
    
    selector = SelectKBest(chi2, k=2)
    # This should work with dtypes='preserve' parameter
    try:
        selector.set_output(transform="pandas", dtypes="preserve")
        X_out = selector.fit_transform(X, y)
        return str(X_out.dtypes.to_dict())
    except TypeError:
        # If dtypes parameter not yet supported, this will raise TypeError
        # The probe will detect this difference between patches
        raise


def probe_05_selectkbest_backward_compatibility():
    """PRESERVE: When dtypes=None or not specified in set_output, the existing behavior must be preserved (no dtype conversion)."""
    # Import inside function as required
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype(
        {
            "petal width (cm)": np.float16,
            "petal length (cm)": np.float16,
        }
    )
    X["cat"] = y.astype("category")
    
    selector = SelectKBest(chi2, k=2)
    # No dtypes parameter - should behave as before
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    
    return str(X_out.dtypes.to_dict())


def probe_06_selectkbest_numpy_input_preserve():
    """O01: When dtypes='preserve' is passed to set_output, _wrap_data_with_container should infer appropriate dtypes from original_input if it is a numpy array."""
    # Import inside function as required
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    # Use numpy array input instead of DataFrame
    X, y = load_iris(return_X_y=True)
    # Convert to float16 to test dtype preservation
    X = X.astype(np.float16)
    
    selector = SelectKBest(chi2, k=2)
    try:
        selector.set_output(transform="pandas", dtypes="preserve")
        X_out = selector.fit_transform(X, y)
        return str(X_out.dtypes.to_dict())
    except TypeError:
        # If dtypes parameter not yet supported, this will raise TypeError
        raise


def probe_07_selectkbest_default_behavior_unchanged():
    """PRESERVE: The set_output method should preserve the existing behavior when dtypes is not specified, including the current transform parameter handling."""
    # Import inside function as required
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype({"petal width (cm)": np.float16})
    
    selector = SelectKBest(chi2, k=2)
    # Test with just transform parameter (no dtypes)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    
    return str(X_out.dtypes.to_dict())


def probe_08_selectkbest_error_handling():
    """O01: _wrap_in_pandas_container should preserve the existing behavior when dtypes is None, including the current error handling for sparse data."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    from scipy.sparse import csr_matrix
    
    # Create sparse matrix to test error handling
    X_sparse = csr_matrix([[1, 0, 3], [0, 0, 1]])
    
    try:
        # This should raise ValueError about sparse data regardless of dtypes parameter
        _wrap_in_pandas_container(X_sparse, columns=["a", "b", "c"])
        return "no_error"  # Should not happen
    except ValueError as e:
        return str(e)


def probe_09_selectkbest_columns_callable():
    """O01: _wrap_in_pandas_container should preserve existing behavior when dtypes is None, including current validation logic for callable columns."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import numpy as np
    
    def get_columns():
        return ["col1", "col2"]
    
    X = np.array([[1, 2], [3, 4]])
    
    try:
        # Should work with callable columns when dtypes=None
        df = _wrap_in_pandas_container(X, columns=get_columns, index=None)
        return str(df.columns.tolist())
    except Exception as e:
        return str(e)


def probe_10_selectkbest_index_preservation():
    """O01: _wrap_data_with_container should preserve the existing behavior when dtypes is not enabled, including the current index and columns extraction logic."""
    from sklearn.utils._set_output import _wrap_data_with_container
    import pandas as pd
    import numpy as np
    
    # Create DataFrame with custom index
    X_df = pd.DataFrame([[1, 2], [3, 4]], columns=['a', 'b'], index=[10, 20])
    X_np = np.array([[1, 2], [3, 4]])
    
    # Mock estimator with get_feature_names_out
    class MockEstimator:
        def get_feature_names_out(self, input_features=None):
            return ['a', 'b']
    
    estimator = MockEstimator()
    
    # Wrap numpy array - should use index from original_input if available
    try:
        result = _wrap_data_with_container("transform", X_np, X_df, estimator)
        if hasattr(result, 'index'):
            return str(result.index.tolist())
        else:
            return "no_index"
    except Exception as e:
        return str(e)


def probe_11_selectkbest_dtype_preservation_effectiveness():
    """O01: Verify that dtype preservation actually works by comparing before/after."""
    import numpy as np
    from sklearn.datasets import load_iris
    from sklearn.feature_selection import SelectKBest
    from sklearn.feature_selection import chi2
    
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype(
        {
            "petal width (cm)": np.float16,
            "petal length (cm)": np.float16,
        }
    )
    X["cat"] = y.astype("category")
    
    # Get original dtypes
    original_dtypes = X.dtypes.to_dict()
    
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    
    # Return comparison of original vs output dtypes
    output_dtypes = X_out.dtypes.to_dict()
    
    return {
        'original': {k: str(v) for k, v in original_dtypes.items()},
        'output': {k: str(v) for k, v in output_dtypes.items()}
    }


def probe_12_selectkbest_set_output_signature():
    """O01: _SetOutputMixin.set_output method should accept a dtypes parameter."""
    from sklearn.utils._set_output import _SetOutputMixin
    import inspect
    
    # Check if set_output method accepts dtypes parameter
    sig = inspect.signature(_SetOutputMixin.set_output)
    params = list(sig.parameters.keys())
    
    return 'dtypes' in params


def probe_13_selectkbest_wrap_in_pandas_signature():
    """O01: _wrap_in_pandas_container function should accept a dtypes parameter."""
    from sklearn.utils._set_output import _wrap_in_pandas_container
    import inspect
    
    # Check if _wrap_in_pandas_container accepts dtypes parameter
    sig = inspect.signature(_wrap_in_pandas_container)
    params = list(sig.parameters.keys())
    
    return 'dtypes' in params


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
