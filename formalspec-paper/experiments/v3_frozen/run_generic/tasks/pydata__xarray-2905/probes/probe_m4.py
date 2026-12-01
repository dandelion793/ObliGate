import numpy as np
import xarray as xr


def probe_01_hasvalues_object_assignment():
    """O04: Variable.__setitem__ should store objects with a values property as the object itself when assigning to object-dtype arrays"""
    # Create DataArray with object dtype containing None
    da = xr.DataArray([None], dtype=object)
    
    # Define class with values property
    class HasValues:
        values = 5
    
    # Assign instance to location
    da.loc[{'dim_0': 0}] = HasValues()
    
    # Observe what's stored in the values array
    return da.values.tolist()


def probe_02_set_assignment_preserves_set():
    """PRESERVE: The behavior for good_indexed.loc[{'dim_0': 0}] = set() should remain unchanged"""
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = set()
    return type(da.values[0]).__name__


def probe_03_pandas_series_values_extraction():
    """O03: as_compatible_data should continue to extract values from pandas objects"""
    import pandas as pd
    series = pd.Series([1, 2, 3])
    # as_compatible_data is called internally during assignment
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = series
    return type(da.values[0]).__name__


def probe_04_xarray_dataarray_values_extraction():
    """O03: as_compatible_data should continue to extract values from xarray objects"""
    da_inner = xr.DataArray([1, 2, 3])
    da_outer = xr.DataArray([None], dtype=object)
    da_outer.loc[{'dim_0': 0}] = da_inner
    return type(da_outer.values[0]).__name__


def probe_05_hasvalues_instance_identity():
    """O06: bad_indexed.loc[{'dim_0': 0}] = HasValues() should store the HasValues instance rather than its values attribute"""
    class HasValues:
        values = 5
    
    da = xr.DataArray([None], dtype=object)
    instance = HasValues()
    da.loc[{'dim_0': 0}] = instance
    
    # Check if the stored object is the same instance (not just equal)
    stored = da.values[0]
    return stored is instance


def probe_06_hasvalues_values_attribute_not_extracted():
    """O01: as_compatible_data should not extract the values attribute from objects when storing in object arrays"""
    class HasValues:
        values = 5
    
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = HasValues()
    
    # The stored value should have a 'values' attribute equal to 5
    stored = da.values[0]
    return getattr(stored, 'values', None)


def probe_07_numpy_array_assignment():
    """PRESERVE: Assignment of numpy arrays should work as before"""
    da = xr.DataArray([None], dtype=object)
    arr = np.array([1, 2, 3])
    da.loc[{'dim_0': 0}] = arr
    return type(da.values[0]).__name__


def probe_08_list_assignment():
    """PRESERVE: Assignment of lists should work as before"""
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = [1, 2, 3]
    return type(da.values[0]).__name__


def probe_09_dict_assignment():
    """PRESERVE: Assignment of dicts should work as before"""
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = {'a': 1}
    return type(da.values[0]).__name__


def probe_10_string_assignment():
    """PRESERVE: Assignment of strings should work as before"""
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = "hello"
    return da.values[0]


def probe_11_none_assignment():
    """PRESERVE: Assignment of None should work as before"""
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = None
    return da.values[0] is None


def probe_12_hasvalues_nested_in_list():
    """O02: as_compatible_data should preserve the original object when it has a values property in nested contexts"""
    class HasValues:
        values = 5
    
    da = xr.DataArray([[None]], dtype=object)
    da.loc[{'dim_0': 0, 'dim_1': 0}] = HasValues()
    return type(da.values[0][0]).__name__


def probe_13_hasvalues_multiple_assignments():
    """O04: Multiple assignments to different locations should all preserve HasValues instances"""
    class HasValues:
        values = 5
    
    da = xr.DataArray([None, None], dtype=object)
    da.loc[{'dim_0': 0}] = HasValues()
    da.loc[{'dim_0': 1}] = HasValues()
    
    # Check both positions
    return [type(da.values[0]).__name__, type(da.values[1]).__name__]


def probe_14_hasvalues_with_different_values_attr():
    """O01: Objects with different values attributes should all be preserved"""
    class HasValues1:
        values = "string"
    
    class HasValues2:
        values = [1, 2, 3]
    
    da = xr.DataArray([None, None], dtype=object)
    da.loc[{'dim_0': 0}] = HasValues1()
    da.loc[{'dim_0': 1}] = HasValues2()
    
    return [getattr(da.values[0], 'values', None), getattr(da.values[1], 'values', None)]


def probe_15_pandas_dataframe_values_extraction():
    """O03: as_compatible_data should extract values from pandas DataFrames"""
    import pandas as pd
    df = pd.DataFrame({'a': [1, 2]})
    da = xr.DataArray([None], dtype=object)
    da.loc[{'dim_0': 0}] = df
    return type(da.values[0]).__name__


def probe_16_hasvalues_in_2d_array():
    """O04: Assignment to 2D object array should preserve HasValues instances"""
    class HasValues:
        values = 5
    
    da = xr.DataArray([[None, None], [None, None]], dtype=object)
    da.loc[{'dim_0': 0, 'dim_1': 0}] = HasValues()
    da.loc[{'dim_0': 1, 'dim_1': 1}] = HasValues()
    
    return [type(da.values[0][0]).__name__, type(da.values[1][1]).__name__]


def probe_17_hasvalues_with_call_method():
    """O01: Objects with both values attr and __call__ method should preserve the object"""
    class HasValuesCallable:
        values = 5
        def __call__(self):
            return "called"
    
    da = xr.DataArray([None], dtype=object)
    instance = HasValuesCallable()
    da.loc[{'dim_0': 0}] = instance
    return hasattr(da.values[0], '__call__')


def probe_18_hasvalues_with_len_method():
    """O01: Objects with both values attr and __len__ method should preserve the object"""
    class HasValuesLen:
        values = 5
        def __len__(self):
            return 1
    
    da = xr.DataArray([None], dtype=object)
    instance = HasValuesLen()
    da.loc[{'dim_0': 0}] = instance
    return hasattr(da.values[0], '__len__')


def probe_19_hasvalues_with_iter_method():
    """O01: Objects with both values attr and __iter__ method should preserve the object"""
    class HasValuesIter:
        values = 5
        def __iter__(self):
            return iter([1, 2, 3])
    
    da = xr.DataArray([None], dtype=object)
    instance = HasValuesIter()
    da.loc[{'dim_0': 0}] = instance
    return hasattr(da.values[0], '__iter__')


def probe_20_hasvalues_dtype_object_vs_other():
    """O04: Behavior should differ between object dtype and other dtypes for HasValues assignment"""
    class HasValues:
        values = 5
    
    # Object dtype case
    da_obj = xr.DataArray([0], dtype=object)
    da_obj.loc[{'dim_0': 0}] = HasValues()
    
    # Integer dtype case - this should trigger coercion to values
    da_int = xr.DataArray([0], dtype=int)
    try:
        da_int.loc[{'dim_0': 0}] = HasValues()
        int_coerced = da_int.values[0]
    except Exception:
        int_coerced = "error"
    
    return {
        'object_dtype_stores_instance': type(da_obj.values[0]).__name__,
        'int_dtype_result': int_coerced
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
