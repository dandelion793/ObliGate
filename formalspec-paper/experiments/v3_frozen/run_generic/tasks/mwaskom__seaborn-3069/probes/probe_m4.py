import io
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from seaborn._core.scales import Nominal
from seaborn._core.plot import Plot
from seaborn._core.properties import Property


def probe_01_nominal_setup_x_axis_margin():
    """O01: Nominal._setup configures matplotlib scale to draw from -0.5 to n+0.5 on categorical axis"""
    # Create nominal scale with categorical data
    data = pd.Series(["a", "b", "c"])
    prop = Property()
    # We need to create a mock axis to observe setup behavior
    fig, ax = plt.subplots()
    # Use PseudoAxis-like behavior by creating a dummy axis with known view interval
    # Since we can't easily inspect the internal mpl_scale setup without rendering,
    # we observe the axis limits after setup and finalize_figure
    try:
        nominal = Nominal()
        # This will trigger _setup but we need to capture the effect
        # Instead, we'll use the full plot pipeline to observe final axis limits
        plot = Plot(data, x="data").add("point").scale(x=nominal)
        # Render to get actual axis state
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close(fig)
        return {"xlim": xlim, "n_categories": len(data.unique())}
    except Exception as e:
        plt.close(fig)
        raise e


def probe_02_nominal_setup_y_axis_margin():
    """O01: Nominal._setup configures matplotlib scale to draw from -0.5 to n+0.5 on y categorical axis"""
    data = pd.Series(["a", "b", "c"])
    try:
        plot = Plot(data, y="data").add("point").scale(y=Nominal())
        ax_obj = plot.plot()
        ylim = ax_obj.get_ylim()
        plt.close()
        return {"ylim": ylim, "n_categories": len(data.unique())}
    except Exception as e:
        plt.close()
        raise e


def probe_03_nominal_grid_disabled_x():
    """O02: Nominal._setup disables grid lines on x-axis where applied"""
    data = pd.Series(["a", "b", "c"])
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        grid_visible = ax_obj.xaxis.get_gridlines()[0].get_visible() if ax_obj.xaxis.get_gridlines() else False
        plt.close()
        return {"x_grid_visible": grid_visible}
    except Exception as e:
        plt.close()
        raise e


def probe_04_nominal_grid_disabled_y():
    """O02: Nominal._setup disables grid lines on y-axis where applied"""
    data = pd.Series(["a", "b", "c"])
    try:
        plot = Plot(data, y="data").add("point").scale(y=Nominal())
        ax_obj = plot.plot()
        grid_visible = ax_obj.yaxis.get_gridlines()[0].get_visible() if ax_obj.yaxis.get_gridlines() else False
        plt.close()
        return {"y_grid_visible": grid_visible}
    except Exception as e:
        plt.close()
        raise e


def probe_05_nominal_y_axis_inverted():
    """O03: Nominal._setup inverts y-axis when applied to y-axis"""
    data = pd.Series(["a", "b", "c"])
    try:
        plot = Plot(data, y="data").add("point").scale(y=Nominal())
        ax_obj = plot.plot()
        is_inverted = ax_obj.yaxis_inverted()
        plt.close()
        return {"y_inverted": is_inverted}
    except Exception as e:
        plt.close()
        raise e


def probe_06_nominal_x_axis_not_inverted():
    """O03: Nominal._setup does NOT invert x-axis when applied to x-axis"""
    data = pd.Series(["a", "b", "c"])
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        is_inverted = ax_obj.xaxis_inverted()
        plt.close()
        return {"x_inverted": is_inverted}
    except Exception as e:
        plt.close()
        raise e


def probe_07_finalize_figure_nominal_margin_applied():
    """O04: Plotter._finalize_figure applies ±0.5 margin adjustment to Nominal scales"""
    # Test that finalize_figure logic handles Nominal scales like string-based limits
    data = pd.Series(["a", "b", "c"])
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        n = len(data.unique())
        expected_min = -0.5
        expected_max = n - 0.5
        plt.close()
        return {
            "xlim": xlim,
            "expected_range": (expected_min, expected_max),
            "n_categories": n
        }
    except Exception as e:
        plt.close()
        raise e


def probe_08_finalize_figure_string_limits_still_work():
    """O07: Existing string-based limit handling in _finalize_figure continues to work"""
    # Test that non-Nominal string handling still works (e.g., direct string limits)
    data = pd.Series(["a", "b", "c"])
    try:
        # Use explicit string limits to test existing path
        plot = Plot(data, x="data").add("point").limit(x=("a", "c"))
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close()
        return {"string_limit_xlim": xlim}
    except Exception as e:
        plt.close()
        raise e


def probe_09_nominal_non_coordinate_preserved():
    """PRESERVE: Nominal scale behavior for non-categorical contexts (legend) preserved"""
    # Test Nominal used in legend context (not coordinate) preserves behavior
    data = pd.Series(["a", "b", "c"])
    try:
        # Use Nominal in color scale (non-coordinate) to check legend behavior
        plot = Plot(data, x="data", color="data").add("point").scale(color=Nominal())
        ax_obj = plot.plot()
        # Check if legend exists and has expected items
        legend = ax_obj.get_legend()
        legend_items = len(legend.legendHandles) if legend else 0
        plt.close()
        return {"legend_items": legend_items, "n_categories": len(data.unique())}
    except Exception as e:
        plt.close()
        raise e


def probe_10_nominal_empty_data():
    """O01/O02/O03: Nominal._setup handles empty data gracefully"""
    data = pd.Series([], dtype="object")
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        x_grid = ax_obj.xaxis.get_gridlines()[0].get_visible() if ax_obj.xaxis.get_gridlines() else False
        plt.close()
        return {"empty_xlim": xlim, "empty_x_grid": x_grid}
    except Exception as e:
        plt.close()
        raise e


def probe_11_nominal_single_category():
    """O01: Nominal._setup with single category produces -0.5 to 0.5 range"""
    data = pd.Series(["a"])
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close()
        return {"single_cat_xlim": xlim}
    except Exception as e:
        plt.close()
        raise e


def probe_12_nominal_with_order_parameter():
    """O01: Nominal._setup respects explicit order parameter for margin calculation"""
    data = pd.Series(["c", "a", "b"])
    order = ["a", "b", "c"]
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal(order=order))
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close()
        return {"ordered_xlim": xlim, "order_length": len(order)}
    except Exception as e:
        plt.close()
        raise e


def probe_13_categorical_plot_behavior_preserved():
    """PRESERVE: Existing categorical plot behavior (grid disable, y-invert) unchanged"""
    # Since we can't directly import seaborn.categorical in this context,
    # we simulate the key behavior by checking that categorical plots still work
    # We'll use the fact that categorical plots use string-based axes internally
    data = pd.DataFrame({"x": ["a", "b", "c"], "y": [1, 2, 3]})
    try:
        # This tests the existing categorical behavior path
        plot = Plot(data, x="x", y="y").add("bar")
        ax_obj = plot.plot()
        # Check y-axis inversion (categorical plots invert y)
        y_inverted = ax_obj.yaxis_inverted()
        # Check grid disabled
        y_grid = ax_obj.yaxis.get_gridlines()[0].get_visible() if ax_obj.yaxis.get_gridlines() else False
        plt.close()
        return {"cat_y_inverted": y_inverted, "cat_y_grid": y_grid}
    except Exception as e:
        plt.close()
        raise e


def probe_14_nominal_on_both_axes():
    """O01/O02/O03: Nominal scale applied to both axes behaves consistently"""
    data = pd.DataFrame({"x": ["a", "b"], "y": ["c", "d"]})
    try:
        plot = Plot(data, x="x", y="y").add("point").scale(x=Nominal(), y=Nominal())
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        ylim = ax_obj.get_ylim()
        x_grid = ax_obj.xaxis.get_gridlines()[0].get_visible() if ax_obj.xaxis.get_gridlines() else False
        y_grid = ax_obj.yaxis.get_gridlines()[0].get_visible() if ax_obj.yaxis.get_gridlines() else False
        y_inverted = ax_obj.yaxis_inverted()
        plt.close()
        return {
            "both_axes_xlim": xlim,
            "both_axes_ylim": ylim,
            "both_axes_x_grid": x_grid,
            "both_axes_y_grid": y_grid,
            "both_axes_y_inverted": y_inverted
        }
    except Exception as e:
        plt.close()
        raise e


def probe_15_nominal_with_numeric_data():
    """PRESERVE: Nominal scale behavior with numeric data (non-categorical context) preserved"""
    # Test Nominal with numeric data to ensure it doesn't break non-categorical usage
    data = pd.Series([1, 2, 3])
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close()
        return {"numeric_data_xlim": xlim}
    except Exception as e:
        plt.close()
        raise e


def probe_16_nominal_none_values():
    """O01/O02/O03: Nominal._setup handles None values in data"""
    data = pd.Series(["a", None, "b"])
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close()
        return {"none_values_xlim": xlim}
    except Exception as e:
        plt.close()
        raise e


def probe_17_finalize_figure_mixed_scales():
    """O04/O07: _finalize_figure handles mixed Nominal and non-Nominal scales correctly"""
    data = pd.DataFrame({"x": ["a", "b"], "y": [1, 2]})
    try:
        plot = Plot(data, x="x", y="y").add("point").scale(x=Nominal(), y=None)
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        ylim = ax_obj.get_ylim()
        plt.close()
        return {"mixed_xlim": xlim, "mixed_ylim": ylim}
    except Exception as e:
        plt.close()
        raise e


def probe_18_nominal_with_custom_order():
    """O01: Nominal._setup with custom order respects the order for margin calculation"""
    data = pd.Series(["z", "x", "y"])
    order = ["x", "y", "z"]
    try:
        plot = Plot(data, x="data").add("point").scale(x=Nominal(order=order))
        ax_obj = plot.plot()
        xlim = ax_obj.get_xlim()
        plt.close()
        return {"custom_order_xlim": xlim, "order": order}
    except Exception as e:
        plt.close()
        raise e


def probe_19_nominal_inverted_y_with_custom_order():
    """O03: Nominal y-axis inversion works with custom order"""
    data = pd.Series(["z", "x", "y"])
    order = ["x", "y", "z"]
    try:
        plot = Plot(data, y="data").add("point").scale(y=Nominal(order=order))
        ax_obj = plot.plot()
        ylim = ax_obj.get_ylim()
        y_inverted = ax_obj.yaxis_inverted()
        plt.close()
        return {"custom_order_ylim": ylim, "y_inverted": y_inverted}
    except Exception as e:
        plt.close()
        raise e


def probe_20_nominal_grid_off_but_theme_override():
    """O02: Grid disabling respects theme override (test preservation of theme control)"""
    # Test that grid can be forced on via theme even with Nominal scale
    data = pd.Series(["a", "b"])
    try:
        # This tests that the implementation allows theme-based grid control
        plot = Plot(data, x="data").add("point").scale(x=Nominal())
        # We can't easily test theme override in isolation, so check base behavior
        ax_obj = plot.plot()
        x_grid = ax_obj.xaxis.get_gridlines()[0].get_visible() if ax_obj.xaxis.get_gridlines() else False
        plt.close()
        return {"base_nominal_x_grid": x_grid}
    except Exception as e:
        plt.close()
        raise e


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
