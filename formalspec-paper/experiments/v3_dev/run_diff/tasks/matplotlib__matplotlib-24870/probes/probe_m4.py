import numpy as np
import matplotlib.pyplot as plt
from matplotlib.contour import ContourSet
from matplotlib.axes._axes import Axes


def probe_01_bool_array_no_levels():
    """O01: contour with boolean array and no levels parameter should set levels to [0.5]"""
    # Create boolean array
    z = np.array([[True, False], [False, True]])
    # We need to trigger contour processing without actually plotting
    # Use minimal contour setup that exercises _process_contour_level_args logic
    # Since we can't call private methods directly, we create a minimal ContourSet
    # But ContourSet requires more setup - instead, we test through the public API
    # by creating a figure and axes and calling contour, then inspect the result
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        # Return the levels attribute of the contour set
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_02_float_array_no_levels():
    """O02: contour with float array and no levels parameter should use default levels calculation"""
    z = np.array([[1.0, 2.0], [3.0, 4.0]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_03_bool_array_with_explicit_levels():
    """O03: contour with boolean array and explicit levels parameter should preserve existing behavior"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, levels=[0.2, 0.8])
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_04_non_boolean_array_with_explicit_levels():
    """O03: contour with non-boolean array and explicit levels parameter should preserve existing behavior"""
    z = np.array([[1.0, 2.0], [3.0, 4.0]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, levels=[1.5, 2.5, 3.5])
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_05_bool_array_filled_contour():
    """O05: filled contour with boolean array should produce single contour line at 0.5 by default"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contourf(z)
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_06_bool_array_visual_equivalence():
    """O06: contour with boolean array should maintain same visual appearance as contour(boolean_array, levels=[0.5])"""
    z = np.array([[True, False], [False, True]])
    fig, (ax1, ax2) = plt.subplots(1, 2)
    try:
        # First contour without explicit levels
        cs1 = ax1.contour(z)
        # Second contour with explicit levels=[0.5]
        cs2 = ax2.contour(z, levels=[0.5])
        # Return number of contour lines in each case
        n1 = len(getattr(cs1, 'collections', []))
        n2 = len(getattr(cs2, 'collections', []))
        return (n1, n2)
    finally:
        plt.close(fig)


def probe_07_empty_bool_array():
    """O01: contour with empty boolean array should handle gracefully"""
    z = np.array([]).reshape(0, 0).astype(bool)
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return getattr(cs, 'levels', None)
    except Exception as e:
        return type(e).__name__
    finally:
        plt.close(fig)


def probe_08_1d_bool_array():
    """O01: contour with 1D boolean array should be handled (should fail or convert appropriately)"""
    z = np.array([True, False, True]).astype(bool)
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return getattr(cs, 'levels', None)
    except Exception as e:
        return type(e).__name__
    finally:
        plt.close(fig)


def probe_09_mixed_dtype_array():
    """O01: contour with array containing both bool and int should not trigger auto-detection"""
    # Create array that's not purely boolean
    z = np.array([[1, 0], [0, 1]])  # integers, not booleans
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_10_masked_bool_array():
    """O01: contour with masked boolean array should still detect boolean dtype"""
    z = np.ma.array([[True, False], [False, True]], mask=[[False, True], [False, False]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return getattr(cs, 'levels', None)
    except Exception as e:
        return type(e).__name__
    finally:
        plt.close(fig)


def probe_11_bool_array_with_origin():
    """O04: contour with boolean array and origin parameter should work with same signature"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, origin='lower')
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_12_bool_array_with_extent():
    """O04: contour with boolean array and extent parameter should work with same signature"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, extent=[0, 1, 0, 1])
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_13_pure_bool_vs_int_bool():
    """O01 [A vs B vs C vs D]: Different patches may treat np.array([1,0], dtype=bool) vs np.array([1,0]) differently"""
    # Pure boolean array
    z_bool = np.array([[True, False], [False, True]])
    # Integer array that looks boolean but isn't
    z_int = np.array([[1, 0], [0, 1]])
    fig, (ax1, ax2) = plt.subplots(1, 2)
    try:
        cs1 = ax1.contour(z_bool)
        cs2 = ax2.contour(z_int)
        return (getattr(cs1, 'levels', None), getattr(cs2, 'levels', None))
    finally:
        plt.close(fig)


def probe_14_filled_contour_bool_levels():
    """O05 [A vs B vs C vs D]: Different patches may set different default levels for filled contours"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contourf(z)
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_15_bool_array_with_cmap():
    """PRESERVE: contour with boolean array and cmap should work with same signature"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, cmap='viridis')
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_16_bool_array_with_linewidth():
    """PRESERVE: contour with boolean array and linewidth should work with same signature"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, linewidths=2.0)
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_17_bool_array_with_alpha():
    """PRESERVE: contour with boolean array and alpha should work with same signature"""
    z = np.array([[True, False], [False, True]])
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z, alpha=0.5)
        return getattr(cs, 'levels', None)
    finally:
        plt.close(fig)


def probe_18_tricontour_bool_array():
    """O01: tricontour with boolean array should also auto-detect (if implemented)"""
    # Test if tri-contour functionality exists and handles boolean arrays
    try:
        from matplotlib.tri import Triangulation
        z = np.array([True, False, True, False])
        x = np.array([0, 1, 0, 1])
        y = np.array([0, 0, 1, 1])
        tri = Triangulation(x, y)
        fig, ax = plt.subplots()
        try:
            cs = ax.tricontour(tri, z)
            return getattr(cs, 'levels', None)
        finally:
            plt.close(fig)
    except ImportError:
        return "no_tricontour"
    except Exception as e:
        return type(e).__name__


def probe_19_bool_array_with_negative_values():
    """O01: contour with boolean array containing negative values (shouldn't happen but test robustness)"""
    # Boolean arrays can't have negative values, but test edge case
    z = np.array([[True, False], [False, True]]).astype(int) * -1
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return getattr(cs, 'levels', None)
    except Exception as e:
        return type(e).__name__
    finally:
        plt.close(fig)


def probe_20_bool_array_large():
    """O01: contour with large boolean array should handle efficiently"""
    z = np.random.choice([True, False], size=(100, 100))
    fig, ax = plt.subplots()
    try:
        cs = ax.contour(z)
        return len(getattr(cs, 'levels', []))
    except Exception as e:
        return type(e).__name__
    finally:
        plt.close(fig)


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
