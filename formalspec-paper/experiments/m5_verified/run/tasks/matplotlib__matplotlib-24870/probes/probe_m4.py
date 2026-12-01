import numpy as np
import matplotlib.pyplot as plt
from io import StringIO
import sys


def probe_01_bool_array_no_levels():
    """O03: Auto-detect bool arrays passed to contour() and default levels to [0.5]"""
    # Create a simple boolean array
    arr = np.array([[True, False], [False, True]])
    # Capture the contour set without specifying levels
    fig, ax = plt.subplots()
    cs = ax.contour(arr)
    # Return the levels used
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_02_bool_array_explicit_levels():
    """O03: Auto-detection should not interfere when levels are explicitly provided"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr, levels=[0.3, 0.7])
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_03_float_array_no_levels():
    """PRESERVE: Non-boolean arrays should retain original default behavior (8 levels)"""
    arr = np.array([[0.1, 0.9], [0.2, 0.8]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_04_int_array_no_levels():
    """PRESERVE: Integer arrays (non-boolean) should retain original default behavior"""
    arr = np.array([[0, 1], [1, 0]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_05_1d_bool_array():
    """O03: Edge case - 1D boolean array (should likely raise error, but observe behavior)"""
    arr = np.array([True, False, True])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_06_empty_bool_array():
    """O03: Edge case - empty boolean array"""
    arr = np.array([]).astype(bool)
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_07_bool_array_with_mask():
    """O03: Boolean array with masked values"""
    arr = np.ma.array([[True, False], [False, True]], mask=[[False, True], [False, False]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_08_mixed_dtype_bool_array():
    """O03: Array with boolean dtype but containing mixed values (True/False only)"""
    arr = np.array([[True, False], [False, True]], dtype=object)
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_09_large_bool_array():
    """O03: Larger boolean array to test performance and correctness"""
    # Create a checkerboard pattern
    ii, jj = np.ogrid[:20, :20]
    arr = (ii + jj) % 2 == 0
    fig, ax = plt.subplots()
    cs = ax.contour(arr)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_10_bool_array_with_other_kwargs():
    """O03: Boolean array with additional contour kwargs (colors, linewidths)"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr, colors='red', linewidths=2)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_11_subclass_bool_array():
    """O03: Boolean array subclass (e.g., np.matrix)"""
    arr = np.matrix([[True, False], [False, True]], dtype=bool)
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_12_bool_array_from_list():
    """O03: Boolean array constructed from Python list"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr.tolist())
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_13_pylab_contour_alias():
    """O03: Using pylab-style contour call (if available)"""
    # Import pylab-style functions
    try:
        from matplotlib.pylab import contour
        arr = np.array([[True, False], [False, True]])
        fig = plt.figure()
        cs = contour(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except ImportError:
        return "pylab_not_available"
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_14_bool_array_with_alpha():
    """O03: Boolean array with alpha parameter"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr, alpha=0.5)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_15_contourf_bool_array():
    """PRESERVE: contourf should not be affected by this change (separate function)"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contourf(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_16_bool_array_with_cmap():
    """O03: Boolean array with colormap specified"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr, cmap='viridis')
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_17_nested_bool_array():
    """O03: Deeply nested boolean structure (if supported)"""
    # Try with object array containing booleans
    arr = np.empty((2, 2), dtype=object)
    arr[0, 0] = True
    arr[0, 1] = False
    arr[1, 0] = False
    arr[1, 1] = True
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(arr)
        levels = list(cs.levels) if hasattr(cs, 'levels') else []
        plt.close(fig)
        return levels
    except Exception as e:
        plt.close(fig)
        return type(e).__name__


def probe_18_bool_array_with_extent():
    """O03: Boolean array with extent parameter"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr, extent=[0, 10, 0, 10])
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_19_bool_array_transposed():
    """O03: Transposed boolean array"""
    arr = np.array([[True, False], [False, True]]).T
    fig, ax = plt.subplots()
    cs = ax.contour(arr)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


def probe_20_bool_array_with_antialiased():
    """O03: Boolean array with antialiased parameter"""
    arr = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    cs = ax.contour(arr, antialiased=True)
    levels = list(cs.levels) if hasattr(cs, 'levels') else []
    plt.close(fig)
    return levels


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
