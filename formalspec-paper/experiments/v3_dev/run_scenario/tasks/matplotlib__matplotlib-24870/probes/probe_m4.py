import numpy as np
import matplotlib.pyplot as plt
from matplotlib import _api


def probe_01_bool_array_no_levels():
    """O01: _process_contour_level_args should set self.levels to [0.5] when z is boolean and no levels provided.
    
    Replicates the user's scenario: plt.contour(boolean_2d_array, ...) without levels parameter.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    # Create figure and axes to capture contour behavior
    fig, ax = plt.subplots()
    cs = ax.contour(im)
    # Return number of contour levels produced
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_02_bool_array_with_levels():
    """O03: _process_contour_level_args should preserve existing behavior when levels parameter is explicitly provided.
    
    Replicates the user's explicit case: contour(boolean_array, levels=[.5])
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, levels=[0.5])
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_03_float_array_no_levels():
    """O02: _process_contour_level_args should preserve existing behavior for non-boolean arrays.
    
    Uses a float array instead of boolean to verify default levels calculation remains unchanged.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 / 20.0  # float array in [0, 1]
    fig, ax = plt.subplots()
    cs = ax.contour(im)
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_04_int_array_no_levels():
    """O02: _process_contour_level_args should preserve existing behavior for non-boolean arrays.
    
    Uses an int array to verify default levels calculation remains unchanged.
    """
    ii, jj = np.ogrid[:100, :100]
    im = ((ii + jj) % 20).astype(int)  # int array
    fig, ax = plt.subplots()
    cs = ax.contour(im)
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_05_bool_array_with_custom_levels():
    """O03: _process_contour_level_args should preserve existing behavior when levels parameter is explicitly provided.
    
    Uses boolean array with custom levels different from [0.5] to verify override works.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, levels=[0.2, 0.8])
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_06_bool_array_with_single_custom_level():
    """O03: _process_contour_level_args should preserve existing behavior when levels parameter is explicitly provided.
    
    Uses boolean array with single custom level different from 0.5 to verify override works.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, levels=[0.3])
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_07_mixed_dtype_array_no_levels():
    """O02: _process_contour_level_args should preserve existing behavior for non-boolean arrays.
    
    Uses array with mixed dtypes (but not bool) - though numpy will coerce, we test with float64.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    # Convert to float but keep same values
    im_float = im.astype(float)
    fig, ax = plt.subplots()
    cs = ax.contour(im_float)
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_08_bool_array_contourf_equivalent():
    """PRESERVE: Contour plots with boolean arrays should maintain same visual appearance as contour(boolean_array, levels=[0.5]).
    
    While contourf isn't the focus, this verifies contour behavior matches the reference case mentioned in O05/O06.
    We use the exact same boolean array and compare level count with explicit [0.5] call.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    
    # Get levels from auto-detected boolean contour
    fig1, ax1 = plt.subplots()
    cs1 = ax1.contour(im)
    levels_auto = cs1.levels
    
    # Get levels from explicit contour with [0.5]
    fig2, ax2 = plt.subplots()
    cs2 = ax2.contour(im, levels=[0.5])
    levels_explicit = cs2.levels
    
    plt.close(fig1)
    plt.close(fig2)
    
    # Return both for comparison - the harness will detect differences
    return {
        "auto_detected": list(levels_auto),
        "explicit_levels_0p5": list(levels_explicit)
    }


def probe_09_bool_array_with_none_levels():
    """O03: _process_contour_level_args should preserve existing behavior when levels parameter is explicitly provided.
    
    Tests edge case where levels=None is passed explicitly (should behave same as not passing levels).
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, levels=None)
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_10_1d_bool_array():
    """PRESERVE: The contour function should continue to work with the same signature and behavior for all existing use cases.
    
    Tests that contour still works with 1D boolean arrays (though it will likely raise, but must preserve existing error behavior).
    """
    try:
        im = np.array([True, False, True])
        fig, ax = plt.subplots()
        cs = ax.contour(im)
        levels = cs.levels
        plt.close(fig)
        return list(levels)
    except Exception as e:
        return type(e).__name__


def probe_11_empty_bool_array():
    """PRESERVE: The contour function should continue to work with the same signature and behavior for all existing use cases.
    
    Tests contour with empty boolean array to preserve existing error behavior.
    """
    try:
        im = np.array([]).astype(bool)
        fig, ax = plt.subplots()
        cs = ax.contour(im)
        levels = cs.levels
        plt.close(fig)
        return list(levels)
    except Exception as e:
        return type(e).__name__


def probe_12_bool_array_with_linewidth():
    """O06: Contour plots with boolean arrays should maintain same visual appearance including styling parameters.
    
    Tests that styling parameters like linewidth are preserved in auto-detection case.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, linewidths=2.0)
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_13_bool_array_with_colors():
    """O06: Contour plots with boolean arrays should maintain same visual appearance including styling parameters.
    
    Tests that color parameters are preserved in auto-detection case.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, colors='red')
    levels = cs.levels
    plt.close(fig)
    return list(levels)


def probe_14_bool_array_with_cmap():
    """O06: Contour plots with boolean arrays should maintain same visual appearance including styling parameters.
    
    Tests that colormap parameters are preserved in auto-detection case.
    """
    ii, jj = np.ogrid[:100, :100]
    im = (ii + jj) % 20 < 10
    fig, ax = plt.subplots()
    cs = ax.contour(im, cmap='viridis')
    levels = cs.levels
    plt.close(fig)
    return list(levels)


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
