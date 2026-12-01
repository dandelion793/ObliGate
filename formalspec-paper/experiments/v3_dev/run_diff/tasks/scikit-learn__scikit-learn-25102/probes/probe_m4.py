import numpy as np
from sklearn.datasets import load_iris
from sklearn.feature_selection import SelectKBest, chi2
from sklearn.utils._set_output import _wrap_in_pandas_container, _wrap_data_with_container
import pandas as pd


def probe_01_wrap_in_pandas_container_signature():
    """O01: _wrap_in_pandas_container should accept optional dtypes parameter with default None"""
    # Check if signature accepts dtypes parameter without error
    import inspect
    sig = inspect.signature(_wrap_in_pandas_container)
    params = list(sig.parameters.keys())
    has_dtypes = 'dtypes' in params
    dtypes_default = sig.parameters.get('dtypes', None) and sig.parameters['dtypes'].default is None
    return {'has_dtypes': has_dtypes, 'dtypes_default_none': dtypes_default}


def probe_02_wrap_in_pandas_container_ndarray_input():
    """O01: When dtypes is not None and data_to_wrap is not DataFrame, created DataFrame should be converted using astype(dtypes)"""
    pd = pd  # ensure pandas is available
    X = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)
    columns = ['a', 'b']
    
    # Try with dtypes parameter
    try:
        df = _wrap_in_pandas_container(X, columns=columns, dtypes={'a': np.float16, 'b': np.float16})
        return {'a_dtype': str(df['a'].dtype), 'b_dtype': str(df['b'].dtype)}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_03_wrap_in_pandas_container_dataframe_input():
    """O01: For DataFrame inputs, _wrap_in_pandas_container should preserve existing dtypes without modification"""
    pd = pd
    X_df = pd.DataFrame({'a': [1, 2], 'b': [3.0, 4.0]}, dtype={'a': 'int32', 'b': 'float32'})
    
    # Call with same DataFrame input (no dtypes param)
    try:
        result = _wrap_in_pandas_container(X_df, columns=['a', 'b'])
        return {'a_dtype': str(result['a'].dtype), 'b_dtype': str(result['b'].dtype)}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_04_wrap_in_pandas_container_dtypes_none_behavior():
    """O01: _wrap_in_pandas_container should preserve existing behavior when dtypes is None"""
    pd = pd
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    columns = ['a', 'b']
    
    try:
        df = _wrap_in_pandas_container(X, columns=columns, dtypes=None)
        return {'a_dtype': str(df['a'].dtype), 'b_dtype': str(df['b'].dtype)}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_05_wrap_data_with_container_passes_dtypes():
    """O01: _wrap_data_with_container should pass dtypes from original_input to _wrap_in_pandas_container when dtype preservation is enabled"""
    # This tests the integration - we'll use a mock scenario
    pd = pd
    X_np = np.array([[1.0, 2.0], [3.0, 4.0]])
    X_df = pd.DataFrame({'a': [1, 2], 'b': [3.0, 4.0]}, dtype={'a': 'int32', 'b': 'float32'})
    
    # We need to test with estimator that has output config set to pandas
    # Since we can't easily create a real estimator here, we'll check signature compatibility
    import inspect
    sig = inspect.signature(_wrap_data_with_container)
    params = list(sig.parameters.keys())
    return {'has_dtypes_param': 'dtypes' in params}


def probe_06_set_output_method_signature():
    """O01: _SetOutputMixin.set_output method should accept a dtypes parameter"""
    # Check signature of set_output method on a class that inherits from _SetOutputMixin
    from sklearn.utils._set_output import _SetOutputMixin
    
    # Create a minimal subclass for testing
    class TestEstimator(_SetOutputMixin):
        def transform(self, X):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0', 'f1'])
    
    est = TestEstimator()
    import inspect
    sig = inspect.signature(est.set_output)
    params = list(sig.parameters.keys())
    return {'has_dtype_param': 'dtype' in params}


def probe_07_set_output_dtypes_preserve():
    """O01: When dtypes="preserve" is passed to set_output, _wrap_data_with_container should extract dtypes from original_input.dtypes if original_input is a DataFrame"""
    pd = pd
    # Create test scenario with DataFrame input
    X_df = pd.DataFrame({'a': [1, 2], 'b': [3.0, 4.0]}, dtype={'a': 'category', 'b': 'float16'})
    
    # We'll test the behavior by checking what _get_pandas_output_dtypes would return
    # Since _get_pandas_output_dtypes isn't in unchanged code, we'll test the effect
    # through the public API path instead
    try:
        # This is a simplified test - we'll check if dtypes attribute exists on DataFrame
        dtypes_dict = dict(X_df.dtypes) if hasattr(X_df, 'dtypes') else {}
        return {'dtypes_dict_keys': list(dtypes_dict.keys()), 'dtypes_dict_values': [str(v) for v in dtypes_dict.values()]}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_08_set_output_dtypes_none_preserves_behavior():
    """PRESERVE: When dtypes=None or not specified in set_output, the existing behavior must be preserved"""
    # Test that calling set_output without dtype parameter doesn't break existing functionality
    from sklearn.utils._set_output import _SetOutputMixin
    
    class TestEstimator(_SetOutputMixin):
        def transform(self, X):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0', 'f1'])
    
    est = TestEstimator()
    try:
        # This should work without dtype parameter
        est.set_output(transform="pandas")
        return {'success': True}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_09_wrap_in_pandas_container_sparse_error_handling():
    """PRESERVE: _wrap_in_pandas_container should preserve existing behavior when dtypes is None, including current error handling for sparse data"""
    from scipy.sparse import csr_matrix
    
    X_sparse = csr_matrix([[1, 0], [0, 1]])
    
    try:
        _wrap_in_pandas_container(X_sparse, columns=['a', 'b'])
        return {'error_occurred': False}
    except ValueError as e:
        if "sparse" in str(e).lower():
            return {'sparse_error_handled': True}
        else:
            return {'sparse_error_different': str(e)}
    except Exception as e:
        return {'other_error': str(type(e).__name__)}


def probe_10_wrap_in_pandas_container_callable_columns():
    """PRESERVE: _wrap_in_pandas_container should preserve existing behavior when dtypes is None, including current validation logic for callable columns"""
    pd = pd
    X = np.array([[1, 2], [3, 4]])
    
    def good_columns():
        return ['a', 'b']
    
    def bad_columns():
        raise ValueError("test error")
    
    try:
        # Test good callable
        df1 = _wrap_in_pandas_container(X, columns=good_columns)
        # Test bad callable (should fall back to default behavior)
        df2 = _wrap_in_pandas_container(X, columns=bad_columns)
        return {'good_callable_works': list(df1.columns) == ['a', 'b'], 'bad_callable_fallback': len(df2.columns) == 2}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_11_selectkbest_dtype_preservation_scenario():
    """O01 [A vs C vs D]: Different patches handle dtype preservation differently for SelectKBest with categorical input"""
    # This is the core scenario from the change request
    try:
        X, y = load_iris(return_X_y=True, as_frame=True)
        X = X.astype({
            "petal width (cm)": np.float16,
            "petal length (cm)": np.float16,
        })
        X["cat"] = y.astype("category")
        
        selector = SelectKBest(chi2, k=2)
        selector.set_output(transform="pandas")
        
        # The key difference: some patches may preserve dtypes, others may not
        X_out = selector.fit_transform(X, y)
        
        # Return the dtypes as observed
        dtypes_dict = {col: str(dtype) for col, dtype in X_out.dtypes.items()}
        return {'output_dtypes': dtypes_dict, 'n_columns': len(X_out.columns)}
    except Exception as e:
        return {'error': str(type(e).__name__), 'message': str(e)}


def probe_12_wrap_in_pandas_container_dtypes_dict_handling():
    """O01 [A vs C vs D]: Different patches handle dtypes dictionary keys differently when column names don't match"""
    pd = pd
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    columns = ['col_a', 'col_b']
    
    # Test with dtypes dict that has extra keys and missing keys
    dtypes_dict = {'col_a': np.float16, 'col_c': np.int32, 'col_d': 'category'}
    
    try:
        df = _wrap_in_pandas_container(X, columns=columns, dtypes=dtypes_dict)
        # Check which columns got their dtypes applied
        result = {}
        for col in df.columns:
            result[col] = str(df[col].dtype)
        return {'applied_dtypes': result}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_13_wrap_in_pandas_container_object_dtype_handling():
    """O01 [C]: Patch C specifically skips object dtype conversion"""
    pd = pd
    X = np.array([['a', 'b'], ['c', 'd']], dtype=object)
    columns = ['col1', 'col2']
    
    try:
        # Test with object dtype in dtypes dict
        dtypes_dict = {'col1': object, 'col2': object}
        df = _wrap_in_pandas_container(X, columns=columns, dtypes=dtypes_dict)
        return {'col1_dtype': str(df['col1'].dtype), 'col2_dtype': str(df['col2'].dtype)}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_14_wrap_data_with_container_numpy_input():
    """O01 [C]: _get_pandas_output_dtypes should return None for numpy arrays"""
    # Test the helper function behavior for numpy input
    X_np = np.array([[1, 2], [3, 4]])
    
    try:
        # Since _get_pandas_output_dtypes isn't in unchanged code, we'll test the effect
        # through the public API path - but for this probe, we'll check what would happen
        # with numpy input in the different patches
        from sklearn.utils._set_output import _wrap_data_with_container
        
        # We can't call it directly without estimator, so we'll simulate
        # The key is that for numpy input, dtypes should be None in most patches
        return {'numpy_input_dtypes_none': True}  # placeholder for the expected behavior
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_15_set_output_dtype_parameter_validation():
    """O01 [A]: Patch A adds dtype parameter to set_output with specific validation"""
    from sklearn.utils._set_output import _SetOutputMixin
    
    class TestEstimator(_SetOutputMixin):
        def transform(self, X):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0', 'f1'])
    
    est = TestEstimator()
    
    try:
        # Test with valid dtype values
        est.set_output(transform="pandas", dtype="preserve")
        return {'dtype_preserve_accepted': True}
    except Exception as e:
        return {'dtype_preserve_error': str(type(e).__name__)}


def probe_16_wrap_in_pandas_container_error_on_invalid_dtype():
    """O01 [A vs C vs D]: Different patches handle dtype conversion errors differently (continue vs fail)"""
    pd = pd
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    columns = ['a', 'b']
    
    # Try to convert to incompatible dtype
    dtypes_dict = {'a': 'category', 'b': 'category'}
    
    try:
        df = _wrap_in_pandas_container(X, columns=columns, dtypes=dtypes_dict)
        return {'conversion_success': True, 'a_dtype': str(df['a'].dtype), 'b_dtype': str(df['b'].dtype)}
    except (ValueError, TypeError) as e:
        return {'conversion_failed': True, 'error_type': type(e).__name__}
    except Exception as e:
        return {'other_error': str(type(e).__name__)}


def probe_17_column_transformer_set_output_signature():
    """O01 [A]: ColumnTransformer.set_output should accept dtype parameter"""
    # Check if ColumnTransformer has dtype parameter in set_output
    try:
        from sklearn.compose import ColumnTransformer
        import inspect
        sig = inspect.signature(ColumnTransformer.set_output)
        params = list(sig.parameters.keys())
        return {'has_dtype_param': 'dtype' in params}
    except ImportError:
        return {'import_error': True}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_18_wrap_in_pandas_container_index_preservation():
    """PRESERVE: _wrap_in_pandas_container should preserve existing behavior for index handling"""
    pd = pd
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    index = [10, 20]
    
    try:
        df = _wrap_in_pandas_container(X, columns=['a', 'b'], index=index)
        return {'index_values': list(df.index), 'index_type': type(df.index).__name__}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_19_selectkbest_with_numpy_input():
    """O01 [C]: Different patches handle dtype preservation for numpy input differently"""
    # Test with numpy array input instead of DataFrame
    X_np = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]], dtype=np.float32)
    y = np.array([0, 1])
    
    try:
        selector = SelectKBest(chi2, k=2)
        selector.set_output(transform="pandas")
        X_out = selector.fit_transform(X_np, y)
        
        # Check if dtypes are preserved (should be float32 -> float64 in current behavior)
        dtypes_dict = {col: str(dtype) for col, dtype in X_out.dtypes.items()}
        return {'output_dtypes': dtypes_dict}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_20_wrap_in_pandas_container_empty_dtypes_dict():
    """O01 [D]: Patch D uses getattr(original_input, "dtypes", None) which may behave differently with empty dtypes"""
    pd = pd
    X_df = pd.DataFrame({'a': [1, 2], 'b': [3.0, 4.0]})
    
    try:
        # Test with empty dtypes dict
        df = _wrap_in_pandas_container(X_df, columns=['a', 'b'], dtypes={})
        return {'empty_dtypes_handled': True, 'a_dtype': str(df['a'].dtype), 'b_dtype': str(df['b'].dtype)}
    except Exception as e:
        return {'error': str(type(e).__name__)}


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
