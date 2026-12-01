import numpy as np
import matplotlib.pyplot as plt
from matplotlib import contour as mcontour
from matplotlib.axes._axes import Axes


def probe_01_bool_array_no_levels():
    """O01: _process_contour_level_args should set self.levels to [0.5] when z is boolean and no levels provided"""
    # Create boolean array
    z = np.array([[True, False], [False, True]])
    # We need to simulate calling _process_contour_level_args
    # Since it's private, we'll use the contour function path and inspect result
    # But for probe, we need to observe the level processing behavior
    # We'll create a minimal contour set and check levels attribute
    try:
        # This will trigger the level processing in contour
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_02_float_array_no_levels():
    """O02: _process_contour_level_args should preserve existing behavior for non-boolean arrays"""
    # Create float array
    z = np.array([[0.0, 1.0], [1.0, 0.0]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_03_bool_array_with_explicit_levels():
    """O03: _process_contour_level_args should preserve existing behavior when levels parameter is explicitly provided"""
    # Create boolean array with explicit levels
    z = np.array([[True, False], [False, True]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z, levels=[0.25, 0.75])
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_04_int_array_no_levels():
    """O02: Preserve behavior for integer arrays (non-boolean)"""
    z = np.array([[0, 1], [1, 0]], dtype=int)
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_05_empty_bool_array():
    """O01: Handle empty boolean array"""
    z = np.array([], dtype=bool).reshape(0, 0)
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_06_1d_bool_array():
    """O01: Handle 1D boolean array (should likely raise error, but observe behavior)"""
    z = np.array([True, False, True], dtype=bool)
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_07_mixed_dtype_array():
    """O01: Handle array that is not purely boolean (should not trigger auto-detection)"""
    # Create array with mixed types - should be converted to object or raise
    z = np.array([[True, 1], [0, False]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_08_bool_array_with_levels_none():
    """O03: Handle levels=None explicitly"""
    z = np.array([[True, False], [False, True]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z, levels=None)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_09_contour_function_signature():
    """O04: contour function should continue to work with same signature"""
    # Test basic contour call with various argument patterns
    z = np.array([[0, 1], [1, 0]])
    try:
        fig, ax = plt.subplots()
        # Test standard call
        cs1 = ax.contour(z)
        # Test with x, y coordinates
        x = np.array([0, 1])
        y = np.array([0, 1])
        cs2 = ax.contour(x, y, z)
        # Test with keyword args
        cs3 = ax.contour(z, linewidths=1.0)
        plt.close(fig)
        return {"cs1_levels": getattr(cs1, 'levels', None),
                "cs2_levels": getattr(cs2, 'levels', None),
                "cs3_levels": getattr(cs3, 'levels', None)}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_10_bool_array_visual_equivalence():
    """O05: Contour plots with boolean arrays should produce single contour line at level 0.5 by default"""
    # Compare default vs explicit [0.5] for boolean array
    z = np.array([[True, False], [False, True]])
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2)
        cs1 = ax1.contour(z)
        cs2 = ax2.contour(z, levels=[0.5])
        # Check if both have same number of levels
        n1 = len(cs1.levels) if hasattr(cs1, 'levels') else 0
        n2 = len(cs2.levels) if hasattr(cs2, 'levels') else 0
        plt.close(fig)
        return {"default_levels_count": n1, "explicit_levels_count": n2}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_11_bool_array_styling_preservation():
    """O06: Contour plots with boolean arrays should maintain same visual appearance"""
    z = np.array([[True, False], [False, True]])
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2)
        # Default boolean contour
        cs1 = ax1.contour(z, colors='red', linestyles='dashed')
        # Explicit [0.5] contour
        cs2 = ax2.contour(z, levels=[0.5], colors='red', linestyles='dashed')
        # Check if both have same properties
        props1 = {
            "colors": getattr(cs1, 'cmap', None),
            "linestyles": getattr(cs1, 'linestyles', None),
            "linewidths": getattr(cs1, 'linewidths', None)
        }
        props2 = {
            "colors": getattr(cs2, 'cmap', None),
            "linestyles": getattr(cs2, 'linestyles', None),
            "linewidths": getattr(cs2, 'linewidths', None)
        }
        plt.close(fig)
        return {"default_props": props1, "explicit_props": props2}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_12_string_levels_parameter():
    """O03: Preserve behavior when levels is string (should raise error, but observe)"""
    z = np.array([[True, False], [False, True]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z, levels="invalid")
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_13_large_bool_array():
    """O01: Handle larger boolean array to test performance and correctness"""
    # Create 10x10 boolean array
    z = np.zeros((10, 10), dtype=bool)
    z[2:5, 2:5] = True
    z[7:, 7:] = True
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z)
        levels = getattr(cs, 'levels', None)
        n_levels = len(levels) if levels is not None else 0
        plt.close(fig)
        return n_levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_14_masked_bool_array():
    """O01: Handle masked boolean array"""
    z = np.array([[True, False], [False, True]])
    masked_z = np.ma.masked_array(z, mask=[[False, True], [False, False]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(masked_z)
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_preserve_contour_with_float_levels():
    """PRESERVE: contour with float levels should work unchanged"""
    z = np.array([[0.1, 0.9], [0.2, 0.8]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z, levels=[0.3, 0.6, 0.9])
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_16_preserve_contour_with_integer_levels():
    """PRESERVE: contour with integer levels should work unchanged"""
    z = np.array([[1, 2], [3, 4]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z, levels=[2, 3])
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_17_preserve_contour_with_callable_locator():
    """PRESERVE: contour with locator should work unchanged"""
    z = np.array([[0, 1], [1, 0]])
    try:
        from matplotlib.ticker import MaxNLocator
        fig, ax = plt.subplots()
        cs = ax.contour(z, locator=MaxNLocator(nbins=3))
        levels = getattr(cs, 'levels', None)
        plt.close(fig)
        return levels
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_18_preserve_contour_with_cmap():
    """PRESERVE: contour with colormap should work unchanged"""
    z = np.array([[0, 1], [1, 0]])
    try:
        fig, ax = plt.subplots()
        cs = ax.contour(z, cmap='viridis')
        cmap_name = getattr(cs, 'cmap', None)
        plt.close(fig)
        return cmap_name.name if hasattr(cmap_name, 'name') else str(cmap_name)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_19_bool_array_with_alpha():
    """O06: Boolean array contour should preserve alpha parameter"""
    z = np.array([[True, False], [False, True]])
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2)
        cs1 = ax1.contour(z, alpha=0.5)
        cs2 = ax2.contour(z, levels=[0.5], alpha=0.5)
        alpha1 = getattr(cs1, 'alpha', None)
        alpha2 = getattr(cs2, 'alpha', None)
        plt.close(fig)
        return {"default_alpha": alpha1, "explicit_alpha": alpha2}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_20_bool_array_with_antialiased():
    """O06: Boolean array contour should preserve antialiased parameter"""
    z = np.array([[True, False], [False, True]])
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2)
        cs1 = ax1.contour(z, antialiased=True)
        cs2 = ax2.contour(z, levels=[0.5], antialiased=True)
        aa1 = getattr(cs1, 'antialiased', None)
        aa2 = getattr(cs2, 'antialiased', None)
        plt.close(fig)
        return {"default_antialiased": aa1, "explicit_antialiased": aa2}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
