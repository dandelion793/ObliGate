import tempfile
import os
import sys
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

def probe_01_interactive_spanselector_xlimits():
    """
    O01: SpanSelector in lib/matplotlib/widgets.py should not modify the axes xlimits when interactive=True and the initial data range does not include 0 (e.g., xdata=[10, 20] should keep xlimits around (10, 20) with margins)
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
    
    # Get current x limits before any interaction
    xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_02_noninteractive_spanselector_xlimits():
    """
    O02: SpanSelector in lib/matplotlib/widgets.py should preserve existing behavior for non-interactive mode (where axes limits are not forced to include 0)
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=False)
    
    # Get current x limits
    xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_03_span_stays_backward_compatibility():
    """
    O03: SpanSelector in lib/matplotlib/widgets.py should maintain backward compatibility with the deprecated span_stays parameter which was equivalent to interactive
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    # Try both interactive=True and span_stays=True (if supported)
    try:
        ss = SpanSelector(ax, lambda *args: None, "horizontal", span_stays=True)
        xlims = ax.get_xlim()
    except TypeError:
        # If span_stays is not accepted, fall back to interactive=True
        ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
        xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_04_interactive_spanselector_ylimits():
    """
    O01: SpanSelector in lib/matplotlib/widgets.py should not modify the axes ylimits when interactive=True and the initial data range does not include 0 (e.g., ydata=[10, 20] should keep ylimits around (10, 20) with margins)
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
    
    # Get current y limits
    ylims = ax.get_ylim()
    plt.close(fig)
    return ylims

def probe_05_interactive_vertical_spanselector():
    """
    O01: SpanSelector in lib/matplotlib/widgets.py should not modify the axes xlimits when interactive=True and orientation is vertical (y-axis selection)
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    ss = SpanSelector(ax, lambda *args: None, "vertical", interactive=True)
    
    # Get current x limits (should remain unchanged)
    xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_06_interactive_spanselector_negative_data():
    """
    PRESERVE: SpanSelector should preserve behavior for data that already includes 0 (e.g., xdata=[-5, 5]) - limits may include 0 naturally
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([-5, 5], [-5, 5])
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
    
    # Get current x limits
    xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_07_interactive_spanselector_zero_in_data():
    """
    PRESERVE: SpanSelector should preserve behavior when 0 is in the data range (e.g., xdata=[0, 20]) - limits should naturally include 0
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([0, 20], [0, 20])
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
    
    # Get current x limits
    xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_08_interactive_spanselector_margins_preserved():
    """
    O01: SpanSelector should preserve default margins when interactive=True (xdata=[10, 20] should have limits like (9.5, 20.5) not (0, 20))
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    # Ensure we're using default margins
    ax.margins(0.05)  # Default margin is 0.05
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
    
    # Get current x limits
    xlims = ax.get_xlim()
    plt.close(fig)
    return xlims

def probe_09_interactive_spanselector_no_set_xlim_calls():
    """
    O04: The _draw_shape method in SpanSelector class should not call ax.set_xlim or ax.set_ylim that would force inclusion of 0
    This probe checks that no unexpected limit changes occur during initialization
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    initial_xlims = ax.get_xlim()
    initial_ylims = ax.get_ylim()
    
    ss = SpanSelector(ax, lambda *args: None, "horizontal", interactive=True)
    
    # Check if limits changed during initialization
    final_xlims = ax.get_xlim()
    final_ylims = ax.get_ylim()
    
    # Return whether limits remained the same (they should)
    plt.close(fig)
    return {
        'xlim_unchanged': abs(final_xlims[0] - initial_xlims[0]) < 1e-10 and abs(final_xlims[1] - initial_xlims[1]) < 1e-10,
        'ylim_unchanged': abs(final_ylims[0] - initial_ylims[0]) < 1e-10 and abs(final_ylims[1] - initial_ylims[1]) < 1e-10,
        'initial_xlims': initial_xlims,
        'final_xlims': final_xlims
    }

def probe_10_interactive_spanselector_with_callback():
    """
    O05: The interactive handle setup in SpanSelector.__init__ should not trigger automatic axis limit adjustments
    Test with a real callback to ensure initialization doesn't alter limits
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    initial_xlims = ax.get_xlim()
    
    # Use a simple callback that doesn't modify axes
    def callback(*args):
        pass
    
    ss = SpanSelector(ax, callback, "horizontal", interactive=True)
    
    final_xlims = ax.get_xlim()
    plt.close(fig)
    return {
        'initial_xlims': initial_xlims,
        'final_xlims': final_xlims,
        'changed': initial_xlims != final_xlims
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
