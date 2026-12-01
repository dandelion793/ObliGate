import matplotlib as mpl
from matplotlib.text import Text
from matplotlib.patches import Patch
from matplotlib.artist import Artist


def probe_01_has_set_antialiased_method():
    """PRESERVE: Text class has no set_antialiased method in unchanged code."""
    return hasattr(Text, 'set_antialiased')


def probe_02_has_get_antialiased_method():
    """PRESERVE: Text class has no get_antialiased method in unchanged code."""
    return hasattr(Text, 'get_antialiased')


def probe_03_text_defaults_to_rcparams_antialias():
    """O03: Text objects retrieve antialiasing state from rcParams["text.antialias"] by default."""
    # Reset to known state
    original = mpl.rcParams['text.antialias']
    try:
        mpl.rcParams['text.antialias'] = True
        t = Text()
        # We cannot directly observe the antialias state, but we can check if it's using rcParams
        # by verifying that no instance attribute exists and that backend drawing would use rcParams
        # Since we can't run drawing, we check the absence of instance storage
        return not hasattr(t, '_antialiased')
    finally:
        mpl.rcParams['text.antialias'] = original


def probe_04_patch_has_antialiased_methods():
    """PRESERVE: Patch class has get_antialiased and set_antialiased methods."""
    p = Patch()
    return (hasattr(p, 'get_antialiased') and callable(p.get_antialiased) and
            hasattr(p, 'set_antialiased') and callable(p.set_antialiased))


def probe_05_patch_antialiased_default_value():
    """PRESERVE: Patch._antialiased defaults to rcParams['patch.antialiased'] when None is passed."""
    original = mpl.rcParams['patch.antialiased']
    try:
        mpl.rcParams['patch.antialiased'] = False
        p = Patch(antialiased=None)
        return p.get_antialiased()
    finally:
        mpl.rcParams['patch.antialiased'] = original


def probe_06_text_inheritance_from_artist():
    """PRESERVE: Text inherits from Artist and shares base attributes."""
    t = Text()
    return isinstance(t, Artist)


def probe_07_text_has_stale_attribute():
    """PRESERVE: Text instances have a _stale attribute."""
    t = Text()
    return hasattr(t, '_stale')


def probe_08_text_set_method_signature():
    """PRESERVE: Text.set() method signature does not include antialiased before change."""
    t = Text()
    sig = t.set.__signature__
    params = list(sig.parameters.keys())
    return 'antialiased' not in params


def probe_09_text_constructor_accepts_no_antialiased():
    """O03: Text constructor does not accept antialiased parameter in unchanged code."""
    # Try to instantiate with antialiased kwarg - should fail with TypeError if not supported
    try:
        Text(antialiased=True)
        return True  # unexpectedly accepted
    except TypeError:
        return False


def probe_10_text_instance_dict_keys():
    """PRESERVE: Text instance __dict__ keys do not include _antialiased."""
    t = Text()
    return '_antialiased' not in t.__dict__


def probe_11_artist_subclass_set_method():
    """PRESERVE: Artist subclasses have auto-generated set() method."""
    t = Text()
    return hasattr(t, 'set') and callable(t.set)


def probe_12_text_get_window_extent_returns_bbox():
    """PRESERVE: Text.get_window_extent() returns a Bbox instance."""
    t = Text()
    result = t.get_window_extent()
    return type(result).__name__ == 'Bbox'


def probe_13_text_update_method_exists():
    """PRESERVE: Text.update() method exists and is inherited."""
    t = Text()
    return hasattr(t, 'update') and callable(t.update)


def probe_14_text_contains_method_exists():
    """PRESERVE: Text.contains() method exists."""
    t = Text()
    return hasattr(t, 'contains') and callable(t.contains)


def probe_15_text_get_text_returns_string():
    """PRESERVE: Text.get_text() returns string (though not defined in snippet, it's standard)."""
    # Since get_text isn't shown in the snippet, we test existence and basic behavior
    t = Text()
    return hasattr(t, 'get_text') and callable(t.get_text)


def probe_16_text_set_text_returns_none():
    """PRESERVE: Text.set_text() returns None."""
    t = Text()
    result = t.set_text("test")
    return result is None


def probe_17_text_get_color_returns_rgba():
    """PRESERVE: Text.get_color() returns color value (though not shown, standard behavior)."""
    t = Text()
    # Check if method exists and returns something reasonable
    if hasattr(t, 'get_color') and callable(t.get_color):
        try:
            color = t.get_color()
            return isinstance(color, (str, tuple))
        except Exception:
            return "method_exists_but_fails"
    return "method_missing"


def probe_18_text_zorder_is_integer():
    """PRESERVE: Text.zorder is an integer."""
    return isinstance(Text.zorder, int)


def probe_19_text_repr_returns_string():
    """PRESERVE: Text.__repr__() returns string containing coordinates and text."""
    t = Text(1.0, 2.0, "hello")
    rep = repr(t)
    return isinstance(rep, str) and "Text(1.0" in rep and "hello" in rep


def probe_20_text_stale_callback_assignment():
    """PRESERVE: Text.stale_callback can be assigned."""
    t = Text()
    return hasattr(t, 'stale_callback')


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
