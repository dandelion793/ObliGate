"""
Behaviour probes for the Text antialiased change request.
Each probe observes; it never asserts.
"""


def probe_01_set_antialiased_true():
    """O01: set_antialiased(True) stores True in _antialiased."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(True)
    return t._antialiased


def probe_02_set_antialiased_false():
    """O01: set_antialiased(False) stores False in _antialiased."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(False)
    return t._antialiased


def probe_03_set_antialiased_none():
    """O01: set_antialiased(None) stores None in _antialiased."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(None)
    return t._antialiased


def probe_04_set_antialiased_marks_stale():
    """O01: set_antialiased marks the artist stale."""
    from matplotlib.text import Text
    t = Text()
    t.stale = False
    t.set_antialiased(True)
    return t.stale


def probe_05_get_antialiased_explicit():
    """O02: get_antialiased returns the explicitly set value when not None."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(False)
    return t.get_antialiased()


def probe_06_get_antialiased_fallback():
    """O02/O10: get_antialiased returns rcParams when _antialiased is None."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(None)
    result = t.get_antialiased()
    rc_val = mpl.rcParams["text.antialiased"]
    return {"_antialiased": t._antialiased, "get_antialiased": result, "rcParams_value": rc_val}


def probe_07_init_antialiased_true():
    """O03: Text(antialiased=True) passes antialiased to set_antialiased."""
    from matplotlib.text import Text
    t = Text(antialiased=True)
    return t._antialiased


def probe_08_init_antialiased_default():
    """O03: Text() defaults antialiased to None."""
    from matplotlib.text import Text
    t = Text()
    return t._antialiased


def probe_09_reset_defaults_antialiased():
    """O04: _reset_visual_defaults calls set_antialiased(None)."""
    from matplotlib.text import Text
    t = Text(antialiased=True)
    t._reset_visual_defaults()
    return t._antialiased


def probe_10_draw_propagates_to_gc():
    """O05: Text.draw calls gc.set_antialiased(self.get_antialiased())."""
    import matplotlib
    matplotlib.use("Agg", force=True)
    from matplotlib.text import Text
    from matplotlib.figure import Figure

    fig = Figure(figsize=(2, 2))
    ax = fig.add_subplot(111)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    text = Text(0.5, 0.5, "test", antialiased=True, transform=ax.transData)
    ax.add_artist(text)

    renderer = fig.canvas.get_renderer()
    calls = []
    original_new_gc = renderer.new_gc

    def tracking_new_gc():
        gc = original_new_gc()
        original_set_aa = gc.set_antialiased

        def tracking_set_aa(b):
            calls.append(b)
            original_set_aa(b)

        gc.set_antialiased = tracking_set_aa
        return gc

    renderer.new_gc = tracking_new_gc
    text.draw(renderer)
    return calls


def probe_11_agg_draw_text_source():
    """O06: backend_agg.draw_text reads antialiased from GC not rcParams."""
    import inspect
    from matplotlib.backends.backend_agg import RendererAgg
    source = inspect.getsource(RendererAgg.draw_text)
    has_gc_get = "gc.get_antialiased" in source
    has_rcparams = (
        "rcParams['text.antialiased']" in source
        or 'rcParams["text.antialiased"]' in source
    )
    return {"gc_get_antialiased": has_gc_get, "rcparams_direct": has_rcparams}


def probe_12_cairo_draw_text_source():
    """O07: backend_cairo.draw_text reads antialiased from GC not rcParams."""
    import inspect
    from matplotlib.backends.backend_cairo import RendererCairo
    source = inspect.getsource(RendererCairo.draw_text)
    has_gc_get = "gc.get_antialiased" in source
    has_rcparams = (
        "rcParams['text.antialiased']" in source
        or 'rcParams["text.antialiased"]' in source
    )
    return {"gc_get_antialiased": has_gc_get, "rcparams_direct": has_rcparams}


def probe_13_mathtext_to_raster_source():
    """O08: _mathtext Output.to_raster uses antialiased from GC not rcParams."""
    import inspect
    from matplotlib._mathtext import Output
    source = inspect.getsource(Output.to_raster)
    has_rcparams = (
        "rcParams['text.antialiased']" in source
        or 'rcParams["text.antialiased"]' in source
    )
    return {"rcparams_direct": has_rcparams}


def probe_14_annotation_has_methods():
    """O09: Annotation inherits set_antialiased and get_antialiased from Text."""
    from matplotlib.text import Annotation, Text
    ann = Annotation("test", (0, 0))
    has_set = hasattr(ann, "set_antialiased")
    has_get = hasattr(ann, "get_antialiased")
    set_inherited = Annotation.set_antialiased is Text.set_antialiased if has_set else False
    get_inherited = Annotation.get_antialiased is Text.get_antialiased if has_get else False
    return {
        "has_set": has_set,
        "has_get": has_get,
        "set_inherited_from_text": set_inherited,
        "get_inherited_from_text": get_inherited,
    }


def probe_15_annotation_init_kwarg():
    """O09: Annotation passes antialiased keyword through __init__ to Text."""
    from matplotlib.text import Annotation
    ann = Annotation("test", (0, 0), antialiased=True)
    return ann._antialiased


def probe_16_get_antialiased_rcparams_dynamic():
    """O10: get_antialiased dynamically reads rcParams when _antialiased is None."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    original = mpl.rcParams["text.antialiased"]
    try:
        mpl.rcParams["text.antialiased"] = not original
        result = t.get_antialiased()
    finally:
        mpl.rcParams["text.antialiased"] = original
    return {"original_rc": original, "flipped_rc": not original, "get_result": result}


def probe_17_antialiased_in_aliases():
    """O11: 'antialiased' in Text property aliases so update accepts it."""
    from matplotlib.text import Text
    aliases = getattr(Text, "_aliases", {})
    has_alias = "antialiased" in aliases
    t = Text()
    t.update({"antialiased": True})
    return {"has_alias": has_alias, "value_after_update": t._antialiased}


def probe_18_preserve_text_color():
    """PRESERVE: Text color still works after adding antialiased."""
    from matplotlib.text import Text
    t = Text(color="red")
    return t.get_color()


def probe_19_preserve_text_rotation():
    """PRESERVE: Text rotation still works after adding antialiased."""
    from matplotlib.text import Text
    t = Text(rotation=45)
    return t.get_rotation()


def probe_20_preserve_text_fontsize():
    """PRESERVE: Text fontsize still works after adding antialiased."""
    from matplotlib.text import Text
    t = Text(fontsize=20)
    return t.get_fontsize()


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
