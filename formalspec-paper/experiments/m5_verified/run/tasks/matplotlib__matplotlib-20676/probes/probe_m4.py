"""
PROBES for interactive SpanSelector incorrectly forcing axes limits to include 0
Each probe observes; it never asserts.
"""

import io
import sys
from contextlib import redirect_stdout

def probe_01_spanselector_interactive_xlimits():
    """PRESERVE: SpanSelector with interactive=True should not modify x-limits when created on axes with non-zero range"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    # Capture current limits before SpanSelector creation
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    # Return the limits as a tuple for comparison
    return {"before": xlim_before, "after": xlim_after}

def probe_02_spanselector_interactive_ylimits():
    """PRESERVE: SpanSelector with interactive=True should not modify y-limits when created on axes with non-zero range"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ylim_before = ax.get_ylim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    ylim_after = ax.get_ylim()
    
    return {"before": ylim_before, "after": ylim_after}

def probe_03_spanselector_interactive_vertical():
    """PRESERVE: SpanSelector with interactive=True and vertical orientation should not modify y-limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ylim_before = ax.get_ylim()
    ss = SpanSelector(ax, lambda x: None, "vertical", interactive=True)
    ylim_after = ax.get_ylim()
    
    return {"before": ylim_before, "after": ylim_after}

def probe_04_spanselector_noninteractive_xlimits():
    """PRESERVE: SpanSelector with interactive=False should not modify x-limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=False)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_05_spanselector_empty_data_xlimits():
    """O03: SpanSelector with interactive=True on empty data should not force x=0 into limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([], [])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_06_spanselector_negative_range_xlimits():
    """O03: SpanSelector with interactive=True on negative x-range should not force x=0 into limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([-20, -10], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_07_spanselector_mixed_sign_range_xlimits():
    """O03: SpanSelector with interactive=True on mixed-sign x-range should preserve existing limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([-5, 15], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_08_spanselector_zero_in_range_xlimits():
    """O03: SpanSelector with interactive=True on range containing zero should preserve limits (no expansion)"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([-10, 10], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_09_spanselector_single_point_xlimits():
    """O03: SpanSelector with interactive=True on single point should not force x=0 into limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([15], [15])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_10_spanselector_log_scale_xlimits():
    """O03: SpanSelector with interactive=True on log scale should not force x=0 into limits (log scale doesn't include 0)"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.set_xscale('log')
    ax.plot([10, 100], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_11_spanselector_custom_margins():
    """PRESERVE: SpanSelector with interactive=True should respect existing margins settings"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.margins(x=0.1, y=0.1)
    ax.plot([10, 20], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_12_spanselector_no_plot_xlimits():
    """O03: SpanSelector with interactive=True on axes with no plot data should not force x=0 into limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    # No plot call
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_13_spanselector_interactive_callback():
    """PRESERVE: SpanSelector with interactive=True should still call callback when span is selected"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Use a mutable container to capture callback calls
    callback_calls = []
    def callback(xmin, xmax):
        callback_calls.append((xmin, xmax))
    
    ss = SpanSelector(ax, callback, "horizontal", interactive=True)
    
    # Simulate a selection by manually calling the callback (since we can't interact in test)
    # But we can at least verify the callback was set up correctly
    return {"callback_set": hasattr(ss, '_onselect') and callable(getattr(ss, '_onselect', None))}

def probe_14_spanselector_interactive_attributes():
    """PRESERVE: SpanSelector with interactive=True should have expected internal attributes"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # Check key attributes exist
    attrs = {
        'ax': ss.ax is ax,
        'interactive': getattr(ss, 'interactive', None),
        'direction': getattr(ss, 'direction', None),
        'onselect': hasattr(ss, '_onselect'),
    }
    
    return attrs

def probe_15_spanselector_horizontal_vs_vertical():
    """O03: SpanSelector with interactive=True should behave consistently for horizontal vs vertical"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, (ax1, ax2) = plt.subplots(1, 2)
    ax1.plot([10, 20], [10, 20])
    ax2.plot([10, 20], [10, 20])
    
    xlim_before = ax1.get_xlim()
    ylim_before = ax2.get_ylim()
    
    ss1 = SpanSelector(ax1, lambda x: None, "horizontal", interactive=True)
    ss2 = SpanSelector(ax2, lambda x: None, "vertical", interactive=True)
    
    xlim_after = ax1.get_xlim()
    ylim_after = ax2.get_ylim()
    
    return {
        "horizontal_x": {"before": xlim_before, "after": xlim_after},
        "vertical_y": {"before": ylim_before, "after": ylim_after}
    }

def probe_16_spanselector_with_existing_limits():
    """O03: SpanSelector with interactive=True should respect explicitly set limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.set_xlim(5, 25)
    ax.plot([10, 20], [10, 20])
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}

def probe_17_spanselector_interactive_draw():
    """PRESERVE: SpanSelector with interactive=True should have drawon=True by default"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    return {"drawon": getattr(ss, 'drawon', None)}

def probe_18_spanselector_eventson():
    """PRESERVE: SpanSelector with interactive=True should have eventson=True by default"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    return {"eventson": getattr(ss, 'eventson', None)}

def probe_19_spanselector_active_state():
    """PRESERVE: SpanSelector with interactive=True should be active by default"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    return {"active": ss.get_active()}

def probe_20_spanselector_multiple_instances():
    """O03: Multiple SpanSelectors with interactive=True should not interfere with each other's limits"""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    xlim_before = ax.get_xlim()
    
    ss1 = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    ss2 = SpanSelector(ax, lambda x: None, "vertical", interactive=True)
    
    xlim_after = ax.get_xlim()
    
    return {"before": xlim_before, "after": xlim_after}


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
