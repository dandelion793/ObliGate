import numpy as np
import matplotlib.pyplot as plt


def probe_01_step_density_sticky_edges():
    """O01: Check that step histogram patches have sticky_edges.y set when density=True"""
    fig, ax = plt.subplots()
    # Use deterministic data
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
    
    # Extract sticky_edges.y from the first patch (should be a Line2D)
    if patches and len(patches) > 0:
        patch = patches[0]
        # For step hist, patches is a Line2D object
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            return {'ymin': patch.sticky_edges.y[0], 'ymax': patch.sticky_edges.y[1]}
    
    return {'sticky_edges_y_set': False}


def probe_02_step_density_y_limits():
    """O02: Check y-axis limits after step histogram with density=True"""
    fig, ax = plt.subplots()
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
    
    # Get the computed y-limits
    ylim = ax.get_ylim()
    
    # Also get the actual density-scaled values that should determine limits
    # Compute what np.histogram would return for density=True
    counts, _ = np.histogram(data, bins=3, density=True)
    
    return {
        'ylim': ylim,
        'density_values_min_max': (float(np.min(counts)), float(np.max(counts))),
        'n_values': [float(x) for x in n]
    }


def probe_03_bar_density_preserved():
    """PRESERVE: bar histogram with density=True should behave identically before/after change"""
    fig, ax = plt.subplots()
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="bar")
    
    # Get y-limits and check patch properties
    ylim = ax.get_ylim()
    
    # For bar, patches should be a BarContainer
    if hasattr(patches, 'patches') and patches.patches:
        first_patch = patches.patches[0]
        has_sticky = hasattr(first_patch, 'sticky_edges') and hasattr(first_patch.sticky_edges, 'y')
        sticky_y = (first_patch.sticky_edges.y[0], first_patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'ylim': ylim,
        'sticky_y': sticky_y,
        'n_values': [float(x) for x in n]
    }


def probe_04_stepfilled_density_preserved():
    """PRESERVE: stepfilled histogram with density=True should behave identically before/after change"""
    fig, ax = plt.subplots()
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="stepfilled")
    
    ylim = ax.get_ylim()
    
    # For stepfilled, patches should be a PatchCollection or similar
    if patches and len(patches) > 0:
        first_patch = patches[0]
        has_sticky = hasattr(first_patch, 'sticky_edges') and hasattr(first_patch.sticky_edges, 'y')
        sticky_y = (first_patch.sticky_edges.y[0], first_patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'ylim': ylim,
        'sticky_y': sticky_y,
        'n_values': [float(x) for x in n]
    }


def probe_05_step_nondensity_preserved():
    """O04: step histogram with density=False should preserve existing behavior"""
    fig, ax = plt.subplots()
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n, bins, patches = ax.hist(data, bins=3, density=False, histtype="step")
    
    ylim = ax.get_ylim()
    
    # Check sticky edges for non-density case
    if patches and len(patches) > 0:
        patch = patches[0]
        has_sticky = hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y')
        sticky_y = (patch.sticky_edges.y[0], patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'ylim': ylim,
        'sticky_y': sticky_y,
        'n_values': [float(x) for x in n]
    }


def probe_06_density_calculation_unchanged():
    """O05: Verify density scaling calculation matches np.histogram exactly"""
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    
    # Compute via matplotlib's hist (which uses np.histogram internally)
    fig, ax = plt.subplots()
    n_matplotlib, bins, _ = ax.hist(data, bins=3, density=True, histtype="bar", alpha=0)
    
    # Compute directly via np.histogram
    n_numpy, _ = np.histogram(data, bins=3, density=True)
    
    return {
        'matplotlib_n': [float(x) for x in n_matplotlib],
        'numpy_n': [float(x) for x in n_numpy],
        'match': np.allclose(n_matplotlib, n_numpy)
    }


def probe_07_step_density_sticky_edges_values():
    """O06: Step histogram patches should have sticky_edges.y set to min/max of density-scaled values"""
    fig, ax = plt.subplots()
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
    
    if patches and len(patches) > 0:
        patch = patches[0]
        if hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y'):
            sticky_min, sticky_max = patch.sticky_edges.y
            density_min, density_max = float(np.min(n)), float(np.max(n))
            return {
                'sticky_min': float(sticky_min),
                'sticky_max': float(sticky_max),
                'density_min': density_min,
                'density_max': density_max,
                'sticky_matches_density': abs(sticky_min - density_min) < 1e-10 and abs(sticky_max - density_max) < 1e-10
            }
    
    return {'sticky_edges_set': False}


def probe_08_bar_vs_step_density_autoscale_identical():
    """O07: y-axis autoscaling should be identical for bar and step when density=True"""
    # Create two subplots to compare
    fig, (ax1, ax2) = plt.subplots(1, 2)
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    
    # Bar histogram
    n_bar, bins_bar, _ = ax1.hist(data, bins=3, density=True, histtype="bar")
    ylim_bar = ax1.get_ylim()
    
    # Step histogram
    n_step, bins_step, _ = ax2.hist(data, bins=3, density=True, histtype="step")
    ylim_step = ax2.get_ylim()
    
    return {
        'bar_ylim': ylim_bar,
        'step_ylim': ylim_step,
        'bar_n': [float(x) for x in n_bar],
        'step_n': [float(x) for x in n_step],
        'ylims_equal': abs(ylim_bar[0] - ylim_step[0]) < 1e-10 and abs(ylim_bar[1] - ylim_step[1]) < 1e-10
    }


def probe_09_empty_data_step_density():
    """O01,O02,O06: Edge case - empty data with step and density=True"""
    fig, ax = plt.subplots()
    data = np.array([])
    try:
        n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
        ylim = ax.get_ylim()
        
        if patches and len(patches) > 0:
            patch = patches[0]
            has_sticky = hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y')
            sticky_y = (patch.sticky_edges.y[0], patch.sticky_edges.y[1]) if has_sticky else None
        else:
            sticky_y = None
            
        return {
            'n_length': len(n),
            'ylim': ylim,
            'sticky_y': sticky_y,
            'error': None
        }
    except Exception as e:
        return {'error': str(e)}


def probe_10_single_bin_step_density():
    """O01,O02,O06: Edge case - single bin with step and density=True"""
    fig, ax = plt.subplots()
    data = np.array([1.0, 2.0, 3.0])
    n, bins, patches = ax.hist(data, bins=1, density=True, histtype="step")
    
    ylim = ax.get_ylim()
    
    if patches and len(patches) > 0:
        patch = patches[0]
        has_sticky = hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y')
        sticky_y = (patch.sticky_edges.y[0], patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'n_values': [float(x) for x in n],
        'ylim': ylim,
        'sticky_y': sticky_y,
        'bins_count': len(bins)
    }


def probe_11_large_scale_step_density():
    """O02,O07: Large scale factor to test rescaling behavior"""
    fig, ax = plt.subplots()
    # Scale data significantly
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0]) * 100.0
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
    
    ylim = ax.get_ylim()
    
    # Compute expected density range manually
    counts, _ = np.histogram(data, bins=3, density=True)
    expected_min, expected_max = float(np.min(counts)), float(np.max(counts))
    
    return {
        'ylim': ylim,
        'expected_density_range': (expected_min, expected_max),
        'n_values': [float(x) for x in n],
        'data_range': (float(np.min(data)), float(np.max(data)))
    }


def probe_12_negative_data_step_density():
    """O01,O02,O06: Negative data values with step and density=True"""
    fig, ax = plt.subplots()
    data = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
    
    ylim = ax.get_ylim()
    
    if patches and len(patches) > 0:
        patch = patches[0]
        has_sticky = hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y')
        sticky_y = (patch.sticky_edges.y[0], patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'ylim': ylim,
        'sticky_y': sticky_y,
        'n_values': [float(x) for x in n],
        'data_min_max': (float(np.min(data)), float(np.max(data)))
    }


def probe_13_barstacked_density_preserved():
    """PRESERVE: barstacked histogram with density=True should behave identically before/after change"""
    fig, ax = plt.subplots()
    # Use two datasets for barstacked
    data1 = np.array([0.0, 1.0, 2.0])
    data2 = np.array([1.0, 2.0, 3.0])
    n, bins, patches = ax.hist([data1, data2], bins=3, density=True, histtype="barstacked")
    
    ylim = ax.get_ylim()
    
    # For barstacked, patches is a BarContainer
    if hasattr(patches, 'patches') and patches.patches:
        first_patch = patches.patches[0]
        has_sticky = hasattr(first_patch, 'sticky_edges') and hasattr(first_patch.sticky_edges, 'y')
        sticky_y = (first_patch.sticky_edges.y[0], first_patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'ylim': ylim,
        'sticky_y': sticky_y,
        'n_values_length': len(n)
    }


def probe_14_step_density_with_weights():
    """O01,O02,O06: Step histogram with weights and density=True"""
    fig, ax = plt.subplots()
    data = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    weights = np.array([1.0, 2.0, 1.0, 2.0, 1.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step", weights=weights)
    
    ylim = ax.get_ylim()
    
    if patches and len(patches) > 0:
        patch = patches[0]
        has_sticky = hasattr(patch, 'sticky_edges') and hasattr(patch.sticky_edges, 'y')
        sticky_y = (patch.sticky_edges.y[0], patch.sticky_edges.y[1]) if has_sticky else None
    else:
        sticky_y = None
    
    return {
        'ylim': ylim,
        'sticky_y': sticky_y,
        'n_values': [float(x) for x in n],
        'weights_sum': float(np.sum(weights))
    }


def probe_15_step_density_log_scale():
    """O02,O07: Step histogram with density=True and log scale y-axis"""
    fig, ax = plt.subplots()
    data = np.array([0.1, 0.5, 1.0, 2.0, 5.0])
    n, bins, patches = ax.hist(data, bins=3, density=True, histtype="step")
    ax.set_yscale('log')
    
    ylim = ax.get_ylim()
    
    return {
        'ylim': ylim,
        'n_values': [float(x) for x in n],
        'has_negative': bool(np.any(n < 0))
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
