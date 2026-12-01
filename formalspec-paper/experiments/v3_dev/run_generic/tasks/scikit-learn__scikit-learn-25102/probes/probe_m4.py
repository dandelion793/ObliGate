import numpy as np
from sklearn.datasets import load_iris
from sklearn.feature_selection import SelectKBest, chi2
from sklearn.utils._set_output import _wrap_in_pandas_container, _wrap_data_with_container
from sklearn.utils._set_output import _SetOutputMixin
import pandas as pd


def probe_01_wrap_in_pandas_container_signature():
    """O01: _wrap_in_pandas_container should accept optional dtypes parameter with default None"""
    # Check signature by attempting to inspect it - but since we can't import
    # the function with new signature yet, we observe what happens when called
    # with dtypes=None (should work) and without dtypes (should work)
    try:
        import inspect
        sig = inspect.signature(_wrap_in_pandas_container)
        params = list(sig.parameters.keys())
        has_dtypes = 'dtypes' in params
        # Check if dtypes has default None
        dtypes_default = sig.parameters.get('dtypes', None)
        dtypes_default_is_none = dtypes_default and dtypes_default.default is None
        return {'has_dtypes_param': has_dtypes, 'dtypes_default_is_none': dtypes_default_is_none}
    except Exception as e:
        return {'error': str(e), 'has_dtypes_param': False, 'dtypes_default_is_none': False}


def probe_02_wrap_in_pandas_container_ndarray_dtypes_preserve():
    """O01: When dtypes is not None and data_to_wrap is ndarray, created DataFrame should be converted using astype(dtypes)"""
    pd_mod = pd
    X = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float16)
    dtypes = {'col0': np.float16, 'col1': np.float16}
    try:
        # Try calling with dtypes parameter - this will fail in current code but succeed after change
        result = _wrap_in_pandas_container(X, columns=['col0', 'col1'], dtypes=dtypes)
        return {'dtypes_preserved': result.dtypes.to_dict()}
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            return {'dtypes_param_not_supported': True}
        return {'error': str(e)}
    except Exception as e:
        return {'error': str(e)}


def probe_03_wrap_in_pandas_container_dataframe_no_change():
    """O01: For DataFrame inputs, _wrap_in_pandas_container should preserve existing dtypes without modification"""
    pd_mod = pd
    X_df = pd_mod.DataFrame({'a': [1, 2], 'b': [3.0, 4.0]}, dtype={'a': 'int32', 'b': 'float32'})
    try:
        result = _wrap_in_pandas_container(X_df, columns=['x', 'y'])
        return {'original_dtypes': X_df.dtypes.to_dict(), 'result_dtypes': result.dtypes.to_dict(), 'columns_changed': list(result.columns) == ['x', 'y']}
    except Exception as e:
        return {'error': str(e)}


def probe_04_wrap_in_pandas_container_none_dtypes_behavior():
    """O01: _wrap_in_pandas_container should preserve existing behavior when dtypes is None"""
    pd_mod = pd
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    try:
        # Current behavior: no dtypes param, should work
        result1 = _wrap_in_pandas_container(X, columns=['col0', 'col1'])
        # With explicit None - should behave same as without
        result2 = _wrap_in_pandas_container(X, columns=['col0', 'col1'], dtypes=None)
        return {
            'result1_dtype': str(result1.dtypes.iloc[0]),
            'result2_dtype': str(result2.dtypes.iloc[0]),
            'same_behavior': result1.dtypes.equals(result2.dtypes)
        }
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            # Current code doesn't accept dtypes, so test without it
            result1 = _wrap_in_pandas_container(X, columns=['col0', 'col1'])
            return {'current_behavior_only': True, 'dtype': str(result1.dtypes.iloc[0])}
        return {'error': str(e)}
    except Exception as e:
        return {'error': str(e)}


def probe_05_wrap_data_with_container_passes_dtypes():
    """O01: _wrap_data_with_container should pass dtypes from original_input to _wrap_in_pandas_container when dtype preservation is enabled"""
    # This tests the interaction - we need to see if dtypes flows through
    # Since current code doesn't have dtypes support, we check if the function
    # accepts dtypes parameter and if the call structure would allow passing
    try:
        import inspect
        sig = inspect.signature(_wrap_data_with_container)
        params = list(sig.parameters.keys())
        has_dtypes_param = 'dtypes' in params
        return {'has_dtypes_param': has_dtypes_param}
    except Exception as e:
        return {'error': str(e)}


def probe_06_set_output_method_accepts_dtypes():
    """O01: _SetOutputMixin.set_output method should accept a dtypes parameter"""
    try:
        import inspect
        sig = inspect.signature(_SetOutputMixin.set_output)
        params = list(sig.parameters.keys())
        has_dtypes = 'dtypes' in params
        dtypes_default = sig.parameters.get('dtypes', None)
        dtypes_default_is_none = dtypes_default and dtypes_default.default is None
        return {'has_dtypes_param': has_dtypes, 'dtypes_default_is_none': dtypes_default_is_none}
    except Exception as e:
        return {'error': str(e), 'has_dtypes_param': False, 'dtypes_default_is_none': False}


def probe_07_set_output_dtypes_preserve_dataframe():
    """O01: When dtypes='preserve' is passed to set_output, _wrap_data_with_container should extract dtypes from original_input.dtypes if original_input is a DataFrame"""
    # Create a simple estimator that uses set_output
    class TestEstimator(_SetOutputMixin):
        def transform(self, X, y=None):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0', 'f1'])
    
    X_df = pd.DataFrame({'a': [1, 2], 'b': [3.0, 4.0]}, dtype={'a': 'category', 'b': 'float16'})
    est = TestEstimator()
    
    try:
        # Try setting dtypes='preserve' - should work after change
        est.set_output(transform='pandas', dtypes='preserve')
        # Check if config stores dtypes
        config = getattr(est, '_sklearn_output_config', {})
        return {'config_has_dtypes': 'dtypes' in config, 'dtypes_value': config.get('dtypes')}
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            return {'dtypes_param_not_supported': True}
        return {'error': str(e)}
    except Exception as e:
        return {'error': str(e)}


def probe_08_set_output_dtypes_none_preserves_behavior():
    """O01: When dtypes=None or not specified in set_output, the existing behavior must be preserved"""
    class TestEstimator(_SetOutputMixin):
        def transform(self, X, y=None):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0', 'f1'])
    
    est = TestEstimator()
    
    try:
        # First try without dtypes (should work)
        est1 = est.set_output(transform='pandas')
        # Then try with dtypes=None (should work same way)
        est2 = est.set_output(transform='pandas', dtypes=None)
        return {'no_dtypes_works': True, 'dtypes_none_works': True}
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            # Current behavior: dtypes not supported, so only test base case
            est1 = est.set_output(transform='pandas')
            return {'current_behavior_only': True, 'base_case_works': True}
        return {'error': str(e)}
    except Exception as e:
        return {'error': str(e)}


def probe_09_selectkbest_pandas_output_dtypes():
    """PRESERVE: Current behavior of SelectKBest with pandas output - dtypes are not preserved"""
    X, y = load_iris(return_X_y=True, as_frame=True)
    X = X.astype({
        "petal width (cm)": np.float16,
        "petal length (cm)": np.float16,
    })
    X["cat"] = y.astype("category")
    
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    X_out = selector.fit_transform(X, y)
    
    return {
        'input_dtypes': X.dtypes.to_dict(),
        'output_dtypes': X_out.dtypes.to_dict(),
        'float16_preserved': 'petal width (cm)' in X_out.dtypes and X_out.dtypes['petal width (cm)'] == np.dtype('float16'),
        'category_preserved': 'cat' in X_out.dtypes and str(X_out.dtypes['cat']) == 'category'
    }


def probe_10_wrap_in_pandas_container_sparse_error():
    """O01: _wrap_in_pandas_container should preserve existing behavior when dtypes is None, including current error handling for sparse data"""
    from scipy.sparse import csr_matrix
    
    X_sparse = csr_matrix([[1, 0], [0, 1]])
    
    try:
        result = _wrap_in_pandas_container(X_sparse, columns=['a', 'b'])
        return {'sparse_handled': False, 'result': str(result)}
    except ValueError as e:
        if "Pandas output does not support sparse data" in str(e):
            return {'sparse_error_preserved': True, 'error_message': str(e)}
        return {'sparse_error_different': True, 'error_message': str(e)}
    except Exception as e:
        return {'other_error': str(e)}


def probe_11_wrap_data_with_container_numpy_inference():
    """O01: When dtypes='preserve' is passed to set_output, _wrap_data_with_container should infer appropriate dtypes from original_input if it is a numpy array"""
    # Test with numpy array input - should infer dtypes like float64 -> float64, int32 -> int32
    X_np = np.array([[1, 2.0], [3, 4.0]], dtype=[('a', 'i4'), ('b', 'f4')])
    
    # Since current code doesn't support this, we check if the infrastructure exists
    try:
        # Try to see if there's dtype inference logic
        import numpy as np
        # Basic inference would be: for ndarray, use X.dtype if structured, else X.dtype
        if X_np.dtype.names:
            inferred = {name: X_np.dtype[name] for name in X_np.dtype.names}
        else:
            inferred = {f'col{i}': X_np.dtype for i in range(X_np.shape[1])}
        return {'numpy_dtype_inference_possible': True, 'inferred_dtypes': str(inferred)}
    except Exception as e:
        return {'error': str(e)}


def probe_12_set_output_backward_compatibility():
    """PRESERVE: set_output method should preserve existing behavior when dtypes is not specified, including current transform parameter handling"""
    class TestEstimator(_SetOutputMixin):
        def transform(self, X, y=None):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0', 'f1'])
    
    est = TestEstimator()
    
    try:
        # Test all current valid usages
        est1 = est.set_output(transform='pandas')
        est2 = est.set_output(transform='default')
        est3 = est.set_output(transform=None)
        
        # Check configs
        config1 = getattr(est1, '_sklearn_output_config', {})
        config2 = getattr(est2, '_sklearn_output_config', {})
        config3 = getattr(est3, '_sklearn_output_config', {})
        
        return {
            'pandas_config': config1.get('transform') == 'pandas',
            'default_config': config2.get('transform') == 'default',
            'none_config_unchanged': len(config3) == 0,
            'all_work': True
        }
    except Exception as e:
        return {'error': str(e)}


def probe_13_wrap_in_pandas_container_callable_columns():
    """PRESERVE: _wrap_in_pandas_container should preserve existing behavior when dtypes is None, including current validation logic for callable columns"""
    pd_mod = pd
    X = np.array([[1, 2], [3, 4]])
    
    def good_columns():
        return ['a', 'b']
    
    def bad_columns():
        raise ValueError("bad")
    
    try:
        # Good callable
        result1 = _wrap_in_pandas_container(X, columns=good_columns)
        # Bad callable should fallback to None behavior
        result2 = _wrap_in_pandas_container(X, columns=bad_columns)
        
        return {
            'good_callable_works': list(result1.columns) == ['a', 'b'],
            'bad_callable_fallback': list(result2.columns) == [0, 1],
            'preserved_behavior': True
        }
    except Exception as e:
        return {'error': str(e)}


def probe_14_set_output_mixin_inheritance():
    """PRESERVE: _SetOutputMixin should preserve existing behavior with inheritance patterns"""
    class Base(_SetOutputMixin):
        def transform(self, X):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0'])
    
    class Child(Base):
        pass
    
    try:
        child = Child()
        child.set_output(transform='pandas')
        # Should work
        return {'inheritance_works': True}
    except Exception as e:
        return {'error': str(e)}


def probe_15_wrap_in_pandas_container_index_handling():
    """PRESERVE: _wrap_in_pandas_container should preserve existing behavior for index parameter"""
    pd_mod = pd
    X = np.array([[1, 2], [3, 4]])
    index = [10, 20]
    
    try:
        result = _wrap_in_pandas_container(X, columns=['a', 'b'], index=index)
        return {
            'index_set_correctly': list(result.index) == index,
            'columns_set_correctly': list(result.columns) == ['a', 'b'],
            'preserved_behavior': True
        }
    except Exception as e:
        return {'error': str(e)}


def probe_16_selectkbest_feature_names_out():
    """PRESERVE: get_feature_names_out should continue to work correctly with pandas output"""
    X, y = load_iris(return_X_y=True, as_frame=True)
    selector = SelectKBest(chi2, k=2)
    selector.set_output(transform="pandas")
    selector.fit(X, y)
    
    try:
        feature_names = selector.get_feature_names_out()
        return {
            'feature_names_type': type(feature_names).__name__,
            'feature_names_length': len(feature_names),
            'feature_names_values': list(feature_names)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_17_wrap_data_with_container_original_input_check():
    """O01: _wrap_data_with_container should preserve existing behavior when dtypes is not enabled, including current index and columns extraction logic"""
    # Test that original_input attributes are still accessed correctly
    class MockInput:
        def __init__(self, index_val, columns_val):
            self.index = index_val
            self.columns = columns_val
    
    mock_input = MockInput([0, 1], ['a', 'b'])
    
    try:
        # Check if the function accesses getattr(original_input, "index", None) etc.
        # We can't call it directly without proper setup, so check signature
        import inspect
        sig = inspect.signature(_wrap_data_with_container)
        params = list(sig.parameters.keys())
        return {'has_original_input_param': 'original_input' in params}
    except Exception as e:
        return {'error': str(e)}


def probe_18_set_output_config_storage():
    """O01: the set_output method should preserve the existing behavior when dtypes is not specified, including current configuration storage"""
    class TestEstimator(_SetOutputMixin):
        def transform(self, X, y=None):
            return X
        def get_feature_names_out(self, input_features=None):
            return np.array(['f0'])
    
    est = TestEstimator()
    
    try:
        # Set transform config
        est.set_output(transform='pandas')
        config = getattr(est, '_sklearn_output_config', {})
        
        # Check structure
        return {
            'config_exists': bool(config),
            'transform_in_config': 'transform' in config,
            'transform_value': config.get('transform'),
            'no_dtypes_in_config': 'dtypes' not in config
        }
    except Exception as e:
        return {'error': str(e)}


def probe_19_wrap_in_pandas_container_error_messages():
    """O01: _wrap_in_pandas_container should preserve existing error messages for invalid inputs"""
    try:
        # Call with invalid input to trigger error
        result = _wrap_in_pandas_container("invalid", columns=['a'])
        return {'unexpected_success': True, 'result': str(result)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message_contains_pandas': 'Pandas' in str(e) or 'pandas' in str(e).lower()}


def probe_20_selectkbest_empty_dataframe():
    """O01: Edge case - empty DataFrame input with dtype preservation"""
    pd_mod = pd
    X_empty = pd_mod.DataFrame({'a': pd_mod.Series(dtype='category'), 'b': pd_mod.Series(dtype='float16')})
    y_empty = np.array([])
    
    # Just check if we can create such a structure
    try:
        return {
            'empty_df_created': True,
            'a_dtype': str(X_empty['a'].dtype),
            'b_dtype': str(X_empty['b'].dtype),
            'shape': X_empty.shape
        }
    except Exception as e:
        return {'error': str(e)}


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
