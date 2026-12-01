import sys
from unittest.mock import patch, MagicMock

def probe_01_level_tags_initial_value():
    """PRESERVE: LEVEL_TAGS is initialized from utils.get_level_tags() at module load time"""
    from django.contrib.messages.storage.base import LEVEL_TAGS
    return dict(LEVEL_TAGS)

def probe_02_message_level_tag_before_override():
    """PRESERVE: Message.level_tag returns correct tag for standard level before override"""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    msg = Message(constants.INFO, "test")
    return msg.level_tag

def probe_03_message_level_tag_after_override_settings():
    """O03: Message.level_tag reflects updated LEVEL_TAGS after @override_settings changes MESSAGE_LEVEL_TAGS"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    # Capture original LEVEL_TAGS
    original_tags = dict(LEVEL_TAGS)
    
    # Apply override that should update LEVEL_TAGS
    with override_settings(MESSAGE_LEVEL_TAGS={constants.DEBUG: 'debug-test'}):
        # Create message with DEBUG level
        msg = Message(constants.DEBUG, "test")
        result = msg.level_tag
    
    # Verify LEVEL_TAGS was updated in the context
    return result

def probe_04_level_tags_identity_after_override():
    """O03: LEVEL_TAGS object identity changes when @override_settings modifies MESSAGE_LEVEL_TAGS"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import LEVEL_TAGS
    
    original_id = id(LEVEL_TAGS)
    
    with override_settings(MESSAGE_LEVEL_TAGS={'custom': 'custom-tag'}):
        modified_id = id(LEVEL_TAGS)
    
    return (original_id != modified_id)

def probe_05_message_level_tag_with_custom_level():
    """O03: Message.level_tag returns custom tag for level defined in MESSAGE_LEVEL_TAGS override"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    custom_level = 999
    with override_settings(MESSAGE_LEVEL_TAGS={custom_level: 'custom-level'}):
        msg = Message(custom_level, "test")
        return msg.level_tag

def probe_06_message_level_tag_fallback_to_empty():
    """O03: Message.level_tag returns empty string for level not present in overridden LEVEL_TAGS"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Override with only a subset of levels
    with override_settings(MESSAGE_LEVEL_TAGS={10: 'debug'}):
        msg = Message(20, "test")  # 20 is not in the override
        return msg.level_tag

def probe_07_level_tags_persistence_across_overrides():
    """O03: LEVEL_TAGS reflects the most recent @override_settings, not cumulative"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import LEVEL_TAGS
    
    with override_settings(MESSAGE_LEVEL_TAGS={'a': 'A'}):
        with override_settings(MESSAGE_LEVEL_TAGS={'b': 'B'}):
            return dict(LEVEL_TAGS)

def probe_08_message_level_tag_in_nested_context():
    """O03: Message.level_tag works correctly when @override_settings is used in nested contexts"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    with override_settings(MESSAGE_LEVEL_TAGS={constants.ERROR: 'error-custom'}):
        msg1 = Message(constants.ERROR, "first")
        with override_settings(MESSAGE_LEVEL_TAGS={constants.ERROR: 'error-nested'}):
            msg2 = Message(constants.ERROR, "second")
        msg3 = Message(constants.ERROR, "third")
    
    return (msg1.level_tag, msg2.level_tag, msg3.level_tag)

def probe_09_level_tags_with_none_override():
    """O03: LEVEL_TAGS handles None value in MESSAGE_LEVEL_TAGS override gracefully"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import LEVEL_TAGS
    
    with override_settings(MESSAGE_LEVEL_TAGS=None):
        return dict(LEVEL_TAGS)

def probe_10_message_level_tag_after_multiple_overrides():
    """O03: Message.level_tag reflects the last applied @override_settings even after multiple layers"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Chain multiple overrides
    with override_settings(MESSAGE_LEVEL_TAGS={constants.INFO: 'info-1'}):
        msg1 = Message(constants.INFO, "one")
        with override_settings(MESSAGE_LEVEL_TAGS={constants.INFO: 'info-2'}):
            msg2 = Message(constants.INFO, "two")
            with override_settings(MESSAGE_LEVEL_TAGS={constants.INFO: 'info-3'}):
                msg3 = Message(constants.INFO, "three")
    
    return (msg1.level_tag, msg2.level_tag, msg3.level_tag)

def probe_11_level_tags_with_empty_dict_override():
    """O03: LEVEL_TAGS becomes empty dict when MESSAGE_LEVEL_TAGS is overridden with empty dict"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import LEVEL_TAGS
    
    with override_settings(MESSAGE_LEVEL_TAGS={}):
        return dict(LEVEL_TAGS)

def probe_12_message_level_tag_with_string_keys():
    """O03: Message.level_tag works when MESSAGE_LEVEL_TAGS uses string keys that convert to int"""
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Django's get_level_tags may accept string keys that map to int levels
    with override_settings(MESSAGE_LEVEL_TAGS={'10': 'debug-str'}):
        msg = Message(10, "test")
        return msg.level_tag

def probe_13_preserve_default_level_tags_structure():
    """PRESERVE: Default LEVEL_TAGS contains standard mapping for INFO, SUCCESS, WARNING, ERROR, DEBUG"""
    from django.contrib.messages.storage.base import LEVEL_TAGS
    from django.contrib.messages import constants
    expected_keys = {constants.DEBUG, constants.INFO, constants.SUCCESS, constants.WARNING, constants.ERROR}
    actual_keys = set(LEVEL_TAGS.keys())
    return sorted(list(actual_keys & expected_keys))

def probe_14_preserve_message_tags_property():
    """PRESERVE: Message.tags property combines extra_tags and level_tag correctly"""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    msg = Message(constants.INFO, "test", extra_tags="custom")
    return msg.tags

def probe_15_preserve_message_level_tag_with_extra_tags():
    """PRESERVE: Message.level_tag is independent of extra_tags value"""
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    msg1 = Message(constants.INFO, "test", extra_tags="first")
    msg2 = Message(constants.INFO, "test", extra_tags="second")
    return (msg1.level_tag, msg2.level_tag)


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
