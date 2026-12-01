import numpy as np
import matplotlib.pyplot as plt


def probe_01_step_density_sticky_edges():
    """O01: Check if step histogram patches have sticky_edges.y set to density-scaled values when density=True.
    This probes whether sticky edges are properly set for step histograms with density=True.
    """
    # Create test data with known density scaling behavior
    np.random.seed(42)
    data = np.random.randn(1000) * 1.5
    
    fig, ax = plt.subplots()
    # Use histtype='step' with density=True
    n, bins, patches = ax.hist(data, bins=20, density=True, histtype="step")
    
    # Extract sticky edges from patches
    sticky_y_values = []
    for patch in patches:
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_y_values.extend(patch.sticky_edges.y)
    
    plt.close(fig)
    return sorted(sticky_y_values)


def probe_02_step_density_autoscale_limits():
    """O02: Check y-axis limits for step histogram with density=True vs bar histogram with same parameters.
    O07: Verify y-axis autoscaling works identically for step and bar when density=True.
    """
    np.random.seed(42)
    data = np.random.randn(1000) * 1.2
    
    fig, (ax_bar, ax_step) = plt.subplots(1, 2, figsize=(10, 4))
    
    # Bar histogram
    ax_bar.hist(data, bins=50, density=True, histtype="bar")
    bar_ylim = ax_bar.get_ylim()
    
    # Step histogram
    ax_step.hist(data, bins=50, density=True, histtype="step")
    step_ylim = ax_step.get_ylim()
    
    plt.close(fig)
    return {
        'bar_ylim': bar_ylim,
        'step_ylim': step_ylim,
        'bar_max': bar_ylim[1],
        'step_max': step_ylim[1],
        'ratio': step_ylim[1] / bar_ylim[1] if bar_ylim[1] != 0 else float('inf')
    }


def probe_03_bar_density_preserve():
    """PRESERVE: Verify bar histogram behavior with density=True is unchanged.
    O03: Preserve existing behavior for histtype='bar' when density=True.
    """
    np.random.seed(42)
    data = np.random.randn(1000)
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=30, density=True, histtype="bar")
    
    # Get the maximum density value from np.histogram for comparison
    n_ref, _ = np.histogram(data, bins=30, density=True)
    
    # Check patch properties
    patch_heights = []
    for patch in patches:
        if hasattr(patch, 'get_height'):
            patch_heights.append(patch.get_height())
    
    plt.close(fig)
    return {
        'n_max': float(np.max(n_ref)),
        'patch_heights_max': float(max(patch_heights)) if patch_heights else None,
        'n_length': len(n),
        'bins_length': len(bins)
    }


def probe_04_step_no_density_preserve():
    """PRESERVE: Verify step histogram behavior with density=False is unchanged.
    O04: Preserve existing behavior for histtype='step' when density=False.
    """
    np.random.seed(42)
    data = np.random.randn(1000)
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=30, density=False, histtype="step")
    
    # For density=False, the sum should be approximately len(data)
    expected_sum = len(data)
    actual_sum = np.sum(n * np.diff(bins))
    
    plt.close(fig)
    return {
        'n_sum_times_bin_width': float(actual_sum),
        'expected_sum': expected_sum,
        'n_max': float(np.max(n)),
        'n_length': len(n)
    }


def probe_05_stepfilled_density_preserve():
    """PRESERVE: Verify stepfilled histogram behavior with density=True is unchanged.
    O03: Preserve existing behavior for histtype='stepfilled' when density=True.
    """
    np.random.seed(42)
    data = np.random.randn(1000)
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=30, density=True, histtype="stepfilled")
    
    # Get the maximum density value from np.histogram for comparison
    n_ref, _ = np.histogram(data, bins=30, density=True)
    
    plt.close(fig)
    return {
        'n_max': float(np.max(n_ref)),
        'n_length': len(n),
        'bins_length': len(bins),
        'patch_count': len(patches)
    }


def probe_06_barstacked_density_preserve():
    """PRESERVE: Verify barstacked histogram behavior with density=True is unchanged.
    O03: Preserve existing behavior for histtype='barstacked' when density=True.
    """
    np.random.seed(42)
    data1 = np.random.randn(500)
    data2 = np.random.randn(500) + 1
    
    fig, ax = plt.subplots()
    # barstacked requires multiple datasets
    n, bins, patches = ax.hist([data1, data2], bins=30, density=True, histtype="barstacked")
    
    plt.close(fig)
    return {
        'n_shape': n.shape if hasattr(n, 'shape') else len(n),
        'bins_length': len(bins),
        'patch_count': len(patches)
    }


def probe_07_step_density_scaling_correctness():
    """O05: Verify density scaling calculation uses np.histogram unchanged for step histograms.
    Also checks O06: sticky_edges.y set to min/max of density-scaled values.
    """
    np.random.seed(42)
    data = np.random.randn(1000) * 2.0
    
    # Reference np.histogram result
    n_ref, bins_ref = np.histogram(data, bins=40, density=True)
    
    fig, ax = plt.subplots()
    n_hist, bins_hist, patches = ax.hist(data, bins=40, density=True, histtype="step")
    
    # Extract sticky edges
    sticky_y = []
    for patch in patches:
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_y.extend(patch.sticky_edges.y)
    
    plt.close(fig)
    
    return {
        'ref_n_max': float(np.max(n_ref)),
        'ref_n_min': float(np.min(n_ref)),
        'hist_n_max': float(np.max(n_hist)),
        'hist_n_min': float(np.min(n_hist)),
        'sticky_y_min': float(min(sticky_y)) if sticky_y else None,
        'sticky_y_max': float(max(sticky_y)) if sticky_y else None,
        'n_match': np.allclose(n_ref, n_hist, atol=1e-10)
    }


def probe_08_step_density_empty_data():
    """O01, O02, O04: Test edge case with empty data array.
    This tests robustness and whether different patches handle edge cases differently.
    """
    data = np.array([])
    
    fig, ax = plt.subplots()
    try:
        n, bins, patches = ax.hist(data, bins=10, density=True, histtype="step")
        has_patches = len(patches) > 0
        ylim = ax.get_ylim()
    except Exception as e:
        has_patches = False
        ylim = str(type(e).__name__)
    finally:
        plt.close(fig)
    
    return {
        'has_patches': has_patches,
        'ylim': ylim
    }


def probe_09_step_density_single_bin():
    """O01, O02: Test with single bin to check boundary behavior.
    Different patches may handle minimal cases differently.
    """
    np.random.seed(42)
    data = np.random.randn(100)
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=1, density=True, histtype="step")
    
    # Check sticky edges
    sticky_y = []
    for patch in patches:
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_y.extend(patch.sticky_edges.y)
    
    ylim = ax.get_ylim()
    plt.close(fig)
    
    return {
        'n_value': float(n[0]) if len(n) > 0 else None,
        'bins_count': len(bins),
        'sticky_y_count': len(sticky_y),
        'ylim': ylim
    }


def probe_10_step_density_large_scale():
    """O02, O07: Test with large scale factor to stress the density scaling and autoscaling.
    This highlights differences in how patches handle extreme scaling.
    """
    np.random.seed(42)
    # Large scale factor that should produce very small density values
    data = np.random.randn(1000) * 1000.0
    
    fig, (ax_bar, ax_step) = plt.subplots(1, 2, figsize=(10, 4))
    
    ax_bar.hist(data, bins=50, density=True, histtype="bar")
    bar_ylim = ax_bar.get_ylim()
    
    ax_step.hist(data, bins=50, density=True, histtype="step")
    step_ylim = ax_step.get_ylim()
    
    plt.close(fig)
    
    return {
        'bar_ylim_ratio': bar_ylim[1] / bar_ylim[0] if bar_ylim[0] != 0 else float('inf'),
        'step_ylim_ratio': step_ylim[1] / step_ylim[0] if step_ylim[0] != 0 else float('inf'),
        'bar_max': bar_ylim[1],
        'step_max': step_ylim[1]
    }


def probe_11_step_density_negative_data():
    """O01, O02: Test with negative-only data to check if sticky edges handle negative densities correctly.
    Some patches might incorrectly assume baseline is always 0.
    """
    np.random.seed(42)
    data = np.random.randn(1000) - 10.0  # Shift to negative range
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=30, density=True, histtype="step")
    
    # Check sticky edges
    sticky_y = []
    for patch in patches:
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_y.extend(patch.sticky_edges.y)
    
    ylim = ax.get_ylim()
    plt.close(fig)
    
    return {
        'data_min': float(np.min(data)),
        'data_max': float(np.max(data)),
        'n_min': float(np.min(n)) if len(n) > 0 else None,
        'n_max': float(np.max(n)) if len(n) > 0 else None,
        'sticky_y': sorted(sticky_y),
        'ylim': ylim
    }


def probe_12_step_density_custom_bottom():
    """O01, O02: Test with custom bottom parameter to see if sticky edges respect it.
    This tests whether patches correctly use the bottom parameter for sticky edges.
    """
    np.random.seed(42)
    data = np.random.randn(1000)
    
    fig, ax = plt.subplots()
    # Note: hist doesn't have bottom parameter, but step histograms internally use bottom
    # We'll test by checking if sticky edges include non-zero values when appropriate
    n, bins, patches = ax.hist(data, bins=30, density=True, histtype="step", bottom=0.1)
    
    # Check sticky edges
    sticky_y = []
    for patch in patches:
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_y.extend(patch.sticky_edges.y)
    
    ylim = ax.get_ylim()
    plt.close(fig)
    
    return {
        'sticky_y_contains_0p1': any(abs(y - 0.1) < 1e-10 for y in sticky_y),
        'sticky_y': sorted(sticky_y),
        'ylim': ylim
    }


def probe_13_step_density_multiple_datasets():
    """O02, O07: Test with multiple datasets to see if autoscaling is consistent across patches.
    Different patches may handle multi-dataset step histograms differently.
    """
    np.random.seed(42)
    data1 = np.random.randn(500)
    data2 = np.random.randn(500) + 2
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    
    # Single dataset
    ax1.hist(data1, bins=30, density=True, histtype="step")
    single_ylim = ax1.get_ylim()
    
    # Multiple datasets
    ax2.hist([data1, data2], bins=30, density=True, histtype="step")
    multi_ylim = ax2.get_ylim()
    
    plt.close(fig)
    
    return {
        'single_ylim': single_ylim,
        'multi_ylim': multi_ylim,
        'single_max': single_ylim[1],
        'multi_max': multi_ylim[1]
    }


def probe_14_step_density_tiny_bins():
    """O01, O02: Test with very few bins (2) to stress the step polygon construction.
    This is a boundary case where different patches may behave differently.
    """
    np.random.seed(42)
    data = np.random.randn(1000)
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=2, density=True, histtype="step")
    
    # Check number of patches and their properties
    patch_info = []
    for i, patch in enumerate(patches):
        if hasattr(patch, 'get_path'):
            path = patch.get_path()
            vertices = path.vertices
            patch_info.append({
                'vertices_count': len(vertices),
                'y_min': float(np.min(vertices[:, 1])),
                'y_max': float(np.max(vertices[:, 1]))
            })
    
    ylim = ax.get_ylim()
    plt.close(fig)
    
    return {
        'bins_count': len(bins),
        'n_count': len(n),
        'patch_count': len(patches),
        'patch_info': patch_info,
        'ylim': ylim
    }


def probe_15_step_density_high_precision():
    """O05, O06: Test precision of density scaling and sticky edges with high-precision data.
    This catches issues where patches might use approximate calculations.
    """
    np.random.seed(42)
    # Use high-precision floating point
    data = np.random.randn(100).astype(np.float64) * 1.000000001
    
    fig, ax = plt.subplots()
    n, bins, patches = ax.hist(data, bins=10, density=True, histtype="step")
    
    # Reference calculation
    n_ref, bins_ref = np.histogram(data, bins=10, density=True)
    
    # Sticky edges
    sticky_y = []
    for patch in patches:
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_y.extend(patch.sticky_edges.y)
    
    plt.close(fig)
    
    return {
        'n_matches_ref': np.allclose(n, n_ref, atol=1e-15),
        'n_sum': float(np.sum(n * np.diff(bins))),
        'sticky_y_count': len(sticky_y),
        'n_max_diff': float(np.max(np.abs(n - n_ref))) if len(n) == len(n_ref) else None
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
