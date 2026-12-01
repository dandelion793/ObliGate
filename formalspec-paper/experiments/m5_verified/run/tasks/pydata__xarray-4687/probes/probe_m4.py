import numpy as np
import xarray as xr


def probe_01_attrs_preserved_on_scalar():
    """PRESERVE: xr.where on scalar DataArray preserves attributes when condition is scalar"""
    da = xr.DataArray(1)
    da.attrs['foo'] = 'bar'
    result = xr.where(da == 0, -1, da)
    return {'attrs': dict(result.attrs), 'dtype': str(result.dtype)}


def probe_02_attrs_preserved_on_1d():
    """PRESERVE: xr.where on 1D DataArray preserves attributes"""
    da = xr.DataArray([1, 2, 3])
    da.attrs['test'] = 'value'
    result = xr.where(da > 1, 5, 0)
    return {'attrs': dict(result.attrs), 'shape': result.shape, 'dtype': str(result.dtype)}


def probe_03_attrs_dropped_by_default():
    """O03: xr.where drops attributes by default (current behavior)"""
    da = xr.DataArray(np.ones([2, 2], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    da.attrs["attr_2"] = "test2"
    result = xr.where(da == 1, 5, 0)
    return {'attrs_count': len(result.attrs), 'attrs_keys': list(result.attrs.keys())}


def probe_04_dtype_converted():
    """O03: xr.where converts dtype (int8 -> int64)"""
    da = xr.DataArray(np.ones([2, 2], dtype=np.int8))
    result = xr.where(da == 1, 5, 0)
    return {'input_dtype': str(da.dtype), 'output_dtype': str(result.dtype)}


def probe_05_attrs_preserved_with_keep_attrs_true():
    """O03: xr.where should preserve attrs when keep_attrs=True is supported"""
    # Try to call with keep_attrs if available, otherwise observe failure
    try:
        da = xr.DataArray([1, 2, 3])
        da.attrs['key'] = 'value'
        # Check if keep_attrs parameter exists in signature
        import inspect
        sig = inspect.signature(xr.where)
        if 'keep_attrs' in sig.parameters:
            result = xr.where(da == 1, 5, 0, keep_attrs=True)
            return {'has_keep_attrs': True, 'attrs_preserved': len(result.attrs) > 0}
        else:
            return {'has_keep_attrs': False}
    except TypeError as e:
        if 'keep_attrs' in str(e):
            return {'has_keep_attrs': False, 'error_contains_keep_attrs': True}
        else:
            raise
    except Exception:
        return {'has_keep_attrs': False, 'other_error': True}


def probe_06_where_with_dataarray_condition():
    """O03: xr.where with DataArray condition preserves attrs from data argument"""
    cond = xr.DataArray([True, False])
    da = xr.DataArray([10, 20])
    da.attrs['data_attr'] = 'present'
    result = xr.where(cond, da, 0)
    return {'result_attrs': dict(result.attrs), 'result_name': result.name}


def probe_07_where_with_mixed_types():
    """O03: xr.where with mixed input types (DataArray + scalar)"""
    da = xr.DataArray([1, 2, 3])
    da.attrs['mixed'] = 'test'
    result = xr.where([True, False, True], da, -999)
    return {'attrs_count': len(result.attrs), 'result_dtype': str(result.dtype)}


def probe_08_where_with_3d_array():
    """O03: xr.where on 3D DataArray with attributes"""
    da = xr.DataArray(np.ones((2, 3, 4), dtype=np.int16))
    da.attrs['dim3'] = 'test'
    result = xr.where(da > 0.5, 1, 0)
    return {
        'input_shape': da.shape,
        'output_shape': result.shape,
        'input_dtype': str(da.dtype),
        'output_dtype': str(result.dtype),
        'attrs_count': len(result.attrs)
    }


def probe_09_where_with_empty_array():
    """O03: xr.where on empty DataArray"""
    da = xr.DataArray(np.array([]), dims=['x'])
    da.attrs['empty'] = 'true'
    result = xr.where(da == 0, 1, 0)
    return {
        'input_size': da.size,
        'output_size': result.size,
        'attrs_count': len(result.attrs),
        'output_dtype': str(result.dtype)
    }


def probe_10_where_with_string_array():
    """O03: xr.where on string-typed DataArray"""
    da = xr.DataArray(['a', 'b', 'c'])
    da.attrs['string'] = 'test'
    # Use condition that works with strings
    result = xr.where(da != 'b', 'X', da)
    return {
        'input_dtype': str(da.dtype),
        'output_dtype': str(result.dtype),
        'attrs_count': len(result.attrs),
        'output_values': result.values.tolist()
    }


def probe_11_where_with_nan_condition():
    """O03: xr.where with NaN-containing condition"""
    da = xr.DataArray([1.0, 2.0, np.nan, 4.0])
    da.attrs['nan_test'] = 'true'
    result = xr.where(np.isnan(da), 999, da)
    return {
        'input_has_nan': np.any(np.isnan(da)),
        'output_has_nan': np.any(np.isnan(result)),
        'attrs_count': len(result.attrs)
    }


def probe_12_where_with_bool_array():
    """PRESERVE: xr.where with boolean array condition"""
    cond = xr.DataArray([True, False, True])
    cond.attrs['cond_attr'] = 'test'
    da = xr.DataArray([10, 20, 30])
    result = xr.where(cond, da, 0)
    return {
        'condition_attrs_count': len(cond.attrs),
        'result_attrs_count': len(result.attrs),
        'result_values': result.values.tolist()
    }


def probe_13_where_with_dataset_input():
    """O03: xr.where with Dataset input (should handle attrs appropriately)"""
    ds = xr.Dataset({'var': ('x', [1, 2, 3])})
    ds.var.attrs['ds_var_attr'] = 'test'
    ds.attrs['ds_attr'] = 'global'
    result = xr.where(ds.var > 1, 5, 0)
    # result should be DataArray, check its attrs
    return {
        'result_type': type(result).__name__,
        'result_attrs_count': len(result.attrs),
        'result_name': result.name
    }


def probe_14_where_with_coordinate_preservation():
    """PRESERVE: xr.where preserves coordinates (not just attrs)"""
    da = xr.DataArray([1, 2, 3], coords={'x': [10, 20, 30]})
    da.attrs['coord_test'] = 'true'
    result = xr.where(da > 1, 5, 0)
    return {
        'coords_preserved': list(result.coords.keys()),
        'x_coord_values': result.coords['x'].values.tolist() if 'x' in result.coords else None,
        'attrs_count': len(result.attrs)
    }


def probe_15_where_with_name_preservation():
    """PRESERVE: xr.where preserves DataArray name"""
    da = xr.DataArray([1, 2, 3], name='temperature')
    da.attrs['name_test'] = 'true'
    result = xr.where(da > 1, 5, 0)
    return {
        'input_name': da.name,
        'output_name': result.name,
        'attrs_count': len(result.attrs)
    }


def probe_16_where_with_complex_dtype():
    """O03: xr.where with complex dtype"""
    da = xr.DataArray([1+2j, 3+4j])
    da.attrs['complex'] = 'test'
    result = xr.where(da.real > 2, da, 0)
    return {
        'input_dtype': str(da.dtype),
        'output_dtype': str(result.dtype),
        'attrs_count': len(result.attrs),
        'output_values': [complex(v) for v in result.values]
    }


def probe_17_where_with_timedelta_dtype():
    """O03: xr.where with timedelta64 dtype"""
    da = xr.DataArray(np.array([1, 2, 3], dtype='timedelta64[D]'))
    da.attrs['timedelta'] = 'test'
    result = xr.where(da > np.timedelta64(1, 'D'), da, np.timedelta64(0, 'D'))
    return {
        'input_dtype': str(da.dtype),
        'output_dtype': str(result.dtype),
        'attrs_count': len(result.attrs)
    }


def probe_18_where_with_datetime_dtype():
    """O03: xr.where with datetime64 dtype"""
    da = xr.DataArray(np.array(['2020-01-01', '2020-01-02'], dtype='datetime64[D]'))
    da.attrs['datetime'] = 'test'
    result = xr.where(da > np.datetime64('2020-01-01'), da, np.datetime64('1970-01-01'))
    return {
        'input_dtype': str(da.dtype),
        'output_dtype': str(result.dtype),
        'attrs_count': len(result.attrs)
    }


def probe_19_where_with_scalar_condition_and_array_x_y():
    """O03: xr.where with scalar condition but array x and y arguments"""
    cond = True
    x = xr.DataArray([1, 2, 3])
    x.attrs['x_attr'] = 'test'
    y = xr.DataArray([10, 20, 30])
    result = xr.where(cond, x, y)
    return {
        'result_attrs_count': len(result.attrs),
        'result_values': result.values.tolist(),
        'result_dtype': str(result.dtype)
    }


def probe_20_where_with_all_false_condition():
    """O03: xr.where with condition that is all False"""
    da = xr.DataArray([1, 2, 3])
    da.attrs['all_false'] = 'test'
    result = xr.where([False, False, False], 999, da)
    return {
        'input_values': da.values.tolist(),
        'output_values': result.values.tolist(),
        'attrs_count': len(result.attrs),
        'output_dtype': str(result.dtype)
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
