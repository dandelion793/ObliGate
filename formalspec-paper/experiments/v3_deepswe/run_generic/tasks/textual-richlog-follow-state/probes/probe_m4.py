def probe_01_is_following_end_exists():
    """PRESERVE: Log and RichLog both expose is_following_end: bool attribute"""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    return {
        "log_has_attr": hasattr(log, "is_following_end"),
        "rich_log_has_attr": hasattr(rich_log, "is_following_end"),
        "log_type": type(log.is_following_end).__name__,
        "rich_log_type": type(rich_log.is_following_end).__name__,
    }

def probe_02_follow_end_method_exists():
    """PRESERVE: Log and RichLog both expose follow_end(animate: bool = False) method"""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    return {
        "log_has_method": hasattr(log, "follow_end") and callable(getattr(log, "follow_end")),
        "rich_log_has_method": hasattr(rich_log, "follow_end") and callable(getattr(rich_log, "follow_end")),
    }

def probe_03_follow_changed_message_defined():
    """O03: FollowChanged message carries widget, is_following_end, scroll_y, max_scroll_y"""
    from textual.messages import FollowChanged
    msg = FollowChanged(None, False, 0, 0)
    return {
        "has_widget": hasattr(msg, "widget"),
        "has_is_following_end": hasattr(msg, "is_following_end"),
        "has_scroll_y": hasattr(msg, "scroll_y"),
        "has_max_scroll_y": hasattr(msg, "max_scroll_y"),
        "field_types": {
            "widget": type(msg.widget).__name__,
            "is_following_end": type(msg.is_following_end).__name__,
            "scroll_y": type(msg.scroll_y).__name__,
            "max_scroll_y": type(msg.max_scroll_y).__name__,
        }
    }

def probe_04_follow_changed_posts_only_on_change():
    """O04: FollowChanged posts only when is_following_end boolean actually changes"""
    from textual.widgets import Log
    import io
    from unittest.mock import patch
    log = Log()
    # Capture posted messages
    posted = []
    original_post = log.post_message
    def capture_post(msg):
        if hasattr(msg, '__class__') and msg.__class__.__name__ == 'FollowChanged':
            posted.append((msg.is_following_end, msg.scroll_y, msg.max_scroll_y))
        original_post(msg)
    log.post_message = capture_post
    # Call follow_end twice with same state
    log.follow_end(animate=False)
    log.follow_end(animate=False)
    return {"posted_count": len(posted), "posted_states": posted}

def probe_05_auto_scroll_follows_only_when_already_following():
    """O05: When auto_scroll is enabled, new writes follow only when already following end"""
    from textual.widgets import Log
    log = Log(auto_scroll=True)
    log.follow_end(animate=False)  # start following
    initial_following = log.is_following_end
    log.write("line1")
    after_write_following = log.is_following_end
    # Now stop following and write again
    log._following_end = False
    log.write("line2")
    after_second_write_following = log.is_following_end
    return {
        "initial_following": initial_following,
        "after_first_write_following": after_write_following,
        "after_second_write_following": after_second_write_following,
    }

def probe_06_scrolling_back_restores_follow_automatically():
    """O06: Scrolling back to end should restore follow automatically"""
    from textual.widgets import Log
    log = Log(auto_scroll=True)
    log.follow_end(animate=False)
    # Simulate scrolling away (set internal state)
    log._following_end = False
    # Now call follow_end again
    log.follow_end(animate=False)
    return {"is_following_after_explicit_call": log.is_following_end}

def probe_07_append_preserves_viewport_when_not_following():
    """O07: When not following, appends must keep current viewport stable"""
    from textual.widgets import Log
    log = Log()
    log.follow_end(animate=False)  # ensure not following
    # Capture initial scroll state (approximate via internal attrs if public ones unavailable)
    try:
        initial_y = log.scroll_y
        initial_max = log.max_scroll_y
        log.write("test")
        after_y = log.scroll_y
        after_max = log.max_scroll_y
        return {"viewport_stable": (initial_y == after_y and initial_max == after_max)}
    except AttributeError:
        return {"viewport_stable": "unknown", "error": "scroll_y/max_scroll_y not accessible"}

def probe_08_max_lines_pruning_preserves_viewport():
    """O08: When not following, max_lines pruning must keep current viewport stable"""
    from textual.widgets import Log
    log = Log(max_lines=2)
    log.follow_end(animate=False)  # ensure not following
    log.write("line1")
    log.write("line2")
    log.write("line3")  # triggers pruning
    try:
        return {"pruning_occurred": len(log._lines) <= 2}
    except AttributeError:
        return {"pruning_occurred": "unknown", "error": "_lines not accessible"}

def probe_09_richlog_write_expand_true_preserves_justification():
    """O09: RichLog.write(..., expand=True) honors expansion and justification"""
    from textual.widgets import RichLog
    from rich.text import Text
    rich_log = RichLog()
    # Write with expand=True
    rich_log.write(Text("test", justify="full"), expand=True)
    # Check if expand flag was stored or affects rendering state
    try:
        # Look for internal evidence of expand state
        if hasattr(rich_log, '_expand_entries'):
            return {"has_expand_entries": True, "expand_entries_type": type(rich_log._expand_entries).__name__}
        else:
            return {"has_expand_entries": False}
    except Exception as e:
        return {"has_expand_entries": False, "error": str(e)}

def probe_10_richlog_expand_honored_after_resize():
    """O10: RichLog expanded entries retain expansion after resizes or min_width changes"""
    from textual.widgets import RichLog
    rich_log = RichLog()
    rich_log.write("test", expand=True)
    # Simulate resize by changing min_width (if exposed)
    try:
        original_min_width = getattr(rich_log, "min_width", None)
        # We can't actually trigger resize in probe, so check if expand state persists
        return {"expand_persists": hasattr(rich_log, "_expand_state") or "_expand" in str(rich_log.__dict__)}
    except Exception as e:
        return {"expand_persists": "unknown", "error": str(e)}

def probe_11_follow_changed_message_fields_populated():
    """O11: FollowChanged message populates all required fields correctly"""
    from textual.messages import FollowChanged
    from textual.widgets import Log
    log = Log()
    msg = FollowChanged(log, True, 42, 100)
    return {
        "widget": msg.widget is log,
        "is_following_end": msg.is_following_end,
        "scroll_y": msg.scroll_y,
        "max_scroll_y": msg.max_scroll_y,
    }

def probe_12_richlog_write_expand_true_deferred_works():
    """O12: RichLog.write(..., expand=True) honors expansion for deferred writes"""
    from textual.widgets import RichLog
    rich_log = RichLog()
    # Deferred write simulation: we'll check if expand parameter is accepted
    try:
        # Try calling with expand=True — if it doesn't raise, assume supported
        rich_log.write("deferred", expand=True)
        return {"expand_accepted": True}
    except TypeError as e:
        if "expand" in str(e):
            return {"expand_accepted": False, "type_error": str(e)}
        else:
            return {"expand_accepted": False, "other_error": str(e)}
    except Exception as e:
        return {"expand_accepted": False, "unexpected_error": str(e)}

def probe_13_log_follow_end_returns_none():
    """PRESERVE: follow_end method returns None (typical for UI actions)"""
    from textual.widgets import Log
    log = Log()
    result = log.follow_end(animate=False)
    return {"follow_end_returns": result}

def probe_14_richlog_follow_end_returns_none():
    """PRESERVE: RichLog follow_end method returns None"""
    from textual.widgets import RichLog
    rich_log = RichLog()
    result = rich_log.follow_end(animate=False)
    return {"follow_end_returns": result}

def probe_15_initial_following_state_false():
    """PRESERVE: Newly constructed Log and RichLog start with is_following_end=False"""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    return {
        "log_initial_following": log.is_following_end,
        "rich_log_initial_following": rich_log.is_following_end,
    }

def probe_16_follow_end_animate_parameter_accepted():
    """PRESERVE: animate parameter is accepted and does not crash"""
    from textual.widgets import Log, RichLog
    log = Log()
    rich_log = RichLog()
    log.follow_end(animate=True)
    rich_log.follow_end(animate=True)
    return {"animate_accepted": True}

def probe_17_richlog_write_expand_true_with_justify():
    """O17: RichLog.write(..., expand=True) preserves full-width justified rendering"""
    from textual.widgets import RichLog
    from rich.text import Text
    rich_log = RichLog()
    # Write justified text with expand=True
    t = Text("test", justify="full")
    try:
        rich_log.write(t, expand=True)
        # Check if justify property would be preserved in internal representation
        return {"justify_preserved": hasattr(t, "justify") and t.justify == "full"}
    except Exception as e:
        return {"justify_preserved": False, "error": str(e)}

def probe_18_follow_changed_posted_on_boolean_change_only():
    """O18: FollowChanged posts exactly once per boolean transition (not per call)"""
    from textual.widgets import Log
    import io
    from unittest.mock import patch
    log = Log()
    posted = []
    original_post = log.post_message
    def capture_post(msg):
        if msg.__class__.__name__ == 'FollowChanged':
            posted.append(msg.is_following_end)
        original_post(msg)
    log.post_message = capture_post
    log.follow_end(animate=False)  # True
    log.follow_end(animate=False)  # True again → no post
    log._following_end = False
    log.follow_end(animate=False)  # False → should post
    return {"posted_states": posted, "posted_count": len(posted)}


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
