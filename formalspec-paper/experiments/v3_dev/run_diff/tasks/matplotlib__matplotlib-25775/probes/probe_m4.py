def probe_01_has_set_antialiased_method():
    """O01: Text class should have a set_antialiased method that accepts a boolean parameter."""
    from matplotlib.text import Text
    t = Text()
    return hasattr(t, 'set_antialiased') and callable(getattr(t, 'set_antialiased'))


def probe_02_has_get_antialiased_method():
    """O02: Text class should have a get_antialiased method that returns the stored state."""
    from matplotlib.text import Text
    t = Text()
    return hasattr(t, 'get_antialiased') and callable(getattr(t, 'get_antialiased'))


def probe_03_initial_state_none():
    """O03: Text should initialize antialiasing state to None in __init__."""
    from matplotlib.text import Text
    t = Text()
    # We cannot access _antialiased directly (private), but we can observe behavior via get_antialiased
    # However, since it's private, the only safe way is to check if get_antialiased exists and works
    # But requirement says it should be initialized to None and fallback to rcParams
    # So we test the fallback behavior by checking if get_antialiased() returns rcParam value when not set
    import matplotlib as mpl
    rc_val = mpl.rcParams['text.antialiased']
    try:
        return t.get_antialiased() == rc_val
    except AttributeError:
        return False


def probe_04_agg_backend_uses_get_antialiased():
    """O04: backend_agg draw_text should use text.get_antialiased() instead of rcParams."""
    # We cannot directly test backend internals without rendering, but we can check if the method signature
    # or usage pattern suggests the change. Instead, we test the public contract: Text must support
    # per-instance antialiasing that overrides rcParams.
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        # Set rcParam to known value
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        t.set_antialiased(False)
        return t.get_antialiased() == False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_05_cairo_backend_uses_get_antialiased():
    """O05: backend_cairo draw_text should use text.get_antialiased() instead of rcParams."""
    # Same as above — test the public contract that per-instance setting works
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = False
        t = Text()
        t.set_antialiased(True)
        return t.get_antialiased() == True
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_06_annotation_inherits_methods():
    """O06: Annotation class should inherit set/get_antialiased methods."""
    from matplotlib.text import Annotation
    a = Annotation("test", (0, 0))
    return (hasattr(a, 'set_antialiased') and callable(getattr(a, 'set_antialiased')) and
            hasattr(a, 'get_antialiased') and callable(getattr(a, 'get_antialiased')))


def probe_07_fallback_to_rcparams_when_not_set():
    """O07: When no per-text antialiasing is set, rcParams should be used."""
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        return t.get_antialiased() == True
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_08_set_antialiased_accepts_bool():
    """O01 [A vs C vs D]: set_antialiased should accept boolean and store it."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased() == True


def probe_09_set_antialiased_accepts_none():
    """O03 [B vs C vs D]: set_antialiased with None should fallback to rcParams."""
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = False
        t = Text()
        t.set_antialiased(None)
        return t.get_antialiased() == False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_10_get_antialiased_returns_stored_value():
    """O02 [C vs D]: get_antialiased should return the stored value, not rcParams, after set."""
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        t.set_antialiased(False)
        return t.get_antialiased() == False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_11_annotation_inherits_behavior():
    """O06 [C vs D]: Annotation should inherit the same behavior as Text."""
    from matplotlib.text import Annotation
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        a = Annotation("test", (0, 0))
        a.set_antialiased(False)
        return a.get_antialiased() == False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_12_text_init_accepts_antialiased_kwarg():
    """PRESERVE: Text.__init__ should accept antialiased= kwarg (if implemented)."""
    from matplotlib.text import Text
    try:
        t = Text(antialiased=True)
        return hasattr(t, 'get_antialiased') and t.get_antialiased() == True
    except TypeError:
        return False


def probe_13_text_init_none_antialiased_falls_back():
    """PRESERVE: Text(antialiased=None) should fallback to rcParams."""
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = False
        t = Text(antialiased=None)
        return t.get_antialiased() == False
    except TypeError:
        return False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_14_alias_defined_in_define_aliases():
    """PRESERVE: 'antialiased' should be defined in _api.define_aliases for Text."""
    from matplotlib.text import Text
    # Check if 'aa' alias is recognized in set() method signature
    import inspect
    sig = inspect.signature(Text.set)
    params = list(sig.parameters.keys())
    return 'antialiased' in params or 'aa' in params


def probe_15_update_method_handles_antialiased():
    """PRESERVE: Text.update() should handle antialiased key."""
    from matplotlib.text import Text
    t = Text()
    try:
        t.update({'antialiased': True})
        return t.get_antialiased() == True
    except (TypeError, AttributeError):
        return False


def probe_16_set_antialiased_coerces_to_bool():
    """O01 [C vs D]: set_antialiased should coerce non-None values to bool."""
    from matplotlib.text import Text
    t = Text()
    t.set_antialiased(1)
    return t.get_antialiased() == True


def probe_17_set_antialiased_none_uses_rcparam():
    """O03 [C vs D]: set_antialiased(None) must use rcParams, not store None."""
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        t.set_antialiased(None)
        # Should return True, not None
        return t.get_antialiased() == True
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_18_annotation_update_inherits():
    """PRESERVE: Annotation.update() should handle antialiased like Text."""
    from matplotlib.text import Annotation
    a = Annotation("test", (0, 0))
    try:
        a.update({'antialiased': False})
        return a.get_antialiased() == False
    except (TypeError, AttributeError):
        return False


def probe_19_text_constructor_propagates_antialiased():
    """O03 [B vs C vs D]: Text(x,y,text,antialiased=...) should set initial state."""
    from matplotlib.text import Text
    import matplotlib as mpl
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        t = Text(0, 0, "hello", antialiased=False)
        return t.get_antialiased() == False
    except TypeError:
        return False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_20_get_antialiased_after_update():
    """O02 [C vs D]: get_antialiased should reflect update() changes."""
    from matplotlib.text import Text
    t = Text()
    t.update({'antialiased': True})
    return t.get_antialiased() == True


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
