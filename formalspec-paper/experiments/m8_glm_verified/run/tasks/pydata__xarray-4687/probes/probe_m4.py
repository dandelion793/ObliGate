"""
Behaviour probes for the xr.where keep_attrs change request.
Each probe observes; it never asserts.
"""


def probe_01_default_attrs_dropped():
    """O07: Existing behavior when keep_attrs is not explicitly provided must remain unchanged (attributes are dropped by default)."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([3, 3], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    da.attrs["attr_2"] = "test2"
    result = xr.where(da == 1, 5, 0)
    return dict(attrs=dict(result.attrs))


def probe_02_keep_attrs_true_preserves():
    """O02: When keep_attrs=True, resulting DataArray should carry attributes from the first xarray input argument (x)."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([3, 3], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    da.attrs["attr_2"] = "test2"
    result = xr.where(da == 1, 5, 0, keep_attrs=True)
    return dict(attrs=dict(result.attrs))


def probe_03_keep_attrs_false_drops():
    """O03: When keep_attrs=False, resulting DataArray should have no attributes."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([3, 3], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    result = xr.where(da == 1, 5, 0, keep_attrs=False)
    return dict(attrs=dict(result.attrs))


def probe_04_keep_attrs_none_global_true():
    """O04: When keep_attrs=None and global option is True, attributes should be preserved."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([3, 3], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    with xr.set_options(keep_attrs=True):
        result = xr.where(da == 1, 5, 0, keep_attrs=None)
    return dict(attrs=dict(result.attrs))


def probe_05_keep_attrs_none_global_false():
    """O04: When keep_attrs=None and global option is False, attributes should be dropped."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([3, 3], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    with xr.set_options(keep_attrs=False):
        result = xr.where(da == 1, 5, 0, keep_attrs=None)
    return dict(attrs=dict(result.attrs))


def probe_06_keep_attrs_none_global_default():
    """O04: When keep_attrs=None and global option is 'default', attributes should be dropped (backward compat)."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([3, 3], dtype=np.int8))
    da.attrs["attr_1"] = "test1"
    with xr.set_options(keep_attrs="default"):
        result = xr.where(da == 1, 5, 0, keep_attrs=None)
    return dict(attrs=dict(result.attrs))


def probe_07_docstring_documents_keep_attrs():
    """O06: The docstring of where should document the keep_attrs parameter."""
    import xarray as xr
    doc = xr.where.__doc__
    if doc is None:
        return False
    return "keep_attrs" in doc


def probe_08_basic_where_values():
    """O08: xr.where should continue to accept cond, x, y with same types and semantics as before."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.array([1, 2, 3, 4, 5]))
    result = xr.where(da > 3, 10, 0)
    return dict(values=result.values.tolist())


def probe_09_both_x_y_have_attrs():
    """O02: When both x and y have attrs and keep_attrs=True, attrs from x (first xarray input) should be used."""
    import xarray as xr
    import numpy as np
    x = xr.DataArray(np.array([1, 2, 3]))
    x.attrs["source"] = "x_data"
    y = xr.DataArray(np.array([4, 5, 6]))
    y.attrs["source"] = "y_data"
    cond = x > 1
    result = xr.where(cond, x, y, keep_attrs=True)
    return dict(attrs=dict(result.attrs))


def probe_10_x_no_attrs_y_has_attrs():
    """O02 edge: When x has no attrs but y does, keep_attrs=True should use attrs from x (which are empty)."""
    import xarray as xr
    import numpy as np
    x = xr.DataArray(np.array([1, 2, 3]))
    y = xr.DataArray(np.array([4, 5, 6]))
    y.attrs["source"] = "y_data"
    cond = x > 1
    result = xr.where(cond, x, y, keep_attrs=True)
    return dict(attrs=dict(result.attrs))


def probe_11_keep_attrs_true_scalar():
    """O02: keep_attrs=True with scalar DataArray preserves attrs (from the MCVE in the issue)."""
    import xarray as xr
    da = xr.DataArray(1)
    da.attrs["foo"] = "bar"
    result = xr.where(da == 0, -1, da, keep_attrs=True)
    return dict(attrs=dict(result.attrs))


def probe_12_signature_accepts_keep_attrs():
    """O01: where should accept a keep_attrs parameter."""
    import xarray as xr
    import inspect
    sig = inspect.signature(xr.where)
    return "keep_attrs" in sig.parameters


def probe_13_keep_attrs_default_is_none():
    """O01: keep_attrs parameter default should be None."""
    import xarray as xr
    import inspect
    sig = inspect.signature(xr.where)
    param = sig.parameters.get("keep_attrs")
    if param is None:
        return "parameter_not_found"
    return param.default


def probe_14_keep_attrs_true_values_correct():
    """O02/O05: When keep_attrs=True, values should still be correct and attrs preserved."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.array([1, 2, 3, 4, 5]))
    da.attrs["units"] = "meters"
    result = xr.where(da > 3, 1, 0, keep_attrs=True)
    return dict(values=result.values.tolist(), attrs=dict(result.attrs))


def probe_15_preserve_where_values():
    """PRESERVE: xr.where should produce correct values (basic functionality unchanged)."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.array([1, 2, 3, 4, 5]))
    result = xr.where(da > 3, 1, 0)
    return dict(values=result.values.tolist())


def probe_16_preserve_where_dims_shape():
    """PRESERVE: xr.where should preserve dimensions and shape."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.ones([4, 5], dtype=np.float64), dims=["x", "y"])
    result = xr.where(da == 1, 5.0, 0.0)
    return dict(dims=list(result.dims), shape=list(result.shape))


def probe_17_preserve_where_with_numpy_cond():
    """PRESERVE: xr.where should work with numpy array condition."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(np.array([1.0, 2.0, 3.0]))
    cond = np.array([True, False, True])
    result = xr.where(cond, da, 0.0)
    return dict(values=result.values.tolist())


def probe_18_preserve_where_coords():
    """PRESERVE: xr.where should preserve coordinates."""
    import xarray as xr
    import numpy as np
    da = xr.DataArray(
        np.array([1.0, 2.0, 3.0]), coords={"t": [10, 20, 30]}, dims=["t"]
    )
    result = xr.where(da > 1.5, da, 0.0)
    return dict(
        coords=list(result.coords.keys()),
        coord_t_values=result.coords["t"].values.tolist(),
    )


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
