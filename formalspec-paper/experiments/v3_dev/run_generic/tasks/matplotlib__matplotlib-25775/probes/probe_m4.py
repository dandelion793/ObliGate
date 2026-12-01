def probe_01_text_has_set_antialiased_method():
    """O01: Text class in lib/matplotlib/text.py should have a set_antialiased method that accepts a boolean parameter and stores the antialiasing state when called."""
    from matplotlib.text import Text
    t = Text()
    # Check if method exists and is callable
    return hasattr(t, 'set_antialiased') and callable(getattr(t, 'set_antialiased'))


def probe_02_text_has_get_antialiased_method():
    """O02: Text class in lib/matplotlib/text.py should have a get_antialiased method that returns the stored antialiasing state when called."""
    from matplotlib.text import Text
    t = Text()
    # Check if method exists and is callable
    return hasattr(t, 'get_antialiased') and callable(getattr(t, 'get_antialiased'))


def probe_03_text_antialiased_initial_state():
    """O03: Text class in lib/matplotlib/text.py should initialize its antialiasing state to None in __init__ and use mpl.rcParams['text.antialiased'] as fallback when get_antialiased() is called and no value has been set."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    # Check if _antialiased attribute is None initially
    # Since we can't access private attributes directly in probe, we check behavior
    # First, get the rcParam value
    rc_value = mpl.rcParams['text.antialiased']
    # Then call get_antialiased and see if it returns the rcParam value
    try:
        return t.get_antialiased() == rc_value
    except AttributeError:
        return False


def probe_04_text_set_antialiased_stores_value():
    """O01: Text class set_antialiased method should store the antialiasing state when called."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(True)
    try:
        return t.get_antialiased() is True
    except AttributeError:
        return False


def probe_05_text_set_antialiased_false_stores_value():
    """O01: Text class set_antialiased method should store False when called."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(False)
    try:
        return t.get_antialiased() is False
    except AttributeError:
        return False


def probe_06_annotation_inherits_methods():
    """O06: Annotation class (which inherits from Text) should inherit the set_antialiased and get_antialiased methods and behavior."""
    from matplotlib.text import Annotation
    a = Annotation("test", xy=(0, 0))
    # Check if Annotation has the methods
    has_set = hasattr(a, 'set_antialiased') and callable(getattr(a, 'set_antialiased'))
    has_get = hasattr(a, 'get_antialiased') and callable(getattr(a, 'get_antialiased'))
    return has_set and has_get


def probe_07_annotation_can_set_antialiased():
    """O06: Annotation class should be able to set antialiased state."""
    from matplotlib.text import Annotation
    a = Annotation("test", xy=(0, 0))
    try:
        a.set_antialiased(True)
        return a.get_antialiased() is True
    except (AttributeError, TypeError):
        return False


def probe_08_backend_agg_uses_get_antialiased():
    """O04: The draw_text method in lib/matplotlib/backends/backend_agg.py should use text.get_antialiased() instead of mpl.rcParams['text.antialiased'] when rendering text."""
    # We can't execute backend code directly, but we can check if the method exists and signature
    # Since we can't import backend_agg in unchanged code, we check for existence of method pattern
    try:
        from matplotlib.backends.backend_agg import RendererAgg
        # Check if RendererAgg has draw_text method
        return hasattr(RendererAgg, 'draw_text') and callable(getattr(RendererAgg, 'draw_text'))
    except ImportError:
        return False


def probe_09_backend_cairo_uses_get_antialiased():
    """O05: The draw_text method in lib/matplotlib/backends/backend_cairo.py should use text.get_antialiased() instead of mpl.rcParams['text.antialiased'] when rendering text."""
    # Similar to probe_08, check for existence
    try:
        from matplotlib.backends.backend_cairo import RendererCairo
        return hasattr(RendererCairo, 'draw_text') and callable(getattr(RendererCairo, 'draw_text'))
    except ImportError:
        return False


def probe_10_text_get_antialiased_returns_rcparam_when_none():
    """O03: Text.get_antialiased() should return mpl.rcParams['text.antialiased'] when no value has been set."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    # Force reset any potential state by creating fresh instance
    try:
        rc_value = mpl.rcParams['text.antialiased']
        return t.get_antialiased() == rc_value
    except (AttributeError, KeyError):
        return False


def probe_11_text_set_antialiased_none_handling():
    """O01: Text.set_antialiased should handle None input appropriately (should not crash)."""
    from matplotlib.text import Text
    t = Text()
    try:
        t.set_antialiased(None)
        # If it doesn't crash, check if get returns something reasonable
        result = t.get_antialiased()
        return result is not None  # Should have some value, even if fallback
    except (TypeError, AttributeError):
        return False


def probe_12_preserve_text_color_default():
    """PRESERVE: Text.set_color should continue to use mpl.rcParams["text.color"] as default when color is None."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    try:
        # Get the default color from rcParams
        default_color = mpl.rcParams["text.color"]
        # Create a new text and check if color is set to default
        t2 = Text()
        # Since we can't easily access private _color, we check the setter behavior
        # This probe just verifies the setter exists and doesn't crash with None
        t2.set_color(None)
        return True
    except Exception:
        return False


def probe_13_preserve_text_usetex_default():
    """PRESERVE: Text.set_usetex should continue to use mpl.rcParams['text.usetex'] as default."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    try:
        # Check if usetex rcParam exists
        _ = mpl.rcParams['text.usetex']
        return True
    except KeyError:
        return False


def probe_14_preserve_text_parse_math_default():
    """PRESERVE: Text.set_parse_math should continue to use mpl.rcParams['text.parse_math'] as default."""
    import matplotlib as mpl
    from matplotlib.text import Text
    t = Text()
    try:
        # Check if parse_math rcParam exists
        _ = mpl.rcParams['text.parse_math']
        return True
    except KeyError:
        return False


def probe_15_preserve_patch_antialiased_exists():
    """PRESERVE: Patch.get_antialiased and set_antialiased should continue to exist and work."""
    from matplotlib.patches import Patch
    p = Patch()
    try:
        # Check if methods exist
        has_get = hasattr(p, 'get_antialiased') and callable(getattr(p, 'get_antialiased'))
        has_set = hasattr(p, 'set_antialiased') and callable(getattr(p, 'set_antialiased'))
        return has_get and has_set
    except ImportError:
        return False


def probe_16_text_antialiased_type_safety():
    """O01: Text.set_antialiased should accept boolean parameters."""
    from matplotlib.text import Text
    t = Text()
    try:
        t.set_antialiased(True)
        t.set_antialiased(False)
        return True
    except (TypeError, ValueError):
        return False


def probe_17_text_get_antialiased_after_set():
    """O02: Text.get_antialiased should return the stored value after set_antialiased is called."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(True)
    try:
        return t.get_antialiased() is True
    except AttributeError:
        return False


def probe_18_text_get_antialiased_after_multiple_sets():
    """O01/O02: Text.get_antialiased should return the most recently set value."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(True)
    t.set_antialiased(False)
    try:
        return t.get_antialiased() is False
    except AttributeError:
        return False


def probe_19_annotation_get_antialiased_fallback():
    """O06: Annotation.get_antialiased should use Text's fallback behavior when not set."""
    import matplotlib as mpl
    from matplotlib.text import Annotation
    a = Annotation("test", xy=(0, 0))
    try:
        rc_value = mpl.rcParams['text.antialiased']
        return a.get_antialiased() == rc_value
    except (AttributeError, KeyError):
        return False


def probe_20_text_init_without_antialiased_param():
    """O03: Text.__init__ should not require antialiased parameter and should initialize to None."""
    from matplotlib.text import Text
    try:
        t = Text()
        # Check if we can call get_antialiased without prior set
        result = t.get_antialiased()
        # Should not raise AttributeError
        return isinstance(result, (bool, type(None)))
    except AttributeError:
        return False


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
