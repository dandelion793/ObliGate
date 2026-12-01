import numpy as np
import xarray as xr

def probe_01_hasvalues_object_assignment():
    """O06: bad_indexed.loc[{'dim_0': 0}] = HasValues() should store the HasValues instance rather than its values attribute (5)"""
    class HasValues(object):
        values = 5
    
    bad_indexed = xr.DataArray([None])
    bad_indexed.loc[{'dim_0': 0}] = HasValues()
    return bad_indexed.values.tolist()

def probe_02_set_assignment():
    """O05: good_indexed.loc[{'dim_0': 0}] = set() should remain unchanged (storing the set object)"""
    good_indexed = xr.DataArray([None])
    good_indexed.loc[{'dim_0': 0}] = set()
    return type(good_indexed.values[0]).__name__

def probe_03_pandas_series_values_extraction():
    """O03: as_compatible_data should continue to extract values from pandas Series for compatibility"""
    import pandas as pd
    series = pd.Series([1, 2, 3])
    # Use as_compatible_data through the public Variable constructor path
    var = xr.Variable(['x'], series)
    return var.values.tolist()

def probe_04_pandas_dataframe_values_extraction():
    """O03 [A vs B vs C vs D]: as_compatible_data should continue to extract values from pandas DataFrame"""
    import pandas as pd
    df = pd.DataFrame([[1, 2], [3, 4]])
    var = xr.Variable(['x', 'y'], df)
    return var.values.tolist()

def probe_05_xarray_dataarray_values_extraction():
    """O03 [A vs B vs C vs D]: as_compatible_data should continue to extract values from xarray DataArray"""
    da = xr.DataArray([[1, 2], [3, 4]])
    var = xr.Variable(['x', 'y'], da)
    return var.values.tolist()

def probe_06_custom_object_with_values_no_ndim():
    """O01 [A vs B vs C vs D]: as_compatible_data should not extract values from objects without ndim when storing in object arrays"""
    class CustomNoNdim(object):
        values = "should_not_be_extracted"
    
    # Create object array context
    arr = xr.DataArray([None], dtype=object)
    arr.loc[0] = CustomNoNdim()
    return type(arr.values[0]).__name__

def probe_07_custom_object_with_values_and_ndim():
    """O02 [A vs B vs C vs D]: as_compatible_data should preserve original object when it has values property but context requires storing object itself"""
    class CustomWithNdim(object):
        values = "should_not_be_extracted"
        ndim = 0
    
    arr = xr.DataArray([None], dtype=object)
    arr.loc[0] = CustomWithNdim()
    return type(arr.values[0]).__name__

def probe_08_pandas_index_values_preservation():
    """O07 [A vs B vs C vs D]: Existing cases where values extraction is appropriate must continue to work"""
    import pandas as pd
    idx = pd.Index([1, 2, 3])
    var = xr.Variable(['x'], idx)
    return var.values.tolist()

def probe_09_numpy_array_no_values_extraction():
    """PRESERVE: numpy arrays should not be affected by values extraction logic"""
    arr = np.array([1, 2, 3])
    var = xr.Variable(['x'], arr)
    return var.values.tolist()

def probe_10_scalar_assignment():
    """PRESERVE: scalar assignments should work as before"""
    da = xr.DataArray([None])
    da.loc[0] = 42
    return da.values.tolist()

def probe_11_list_assignment():
    """PRESERVE: list assignments should work as before"""
    da = xr.DataArray([None])
    da.loc[0] = [1, 2, 3]
    return type(da.values[0]).__name__

def probe_12_dict_assignment():
    """PRESERVE: dict assignments should work as before (though may raise error in some versions)"""
    try:
        da = xr.DataArray([None])
        da.loc[0] = {'a': 1}
        return type(da.values[0]).__name__
    except Exception as e:
        return type(e).__name__

def probe_13_custom_object_with_values_and_ndim_nonzero():
    """O04 [A vs B vs C vs D]: Variable.__setitem__ should store objects with values property as object itself when assigning to object-dtype arrays"""
    class CustomNonzeroNdim(object):
        values = 99
        ndim = 1
    
    arr = xr.DataArray([None], dtype=object)
    arr.loc[0] = CustomNonzeroNdim()
    return type(arr.values[0]).__name__

def probe_14_pandas_series_with_values_attr():
    """O03 [A vs B vs C vs D]: pandas Series has values attr but should still extract values"""
    import pandas as pd
    series = pd.Series([10, 20])
    # Check that series.values exists and is ndarray
    var = xr.Variable(['x'], series)
    return isinstance(var.values, np.ndarray)

def probe_15_custom_object_with_values_but_not_pandas():
    """O01 [A vs B vs C vs D]: custom object with values attr but not pandas/xarray should not have values extracted"""
    class NonPandasObject(object):
        values = "custom_value"
    
    arr = xr.DataArray([None], dtype=object)
    arr.loc[0] = NonPandasObject()
    return arr.values[0].values

def probe_16_empty_list_assignment():
    """PRESERVE: empty list assignment should work"""
    da = xr.DataArray([None])
    da.loc[0] = []
    return type(da.values[0]).__name__

def probe_17_none_assignment():
    """PRESERVE: None assignment should work"""
    da = xr.DataArray([None])
    da.loc[0] = None
    return da.values[0] is None

def probe_18_tuple_assignment():
    """PRESERVE: tuple assignment should work"""
    da = xr.DataArray([None])
    da.loc[0] = (1, 2)
    return type(da.values[0]).__name__

def probe_19_custom_object_with_values_and_ndim_zero():
    """O02 [A vs B vs C vs D]: custom object with values and ndim=0 should be preserved"""
    class ZeroDimObject(object):
        values = "zero_dim_value"
        ndim = 0
    
    arr = xr.DataArray([None], dtype=object)
    arr.loc[0] = ZeroDimObject()
    return type(arr.values[0]).__name__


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
