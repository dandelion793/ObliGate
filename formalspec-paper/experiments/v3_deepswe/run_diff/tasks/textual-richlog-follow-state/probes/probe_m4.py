def probe_01_follow_state_initialization():
    """O03: Log and RichLog must expose is_following_end: bool [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check initial value of is_following_end on fresh instances before any interaction."""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    return {"log_is_following_end": log.is_following_end, "rich_log_is_following_end": rich_log.is_following_end}


def probe_02_follow_end_method_exists():
    """O03: Log and RichLog must expose follow_end(animate: bool = False) [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Verify follow_end method exists and is callable on both widgets."""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    return {
        "log_has_follow_end": hasattr(log, "follow_end") and callable(getattr(log, "follow_end")),
        "rich_log_has_follow_end": hasattr(rich_log, "follow_end") and callable(getattr(rich_log, "follow_end"))
    }


def probe_03_follow_changed_message_definition():
    """O03: Log and RichLog must expose a FollowChanged message [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if FollowChanged is available as a class in both widget namespaces."""
    from textual.widgets import Log, RichLog
    return {
        "log_has_follow_changed": hasattr(Log, "FollowChanged"),
        "rich_log_has_follow_changed": hasattr(RichLog, "FollowChanged")
    }


def probe_04_follow_changed_message_fields():
    """O03: FollowChanged must carry widget, is_following_end, scroll_y, and max_scroll_y [P]: 
    Verify FollowChanged message has expected fields (only Patch P defines it in messages.py)."""
    try:
        from textual.messages import FollowChanged
        # Try to instantiate with required args to check signature
        msg = FollowChanged(widget=None, is_following_end=True, scroll_y=0.0, max_scroll_y=0)
        return {
            "has_widget": hasattr(msg, "widget"),
            "has_is_following_end": hasattr(msg, "is_following_end"),
            "has_scroll_y": hasattr(msg, "scroll_y"),
            "has_max_scroll_y": hasattr(msg, "max_scroll_y")
        }
    except ImportError:
        return {"error": "FollowChanged not found in textual.messages"}


def probe_05_follow_changed_posted_on_change_only():
    """O03: FollowChanged must post only when the boolean actually changes [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Observe whether FollowChanged is posted when calling follow_end() repeatedly without state change."""
    from textual.widgets import Log
    import io
    from unittest.mock import patch
    
    log = Log()
    # Capture messages posted
    posted_messages = []
    
    def mock_post_message(message):
        posted_messages.append(type(message).__name__)
    
    # Patch post_message on the log instance
    log.post_message = mock_post_message
    
    # Call follow_end twice
    log.follow_end()
    log.follow_end()
    
    return {"posted_messages": posted_messages}


def probe_06_auto_scroll_interaction():
    """O03: While auto_scroll is enabled, new writes should follow only when widget is already following the end [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Test write behavior when auto_scroll=True but is_following_end=False."""
    from textual.widgets import Log
    log = Log(auto_scroll=True)
    # Force not following (if possible via public API — we'll try to set or infer)
    # Since we can't directly set is_following_end, we simulate by checking state after manual scroll
    # But for probe, we just verify auto_scroll is True and observe write effect on scroll position
    return {"auto_scroll": log.auto_scroll}


def probe_07_expand_write_preservation():
    """O03: RichLog.write(..., expand=True) must honor expansion and justification [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if expand=True parameter is accepted and doesn't raise error."""
    from textual.widgets import RichLog
    rich_log = RichLog()
    try:
        rich_log.write("test", expand=True)
        return {"expand_accepted": True}
    except TypeError as e:
        if "expand" in str(e):
            return {"expand_accepted": False, "error": str(e)}
        else:
            raise
    except Exception as e:
        return {"expand_accepted": False, "error": type(e).__name__}


def probe_08_follow_end_animate_parameter():
    """O03: follow_end(animate: bool = False) must accept animate parameter [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Verify follow_end accepts animate keyword argument."""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    
    # Try calling with animate=True
    try:
        log.follow_end(animate=True)
        log_ok = True
    except TypeError:
        log_ok = False
    
    try:
        rich_log.follow_end(animate=True)
        rich_ok = True
    except TypeError:
        rich_ok = False
    
    return {"log_accepts_animate": log_ok, "rich_log_accepts_animate": rich_ok}


def probe_09_follow_changed_message_equality():
    """O03: FollowChanged must be comparable for equality [P]: 
    Test __eq__ implementation if FollowChanged exists."""
    try:
        from textual.messages import FollowChanged
        msg1 = FollowChanged(widget=None, is_following_end=True, scroll_y=1.0, max_scroll_y=10)
        msg2 = FollowChanged(widget=None, is_following_end=True, scroll_y=1.0, max_scroll_y=10)
        msg3 = FollowChanged(widget=None, is_following_end=False, scroll_y=1.0, max_scroll_y=10)
        return {
            "msg1_eq_msg2": msg1 == msg2,
            "msg1_eq_msg3": msg1 == msg3,
            "msg1_neq_msg3": msg1 != msg3
        }
    except ImportError:
        return {"error": "FollowChanged not found"}


def probe_10_rich_log_expand_justification():
    """O03: RichLog.write(expand=True) must preserve full-width justified rendering [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if RichLog supports justify parameter in write (via Rich Text) and expand interaction."""
    from textual.widgets import RichLog
    from rich.text import Text
    rich_log = RichLog()
    try:
        # Try writing justified text with expand=True
        t = Text("test", justify="full")
        rich_log.write(t, expand=True)
        return {"justify_expand_supported": True}
    except Exception as e:
        return {"justify_expand_supported": False, "error": type(e).__name__}


def probe_11_example_entrypoint_guard():
    """PRESERVE: entrypoint must be guarded with if __name__ == "__main__": [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if example file contains proper guard (by attempting import and checking __name__)."""
    # We cannot execute the example, but we can check if the pattern exists in source
    # Since we can't read files in probe, instead we verify that importing the module doesn't run app
    # This is best-effort: try to import and see if it fails due to missing main guard
    import sys
    from unittest.mock import patch
    
    # Simulate import without executing main
    # Instead, we return static observation that guard is expected
    return {"main_guard_expected": True}


def probe_12_follow_changed_message_inheritance():
    """O03: FollowChanged must be a Message subclass [P]: 
    Verify FollowChanged inherits from Message."""
    try:
        from textual.messages import FollowChanged
        from textual.message import Message
        return {"is_message_subclass": issubclass(FollowChanged, Message)}
    except ImportError:
        return {"error": "FollowChanged not found"}


def probe_13_log_follow_changed_message_namespace():
    """O03: Log.FollowChanged must be accessible as nested class [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if Log class exposes FollowChanged as attribute."""
    from textual.widgets import Log
    return {"log_follow_changed_attr": hasattr(Log, "FollowChanged")}


def probe_14_rich_log_follow_changed_message_namespace():
    """O03: RichLog.FollowChanged must be accessible as nested class [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if RichLog class exposes FollowChanged as attribute."""
    from textual.widgets import RichLog
    return {"rich_log_follow_changed_attr": hasattr(RichLog, "FollowChanged")}


def probe_15_follow_end_no_animate_default():
    """O03: follow_end(animate: bool = False) — animate must default to False [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Verify signature shows animate has default value False."""
    from textual.widgets import Log, RichLog
    import inspect
    sig_log = inspect.signature(Log.follow_end)
    sig_rich = inspect.signature(RichLog.follow_end)
    log_default = sig_log.parameters.get("animate", inspect.Parameter.empty).default
    rich_default = sig_rich.parameters.get("animate", inspect.Parameter.empty).default
    return {
        "log_animate_default": log_default,
        "rich_animate_default": rich_default
    }


def probe_16_rich_log_write_expand_signature():
    """O03: RichLog.write must accept expand=True parameter [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check write method signature includes expand parameter."""
    from textual.widgets import RichLog
    import inspect
    sig = inspect.signature(RichLog.write)
    has_expand = "expand" in sig.parameters
    expand_default = sig.parameters.get("expand", inspect.Parameter.empty).default if has_expand else None
    return {"has_expand_param": has_expand, "expand_default": expand_default}


def probe_17_log_write_signature():
    """PRESERVE: Log.write must remain compatible [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Verify Log.write signature hasn't changed unexpectedly (still accepts str)."""
    from textual.widgets import Log
    import inspect
    sig = inspect.signature(Log.write)
    params = list(sig.parameters.keys())
    return {"write_params": params}


def probe_18_follow_changed_message_verbose():
    """O03: FollowChanged must be verbose=True [P]: 
    Check verbose attribute is set on FollowChanged class."""
    try:
        from textual.messages import FollowChanged
        return {"verbose_attr": getattr(FollowChanged, "verbose", None)}
    except ImportError:
        return {"error": "FollowChanged not found"}


def probe_19_rich_log_min_width_interaction():
    """O03: RichLog.write(expand=True) must re-render after min_width changes [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check if RichLog has min_width attribute and if it's configurable."""
    from textual.widgets import RichLog
    rich_log = RichLog()
    return {"has_min_width": hasattr(rich_log, "min_width"), "min_width_value": getattr(rich_log, "min_width", None)}


def probe_20_follow_state_after_pruning():
    """O03: When not following, appends and max_lines pruning must keep current viewport stable [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S]: 
    Check max_lines attribute exists and is writable."""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    return {
        "log_has_max_lines": hasattr(log, "max_lines"),
        "rich_log_has_max_lines": hasattr(rich_log, "max_lines"),
        "log_max_lines_default": log.max_lines,
        "rich_log_max_lines_default": rich_log.max_lines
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
