import sys
import io
from contextlib import redirect_stdout, redirect_stderr

def probe_01_xlimits_unchanged_after_init():
    """
    O01: SpanSelector in lib/matplotlib/widgets.py should not modify the axes xlimits when interactive=True and the initial data range does not include 0 (e.g., xdata=[10, 20] should keep xlimits around (10, 20) with margins)
    """
    # Import inside function to avoid dependency issues in unchanged code
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    # Create figure and axis with data that doesn't include 0
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Capture initial limits
    xlim_before = ax.get_xlim()
    
    # Create interactive SpanSelector
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # Capture limits after creation
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'includes_zero': xlim_after[0] <= 0 <= xlim_after[1]
    }

def probe_02_xlimits_unchanged_after_init_non_interactive():
    """
    O02: SpanSelector in lib/matplotlib/widgets.py should preserve existing behavior for non-interactive mode (where axes limits are not forced to include 0)
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    
    # Create non-interactive SpanSelector
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=False)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'includes_zero': xlim_after[0] <= 0 <= xlim_after[1]
    }

def probe_03_span_stays_backward_compatibility():
    """
    O03: SpanSelector in lib/matplotlib/widgets.py should maintain backward compatibility with the deprecated span_stays parameter which was equivalent to interactive
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    
    # Try to create SpanSelector with span_stays parameter (deprecated but should work)
    try:
        ss = SpanSelector(ax, lambda x: None, "horizontal", span_stays=True)
        has_span_stays = True
        xlim_after = ax.get_xlim()
    except TypeError:
        has_span_stays = False
        xlim_after = xlim_before
    
    plt.close(fig)
    
    return {
        'has_span_stays': has_span_stays,
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after
    }

def probe_04_draw_shape_no_xlim_set():
    """
    O04: The _draw_shape method in SpanSelector class should not call ax.set_xlim or ax.set_ylim that would force inclusion of 0
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Get initial limits
    xlim_before = ax.get_xlim()
    ylim_before = ax.get_ylim()
    
    # Create SpanSelector
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # Simulate drawing by calling _draw_shape with some values
    # This is implementation-specific but we can check if limits changed
    xlim_after = ax.get_xlim()
    ylim_after = ax.get_ylim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'ylim_before': ylim_before,
        'ylim_after': ylim_after,
        'xlim_changed': xlim_before != xlim_after,
        'ylim_changed': ylim_before != ylim_after
    }

def probe_05_interactive_setup_no_auto_adjust():
    """
    O05: The interactive handle setup in SpanSelector.__init__ should not trigger automatic axis limit adjustments
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Record limits before and after SpanSelector creation
    xlim_before = ax.get_xlim()
    
    # Create SpanSelector - this should trigger interactive handle setup
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'zero_forced': xlim_after[0] <= 0 <= xlim_after[1]
    }

def probe_06_yaxis_behavior_with_horizontal_selector():
    """
    PRESERVE: SpanSelector with horizontal orientation should not affect y-limits when data doesn't include 0 in y-dimension
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    # Data where y-range doesn't include 0
    ax.plot([1, 2], [10, 20])
    
    ylim_before = ax.get_ylim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    ylim_after = ax.get_ylim()
    
    plt.close(fig)
    
    return {
        'ylim_before': ylim_before,
        'ylim_after': ylim_after,
        'changed': ylim_before != ylim_after,
        'includes_zero': ylim_after[0] <= 0 <= ylim_after[1]
    }

def probe_07_xaxis_behavior_with_vertical_selector():
    """
    PRESERVE: SpanSelector with vertical orientation should not affect x-limits when data doesn't include 0 in x-dimension
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    # Data where x-range doesn't include 0
    ax.plot([10, 20], [1, 2])
    
    xlim_before = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "vertical", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'includes_zero': xlim_after[0] <= 0 <= xlim_after[1]
    }

def probe_08_non_interactive_vertical_selector():
    """
    PRESERVE: Non-interactive SpanSelector should not modify limits regardless of orientation
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    ylim_before = ax.get_ylim()
    
    ss = SpanSelector(ax, lambda x: None, "vertical", interactive=False)
    
    xlim_after = ax.get_xlim()
    ylim_after = ax.get_ylim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'ylim_before': ylim_before,
        'ylim_after': ylim_after,
        'xlim_changed': xlim_before != xlim_after,
        'ylim_changed': ylim_before != ylim_after
    }

def probe_09_empty_data_range():
    """
    O01: SpanSelector should not modify xlimits when interactive=True and empty data range (edge case)
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    # Plot empty data
    ax.plot([], [])
    
    xlim_before = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after
    }

def probe_10_negative_data_range():
    """
    O01: SpanSelector should not modify xlimits when interactive=True and data range is negative (doesn't include 0)
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([-20, -10], [-20, -10])
    
    xlim_before = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'includes_zero': xlim_after[0] <= 0 <= xlim_after[1]
    }

def probe_11_data_range_including_zero():
    """
    PRESERVE: When data range includes 0, limits may be adjusted (existing behavior should be preserved)
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([-5, 5], [-5, 5])
    
    xlim_before = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'data_includes_zero': -5 <= 0 <= 5,
        'limits_include_zero': xlim_after[0] <= 0 <= xlim_after[1]
    }

def probe_12_span_stays_false_equivalent():
    """
    O03: span_stays=False should be equivalent to interactive=False
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    
    # Test span_stays=False
    try:
        ss1 = SpanSelector(ax, lambda x: None, "horizontal", span_stays=False)
        span_stays_false_works = True
        xlim_after_span_stays = ax.get_xlim()
    except TypeError:
        span_stays_false_works = False
        xlim_after_span_stays = xlim_before
    
    # Reset and test interactive=False
    ax.clear()
    ax.plot([10, 20], [10, 20])
    ss2 = SpanSelector(ax, lambda x: None, "horizontal", interactive=False)
    xlim_after_interactive = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'span_stays_false_works': span_stays_false_works,
        'xlim_after_span_stays': xlim_after_span_stays,
        'xlim_after_interactive': xlim_after_interactive,
        'equivalent': xlim_after_span_stays == xlim_after_interactive
    }

def probe_13_margins_preserved():
    """
    O01: SpanSelector should preserve margins when not forcing 0 inclusion
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Get current margins
    xlim_before = ax.get_xlim()
    
    # Create interactive SpanSelector
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    # Calculate approximate margin ratio
    data_range = 20 - 10
    before_margin = (xlim_before[1] - xlim_before[0]) - data_range
    after_margin = (xlim_after[1] - xlim_after[0]) - data_range
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'data_range': data_range,
        'before_margin': before_margin,
        'after_margin': after_margin,
        'margin_ratio_before': before_margin / data_range if data_range else 0,
        'margin_ratio_after': after_margin / data_range if data_range else 0
    }

def probe_14_multiple_span_selectors():
    """
    O01: Multiple SpanSelectors should not compound limit changes
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    
    # Create first SpanSelector
    ss1 = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after_first = ax.get_xlim()
    
    # Create second SpanSelector on same axis
    ss2 = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after_second = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after_first': xlim_after_first,
        'xlim_after_second': xlim_after_second,
        'first_changed': xlim_before != xlim_after_first,
        'second_changed': xlim_after_first != xlim_after_second
    }

def probe_15_callback_execution():
    """
    PRESERVE: SpanSelector callback should execute without affecting limits
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Capture callback calls
    callback_calls = []
    def callback(xmin, xmax):
        callback_calls.append((xmin, xmax))
    
    xlim_before = ax.get_xlim()
    
    ss = SpanSelector(ax, callback, "horizontal", interactive=True)
    
    # Simulate some interaction by manually calling the callback
    # This tests that callback execution doesn't change limits
    try:
        callback(12, 18)
    except:
        pass
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'callback_calls': len(callback_calls),
        'limits_unchanged': xlim_before == xlim_after
    }

def probe_16_span_stays_deprecation_warning():
    """
    O03: Using span_stays should emit deprecation warning but still work
    """
    import matplotlib
    matplotlib.use('Agg')
    import warnings
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Capture warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            ss = SpanSelector(ax, lambda x: None, "horizontal", span_stays=True)
            warning_caught = any("span_stays" in str(warning.message).lower() for warning in w)
        except:
            warning_caught = False
    
    plt.close(fig)
    
    return {
        'warning_caught': warning_caught,
        'warning_count': len(w),
        'warnings': [str(warning.message) for warning in w]
    }

def probe_17_interactive_false_default():
    """
    PRESERVE: Default interactive=False should not change behavior
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    
    # Create SpanSelector without specifying interactive (should default to False)
    ss = SpanSelector(ax, lambda x: None, "horizontal")
    
    xlim_after = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'xlim_before': xlim_before,
        'xlim_after': xlim_after,
        'changed': xlim_before != xlim_after,
        'default_interactive_false': True
    }

def probe_18_span_stays_true_equivalent():
    """
    O03: span_stays=True should be equivalent to interactive=True
    """
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    xlim_before = ax.get_xlim()
    
    # Test span_stays=True
    try:
        ss1 = SpanSelector(ax, lambda x: None, "horizontal", span_stays=True)
        span_stays_true_works = True
        xlim_after_span_stays = ax.get_xlim()
    except TypeError:
        span_stays_true_works = False
        xlim_after_span_stays = xlim_before
    
    # Reset and test interactive=True
    ax.clear()
    ax.plot([10, 20], [10, 20])
    ss2 = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after_interactive = ax.get_xlim()
    
    plt.close(fig)
    
    return {
        'span_stays_true_works': span_stays_true_works,
        'xlim_after_span_stays': xlim_after_span_stays,
        'xlim_after_interactive': xlim_after_interactive,
        'equivalent': xlim_after_span_stays == xlim_after_interactive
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
