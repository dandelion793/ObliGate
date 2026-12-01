import matplotlib.pyplot as plt
from matplotlib.offsetbox import DrawingArea, HPacker, VPacker, _get_aligned_offsets
from matplotlib.patches import Rectangle


def probe_01_top_alignment():
    """O01: _get_aligned_offsets should align top edges when align='top' with height/descent data.
    Uses direct function call with simple test case to observe offset behavior.
    """
    # Two boxes: (height, descent) pairs - same descent for simplicity
    hd_list = [(20, 0), (30, 0)]
    height, descent, offsets = _get_aligned_offsets(hd_list, None, "top")
    # For top alignment: both boxes should have same top position = offset + height
    # With descent=0 and height=None, height becomes max(20,30)=30
    # So box1: offset1 + 20 should equal box2: offset2 + 30 = 30 (since top should be at y=30)
    # Thus offset1 = 10, offset2 = 0
    return {"height": height, "descent": descent, "offsets": offsets}


def probe_02_bottom_alignment():
    """O02: _get_aligned_offsets should align bottom edges when align='bottom' with height/descent data.
    Uses direct function call with simple test case to observe offset behavior.
    """
    # Two boxes: (height, descent) pairs - same descent for simplicity
    hd_list = [(20, 0), (30, 0)]
    height, descent, offsets = _get_aligned_offsets(hd_list, None, "bottom")
    # For bottom alignment: both boxes should have same bottom position = offset
    # With descent=0 and height=None, height becomes max(20,30)=30
    # So both offsets should be 0 (bottoms at y=0)
    return {"height": height, "descent": descent, "offsets": offsets}


def probe_03_baseline_preserve():
    """PRESERVE: _get_aligned_offsets should preserve existing behavior for align='baseline'.
    This is existing behavior that must not change.
    """
    hd_list = [(20, 5), (30, 10)]  # different descents
    height, descent, offsets = _get_aligned_offsets(hd_list, None, "baseline")
    return {"height": height, "descent": descent, "offsets": offsets}


def probe_04_center_preserve():
    """PRESERVE: _get_aligned_offsets should preserve existing behavior for align='center'.
    This is existing behavior that must not change.
    """
    hd_list = [(20, 0), (30, 0)]
    height, descent, offsets = _get_aligned_offsets(hd_list, None, "center")
    return {"height": height, "descent": descent, "offsets": offsets}


def probe_05_left_right_preserve():
    """PRESERVE: _get_aligned_offsets should preserve existing behavior for align='left'/'right'.
    These are used by VPacker and must not change.
    """
    hd_list = [(20, 0), (30, 0)]
    left_result = _get_aligned_offsets(hd_list, None, "left")
    right_result = _get_aligned_offsets(hd_list, None, "right")
    return {"left": left_result, "right": right_result}


def probe_06_hpacker_top():
    """O04: HPacker should show top-aligned children when align='top'.
    Uses HPacker with two different-height DrawingAreas to observe vertical alignment.
    """
    da1 = DrawingArea(10, 20)
    rect1 = Rectangle((0, 0), 10, 20)
    da1.add_artist(rect1)

    da2 = DrawingArea(10, 30)
    rect2 = Rectangle((0, 0), 10, 30)
    da2.add_artist(rect2)

    packer = HPacker(children=[da1, da2], pad=0, sep=0, align="top")
    
    # Get renderer for extent calculation
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        # Offsets are (x, y) for each child - we care about y offsets
        y_offsets = [oy for ox, oy in offsets]
        return {"width": w, "height": h, "y_offsets": y_offsets}
    finally:
        plt.close()


def probe_07_hpacker_bottom():
    """O04: HPacker should show bottom-aligned children when align='bottom'.
    Uses HPacker with two different-height DrawingAreas to observe vertical alignment.
    """
    da1 = DrawingArea(10, 20)
    rect1 = Rectangle((0, 0), 10, 20)
    da1.add_artist(rect1)

    da2 = DrawingArea(10, 30)
    rect2 = Rectangle((0, 0), 10, 30)
    da2.add_artist(rect2)

    packer = HPacker(children=[da1, da2], pad=0, sep=0, align="bottom")
    
    # Get renderer for extent calculation
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        # Offsets are (x, y) for each child - we care about y offsets
        y_offsets = [oy for ox, oy in offsets]
        return {"width": w, "height": h, "y_offsets": y_offsets}
    finally:
        plt.close()


def probe_08_vpacker_left():
    """O05: VPacker should continue to work correctly with left/right alignment.
    Uses VPacker with horizontal alignment options to ensure no regression.
    """
    da1 = DrawingArea(20, 10)
    rect1 = Rectangle((0, 0), 20, 10)
    da1.add_artist(rect1)

    da2 = DrawingArea(30, 10)
    rect2 = Rectangle((0, 0), 30, 10)
    da2.add_artist(rect2)

    packer = VPacker(children=[da1, da2], pad=0, sep=0, align="left")
    
    # Get renderer for extent calculation
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        # Offsets are (x, y) for each child - we care about x offsets for horizontal alignment
        x_offsets = [ox for ox, oy in offsets]
        return {"width": w, "height": h, "x_offsets": x_offsets}
    finally:
        plt.close()


def probe_09_vpacker_right():
    """O05: VPacker should continue to work correctly with left/right alignment.
    Uses VPacker with horizontal alignment options to ensure no regression.
    """
    da1 = DrawingArea(20, 10)
    rect1 = Rectangle((0, 0), 20, 10)
    da1.add_artist(rect1)

    da2 = DrawingArea(30, 10)
    rect2 = Rectangle((0, 0), 30, 10)
    da2.add_artist(rect2)

    packer = VPacker(children=[da1, da2], pad=0, sep=0, align="right")
    
    # Get renderer for extent calculation
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        # Offsets are (x, y) for each child - we care about x offsets for horizontal alignment
        x_offsets = [ox for ox, oy in offsets]
        return {"width": w, "height": h, "x_offsets": x_offsets}
    finally:
        plt.close()


def probe_10_hpacker_top_vs_bottom_difference():
    """O01 vs O02 [C vs D]: Different patches swap top/bottom logic in _get_aligned_offsets.
    This probe reveals the difference by comparing top and bottom alignment results.
    """
    hd_list = [(20, 0), (30, 0)]
    
    top_height, top_descent, top_offsets = _get_aligned_offsets(hd_list, None, "top")
    bottom_height, bottom_descent, bottom_offsets = _get_aligned_offsets(hd_list, None, "bottom")
    
    # For correct behavior: top alignment should give different offsets than bottom
    # Specifically, with height=30, top alignment should position shorter box higher
    # Bottom alignment should position both at same bottom (offsets[0] == offsets[1])
    return {
        "top_offsets": top_offsets,
        "bottom_offsets": bottom_offsets,
        "top_height": top_height,
        "bottom_height": bottom_height
    }


def probe_11_hpacker_with_none_height():
    """O01/O02: Test _get_aligned_offsets with explicit height=None to verify max height calculation.
    This exercises the height calculation path which is critical for alignment.
    """
    hd_list = [(15, 2), (25, 3), (10, 1)]
    height, descent, offsets = _get_aligned_offsets(hd_list, None, "top")
    return {"height": height, "descent": descent, "offsets": offsets}


def probe_12_hpacker_with_explicit_height():
    """O01/O02: Test _get_aligned_offsets with explicit height to verify it's used correctly.
    This exercises the height parameter handling which affects alignment calculations.
    """
    hd_list = [(15, 2), (25, 3)]
    height, descent, offsets = _get_aligned_offsets(hd_list, 40, "top")
    return {"height": height, "descent": descent, "offsets": offsets}


def probe_13_hpacker_mixed_descents():
    """O01/O02: Test _get_aligned_offsets with non-zero descents to verify descent handling.
    Descents affect baseline alignment and may interact with top/bottom logic.
    """
    hd_list = [(20, 5), (30, 8)]
    top_result = _get_aligned_offsets(hd_list, None, "top")
    bottom_result = _get_aligned_offsets(hd_list, None, "bottom")
    return {"top": top_result, "bottom": bottom_result}


def probe_14_vpacker_baseline():
    """O03 [A vs C]: VPacker uses baseline alignment - this probe ensures it works correctly
    and doesn't break with patches that modify _get_aligned_offsets.
    """
    da1 = DrawingArea(20, 10)
    rect1 = Rectangle((0, 0), 20, 10)
    da1.add_artist(rect1)

    da2 = DrawingArea(30, 15)
    rect2 = Rectangle((0, 0), 30, 15)
    da2.add_artist(rect2)

    packer = VPacker(children=[da1, da2], pad=0, sep=0, align="baseline")
    
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        y_offsets = [oy for ox, oy in offsets]
        return {"width": w, "height": h, "y_offsets": y_offsets}
    finally:
        plt.close()


def probe_15_hpacker_center():
    """O03: Test center alignment in HPacker to ensure it's not affected by top/bottom fixes.
    Center alignment should remain unchanged.
    """
    da1 = DrawingArea(10, 20)
    rect1 = Rectangle((0, 0), 10, 20)
    da1.add_artist(rect1)

    da2 = DrawingArea(10, 30)
    rect2 = Rectangle((0, 0), 10, 30)
    da2.add_artist(rect2)

    packer = HPacker(children=[da1, da2], pad=0, sep=0, align="center")
    
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        y_offsets = [oy for ox, oy in offsets]
        return {"width": w, "height": h, "y_offsets": y_offsets}
    finally:
        plt.close()


def probe_16_empty_children():
    """O04/O05: Test HPacker/VPacker with empty children list to ensure robustness.
    Edge case that might behave differently with various patches.
    """
    packer = HPacker(children=[], pad=0, sep=0, align="top")
    
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        return {"width": w, "height": h, "offsets_count": len(offsets)}
    finally:
        plt.close()


def probe_17_single_child():
    """O04/O05: Test HPacker with single child to ensure alignment still works.
    Simple case that should be unaffected but reveals implementation differences.
    """
    da = DrawingArea(10, 25)
    rect = Rectangle((0, 0), 10, 25)
    da.add_artist(rect)

    packer = HPacker(children=[da], pad=0, sep=0, align="top")
    
    fig, ax = plt.subplots(figsize=(1, 1))
    try:
        renderer = fig.canvas.get_renderer()
        w, h, xd, yd, offsets = packer.get_extent_offsets(renderer)
        y_offsets = [oy for ox, oy in offsets]
        return {"width": w, "height": h, "y_offsets": y_offsets}
    finally:
        plt.close()


def probe_18_hpacker_top_bottom_symmetry():
    """O01 vs O02 [C vs D]: Test symmetry between top and bottom alignment.
    In correct implementation, top and bottom should be symmetric operations.
    """
    hd_list = [(10, 0), (20, 0), (15, 0)]
    
    top_height, top_descent, top_offsets = _get_aligned_offsets(hd_list, None, "top")
    bottom_height, bottom_descent, bottom_offsets = _get_aligned_offsets(hd_list, None, "bottom")
    
    # With height=20, top alignment should position boxes so tops are at y=20
    # So offsets should be [10, 0, 5] (20-10, 20-20, 20-15)
    # Bottom alignment should position all at y=0, so offsets should be [0, 0, 0]
    return {
        "top_offsets": top_offsets,
        "bottom_offsets": bottom_offsets,
        "top_height": top_height,
        "bottom_height": bottom_height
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
