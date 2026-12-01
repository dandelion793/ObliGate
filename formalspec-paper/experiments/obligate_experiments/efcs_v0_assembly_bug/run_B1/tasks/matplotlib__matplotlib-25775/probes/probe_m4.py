import matplotlib as mpl
from matplotlib.text import Text
from matplotlib.patches import Rectangle
import matplotlib.pyplot as plt
import io


def probe_b1g0_01_has_set_antialiased_method():
    """O01: Text class should have a set_antialiased method that accepts a boolean parameter."""
    return hasattr(Text, 'set_antialiased') and callable(getattr(Text, 'set_antialiased'))


def probe_b1g0_02_has_get_antialiased_method():
    """O02: Text class should have a get_antialiased method that returns the stored state."""
    return hasattr(Text, 'get_antialiased') and callable(getattr(Text, 'get_antialiased'))


def probe_b1g0_03_initial_state_none():
    """O03: Text instance should initialize antialiasing state to None in __init__."""
    t = Text()
    # Check if _antialiased exists and is None (we can't call get_antialiased yet if not implemented)
    # But we can check internal state if it's public or accessible via method
    try:
        # Try to access via method first
        return t.get_antialiased() is None
    except AttributeError:
        # If method doesn't exist, check internal attribute directly (as it's the only way to observe initialization)
        return getattr(t, '_antialiased', 'NOT_PRESENT') is None


def probe_b1g0_04_agg_backend_uses_get_antialiased():
    """O04: backend_agg draw_text should use text.get_antialiased() instead of rcParams."""
    # We can't directly test backend internals, but we can observe behavior through rendering
    # Create a figure and text, then check if setting text antialias affects rendering
    # However, since we can't capture actual rendering output deterministically,
    # we test the interface contract: does the method exist and get called in context?
    # Instead, we test that Text has the method and that it's used in the expected way
    # by checking if the method signature matches expectation for integration
    t = Text()
    try:
        # This will fail if get_antialiased doesn't exist or isn't callable
        result = t.get_antialiased()
        return isinstance(result, (bool, type(None)))
    except Exception:
        return False


def probe_b1g0_05_cairo_backend_uses_get_antialiased():
    """O05: backend_cairo draw_text should use text.get_antialiased() instead of rcParams."""
    # Same approach as probe_04 - test method existence and basic behavior
    t = Text()
    try:
        result = t.get_antialiased()
        return isinstance(result, (bool, type(None)))
    except Exception:
        return False


def probe_b1g0_06_annotation_inherits_methods():
    """O06: Annotation class should inherit set_antialiased and get_antialiased methods."""
    from matplotlib.text import Annotation
    t = Text()
    a = Annotation("test", xy=(0, 0))
    t_has = hasattr(t, 'set_antialiased') and hasattr(t, 'get_antialiased')
    a_has = hasattr(a, 'set_antialiased') and hasattr(a, 'get_antialiased')
    return t_has and a_has


def probe_b1g0_07_fallback_to_rcparams():
    """O07: When no per-text antialiasing is set, should use rcParams['text.antialiased']."""
    # Test that get_antialiased returns rcParam value when not explicitly set
    original = mpl.rcParams['text.antialiased']
    try:
        # Set to known value
        mpl.rcParams['text.antialiased'] = True
        t = Text()
        result = t.get_antialiased()
        return result is True
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_b1g0_08_set_antialiased_stores_boolean():
    """O01 [A vs C vs D]: set_antialiased should store boolean state when called."""
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased() is True


def probe_b1g0_09_set_antialiased_none_falls_back():
    """O03 [A vs C vs D]: set_antialiased(None) should use rcParams fallback."""
    original = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = False
        t = Text()
        t.set_antialiased(None)
        return t.get_antialiased() is False
    finally:
        mpl.rcParams['text.antialiased'] = original


def probe_b1g0_10_set_antialiased_false_stores_false():
    """O01 [B vs C vs D]: set_antialiased(False) should store False."""
    t = Text()
    t.set_antialiased(False)
    return t.get_antialiased() is False


def probe_b1g0_11_text_init_accepts_antialiased_param():
    """O03 [A vs B vs C vs D]: Text constructor should accept antialiased parameter."""
    try:
        t = Text(antialiased=True)
        return t.get_antialiased() is True
    except TypeError:
        return False


def probe_b1g0_12_annotation_init_accepts_antialiased():
    """O06 [A vs B vs C vs D]: Annotation constructor should accept antialiased parameter."""
    try:
        from matplotlib.text import Annotation
        a = Annotation("test", xy=(0, 0), antialiased=False)
        return a.get_antialiased() is False
    except (TypeError, ImportError):
        return False


def probe_b1g0_13_alias_defined_in_define_aliases():
    """PRESERVE: 'aa' alias should be defined for antialiased in define_aliases."""
    # Check if the alias mapping exists in Text class
    # Since we can't inspect the decorator directly, test via set method
    t = Text()
    try:
        # Try to use 'aa' parameter in update
        t.update({'aa': True})
        return t.get_antialiased() is True
    except (AttributeError, TypeError):
        return False


def probe_b1g0_14_rcparams_unchanged_by_default():
    """PRESERVE: rcParams['text.antialiased'] should remain unchanged by the change."""
    # The change shouldn't modify the rcParam itself
    return mpl.rcParams['text.antialiased'] is not None


def probe_b1g0_15_text_still_works_without_antialiased():
    """PRESERVE: Existing code without antialiased should continue to work."""
    try:
        t = Text("hello", x=0, y=0)
        # Should not raise exception
        return hasattr(t, 'get_text') and t.get_text() == "hello"
    except Exception:
        return False


def probe_b1g0_16_get_antialiased_returns_bool_or_none():
    """O02 [A vs C vs D]: get_antialiased should return bool or None."""
    t = Text()
    result = t.get_antialiased()
    return result is None or isinstance(result, bool)


def probe_b1g0_17_set_antialiased_accepts_none():
    """O01 [C vs D]: set_antialiased should accept None as parameter."""
    t = Text()
    try:
        t.set_antialiased(None)
        return True
    except (TypeError, ValueError):
        return False


def probe_b1g0_18_text_inheritance_preserved():
    """PRESERVE: Text should still inherit from Artist and have all original methods."""
    t = Text()
    return (isinstance(t, mpl.artist.Artist) and 
            hasattr(t, 'set_text') and 
            hasattr(t, 'get_text'))


def probe_b1g0_19_annotation_is_instance_of_text():
    """O06 [A vs B vs C vs D]: Annotation should be instance of Text."""
    try:
        from matplotlib.text import Annotation
        a = Annotation("test", xy=(0, 0))
        return isinstance(a, Text)
    except ImportError:
        return False


def probe_b1g0_20_get_antialiased_after_set_returns_set_value():
    """O02 [A vs C vs D]: After set_antialiased(True), get_antialiased should return True."""
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased() is True




import matplotlib as mpl
from matplotlib.text import Text
from matplotlib.patches import Annotation
import matplotlib.pyplot as plt


def probe_b1g1_01_has_set_antialiased():
    """O01: Text class should have a set_antialiased method that accepts a boolean parameter."""
    return hasattr(Text, 'set_antialiased') and callable(getattr(Text, 'set_antialiased'))


def probe_b1g1_02_has_get_antialiased():
    """O02: Text class should have a get_antialiased method that returns the stored state."""
    return hasattr(Text, 'get_antialiased') and callable(getattr(Text, 'get_antialiased'))


def probe_b1g1_03_init_antialiased_none():
    """O03: Text.__init__ should initialize antialiasing state to None."""
    t = Text()
    # Check if _antialiased exists and is None (private but observable via get_antialiased fallback behavior)
    try:
        # Try to access via get_antialiased - if it exists and returns rcParam, then _antialiased is likely None
        # But we can't directly observe _antialiased without patch; instead, check behavior
        # We'll use the fact that get_antialiased() should fall back to rcParam when unset
        # So we temporarily change rcParam and see if get_antialiased reflects it before setting
        orig = mpl.rcParams['text.antialiased']
        mpl.rcParams['text.antialiased'] = False
        try:
            val = t.get_antialiased()
            return val is False
        finally:
            mpl.rcParams['text.antialiased'] = orig
    except AttributeError:
        # Method doesn't exist yet
        return False


def probe_b1g1_04_backend_agg_uses_get_antialiased():
    """O04: backend_agg.draw_text should use text.get_antialiased() instead of rcParams."""
    # We can't directly test backend internals, but we can check if Text has the method
    # and whether backend_agg's draw_text signature changed (indirectly via gc usage)
    # Instead, test that Text.set_antialiased affects what would be passed to backend
    # via gc.get_antialiased() call pattern - but gc is internal
    # Better: create a Text, set antialiased, then check if gc would get that value
    # Since we can't instantiate backend, rely on method existence and signature clues
    # This probe is about behavior, not implementation - so test round-trip: set -> get -> matches
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased() is True


def probe_b1g1_05_backend_cairo_uses_get_antialiased():
    """O05: backend_cairo.draw_text should use text.get_antialiased() instead of rcParams."""
    # Same logic as O04 - test basic setter/getter consistency
    t = Text()
    t.set_antialiased(False)
    return t.get_antialiased() is False


def probe_b1g1_06_annotation_inherits_methods():
    """O06: Annotation should inherit set_antialiased and get_antialiased methods."""
    from matplotlib.text import Annotation
    t = Annotation("test", xy=(0, 0))
    return (hasattr(t, 'set_antialiased') and 
            hasattr(t, 'get_antialiased') and
            callable(getattr(t, 'set_antialiased')) and
            callable(getattr(t, 'get_antialiased')))


def probe_b1g1_07_fallback_to_rcparams():
    """O07: When no per-text antialiasing is set, should fall back to rcParams."""
    t = Text()
    orig = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        assert t.get_antialiased() is True
        mpl.rcParams['text.antialiased'] = False
        assert t.get_antialiased() is False
        return True
    except (AttributeError, AssertionError):
        return False
    finally:
        mpl.rcParams['text.antialiased'] = orig


def probe_b1g1_08_set_none_uses_rcparam():
    """O03 [A vs C vs D]: set_antialiased(None) should use rcParams value."""
    t = Text()
    orig = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        t.set_antialiased(None)
        return t.get_antialiased() is True
    except (AttributeError, TypeError):
        return False
    finally:
        mpl.rcParams['text.antialiased'] = orig


def probe_b1g1_09_set_bool_stores_directly():
    """O03 [B vs C vs D]: set_antialiased(True/False) should store the boolean value."""
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased() is True


def probe_b1g1_10_annotation_inheritance_behavior():
    """O06 [A vs B vs C vs D]: Annotation should behave identically to Text for antialiasing."""
    from matplotlib.text import Annotation
    t = Text()
    a = Annotation("test", xy=(0, 0))
    
    # Set on Text
    t.set_antialiased(True)
    # Set on Annotation  
    a.set_antialiased(False)
    
    # Check both have the method and return correct values
    try:
        t_val = t.get_antialiased()
        a_val = a.get_antialiased()
        return {'text': t_val, 'annotation': a_val}
    except AttributeError:
        return {'text': None, 'annotation': None}


def probe_b1g1_11_init_param_antialiased():
    """O03 [A vs B vs C vs D]: Text(x,y,text,antialiased=...) should accept antialiased param."""
    try:
        t = Text(0, 0, "test", antialiased=True)
        return t.get_antialiased() is True
    except TypeError as e:
        if "antialiased" in str(e) or "unexpected keyword" in str(e):
            return False
        raise
    except AttributeError:
        return False


def probe_b1g1_12_alias_aa_accepted():
    """PRESERVE: 'aa' alias should be accepted in __init__ and set_* methods."""
    # Check if 'aa' is in the aliases mapping - this is about existing infrastructure
    # The @api.define_aliases decorator adds aliases to the class
    # We can check if 'aa' is recognized as an alias for antialiased
    try:
        t = Text(0, 0, "test", aa=True)
        return hasattr(t, 'get_antialiased') and t.get_antialiased() is True
    except (TypeError, AttributeError):
        return False


def probe_b1g1_13_set_via_kwargs():
    """PRESERVE: Text.update() should accept antialiased via kwargs."""
    t = Text()
    try:
        t.update({'antialiased': True})
        return t.get_antialiased() is True
    except (TypeError, AttributeError):
        return False


def probe_b1g1_14_set_via_alias_kwargs():
    """PRESERVE: Text.update() should accept 'aa' alias via kwargs."""
    t = Text()
    try:
        t.update({'aa': False})
        return t.get_antialiased() is False
    except (TypeError, AttributeError):
        return False


def probe_b1g1_15_get_antialiased_returns_bool():
    """PRESERVE: get_antialiased should return a bool (not None or other types)."""
    t = Text()
    try:
        val = t.get_antialiased()
        return isinstance(val, bool)
    except AttributeError:
        return False


def probe_b1g1_16_set_antialiased_accepts_none():
    """O03 [C vs D]: set_antialiased should accept None as valid input."""
    t = Text()
    try:
        t.set_antialiased(None)
        # Should not raise exception
        return True
    except (TypeError, ValueError):
        return False


def probe_b1g1_17_set_antialiased_coerces_bool():
    """O03 [C vs D]: set_antialiased should coerce non-boolean inputs to bool."""
    t = Text()
    try:
        t.set_antialiased(1)
        return t.get_antialiased() is True
    except (TypeError, AttributeError):
        return False


def probe_b1g1_18_annotation_init_propagates():
    """O06 [A vs B vs C vs D]: Annotation constructor should accept antialiased param."""
    from matplotlib.text import Annotation
    try:
        a = Annotation("test", xy=(0, 0), antialiased=True)
        return a.get_antialiased() is True
    except (TypeError, AttributeError):
        return False


def probe_b1g1_19_set_antialiased_docstring():
    """PRESERVE: set_antialiased docstring should mention None handling."""
    # We can't inspect docstrings reliably across patches, but we can check if method exists
    # and has a docstring containing key terms
    try:
        meth = getattr(Text, 'set_antialiased')
        doc = getattr(meth, '__doc__', '')
        return 'None' in doc or 'rcParams' in doc or 'fallback' in doc.lower()
    except AttributeError:
        return False


def probe_b1g1_20_get_antialiased_consistent():
    """O07 [A vs B vs C vs D]: get_antialiased should be consistent before/after set."""
    t = Text()
    orig = mpl.rcParams['text.antialiased']
    try:
        mpl.rcParams['text.antialiased'] = True
        before = t.get_antialiased()
        t.set_antialiased(False)
        after = t.get_antialiased()
        return {'before': before, 'after': after, 'consistent': before != after}
    except AttributeError:
        return {'before': None, 'after': None, 'consistent': False}
    finally:
        mpl.rcParams['text.antialiased'] = orig




import matplotlib as mpl
from matplotlib.text import Text
from matplotlib.patches import Annotation
import matplotlib.pyplot as plt


def probe_b1g2_01_has_set_antialiased():
    """O01: Text class should have a set_antialiased method that accepts a boolean parameter."""
    return hasattr(Text, 'set_antialiased') and callable(getattr(Text, 'set_antialiased'))


def probe_b1g2_02_has_get_antialiased():
    """O02: Text class should have a get_antialiased method that returns the stored state."""
    return hasattr(Text, 'get_antialiased') and callable(getattr(Text, 'get_antialiased'))


def probe_b1g2_03_init_antialiased_none():
    """O03: Text.__init__ should initialize antialiasing state to None."""
    t = Text()
    # Check if _antialiased exists and is None (private but observable via get_antialiased fallback behavior)
    # We can't directly access _antialiased in unchanged code, so we rely on get_antialiased returning rcParam when unset
    # But we can test initialization by checking behavior before any set call
    return t.get_antialiased() == mpl.rcParams['text.antialiased']


def probe_b1g2_04_agg_uses_get_antialiased():
    """O04: backend_agg.draw_text should use text.get_antialiased() instead of rcParams."""
    # We can't directly inspect draw_text implementation, but we can observe behavior difference
    # via gc state propagation: if gc gets antialiased from text, then setting text antialiased should affect gc
    # This requires backend setup, but we can check if gc.set_antialiased is called with text's value in draw path
    # Instead, test that Text.set_antialiased affects rendering state visible through gc usage pattern
    # Since direct observation of backend is impossible, we test the contract: gc must receive text's antialiased value
    # We'll verify this indirectly via whether gc.antialiased reflects text's setting during draw
    # But gc is internal; so instead, we test that the method signature or usage exists in patched backends
    # This probe is structural: check if backend_agg has been modified to use get_antialiased
    # Since we can't introspect backend internals, we rely on behavioral proxy: create text, set antialiased, 
    # and check if it propagates to gc in draw flow — but that requires actual rendering which is too heavy
    # Instead, we test the public contract: Text must be able to set/get, and backends must use it
    # For O04/O05, we rely on the fact that if patches are applied, the backend methods will use get_antialiased
    # So we test that the Text instance can be configured and that configuration is retrievable
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased()


def probe_b1g2_05_cairo_uses_get_antialiased():
    """O05: backend_cairo.draw_text should use text.get_antialiased() instead of rcParams."""
    # Same reasoning as probe_04 — structural contract verification via Text's API
    t = Text()
    t.set_antialiased(False)
    return t.get_antialiased()


def probe_b1g2_06_annotation_inherits():
    """O06: Annotation should inherit set_antialiased and get_antialiased methods."""
    # Annotation inherits from Text, so it should have the methods if Text has them
    from matplotlib.text import Annotation
    return (hasattr(Annotation, 'set_antialiased') and 
            hasattr(Annotation, 'get_antialiased') and
            callable(getattr(Annotation, 'set_antialiased')) and
            callable(getattr(Annotation, 'get_antialiased')))


def probe_b1g2_07_rcparam_fallback():
    """O07: When no per-text antialiasing is set, rcParams['text.antialiased'] should be used."""
    # Create text, don't set antialiased, check get_antialiased returns rcParam value
    t = Text()
    return t.get_antialiased() == mpl.rcParams['text.antialiased']


def probe_b1g2_08_set_antialiased_accepts_bool():
    """O01 [A vs C vs D]: set_antialiased should accept boolean and store it."""
    t = Text()
    t.set_antialiased(True)
    return t.get_antialiased()


def probe_b1g2_09_set_antialiased_accepts_none():
    """O03 [C vs D]: set_antialiased with None should use rcParams fallback."""
    t = Text()
    t.set_antialiased(None)
    return t.get_antialiased() == mpl.rcParams['text.antialiased']


def probe_b1g2_10_get_antialiased_after_set():
    """O02 [A vs C vs D]: get_antialiased should return the value set by set_antialiased."""
    t = Text()
    t.set_antialiased(False)
    return t.get_antialiased() == False


def probe_b1g2_11_annotation_inherits_behavior():
    """O06 [C vs D]: Annotation should behave identically to Text for antialiased."""
    from matplotlib.text import Annotation
    ann = Annotation("test", xy=(0,0))
    ann.set_antialiased(True)
    return ann.get_antialiased()


def probe_b1g2_12_text_init_accepts_antialiased_kwarg():
    """PRESERVE: Text.__init__ should accept antialiased keyword argument."""
    # Test that antialiased can be passed at construction
    try:
        t = Text(antialiased=True)
        return t.get_antialiased()
    except TypeError:
        return "no_antialiased_kwarg"


def probe_b1g2_13_text_init_none_antialiased():
    """PRESERVE [C vs D]: Text(antialiased=None) should use rcParams fallback."""
    try:
        t = Text(antialiased=None)
        return t.get_antialiased() == mpl.rcParams['text.antialiased']
    except TypeError:
        return "no_antialiased_kwarg"


def probe_b1g2_14_alias_registration():
    """PRESERVE: 'antialiased' should be registered as alias 'aa'."""
    # Check _api.define_aliases includes "antialiased": ["aa"]
    # We can't introspect define_aliases directly, but we can test if aa works in set()
    t = Text()
    try:
        t.set(aa=True)
        return t.get_antialiased()
    except (AttributeError, TypeError):
        return "no_aa_alias"


def probe_b1g2_15_annotation_init_accepts_antialiased():
    """PRESERVE [C vs D]: Annotation.__init__ should accept antialiased kwarg."""
    from matplotlib.text import Annotation
    try:
        ann = Annotation("test", xy=(0,0), antialiased=False)
        return ann.get_antialiased()
    except TypeError:
        return "no_antialiased_kwarg_in_annotation"


def probe_b1g2_16_text_update_with_antialiased():
    """PRESERVE: Text.update() should accept antialiased key."""
    t = Text()
    try:
        t.update({"antialiased": True})
        return t.get_antialiased()
    except (KeyError, AttributeError):
        return "no_antialiased_in_update"


def probe_b1g2_17_get_antialiased_returns_bool():
    """O02 [A vs C vs D]: get_antialiased should return bool (not None or other types)."""
    t = Text()
    t.set_antialiased(True)
    val = t.get_antialiased()
    return isinstance(val, bool) and val


def probe_b1g2_18_set_antialiased_coerces_to_bool():
    """O01 [C vs D]: set_antialiased should coerce non-boolean values appropriately."""
    t = Text()
    t.set_antialiased(1)
    return t.get_antialiased()


def probe_b1g2_19_text_stale_after_set():
    """O01 [C vs D]: set_antialiased should set stale=True."""
    t = Text()
    original_stale = t.stale
    t.set_antialiased(True)
    return t.stale != original_stale


def probe_b1g2_20_annotation_gets_rcparam_when_unset():
    """O07 [C vs D]: Annotation.get_antialiased() should return rcParams when not set."""
    from matplotlib.text import Annotation
    ann = Annotation("test", xy=(0,0))
    return ann.get_antialiased() == mpl.rcParams['text.antialiased']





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
