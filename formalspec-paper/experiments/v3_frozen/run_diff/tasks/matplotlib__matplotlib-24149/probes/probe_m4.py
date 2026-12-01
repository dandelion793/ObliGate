import numpy as np
import matplotlib.pyplot as plt


def probe_01_all_nan_x_and_height():
    """O03: ax.bar([np.nan], [np.nan]) should return a BarCollection with one Rectangle having nan for x and height.
    This is the core bug reproduction case."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([np.nan], [np.nan])
        # Return basic observable properties: number of bars and first bar's x position
        if len(collection.patches) > 0:
            rect = collection.patches[0]
            return {
                'n_bars': len(collection.patches),
                'x': getattr(rect, 'get_x', lambda: None)(),
                'width': getattr(rect, 'get_width', lambda: None)(),
                'height': getattr(rect, 'get_height', lambda: None)(),
                'has_nan_x': np.isnan(getattr(rect, 'get_x', lambda: float('nan'))()),
                'has_nan_height': np.isnan(getattr(rect, 'get_height', lambda: float('nan'))())
            }
        return {'n_bars': 0}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_02_finite_x_nan_height():
    """O04: ax.bar([0], [np.nan]) should still work (mixed data).
    This tests that the fix doesn't break valid mixed cases."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([0], [np.nan])
        if len(collection.patches) > 0:
            rect = collection.patches[0]
            return {
                'n_bars': len(collection.patches),
                'x': getattr(rect, 'get_x', lambda: None)(),
                'height': getattr(rect, 'get_height', lambda: None)(),
                'x_is_finite': np.isfinite(getattr(rect, 'get_x', lambda: float('nan'))()),
                'height_is_nan': np.isnan(getattr(rect, 'get_height', lambda: float('nan'))())
            }
        return {'n_bars': 0}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_03_finite_data():
    """O05: ax.bar([1, 2, 3], [4, 5, 6]) should still work (valid finite data).
    PRESERVE: This tests that normal operation is not broken."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([1, 2, 3], [4, 5, 6])
        if len(collection.patches) > 0:
            rect = collection.patches[0]
            return {
                'n_bars': len(collection.patches),
                'first_x': getattr(rect, 'get_x', lambda: None)(),
                'first_height': getattr(rect, 'get_height', lambda: None)(),
                'x_is_finite': np.isfinite(getattr(rect, 'get_x', lambda: float('nan'))()),
                'height_is_finite': np.isfinite(getattr(rect, 'get_height', lambda: float('nan'))())
            }
        return {'n_bars': 0}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_04_nan_x_finite_height():
    """O03 [A vs C vs D]: ax.bar([np.nan], [1]) should be tested - the bug report says this raises.
    Different patches handle this differently: some catch StopIteration in _convert_dx, others fix _safe_first_finite."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([np.nan], [1])
        if len(collection.patches) > 0:
            rect = collection.patches[0]
            return {
                'n_bars': len(collection.patches),
                'x_is_nan': np.isnan(getattr(rect, 'get_x', lambda: float('nan'))()),
                'height': getattr(rect, 'get_height', lambda: None)()
            }
        return {'n_bars': 0}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_05_empty_list():
    """O03 [C]: Test _safe_first_finite behavior with empty list - patch C returns None, others may raise or behave differently.
    This exercises the underlying function change directly through its public API."""
    from matplotlib import cbook
    try:
        result = cbook._safe_first_finite([])
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_06_all_nan_array():
    """O01 [C]: Test _safe_first_finite with all-NaN array - patch C returns None, unchanged code raises StopIteration."""
    from matplotlib import cbook
    import numpy as np
    try:
        result = cbook._safe_first_finite(np.array([np.nan, np.nan, np.nan]))
        return {'result': result, 'type': type(result).__name__, 'is_none': result is None}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_07_mixed_nan_finite_array():
    """O01: Test _safe_first_finite with mixed array - should return first finite value, unchanged behavior."""
    from matplotlib import cbook
    import numpy as np
    try:
        result = cbook._safe_first_finite(np.array([np.nan, 42, np.nan]))
        return {'result': result, 'type': type(result).__name__, 'is_finite': np.isfinite(result)}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_08_single_finite():
    """PRESERVE: Test _safe_first_finite with single finite value - should return it unchanged."""
    from matplotlib import cbook
    try:
        result = cbook._safe_first_finite([42])
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_09_string_input():
    """PRESERVE: Test _safe_first_finite with string input - should raise TypeError, unchanged behavior."""
    from matplotlib import cbook
    try:
        result = cbook._safe_first_finite("hello")
        return {'result': result}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_10_bar_with_nan_width():
    """O03 [A vs D]: Test ax.bar with nan width parameter - different patches may handle StopIteration differently in _convert_dx."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([1], [1], width=np.nan)
        if len(collection.patches) > 0:
            rect = collection.patches[0]
            return {
                'n_bars': len(collection.patches),
                'width': getattr(rect, 'get_width', lambda: None)(),
                'width_is_nan': np.isnan(getattr(rect, 'get_width', lambda: float('nan'))())
            }
        return {'n_bars': 0}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_11_multiple_nan_x():
    """O03 [A vs C vs D]: Test ax.bar with multiple NaN x values - [np.nan, np.nan] - different patches may handle the conversion differently."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([np.nan, np.nan], [1, 2])
        return {
            'n_bars': len(collection.patches),
            'first_x_is_nan': np.isnan(getattr(collection.patches[0], 'get_x', lambda: float('nan'))()) if collection.patches else None,
            'second_x_is_nan': np.isnan(getattr(collection.patches[1], 'get_x', lambda: float('nan'))()) if len(collection.patches) > 1 else None
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_12_bar_collection_type():
    """O03: Verify returned object is BarCollection - basic type preservation."""
    f, ax = plt.subplots()
    try:
        result = ax.bar([1], [1])
        return {
            'type_name': type(result).__name__,
            'is_bar_container': hasattr(result, 'patches'),
            'has_patches_attr': hasattr(result, 'patches')
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_13_safe_first_finite_none_input():
    """O01 [C]: Test _safe_first_finite with None input - should raise TypeError, unchanged behavior."""
    from matplotlib import cbook
    try:
        result = cbook._safe_first_finite(None)
        return {'result': result}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_14_bar_with_nan_bottom():
    """O03 [A vs D]: Test ax.bar with nan bottom parameter - different patches may handle StopIteration in _convert_dx differently."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([1], [1], bottom=np.nan)
        if len(collection.patches) > 0:
            rect = collection.patches[0]
            return {
                'n_bars': len(collection.patches),
                'bottom': getattr(rect, 'get_y', lambda: None)(),
                'bottom_is_nan': np.isnan(getattr(rect, 'get_y', lambda: float('nan'))())
            }
        return {'n_bars': 0}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_15_two_element_mixed():
    """O04: Test ax.bar with mixed two-element arrays - [0, np.nan] and [1, 2] - verify mixed data works."""
    f, ax = plt.subplots()
    try:
        collection = ax.bar([0, np.nan], [1, 2])
        return {
            'n_bars': len(collection.patches),
            'first_x_is_finite': np.isfinite(getattr(collection.patches[0], 'get_x', lambda: float('nan'))()) if collection.patches else None,
            'second_x_is_nan': np.isnan(getattr(collection.patches[1], 'get_x', lambda: float('nan'))()) if len(collection.patches) > 1 else None
        }
    except Exception as e:
        return {'error': type(e).__name__}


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
