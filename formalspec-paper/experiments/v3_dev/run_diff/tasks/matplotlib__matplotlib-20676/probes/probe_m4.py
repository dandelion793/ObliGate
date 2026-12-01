"""
PROBES for SpanSelector interactive mode axis limit behavior.

Each probe observes behavior without asserting. Probes are designed to distinguish
between the candidate patches (A, B, C, D) and the unchanged code by exercising
scenarios where their implementations differ in handling axis limits when interactive=True.
"""

def probe_01_initial_xlim_no_zero():
    """
    O01: SpanSelector with data [10,20] should preserve xlimits around (10,20) + margins
    when interactive=True, not force inclusion of 0.
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    # Get initial limits before creating SpanSelector
    initial_xlim = ax.get_xlim()
    
    # Create interactive SpanSelector
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # Return observed xlim after SpanSelector creation
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_02_initial_xlim_with_zero():
    """
    O01: SpanSelector with data including 0 should not change behavior - limits may include 0 naturally
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([0, 10], [0, 10])
    initial_xlim = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_03_non_interactive_mode():
    """
    O02: Non-interactive mode should preserve existing behavior (no forced 0 inclusion)
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    initial_xlim = ax.get_xlim()
    
    # Non-interactive mode (interactive=False)
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=False)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_04_span_stays_deprecated():
    """
    O03: Backward compatibility with deprecated span_stays parameter
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    initial_xlim = ax.get_xlim()
    
    # Use deprecated span_stays parameter instead of interactive
    ss = SpanSelector(ax, lambda x: None, "horizontal", span_stays=True)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_05_horizontal_vs_vertical():
    """
    O01: Behavior should be consistent for horizontal vs vertical spans
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    # Horizontal span test
    fig_h, ax_h = plt.subplots()
    ax_h.plot([10, 20], [10, 20])
    initial_xlim_h = ax_h.get_xlim()
    ss_h = SpanSelector(ax_h, lambda x: None, "horizontal", interactive=True)
    final_xlim_h = ax_h.get_xlim()
    plt.close(fig_h)
    
    # Vertical span test
    fig_v, ax_v = plt.subplots()
    ax_v.plot([10, 20], [10, 20])
    initial_ylim_v = ax_v.get_ylim()
    ss_v = SpanSelector(ax_v, lambda x: None, "vertical", interactive=True)
    final_ylim_v = ax_v.get_ylim()
    plt.close(fig_v)
    
    return {
        "horizontal": {"initial_xlim": initial_xlim_h, "final_xlim": final_xlim_h},
        "vertical": {"initial_ylim": initial_ylim_v, "final_ylim": final_ylim_v}
    }


def probe_06_edge_handle_positions():
    """
    O04: _draw_shape should not call set_xlim/set_ylim that force 0 inclusion
    This probes whether edge handles are positioned at axis limits vs 0
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Create SpanSelector and get handle positions
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # Access edge handles through public API - we need to check if they're at axis limits
    # Since direct access to _edge_handles is private, we observe behavior through limits
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"final_xlim": final_xlim}


def probe_07_interactive_init_behavior():
    """
    O05: Interactive handle setup should not trigger automatic axis limit adjustments
    Test with different initial axis limits
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    # Test case 1: axis limits far from 0
    fig1, ax1 = plt.subplots()
    ax1.set_xlim(100, 200)
    ax1.set_ylim(100, 200)
    initial_xlim1 = ax1.get_xlim()
    ss1 = SpanSelector(ax1, lambda x: None, "horizontal", interactive=True)
    final_xlim1 = ax1.get_xlim()
    plt.close(fig1)
    
    # Test case 2: axis limits crossing 0
    fig2, ax2 = plt.subplots()
    ax2.set_xlim(-5, 5)
    ax2.set_ylim(-5, 5)
    initial_xlim2 = ax2.get_xlim()
    ss2 = SpanSelector(ax2, lambda x: None, "horizontal", interactive=True)
    final_xlim2 = ax2.get_xlim()
    plt.close(fig2)
    
    return {
        "far_from_zero": {"initial": initial_xlim1, "final": final_xlim1},
        "crossing_zero": {"initial": initial_xlim2, "final": final_xlim2}
    }


def probe_08_rect_initial_position():
    """
    O04: _draw_shape method should not force 0 inclusion - check rectangle initialization
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    # Create SpanSelector and observe if rectangle affects limits
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # The rectangle should be created but not visible initially
    # Check if limits changed during creation
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"final_xlim": final_xlim}


def probe_09_multiple_span_selectors():
    """
    PRESERVE: Multiple SpanSelectors on same axes should not interfere
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    initial_xlim = ax.get_xlim()
    
    # Create two SpanSelectors
    ss1 = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    ss2 = SpanSelector(ax, lambda x: None, "vertical", interactive=True)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_10_empty_data():
    """
    PRESERVE: Empty data should not cause crashes or unexpected behavior
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([], [])  # Empty data
    initial_xlim = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_11_margins_preserved():
    """
    PRESERVE: Axis margins should be preserved when limits don't change
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.margins(0.1)  # Set non-default margins
    ax.plot([10, 20], [10, 20])
    initial_xlim = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_12_log_scale():
    """
    PRESERVE: Log scale behavior should be preserved
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.set_yscale('log')
    ax.plot([10, 20], [10, 20])
    initial_xlim = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_13_span_selector_callback():
    """
    O01 [B vs D]: Different patches initialize edge handles at different positions,
    which may affect callback behavior when user interacts
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    import numpy as np
    
    # Capture callback calls to see if initial handle positions affect behavior
    calls = []
    
    def callback(xmin, xmax):
        calls.append((xmin, xmax))
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    ss = SpanSelector(ax, callback, "horizontal", interactive=True)
    
    # Simulate a simple interaction to trigger handle movement
    # We can't fully simulate mouse events, but we can check initial state
    # The key difference is where handles are initialized - at axis limits vs 0
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"final_xlim": final_xlim, "callback_calls": len(calls)}


def probe_14_tool_line_handles_creation():
    """
    O04 [C vs D]: Different approaches to prevent autoscaling during handle creation
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    initial_xlim = ax.get_xlim()
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # The critical observation is whether limits changed during handle creation
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"initial_xlim": initial_xlim, "final_xlim": final_xlim}


def probe_15_rect_transform():
    """
    O04 [D]: Patch D changes rectangle initialization to use axis limits instead of (0,0)
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # Observe if rectangle positioning affects limits
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"final_xlim": final_xlim}


def probe_16_interactive_vs_non_interactive_limits():
    """
    O01 vs O02 [A vs B vs C vs D]: Compare limit changes between interactive modes
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    # Interactive mode
    fig_i, ax_i = plt.subplots()
    ax_i.plot([10, 20], [10, 20])
    initial_i = ax_i.get_xlim()
    ss_i = SpanSelector(ax_i, lambda x: None, "horizontal", interactive=True)
    final_i = ax_i.get_xlim()
    plt.close(fig_i)
    
    # Non-interactive mode
    fig_n, ax_n = plt.subplots()
    ax_n.plot([10, 20], [10, 20])
    initial_n = ax_n.get_xlim()
    ss_n = SpanSelector(ax_n, lambda x: None, "horizontal", interactive=False)
    final_n = ax_n.get_xlim()
    plt.close(fig_n)
    
    return {
        "interactive": {"initial": initial_i, "final": final_i},
        "non_interactive": {"initial": initial_n, "final": final_n}
    }


def probe_17_span_stays_backward_compatibility():
    """
    O03 [A vs B vs C vs D]: Test that span_stays=True behaves identically to interactive=True
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    # Test interactive=True
    fig_i, ax_i = plt.subplots()
    ax_i.plot([10, 20], [10, 20])
    initial_i = ax_i.get_xlim()
    ss_i = SpanSelector(ax_i, lambda x: None, "horizontal", interactive=True)
    final_i = ax_i.get_xlim()
    plt.close(fig_i)
    
    # Test span_stays=True
    fig_s, ax_s = plt.subplots()
    ax_s.plot([10, 20], [10, 20])
    initial_s = ax_s.get_xlim()
    ss_s = SpanSelector(ax_s, lambda x: None, "horizontal", span_stays=True)
    final_s = ax_s.get_xlim()
    plt.close(fig_s)
    
    return {
        "interactive_true": {"initial": initial_i, "final": final_i},
        "span_stays_true": {"initial": initial_s, "final": final_s}
    }


def probe_18_edge_handle_initial_positions():
    """
    O05 [B vs D]: Different patches initialize edge handles at different positions
    B uses center of limits, D uses full limits - this affects initial handle placement
    """
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector
    
    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    
    ss = SpanSelector(ax, lambda x: None, "horizontal", interactive=True)
    
    # The key difference is observable in how handles are positioned initially
    # We observe through the effect on axis limits
    final_xlim = ax.get_xlim()
    plt.close(fig)
    return {"final_xlim": final_xlim}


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
