import numpy as np
import matplotlib.pyplot as plt


def probe_01_safe_first_finite_all_nan():
    """O01: _safe_first_finite returns np.nan for all-nan input instead of raising StopIteration"""
    from matplotlib.cbook import _safe_first_finite
    try:
        result = _safe_first_finite([np.nan, np.nan])
        return {'type': type(result).__name__, 'is_nan': np.isnan(result) if hasattr(result, '__float__') else False}
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_02_safe_first_finite_mixed():
    """O01: _safe_first_finite handles mixed finite/nan input correctly"""
    from matplotlib.cbook import _safe_first_finite
    try:
        result = _safe_first_finite([np.nan, 1.0, np.nan])
        return {'type': type(result).__name__, 'value': float(result) if hasattr(result, '__float__') else str(result)}
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_03_safe_first_finite_finite_only():
    """O01: _safe_first_finite works with all-finite input (preserves existing behavior)"""
    from matplotlib.cbook import _safe_first_finite
    try:
        result = _safe_first_finite([1.0, 2.0, 3.0])
        return {'type': type(result).__name__, 'value': float(result) if hasattr(result, '__float__') else str(result)}
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_04_bar_all_nan_x_and_height():
    """O03: ax.bar([np.nan], [np.nan]) creates BarCollection without exception"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan], [np.nan])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'first_width': getattr(result[0], 'get_width', lambda: None)(),
            'first_height': getattr(result[0], 'get_height', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_05_bar_nan_x_finite_height():
    """O04: ax.bar([np.nan], [0]) works (mixed data - nan x, finite height)"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan], [0])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'first_height': getattr(result[0], 'get_height', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_06_bar_finite_x_nan_height():
    """O04: ax.bar([0], [np.nan]) works (mixed data - finite x, nan height)"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([0], [np.nan])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'first_height': getattr(result[0], 'get_height', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_07_bar_finite_data():
    """O05: ax.bar([1,2,3], [4,5,6]) works with valid finite data"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([1, 2, 3], [4, 5, 6])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'first_height': getattr(result[0], 'get_height', lambda: None)(),
            'last_x': getattr(result[-1], 'get_x', lambda: None)(),
            'last_height': getattr(result[-1], 'get_height', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_08_bar_empty_lists():
    """PRESERVE: ax.bar([], []) should behave consistently (empty input)"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([], [])
        return {
            'type': type(result).__name__,
            'len': len(result),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_09_bar_single_finite():
    """PRESERVE: ax.bar([1], [2]) should work as before (basic case)"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([1], [2])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'first_height': getattr(result[0], 'get_height', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_10_bar_nan_x_list():
    """O03: ax.bar([np.nan, np.nan], [1, 2]) with multiple nan x-coordinates"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan, np.nan], [1, 2])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'second_x': getattr(result[1], 'get_x', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_11_bar_mixed_x_coordinates():
    """O04: ax.bar([np.nan, 1.0], [1, 2]) with mixed x-coordinates"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan, 1.0], [1, 2])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
            'second_x': getattr(result[1], 'get_x', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_12_bar_2d_arrays():
    """PRESERVE: ax.bar with 2D arrays should behave consistently"""
    f, ax = plt.subplots()
    try:
        result = ax.bar(np.array([[1]]), np.array([[2]]))
        return {
            'type': type(result).__name__,
            'len': len(result),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_13_bar_width_parameter():
    """O02: ax.bar with width parameter and nan x-coordinates"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan], [np.nan], width=0.5)
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_width': getattr(result[0], 'get_width', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_14_bar_bottom_parameter():
    """O02: ax.bar with bottom parameter and nan x-coordinates"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan], [np.nan], bottom=1.0)
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_bottom': getattr(result[0], 'get_y', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_15_bar_align_parameter():
    """PRESERVE: ax.bar with align parameter should work with nan inputs"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.nan], [np.nan], align='edge')
        return {
            'type': type(result).__name__,
            'len': len(result),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_16_safe_first_finite_scalar_nan():
    """O01: _safe_first_finite with scalar np.nan input"""
    from matplotlib.cbook import _safe_first_finite
    try:
        result = _safe_first_finite(np.nan)
        return {'type': type(result).__name__, 'is_nan': np.isnan(result) if hasattr(result, '__float__') else False}
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_17_safe_first_finite_empty_list():
    """O01: _safe_first_finite with empty list input"""
    from matplotlib.cbook import _safe_first_finite
    try:
        result = _safe_first_finite([])
        return {'type': type(result).__name__, 'result': str(result)}
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_18_bar_string_x_coordinates():
    """PRESERVE: ax.bar with string x-coordinates should not be affected"""
    f, ax = plt.subplots()
    try:
        result = ax.bar(['a'], [1])
        return {
            'type': type(result).__name__,
            'len': len(result),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_19_bar_masked_array():
    """O03: ax.bar with masked array containing only NaNs"""
    f, ax = plt.subplots()
    try:
        masked = np.ma.array([np.nan], mask=[False])
        result = ax.bar(masked, [np.nan])
        return {
            'type': type(result).__name__,
            'len': len(result),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


def probe_20_bar_inf_values():
    """PRESERVE: ax.bar with inf values should behave consistently"""
    f, ax = plt.subplots()
    try:
        result = ax.bar([np.inf], [1])
        return {
            'type': type(result).__name__,
            'len': len(result),
            'first_x': getattr(result[0], 'get_x', lambda: None)(),
        }
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_args': str(e)}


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
