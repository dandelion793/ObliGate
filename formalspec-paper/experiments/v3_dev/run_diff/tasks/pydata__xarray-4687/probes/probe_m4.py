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
    ds = xr.Dataset({"a": ("x", [1, 2, 3])})
    ds.attrs["test"] = "value"
    result = xr.where(ds.a > 1, ds, 0)
    return dict(result.attrs)


def probe_03_variable_attrs_preserved():
    """O03: xr.where preserves attributes from Variable input"""
    var = xr.Variable("x", [1, 2, 3])
    var.attrs["test"] = "value"
    result = xr.where(var > 1, var, 0)
    return dict(result.attrs)


def probe_04_scalar_inputs_no_attrs():
    """O04: xr.where with scalar inputs has empty attrs (backward compatibility)"""
    result = xr.where(True, 1, 2)
    return dict(result.attrs)


def probe_05_numpy_array_inputs_no_attrs():
    """O04: xr.where with numpy array inputs has empty attrs (backward compatibility)"""
    result = xr.where(np.array([True, False]), np.array([1, 2]), np.array([3, 4]))
    return dict(result.attrs)


def probe_06_mixed_inputs_attrs_from_x():
    """O01/O02/O03: xr.where with mixed inputs preserves attrs from x argument"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["from_x"] = "value"
    result = xr.where(da > 1, da, np.array([0, 0, 0]))
    return dict(result.attrs)


def probe_07_mixed_inputs_attrs_from_y():
    """O01/O02/O03: xr.where with mixed inputs preserves attrs from y when x has no attrs"""
    da = xr.DataArray([1, 2, 3])
    y_da = xr.DataArray([10, 20, 30])
    y_da.attrs["from_y"] = "value"
    result = xr.where(da > 1, da, y_da)
    return dict(result.attrs)


def probe_08_cond_has_attrs_but_not_used():
    """PRESERVE: xr.where does not use attrs from cond argument when x/y have attrs"""
    cond = xr.DataArray([True, False])
    cond.attrs["cond_attr"] = "should_not_appear"
    x = xr.DataArray([1, 2])
    x.attrs["x_attr"] = "should_appear"
    result = xr.where(cond, x, 0)
    return dict(result.attrs)


def probe_09_keep_attrs_none_default():
    """O01/O02/O03 [A vs B vs C vs D]: xr.where with keep_attrs=None uses default behavior"""
    # This tests the default behavior when keep_attrs is not specified
    da = xr.DataArray([1, 2, 3])
    da.attrs["test"] = "value"
    result = xr.where(da > 1, da, 0)
    return dict(result.attrs)


def probe_10_keep_attrs_true_explicit():
    """O01/O02/O03 [A vs B vs C vs D]: xr.where with keep_attrs=True explicitly"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["test"] = "value"
    try:
        result = xr.where(da > 1, da, 0, keep_attrs=True)
        return dict(result.attrs)
    except TypeError:
        return "TypeError"


def probe_11_keep_attrs_false_explicit():
    """O01/O02/O03 [A vs B vs C vs D]: xr.where with keep_attrs=False explicitly"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["test"] = "value"
    try:
        result = xr.where(da > 1, da, 0, keep_attrs=False)
        return dict(result.attrs)
    except TypeError:
        return "TypeError"


def probe_12_keep_attrs_override_explicit():
    """O01/O02/O03 [A vs B vs C vs D]: xr.where with keep_attrs='override' explicitly"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["test"] = "value"
    try:
        result = xr.where(da > 1, da, 0, keep_attrs="override")
        return dict(result.attrs)
    except TypeError:
        return "TypeError"


def probe_13_dataset_with_vars_and_attrs():
    """O02: xr.where on Dataset preserves both dataset attrs and variable attrs"""
    ds = xr.Dataset({"a": ("x", [1, 2, 3])})
    ds.attrs["ds_attr"] = "ds_value"
    ds["a"].attrs["var_attr"] = "var_value"
    result = xr.where(ds.a > 1, ds, 0)
    return {"ds_attrs": dict(result.attrs), "var_attrs": dict(result["a"].attrs)}


def probe_14_dataarray_name_preserved():
    """PRESERVE: xr.where preserves DataArray name"""
    da = xr.DataArray([1, 2, 3], name="test_array")
    result = xr.where(da > 1, da, 0)
    return result.name


def probe_15_dataarray_coords_preserved():
    """PRESERVE: xr.where preserves DataArray coordinates"""
    da = xr.DataArray([1, 2, 3], coords={"x": [10, 20, 30]})
    result = xr.where(da > 1, da, 0)
    return list(result.coords.keys())


def probe_16_dtype_preservation():
    """PRESERVE: xr.where preserves dtype when possible (not part of requirements but observed behavior)"""
    da = xr.DataArray([1, 2, 3], dtype=np.int8)
    result = xr.where(da > 1, da, 0)
    return str(result.dtype)


def probe_17_empty_dataarray():
    """O01: xr.where on empty DataArray with attrs"""
    da = xr.DataArray([], dtype=np.int64)
    da.attrs["empty"] = "test"
    result = xr.where(da > 0, da, 0)
    return dict(result.attrs)


def probe_18_nested_structure_dataset():
    """O02: xr.where on Dataset with multiple variables and attrs"""
    ds = xr.Dataset({
        "a": ("x", [1, 2]),
        "b": ("x", [3, 4])
    })
    ds.attrs["dataset"] = "test"
    ds["a"].attrs["a_var"] = "a_value"
    ds["b"].attrs["b_var"] = "b_value"
    result = xr.where(ds.a > 1, ds, 0)
    return {
        "dataset_attrs": dict(result.attrs),
        "a_attrs": dict(result["a"].attrs),
        "b_attrs": dict(result["b"].attrs)
    }


def probe_19_cond_only_has_attrs():
    """O01/O02/O03 [A vs C]: xr.where when only cond has attrs and x/y are scalars"""
    cond = xr.DataArray([True, False])
    cond.attrs["cond_only"] = "value"
    result = xr.where(cond, 1, 0)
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
