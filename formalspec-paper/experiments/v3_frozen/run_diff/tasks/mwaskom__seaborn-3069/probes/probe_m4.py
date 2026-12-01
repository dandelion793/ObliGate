import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

def probe_01_x_nominal_limits():
    """O01: Nominal scale on x-axis should draw from -0.5 to n+0.5 where n is number of categories.
    Test with simple categorical data and check resulting x-limits."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "n_categories": 3}

def probe_02_y_nominal_limits():
    """O01: Nominal scale on y-axis should draw from -0.5 to n+0.5 where n is number of categories.
    Test with simple categorical data and check resulting y-limits."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": [1, 2, 3], "y": ["A", "B", "C"]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(y=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_ylim()
    plt.close(fig)
    return {"ylim": limits, "n_categories": 3}

def probe_03_y_inversion():
    """O03: Nominal scale on y-axis should invert the axis (like categorical plots).
    Check if y-axis is inverted after plotting."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": [1, 2, 3], "y": ["A", "B", "C"]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(y=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    is_inverted = ax.yaxis_inverted()
    plt.close(fig)
    return is_inverted

def probe_04_x_grid_disabled():
    """O02: Grid should be disabled on axis with Nominal scale.
    Test with whitegrid style that normally shows grid."""
    import seaborn.objects as so
    import matplotlib as mpl
    # Capture current style to avoid side effects
    original_style = mpl.rcParams["axes.grid"]
    try:
        mpl.rcParams["axes.grid"] = True
        data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
        p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
        fig, ax = plt.subplots()
        p.on(ax).plot()
        grid_visible = ax.xaxis.get_gridlines()[0].get_visible() if ax.xaxis.get_gridlines() else False
        plt.close(fig)
        return grid_visible
    finally:
        mpl.rcParams["axes.grid"] = original_style

def probe_05_y_grid_disabled():
    """O02: Grid should be disabled on y-axis with Nominal scale.
    Test with whitegrid style that normally shows grid."""
    import seaborn.objects as so
    import matplotlib as mpl
    original_style = mpl.rcParams["axes.grid"]
    try:
        mpl.rcParams["axes.grid"] = True
        data = pd.DataFrame({"x": [1, 2, 3], "y": ["A", "B", "C"]})
        p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(y=so.Nominal())
        fig, ax = plt.subplots()
        p.on(ax).plot()
        grid_visible = ax.yaxis.get_gridlines()[0].get_visible() if ax.yaxis.get_gridlines() else False
        plt.close(fig)
        return grid_visible
    finally:
        mpl.rcParams["axes.grid"] = original_style

def probe_06_no_limits_override():
    """O04: _finalize_figure should apply ±0.5 margin adjustment to Nominal scales when no explicit limits set.
    Test that nominal behavior doesn't interfere when user sets explicit limits."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal()).limit(x=(0.2, 2.8))
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "explicit_limit_set": True}

def probe_07_string_limits_still_work():
    """O07: Existing string-based limit handling must continue to work.
    Test with string limits that trigger the existing code path."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    # This should trigger the string-based limit handling in _finalize_figure
    p = so.Plot(data, x="x", y="y").add(so.Dot()).limit(x=("B", "C"))
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "string_limits_used": True}

def probe_08_empty_categories():
    """O01/O02/O03: Behavior with empty category list.
    Test edge case where no categories exist."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": [], "y": []})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    grid_visible = ax.xaxis.get_gridlines()[0].get_visible() if ax.xaxis.get_gridlines() else False
    plt.close(fig)
    return {"xlim": limits, "grid_visible": grid_visible, "empty_data": True}

def probe_09_single_category():
    """O01: Behavior with single category (n=1) should give limits from -0.5 to 1.5."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A"], "y": [1]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "n_categories": 1}

def probe_10_categorical_plot_preserved():
    """PRESERVE: Existing categorical plot behavior must be unchanged.
    Test traditional categorical plot (not objects interface) still works."""
    import seaborn as sns
    import matplotlib.pyplot as plt
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    fig, ax = plt.subplots()
    sns.stripplot(data=data, x="x", y="y", ax=ax)
    limits = ax.get_xlim()
    grid_visible = ax.xaxis.get_gridlines()[0].get_visible() if ax.xaxis.get_gridlines() else False
    is_inverted = ax.yaxis_inverted()
    plt.close(fig)
    return {"xlim": limits, "grid_visible": grid_visible, "y_inverted": is_inverted, "categorical_plot": True}

def probe_11_legend_nominal_preserved():
    """PRESERVE: Nominal scale behavior for non-categorical contexts (legend) must be preserved.
    Test that legend generation still works with Nominal scale."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3], "hue": ["X", "Y", "Z"]})
    p = so.Plot(data, x="x", y="y", color="hue").add(so.Dot()).scale(color=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    # Check if legend exists and has expected items
    legend = ax.get_legend()
    n_legend_items = len(legend.legendHandles) if legend else 0
    plt.close(fig)
    return {"legend_items": n_legend_items, "legend_exists": legend is not None}

def probe_12_non_coordinate_nominal_preserved():
    """PRESERVE: Nominal scale behavior for non-coordinate variables must be preserved.
    Test Nominal scale used for color/size/hue, not x/y coordinates."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": [1, 2, 3], "y": [1, 2, 3], "color": ["A", "B", "C"]})
    p = so.Plot(data, x="x", y="y", color="color").add(so.Dot()).scale(color=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    # Check basic rendering worked
    n_artists = len(ax.collections)
    plt.close(fig)
    return {"collections": n_artists, "non_coordinate_use": True}

def probe_13_x_axis_inversion_check():
    """O03: Verify x-axis is NOT inverted when Nominal scale is applied to x-axis.
    Only y-axis should be inverted."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    is_inverted = ax.xaxis_inverted()
    plt.close(fig)
    return is_inverted

def probe_14_multiple_subplots():
    """O01/O02/O03: Behavior in multiple subplots context.
    Test that nominal adjustments apply correctly in subplot contexts."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"] * 2, "y": [1, 2, 3] * 2, "col": ["X", "X", "X", "Y", "Y", "Y"]})
    p = so.Plot(data, x="x", y="y", col="col").add(so.Dot()).scale(x=so.Nominal())
    fig = p.plot()
    # Get limits from first subplot
    ax1 = fig.axes[0]
    limits1 = ax1.get_xlim()
    # Get limits from second subplot
    ax2 = fig.axes[1]
    limits2 = ax2.get_xlim()
    plt.close(fig)
    return {"subplot1_xlim": limits1, "subplot2_xlim": limits2, "n_subplots": 2}

def probe_15_nominal_with_order():
    """O01: Behavior with explicit order parameter in Nominal scale.
    Test that ±0.5 logic applies correctly when order is specified."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["C", "A", "B"], "y": [1, 2, 3]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal(order=["A", "B", "C"]))
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "order_specified": True}

def probe_16_grid_disabled_with_explicit_grid_on():
    """O02: Grid should be disabled even when user explicitly enables grid via axes methods.
    Test interaction between Nominal scale and explicit grid calls."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
    fig, ax = plt.subplots()
    # Explicitly enable grid before plotting
    ax.grid(True)
    p.on(ax).plot()
    grid_visible = ax.xaxis.get_gridlines()[0].get_visible() if ax.xaxis.get_gridlines() else False
    plt.close(fig)
    return grid_visible

def probe_17_y_axis_inversion_order():
    """O03: Verify y-axis inversion happens after other setup, not before.
    Test that inversion is applied consistently regardless of order of operations."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": [1, 2, 3], "y": ["A", "B", "C"]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(y=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    # Check limits to verify inversion direction
    ylim = ax.get_ylim()
    plt.close(fig)
    return {"ylim": ylim, "inversion_direction_correct": ylim[0] > ylim[1]}

def probe_18_nominal_with_numeric_categories():
    """O01: Behavior with numeric categories (e.g., integers as categories).
    Test that ±0.5 logic applies to numeric categorical data."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": [1, 2, 3], "y": [1, 2, 3]})
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal())
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "numeric_categories": True}

def probe_19_no_duplicate_adjustments():
    """O04: Verify _finalize_figure doesn't apply ±0.5 adjustment twice.
    Test that string-based limit handling and nominal adjustment don't conflict."""
    import seaborn.objects as so
    data = pd.DataFrame({"x": ["A", "B", "C"], "y": [1, 2, 3]})
    # This should trigger both paths - string limits and nominal scale
    p = so.Plot(data, x="x", y="y").add(so.Dot()).scale(x=so.Nominal()).limit(x=("A", "C"))
    fig, ax = plt.subplots()
    p.on(ax).plot()
    limits = ax.get_xlim()
    plt.close(fig)
    return {"xlim": limits, "both_paths_triggered": True}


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
