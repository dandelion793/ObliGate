import matplotlib
matplotlib.use('Agg')


def probe_01_horizontal_interactive_xlim():
    """O01: Horizontal SpanSelector with interactive=True on axes with x-data [10,20] must not expand xlim to include 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "zero_in_xlim_after": xlim_after[0] <= 0 <= xlim_after[1],
    }


def probe_02_horizontal_interactive_xlim_negative():
    """O01: Horizontal SpanSelector with interactive=True on axes with negative x-data must not expand xlim toward 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([-20, -10], [1, 2])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "zero_in_xlim_after": xlim_after[0] <= 0 <= xlim_after[1],
    }


def probe_03_vertical_interactive_ylim():
    """O02: Vertical SpanSelector with interactive=True on axes with y-data [10,20] must not expand ylim to include 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([1, 2], [10, 20])
    fig.canvas.draw()
    ylim_before = ax.get_ylim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "vertical", interactive=True)
    fig.canvas.draw()
    ylim_after = ax.get_ylim()
    plt.close(fig)
    return {
        "ylim_before": tuple(round(y, 4) for y in ylim_before),
        "ylim_after": tuple(round(y, 4) for y in ylim_after),
        "zero_in_ylim_after": ylim_after[0] <= 0 <= ylim_after[1],
    }


def probe_04_vertical_interactive_ylim_negative():
    """O02: Vertical SpanSelector with interactive=True on axes with negative y-data must not expand ylim toward 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([1, 2], [-20, -10])
    fig.canvas.draw()
    ylim_before = ax.get_ylim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "vertical", interactive=True)
    fig.canvas.draw()
    ylim_after = ax.get_ylim()
    plt.close(fig)
    return {
        "ylim_before": tuple(round(y, 4) for y in ylim_before),
        "ylim_after": tuple(round(y, 4) for y in ylim_after),
        "zero_in_ylim_after": ylim_after[0] <= 0 <= ylim_after[1],
    }


def probe_05_toollinehandles_axvline_xlim():
    """O03: ToolLineHandles creating axvline handle lines must not cause autoscaling that expands xlim to include 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import ToolLineHandles

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    handles = ToolLineHandles(ax, [0, 0], "vertical")
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "zero_in_xlim_after": xlim_after[0] <= 0 <= xlim_after[1],
    }


def probe_06_toollinehandles_axhline_ylim():
    """O03: ToolLineHandles creating axhline handle lines must not cause autoscaling that expands ylim to include 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import ToolLineHandles

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    ylim_before = ax.get_ylim()
    handles = ToolLineHandles(ax, [0, 0], "horizontal")
    fig.canvas.draw()
    ylim_after = ax.get_ylim()
    plt.close(fig)
    return {
        "ylim_before": tuple(round(y, 4) for y in ylim_before),
        "ylim_after": tuple(round(y, 4) for y in ylim_after),
        "zero_in_ylim_after": ylim_after[0] <= 0 <= ylim_after[1],
    }


def probe_07_noninteractive_horizontal_xlim():
    """O04: Non-interactive horizontal SpanSelector must not alter axes x-limits."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=False)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "xlim_changed": xlim_before != xlim_after,
    }


def probe_08_noninteractive_vertical_ylim():
    """O04: Non-interactive vertical SpanSelector must not alter axes y-limits."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([1, 2], [10, 20])
    fig.canvas.draw()
    ylim_before = ax.get_ylim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "vertical", interactive=False)
    fig.canvas.draw()
    ylim_after = ax.get_ylim()
    plt.close(fig)
    return {
        "ylim_before": tuple(round(y, 4) for y in ylim_before),
        "ylim_after": tuple(round(y, 4) for y in ylim_after),
        "ylim_changed": ylim_before != ylim_after,
    }


def probe_09_interactive_set_extents_handles():
    """O05/O06: Setting extents on interactive SpanSelector must update ToolLineHandles positions."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    ss.extents = (12, 18)
    fig.canvas.draw()
    edge_handles = ss._edge_handles
    handle_positions = []
    for line in edge_handles.artists:
        xdata = line.get_xdata()
        handle_positions.append(round(float(xdata[0]), 4))
    plt.close(fig)
    return {
        "set_extents": (12, 18),
        "handle_positions": handle_positions,
    }


def probe_10_interactive_set_extents_vertical_handles():
    """O05/O06: Setting extents on vertical interactive SpanSelector must update ToolLineHandles positions."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([1, 2], [10, 20])
    fig.canvas.draw()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "vertical", interactive=True)
    ss.extents = (12, 18)
    fig.canvas.draw()
    edge_handles = ss._edge_handles
    handle_positions = []
    for line in edge_handles.artists:
        ydata = line.get_ydata()
        handle_positions.append(round(float(ydata[0]), 4))
    plt.close(fig)
    return {
        "set_extents": (12, 18),
        "handle_positions": handle_positions,
    }


def probe_11_extents_setter_getter_roundtrip():
    """O06: SpanSelector extents getter must reflect values set by extents setter."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    ss.extents = (13, 17)
    extents_read = ss.extents
    plt.close(fig)
    return {
        "set_extents": (13, 17),
        "read_extents": tuple(round(v, 4) for v in extents_read),
    }


def probe_12_data_includes_zero():
    """PRESERVE: When data already includes 0, interactive SpanSelector should still work correctly."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([-10, 10], [-10, 10])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    ss.extents = (-5, 5)
    extents_read = ss.extents
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "zero_in_xlim_before": xlim_before[0] <= 0 <= xlim_before[1],
        "set_extents": (-5, 5),
        "read_extents": tuple(round(v, 4) for v in extents_read),
    }


def probe_13_horizontal_interactive_ylim_preserved():
    """PRESERVE: Horizontal interactive SpanSelector must not change y-axis limits."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    ylim_before = ax.get_ylim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    fig.canvas.draw()
    ylim_after = ax.get_ylim()
    plt.close(fig)
    return {
        "ylim_before": tuple(round(y, 4) for y in ylim_before),
        "ylim_after": tuple(round(y, 4) for y in ylim_after),
        "ylim_changed": ylim_before != ylim_after,
    }


def probe_14_vertical_interactive_xlim_preserved():
    """PRESERVE: Vertical interactive SpanSelector must not change x-axis limits."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "vertical", interactive=True)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "xlim_changed": xlim_before != xlim_after,
    }


def probe_15_toollinehandles_set_data_updates():
    """PRESERVE: ToolLineHandles.set_data must update handle line positions correctly."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import ToolLineHandles

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    handles = ToolLineHandles(ax, [0, 0], "vertical")
    handles.set_data([12, 18])
    fig.canvas.draw()
    positions_after = []
    for line in handles.artists:
        xdata = line.get_xdata()
        positions_after.append(round(float(xdata[0]), 4))
    plt.close(fig)
    return {
        "set_data_values": [12, 18],
        "handle_positions_after": positions_after,
    }


def probe_16_large_data_range_interactive():
    """O01: Horizontal interactive SpanSelector with large data range must not expand xlim to include 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([100, 200], [100, 200])
    fig.canvas.draw()
    xlim_before = ax.get_xlim()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_before": tuple(round(x, 4) for x in xlim_before),
        "xlim_after": tuple(round(x, 4) for x in xlim_after),
        "zero_in_xlim_after": xlim_after[0] <= 0 <= xlim_after[1],
    }


def probe_17_toollinehandles_set_data_horizontal():
    """PRESERVE: ToolLineHandles.set_data on horizontal handles must update y-positions correctly."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import ToolLineHandles

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    handles = ToolLineHandles(ax, [0, 0], "horizontal")
    handles.set_data([15, 25])
    fig.canvas.draw()
    positions_after = []
    for line in handles.artists:
        ydata = line.get_ydata()
        positions_after.append(round(float(ydata[0]), 4))
    plt.close(fig)
    return {
        "set_data_values": [15, 25],
        "handle_positions_after": positions_after,
    }


def probe_18_interactive_extents_xlim_after_set():
    """O05/O06: After setting extents on interactive horizontal SpanSelector, xlim must not include 0 if data excludes 0."""
    from matplotlib import pyplot as plt
    from matplotlib.widgets import SpanSelector

    fig, ax = plt.subplots()
    ax.plot([10, 20], [10, 20])
    fig.canvas.draw()
    ss = SpanSelector(ax, lambda vmin, vmax: None, "horizontal", interactive=True)
    ss.extents = (12, 18)
    fig.canvas.draw()
    xlim_after = ax.get_xlim()
    plt.close(fig)
    return {
        "xlim_after_set_extents": tuple(round(x, 4) for x in xlim_after),
        "zero_in_xlim": xlim_after[0] <= 0 <= xlim_after[1],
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
