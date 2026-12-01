import numpy as np

def probe_01_top_alignment_offsets():
    """O01: _get_aligned_offsets should align top edges when align='top'"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # hd_list: [(height, descent), ...]
    # For top alignment: all boxes should have same top edge = same y-coordinate for top boundary
    # Top edge position = bottom_offset + height, so to align tops we need different bottom offsets
    hd_list = [(20, 0), (30, 0)]  # two boxes, heights 20 and 30, no descent
    height = None  # will be max(20,30) = 30
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="top")
    # With align="top": offsets should be [descent1, descent2] = [0, 0] 
    # But the top alignment logic in current code uses the "left/top" branch which returns [d for h,d in hd_list]
    return offsets

def probe_02_bottom_alignment_offsets():
    """O02: _get_aligned_offsets should align bottom edges when align='bottom'"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # For bottom alignment: all boxes should have same bottom edge = same y-coordinate for bottom boundary
    # Bottom edge position = bottom_offset, so to align bottoms we need same offsets
    hd_list = [(20, 0), (30, 0)]
    height = None  # will be 30
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="bottom")
    # Current code for "right/bottom": [height - h + d for h,d in hd_list] = [30-20+0, 30-30+0] = [10, 0]
    # After fix, should be [0, 0] for bottom alignment
    return offsets

def probe_03_baseline_alignment_offsets():
    """O03: _get_aligned_offsets preserves baseline alignment behavior"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # Baseline alignment should compute height_descent = max(h-d) and descent = max(d)
    hd_list = [(20, 5), (30, 10)]  # heights with descents
    _, descent, offsets = _get_aligned_offsets(hd_list, None, align="baseline")
    # height_descent = max(20-5, 30-10) = max(15,20) = 20
    # descent = max(5,10) = 10
    # height = 20 + 10 = 30
    # offsets = [0, 0] (all zeros)
    return {"descent": descent, "offsets": offsets}

def probe_04_center_alignment_offsets():
    """O03: _get_aligned_offsets preserves center alignment behavior"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(20, 0), (30, 0)]
    height = 30
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="center")
    # offsets = [(height-h)*.5 + d for h,d in hd_list] = [(30-20)*.5+0, (30-30)*.5+0] = [5.0, 0.0]
    return offsets

def probe_05_left_alignment_offsets():
    """O03: _get_aligned_offsets preserves left alignment behavior (used by VPacker)"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # Left alignment is used by VPacker for horizontal alignment
    hd_list = [(20, 0), (30, 0)]  # (height, xdescent) - for VPacker, these are widths and xdescents
    _, _, offsets = _get_aligned_offsets(hd_list, None, align="left")
    # Should be [d for h,d in hd_list] = [0, 0]
    return offsets

def probe_06_right_alignment_offsets():
    """O03: _get_aligned_offsets preserves right alignment behavior (used by VPacker)"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # Right alignment is used by VPacker for horizontal alignment
    hd_list = [(20, 0), (30, 0)]
    height = 30
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="right")
    # Should be [height - h + d for h,d in hd_list] = [30-20+0, 30-30+0] = [10, 0]
    return offsets

def probe_07_top_vs_bottom_symmetry():
    """O01,O02: Compare top and bottom alignment results for symmetry"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(10, 0), (20, 0), (15, 0)]
    height = 20
    _, _, top_offsets = _get_aligned_offsets(hd_list, height, align="top")
    _, _, bottom_offsets = _get_aligned_offsets(hd_list, height, align="bottom")
    # In current buggy code: top gives [0,0,0], bottom gives [10,0,5]
    # After fix: top should give [10,0,5], bottom should give [0,0,0] (symmetric)
    return {"top": top_offsets, "bottom": bottom_offsets}

def probe_08_empty_hd_list():
    """PRESERVE: _get_aligned_offsets handles empty hd_list gracefully"""
    from matplotlib.offsetbox import _get_aligned_offsets
    try:
        _, _, offsets = _get_aligned_offsets([], None, align="top")
        return {"success": True, "offsets": offsets}
    except Exception as e:
        return {"success": False, "error": type(e).__name__}

def probe_09_single_item_hd_list():
    """PRESERVE: _get_aligned_offsets handles single-item hd_list"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(25, 3)]
    _, _, offsets = _get_aligned_offsets(hd_list, None, align="top")
    return {"offsets": offsets, "length": len(offsets)}

def probe_10_align_none_handling():
    """PRESERVE: _get_aligned_offsets handles invalid align values"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(20, 0)]
    try:
        _get_aligned_offsets(hd_list, None, align="invalid")
        return {"error": "none"}
    except ValueError as e:
        return {"error": "ValueError", "message": str(e)}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_11_top_with_descent():
    """O01: _get_aligned_offsets top alignment with non-zero descents"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # hd_list elements are (height, descent) where descent is how far below baseline
    # For top alignment, we want top edges aligned, so positions should account for descent
    hd_list = [(20, 5), (30, 10)]
    height = None  # will be 30
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="top")
    # Current code returns [5, 10] (the descents), but top alignment should position so tops align
    # Top position = offset + height, so to align tops: offset1 + 20 = offset2 + 30 => offset1 = offset2 + 10
    # So offsets should be [10, 0] or similar, not [5, 10]
    return offsets

def probe_12_bottom_with_descent():
    """O02: _get_aligned_offsets bottom alignment with non-zero descents"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(20, 5), (30, 10)]
    height = None  # will be 30
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="bottom")
    # Bottom position = offset, so to align bottoms: offset1 = offset2
    # Should return [0, 0] or same value for both
    return offsets

def probe_13_hpacer_top_alignment():
    """O04: HPacker with align='top' produces expected alignment"""
    # Since we can't render without matplotlib backend setup, we test the internal method call pattern
    # HPacker uses _get_aligned_offsets with height/descent data for vertical alignment
    from matplotlib.offsetbox import _get_aligned_offsets
    # Simulate what HPacker would pass: children heights and descents
    # For HPacker, alignment is vertical, so we use height/descent pairs
    hd_list = [(10, 0), (20, 0), (15, 0)]  # three children with heights
    height = 20
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="top")
    # For top-aligned HPacker, the top edges should align, meaning the y-offsets should position
    # each child so their top edges are at the same y coordinate
    return {"align": "top", "offsets": offsets, "height": height}

def probe_14_hpacer_bottom_alignment():
    """O04: HPacker with align='bottom' produces expected alignment"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(10, 0), (20, 0), (15, 0)]
    height = 20
    _, _, offsets = _get_aligned_offsets(hd_list, height, align="bottom")
    return {"align": "bottom", "offsets": offsets, "height": height}

def probe_15_vpacer_left_alignment():
    """O05: VPacker with align='left' (horizontal alignment) works correctly"""
    from matplotlib.offsetbox import _get_aligned_offsets
    # VPacker uses the same function but for horizontal alignment, so (width, xdescent) pairs
    wd_list = [(10, 0), (20, 0), (15, 0)]  # widths and xdescents
    width = 20
    _, _, offsets = _get_aligned_offsets(wd_list, width, align="left")
    return {"align": "left", "offsets": offsets, "width": width}

def probe_16_vpacer_right_alignment():
    """O05: VPacker with align='right' (horizontal alignment) works correctly"""
    from matplotlib.offsetbox import _get_aligned_offsets
    wd_list = [(10, 0), (20, 0), (15, 0)]
    width = 20
    _, _, offsets = _get_aligned_offsets(wd_list, width, align="right")
    return {"align": "right", "offsets": offsets, "width": width}

def probe_17_align_parameter_validation():
    """PRESERVE: _get_aligned_offsets validates align parameter correctly"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(10, 0)]
    try:
        _get_aligned_offsets(hd_list, None, align="TOP")  # uppercase should fail
        return {"valid": False, "reason": "uppercase_allowed"}
    except ValueError:
        return {"valid": True, "reason": "validation_works"}
    except Exception as e:
        return {"valid": False, "reason": type(e).__name__}

def probe_18_height_none_calculation():
    """PRESERVE: _get_aligned_offsets correctly calculates height when None"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(15, 2), (10, 5), (20, 1)]
    height, _, _ = _get_aligned_offsets(hd_list, None, align="top")
    # Should be max(15,10,20) = 20
    return height

def probe_19_descent_preservation():
    """PRESERVE: _get_aligned_offsets preserves descent calculation for baseline"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(15, 3), (10, 7), (20, 2)]
    _, descent, _ = _get_aligned_offsets(hd_list, None, align="baseline")
    # descent should be max(3,7,2) = 7
    return descent

def probe_20_mixed_alignment_scenarios():
    """O01,O02,O03: Comprehensive test of multiple alignments on same data"""
    from matplotlib.offsetbox import _get_aligned_offsets
    hd_list = [(12, 1), (18, 3), (15, 2)]
    results = {}
    for align in ["top", "bottom", "baseline", "center", "left", "right"]:
        try:
            height, descent, offsets = _get_aligned_offsets(hd_list, None, align=align)
            results[align] = {"height": height, "descent": descent, "offsets": list(offsets)}
        except Exception as e:
            results[align] = {"error": type(e).__name__}
    return results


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
