import tempfile
import os
import sys
from unittest import mock

def probe_01_has_set_antialiased_method():
    """O01: Text class should have a set_antialiased method that accepts a boolean parameter"""
    from matplotlib.text import Text
    t = Text()
    # Check that the method exists and is callable
    return hasattr(t, 'set_antialiased') and callable(getattr(t, 'set_antialiased'))

def probe_02_has_get_antialiased_method():
    """O02: Text class should have a get_antialiased method that returns the stored antialiasing state"""
    from matplotlib.text import Text
    t = Text()
    # Check that the method exists and is callable
    return hasattr(t, 'get_antialiased') and callable(getattr(t, 'get_antialiased'))

def probe_03_initializes_to_none_and_uses_rcparam_fallback():
    """O03: Text class should initialize antialiasing state to None in __init__ and use rcParams as fallback"""
    from matplotlib.text import Text
    import matplotlib as mpl
    # Store original rcParam
    original_value = mpl.rcParams['text.antialiased']
    try:
        # Set to known value for testing
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        # Should return rcParam value when not explicitly set
        return t.get_antialiased() == True
    finally:
        mpl.rcParams['text.antialiased'] = original_value

def probe_04_agg_backend_uses_get_antialiased():
    """O04: backend_agg draw_text should use text.get_antialiased() instead of rcParams"""
    from matplotlib.text import Text
    import matplotlib as mpl
    # We can't directly test backend_agg's internal logic without rendering,
    # but we can verify the Text object has the expected behavior that the backend would use
    # This probe checks that the Text object provides the interface the backend needs
    t = Text()
    # Check that get_antialiased exists and works
    return hasattr(t, 'get_antialiased') and callable(t.get_antialiased)

def probe_05_cairo_backend_uses_get_antialiased():
    """O05: backend_cairo draw_text should use text.get_antialiased() instead of rcParams"""
    from matplotlib.text import Text
    # Similar to probe_04 - verify the Text object provides the needed interface
    t = Text()
    # Check that get_antialiased exists and works
    return hasattr(t, 'get_antialiased') and callable(t.get_antialiased)

def probe_06_annotation_inherits_methods():
    """O06: Annotation class should inherit set_antialiased and get_antialiased methods"""
    from matplotlib.text import Annotation
    # Annotation inherits from Text, so it should have these methods
    a = Annotation("test", (0, 0))
    has_set = hasattr(a, 'set_antialiased') and callable(getattr(a, 'set_antialiased'))
    has_get = hasattr(a, 'get_antialiased') and callable(getattr(a, 'get_antialiased'))
    return has_set and has_get

def probe_07_per_text_overrides_rcparam():
    """O07: Per-text setting should override rcParam when explicitly set"""
    from matplotlib.text import Text
    import matplotlib as mpl
    # Store original rcParam
    original_value = mpl.rcParams['text.antialiased']
    try:
        # Set rcParam to False
        mpl.rcParams['text.antialiased'] = False
        t = Text()
        # Initially should return False (rcParam value)
        initial_value = t.get_antialiased()
        # Set to True
        t.set_antialiased(True)
        # Should now return True (explicitly set value)
        set_value = t.get_antialiased()
        return initial_value == False and set_value == True
    finally:
        mpl.rcParams['text.antialiased'] = original_value

def probe_08_unset_returns_rcparam_value():
    """PRESERVE: When no per-text antialiasing is set, should continue to work with rcParams"""
    from matplotlib.text import Text
    import matplotlib as mpl
    # Store original rcParam
    original_value = mpl.rcParams['text.antialiased']
    try:
        # Set rcParam to True
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        # Should return True when not explicitly set
        return t.get_antialiased() == True
    finally:
        mpl.rcParams['text.antialiased'] = original_value

def probe_09_set_antialiased_accepts_boolean():
    """O01: set_antialiased should accept boolean parameter"""
    from matplotlib.text import Text
    t = Text()
    # Try setting to True and False
    try:
        t.set_antialiased(True)
        t.set_antialiased(False)
        return True
    except Exception:
        return False

def probe_10_get_antialiased_returns_stored_state():
    """O02: get_antialiased should return the stored antialiasing state"""
    from matplotlib.text import Text
    t = Text()
    # Set to True, then check
    t.set_antialiased(True)
    if t.get_antialiased() != True:
        return False
    # Set to False, then check
    t.set_antialiased(False)
    return t.get_antialiased() == False

def probe_11_annotation_inherits_behavior():
    """O06: Annotation should inherit the same behavior as Text"""
    from matplotlib.text import Annotation
    import matplotlib as mpl
    original_value = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = False
        a = Annotation("test", (0, 0))
        # Should initially return rcParam value
        initial = a.get_antialiased()
        a.set_antialiased(True)
        # Should return the set value
        after_set = a.get_antialiased()
        return initial == False and after_set == True
    finally:
        mpl.rcParams['text.antialiased'] = original_value

def probe_12_text_class_has_antialiased_attribute():
    """O03: Text class should store antialiasing state (implementation detail verification)"""
    from matplotlib.text import Text
    t = Text()
    # Check that there's an internal attribute to store the state
    # The requirement says it should be initialized to None in __init__
    # We can check if the attribute exists and is None initially
    return hasattr(t, '_antialiased') and t._antialiased is None

def probe_13_set_antialiased_changes_internal_state():
    """O01: set_antialiased should store the antialiasing state"""
    from matplotlib.text import Text
    t = Text()
    # Set to True and check internal state
    t.set_antialiased(True)
    if not hasattr(t, '_antialiased') or t._antialiased != True:
        return False
    # Set to False and check
    t.set_antialiased(False)
    return hasattr(t, '_antialiased') and t._antialiased == False

def probe_14_annotation_is_subclass_of_text():
    """O06: Annotation should inherit from Text"""
    from matplotlib.text import Annotation, Text
    return issubclass(Annotation, Text)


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
