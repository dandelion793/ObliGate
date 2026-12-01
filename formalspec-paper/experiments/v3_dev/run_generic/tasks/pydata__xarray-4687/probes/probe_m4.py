import numpy as np
import xarray as xr


def probe_01_dataarray_attrs_preserved():
    """O01: xr.where preserves attributes from DataArray input"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["test"] = "value"
    result = xr.where(da > 1, da, 0)
    return dict(result.attrs)


def probe_02_dataset_attrs_preserved():
    """O02: xr.where preserves attributes from Dataset input"""
    ds = xr.Dataset({"var": ("x", [1, 2, 3])})
    ds.attrs["test"] = "value"
    result = xr.where(ds.var > 1, ds.var, 0)
    # For Dataset case, we need to check the DataArray result's attrs
    # Since xr.where on Dataset args returns DataArray when mixed with scalars
    # Let's use pure Dataset where call
    ds2 = xr.Dataset({"a": ("x", [1, 2, 3]), "b": ("x", [4, 5, 6])})
    ds2.attrs["test"] = "value"
    cond = ds2.a > 1
    result_ds = xr.where(cond, ds2, 0)  # This returns Dataset
    return dict(result_ds.attrs)


def probe_03_variable_attrs_preserved():
    """O03: xr.where preserves attributes from Variable input"""
    var = xr.Variable("x", [1, 2, 3])
    var.attrs["test"] = "value"
    result = xr.where(var > 1, var, 0)
    return dict(result.attrs)


def probe_04_scalar_inputs_no_attrs():
    """O04: xr.where with scalar inputs (no attrs concept)"""
    # Scalars don't have attrs, so this should not fail and result should have no attrs
    result = xr.where(True, 1, 0)
    # Result is a numpy scalar or int - no attrs attribute
    try:
        return hasattr(result, "attrs")
    except:
        return False


def probe_05_numpy_array_inputs_no_attrs():
    """O04: xr.where with numpy array inputs (no attrs concept)"""
    arr = np.array([1, 2, 3])
    result = xr.where(arr > 1, arr, 0)
    # numpy arrays don't have attrs
    return hasattr(result, "attrs")


def probe_06_dataarray_name_preserved():
    """PRESERVE: xr.where preserves DataArray name"""
    da = xr.DataArray([1, 2, 3], name="my_var")
    result = xr.where(da > 1, da, 0)
    return result.name


def probe_07_dataarray_coords_preserved():
    """PRESERVE: xr.where preserves DataArray coordinates"""
    da = xr.DataArray([1, 2, 3], coords={"x": [10, 20, 30]}, dims="x")
    result = xr.where(da > 1, da, 0)
    return list(result.coords.keys())


def probe_08_dataarray_dims_preserved():
    """PRESERVE: xr.where preserves DataArray dimensions"""
    da = xr.DataArray([[1, 2], [3, 4]], dims=("x", "y"))
    result = xr.where(da > 1, da, 0)
    return list(result.dims)


def probe_09_dataarray_shape_preserved():
    """PRESERVE: xr.where preserves DataArray shape"""
    da = xr.DataArray([[1, 2], [3, 4]])
    result = xr.where(da > 1, da, 0)
    return result.shape


def probe_10_empty_dataarray_attrs():
    """O01: xr.where on empty DataArray with attrs"""
    da = xr.DataArray([], dtype=int)
    da.attrs["empty"] = "test"
    result = xr.where(da == 0, da, 0)
    return dict(result.attrs)


def probe_11_multidim_dataarray_attrs():
    """O01: xr.where on multidimensional DataArray with attrs"""
    da = xr.DataArray(np.ones((2, 3)), dims=("x", "y"))
    da.attrs["multi"] = "dim"
    result = xr.where(da == 1, da, 0)
    return dict(result.attrs)


def probe_12_dataset_with_vars_attrs():
    """O02: xr.where on Dataset with multiple variables and attrs"""
    ds = xr.Dataset({
        "a": ("x", [1, 2]),
        "b": ("x", [3, 4])
    })
    ds.attrs["dataset"] = "test"
    cond = ds.a > 1
    result = xr.where(cond, ds, 0)  # Returns Dataset
    return dict(result.attrs)


def probe_13_variable_with_coords_attrs():
    """O03: xr.where on Variable with coordinates and attrs"""
    var = xr.Variable("x", [1, 2, 3])
    var.attrs["var_attr"] = "test"
    result = xr.where(var > 1, var, 0)
    return dict(result.attrs)


def probe_14_mixed_inputs_dataarray_first():
    """O01: xr.where with DataArray first argument preserves its attrs"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["first"] = "da"
    result = xr.where(da > 1, 5, da)  # DataArray is third arg but still should preserve
    return dict(result.attrs)


def probe_15_mixed_inputs_dataset_first():
    """O02: xr.where with Dataset first argument preserves its attrs"""
    ds = xr.Dataset({"var": ("x", [1, 2, 3])})
    ds.attrs["first"] = "ds"
    cond = ds.var > 1
    result = xr.where(cond, ds, 0)  # Dataset is second arg in ternary, but condition is DataArray
    # Let's do direct Dataset where: xr.where(condition, dataset, fill)
    result2 = xr.where(cond, ds, 0)
    return dict(result2.attrs)


def probe_16_nested_where_calls():
    """O01/O02/O03: nested xr.where calls preserve attrs through multiple operations"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["nested"] = "test"
    inner = xr.where(da > 1, da, 0)
    outer = xr.where(inner > 1, inner, 0)
    return dict(outer.attrs)


def probe_17_bool_condition_dataarray():
    """O01: xr.where with boolean DataArray condition preserves attrs from data args"""
    cond = xr.DataArray([True, False, True])
    da = xr.DataArray([1, 2, 3])
    da.attrs["data"] = "test"
    result = xr.where(cond, da, 0)
    return dict(result.attrs)


def probe_18_string_attrs_preserved():
    """O01: xr.where preserves string attributes correctly"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["str_key"] = "string_value"
    da.attrs["int_key"] = 42
    result = xr.where(da > 1, da, 0)
    return dict(result.attrs)


def probe_19_none_attrs_handling():
    """O01: xr.where handles None values in attrs gracefully"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["none_key"] = None
    result = xr.where(da > 1, da, 0)
    return {"none_key": result.attrs.get("none_key")}


def probe_20_empty_attrs_dict():
    """O01: xr.where on DataArray with empty attrs dict"""
    da = xr.DataArray([1, 2, 3])
    da.attrs = {}
    result = xr.where(da > 1, da, 0)
    return dict(result.attrs)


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
