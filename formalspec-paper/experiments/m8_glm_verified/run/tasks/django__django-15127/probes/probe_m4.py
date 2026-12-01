"""
Behaviour probes for the LEVEL_TAGS / override_settings change request.
Each probe observes; it never asserts.
"""


def probe_01_builtin_level_tags():
    """O03: Message.level_tag returns correct tags for all built-in levels without override."""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    return {
        'DEBUG': Message(constants.DEBUG, "t").level_tag,
        'INFO': Message(constants.INFO, "t").level_tag,
        'SUCCESS': Message(constants.SUCCESS, "t").level_tag,
        'WARNING': Message(constants.WARNING, "t").level_tag,
        'ERROR': Message(constants.ERROR, "t").level_tag,
    }


def probe_02_custom_level_tag_with_override():
    """O01: Message.level_tag returns correct tag for custom level inside override_settings."""
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        return Message(99, "t").level_tag


def probe_03_level_tags_var_with_override():
    """O02: LEVEL_TAGS module variable reflects overridden MESSAGE_TAGS."""
    from django.contrib.messages.storage import base
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        return base.LEVEL_TAGS.get(99, '')


def probe_04_level_tags_during_and_after_override():
    """O02: LEVEL_TAGS contains custom level during override and not after."""
    from django.contrib.messages.storage import base
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        during = base.LEVEL_TAGS.get(99, '')
    after = base.LEVEL_TAGS.get(99, '')
    return {'during': during, 'after': after}


def probe_05_level_tag_during_and_after_override():
    """O02: Message.level_tag for custom level is correct during override and empty after."""
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        during = Message(99, "t").level_tag
    after = Message(99, "t").level_tag
    return {'during': during, 'after': after}


def probe_06_override_builtin_level_tag():
    """O01: Message.level_tag returns overridden tag for built-in level when MESSAGE_TAGS overrides it."""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={constants.ERROR: 'danger'}):
        return Message(constants.ERROR, "t").level_tag


def probe_07_builtin_tag_restored_after_override():
    """O02: Built-in level_tag reverts to default after override_settings exits."""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={constants.ERROR: 'danger'}):
        during = Message(constants.ERROR, "t").level_tag
    after = Message(constants.ERROR, "t").level_tag
    return {'during': during, 'after': after}


def probe_08_tags_custom_level_with_override():
    """O04: Message.tags includes correct level_tag for custom level with override."""
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        return Message(99, "t").tags


def probe_09_tags_extra_and_builtin_level():
    """O04: Message.tags includes both extra_tags and built-in level_tag."""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    return Message(constants.ERROR, "t", extra_tags="extra").tags


def probe_10_tags_custom_level_with_extra():
    """O04: Message.tags includes both extra_tags and custom level_tag with override."""
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        return Message(99, "t", extra_tags="extra").tags


def probe_11_nested_override_settings():
    """O02: Nested override_settings correctly updates LEVEL_TAGS at each level."""
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'outer'}):
        outer = Message(99, "t").level_tag
        with override_settings(MESSAGE_TAGS={99: 'inner'}):
            inner = Message(99, "t").level_tag
        after_inner = Message(99, "t").level_tag
    return {'outer': outer, 'inner': inner, 'after_inner': after_inner}


def probe_12_empty_msg_tags_override_builtin():
    """PRESERVE: Built-in level tags still work when MESSAGE_TAGS is overridden to empty dict."""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={}):
        return Message(constants.ERROR, "t").level_tag


def probe_13_override_settings_sufficient():
    """O05: override_settings(MESSAGE_TAGS=...) alone suffices without manual LEVEL_TAGS patching."""
    from django.contrib.messages.storage import base
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom'}):
        level_tags_has_custom = 99 in base.LEVEL_TAGS
        msg_level_tag = Message(99, "t").level_tag
        msg_tags = Message(99, "t").tags
    return {
        'level_tags_has_custom': level_tags_has_custom,
        'msg_level_tag': msg_level_tag,
        'msg_tags': msg_tags,
    }


def probe_14_unknown_level_empty_tag():
    """PRESERVE: Message.level_tag returns empty string for unknown level without override."""
    from django.contrib.messages.storage.base import Message
    return Message(999, "t").level_tag


def probe_15_tags_only_extra_unknown_level():
    """PRESERVE: Message.tags with extra_tags but unknown level returns just extra_tags."""
    from django.contrib.messages.storage.base import Message
    return Message(999, "t", extra_tags="extra").tags


def probe_16_level_tags_default_contents():
    """PRESERVE: LEVEL_TAGS contains all built-in level tags by default."""
    from django.contrib.messages.storage import base
    from django.contrib.messages import constants
    return {
        constants.DEBUG: base.LEVEL_TAGS.get(constants.DEBUG),
        constants.INFO: base.LEVEL_TAGS.get(constants.INFO),
        constants.SUCCESS: base.LEVEL_TAGS.get(constants.SUCCESS),
        constants.WARNING: base.LEVEL_TAGS.get(constants.WARNING),
        constants.ERROR: base.LEVEL_TAGS.get(constants.ERROR),
    }


def probe_17_multiple_custom_levels():
    """O01: Multiple custom levels in a single override_settings are all reflected."""
    from django.contrib.messages.storage.base import Message
    from django.test.utils import override_settings
    with override_settings(MESSAGE_TAGS={99: 'custom99', 100: 'custom100'}):
        return {
            99: Message(99, "t").level_tag,
            100: Message(100, "t").level_tag,
        }


def probe_18_tags_both_empty():
    """PRESERVE: Message.tags returns empty string when both extra_tags and level_tag are falsy."""
    from django.contrib.messages.storage.base import Message
    return Message(999, "t").tags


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
