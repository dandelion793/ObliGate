import sys
import os
from unittest.mock import patch, MagicMock

def probe_01_override_settings_custom_tags():
    """O01: Message.level_tag should return correct tag value based on current settings.MESSAGE_TAGS when using @override_settings"""
    # Import inside function to avoid early settings access
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # First ensure settings are configured (minimal setup)
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Create a message with INFO level
    msg = Message(20, "test message")
    
    # Get level_tag before override
    original_tag = msg.level_tag
    
    # Override with custom MESSAGE_TAGS
    with override_settings(MESSAGE_TAGS={20: 'custom-info'}):
        # Create new message after override to get updated LEVEL_TAGS
        msg_after = Message(20, "test message")
        return msg_after.level_tag

def probe_02_default_tags_no_override():
    """O02: Message.level_tag should return default tag (e.g., 'info') for standard message levels when no custom MESSAGE_TAGS is set"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Create message with standard INFO level
    msg = Message(constants.INFO, "test message")
    return msg.level_tag

def probe_03_no_corresponding_tag():
    """O03: Message.level_tag should return empty string when message level has no corresponding tag in DEFAULT_TAGS or settings.MESSAGE_TAGS"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Use a non-standard level that has no default mapping
    msg = Message(999, "test message")
    return msg.level_tag

def probe_04_level_tags_dynamic_update():
    """O04: LEVEL_TAGS variable should be updated dynamically to reflect changes to settings.MESSAGE_TAGS made via @override_settings"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import LEVEL_TAGS
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Get original LEVEL_TAGS
    original_tags = dict(LEVEL_TAGS)
    
    # Override with custom tags and check if LEVEL_TAGS changed
    with override_settings(MESSAGE_TAGS={10: 'debug-custom'}):
        # We need to re-import or access the module's LEVEL_TAGS after override
        # Since LEVEL_TAGS is module-level, we'll check by creating a message
        from django.contrib.messages.storage.base import Message
        msg = Message(10, "test")
        return msg.level_tag

def probe_05_preserve_existing_behavior():
    """PRESERVE: Existing behavior for message tags must be preserved for all cases not involving @override_settings(MESSAGE_TAGS=...)"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Test standard levels
    info_msg = Message(constants.INFO, "info")
    warning_msg = Message(constants.WARNING, "warning")
    error_msg = Message(constants.ERROR, "error")
    
    return {
        'info': info_msg.level_tag,
        'warning': warning_msg.level_tag,
        'error': error_msg.level_tag
    }

def probe_06_override_settings_multiple_levels():
    """O01: Test override_settings with multiple custom levels"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={10: 'debug-new', 20: 'info-new', 30: 'success-new'}):
        debug_msg = Message(10, "debug")
        info_msg = Message(20, "info")
        success_msg = Message(30, "success")
        return {
            'debug': debug_msg.level_tag,
            'info': info_msg.level_tag,
            'success': success_msg.level_tag
        }

def probe_07_override_settings_empty_dict():
    """O04: Test override_settings with empty MESSAGE_TAGS dict"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={}):
        msg = Message(20, "test")
        return msg.level_tag

def probe_08_override_settings_none_value():
    """O03: Test override_settings with None for a level (should result in empty string)"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={999: None}):
        msg = Message(999, "test")
        return msg.level_tag

def probe_09_preserve_default_mapping():
    """PRESERVE: Verify default mapping for standard levels remains unchanged"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Standard levels should map to standard tags
    levels_and_expected = [
        (constants.DEBUG, 'debug'),
        (constants.INFO, 'info'),
        (constants.SUCCESS, 'success'),
        (constants.WARNING, 'warning'),
        (constants.ERROR, 'error'),
    ]
    
    results = {}
    for level, expected in levels_and_expected:
        msg = Message(level, "test")
        results[f"level_{level}"] = msg.level_tag
    
    return results

def probe_10_override_settings_partial_override():
    """O01: Test override_settings with partial override (some levels overridden, others not)"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Override only DEBUG level
    with override_settings(MESSAGE_TAGS={10: 'debug-custom'}):
        debug_msg = Message(10, "debug")
        info_msg = Message(constants.INFO, "info")  # Should use default
        return {
            'debug': debug_msg.level_tag,
            'info': info_msg.level_tag
        }

def probe_11_override_settings_string_level():
    """O01: Test override_settings with string level keys (should work as well)"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Django settings can have string keys, but our code uses int(level), so test both
    with override_settings(MESSAGE_TAGS={'10': 'debug-str'}):
        msg = Message(10, "debug")
        return msg.level_tag

def probe_12_preserve_level_tag_property():
    """PRESERVE: Message.level_tag property should continue to work as property (not method)"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    msg = Message(constants.INFO, "test")
    # Check it's a property by accessing without parentheses
    return isinstance(msg.level_tag, str)

def probe_13_override_settings_nested_context():
    """O04: Test nested override_settings contexts"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Outer override
    with override_settings(MESSAGE_TAGS={20: 'outer-info'}):
        msg_outer = Message(20, "outer")
        # Inner override
        with override_settings(MESSAGE_TAGS={20: 'inner-info'}):
            msg_inner = Message(20, "inner")
        # Back to outer
        msg_outer2 = Message(20, "outer2")
    
    return {
        'outer_first': msg_outer.level_tag,
        'inner': msg_inner.level_tag,
        'outer_second': msg_outer2.level_tag
    }

def probe_14_override_settings_nonexistent_level():
    """O03: Test override_settings with level that doesn't exist in DEFAULT_TAGS and isn't overridden"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    # Level 999 is not in DEFAULT_TAGS and we won't override it
    with override_settings(MESSAGE_TAGS={10: 'debug'}):
        msg = Message(999, "test")
        return msg.level_tag

def probe_15_preserve_message_creation():
    """PRESERVE: Message creation should work without errors for standard cases"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    try:
        msg = Message(constants.INFO, "test message", extra_tags="extra")
        return {
            'level': msg.level,
            'message': msg.message,
            'extra_tags': msg.extra_tags,
            'tags': msg.tags,
            'level_tag': msg.level_tag
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_16_override_settings_empty_string_tag():
    """O01: Test override_settings with empty string tag"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={20: ''}):
        msg = Message(20, "test")
        return msg.level_tag

def probe_17_override_settings_zero_level():
    """O01: Test override_settings with level 0"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={0: 'zero'}):
        msg = Message(0, "test")
        return msg.level_tag

def probe_18_preserve_tags_property():
    """PRESERVE: Message.tags property should continue to work correctly"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    msg = Message(constants.INFO, "test", extra_tags="custom")
    return msg.tags

def probe_19_override_settings_boolean_tag():
    """O01: Test override_settings with boolean tag (should convert to string)"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={20: True}):
        msg = Message(20, "test")
        return msg.level_tag

def probe_20_override_settings_unicode_tag():
    """O01: Test override_settings with unicode tag"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Ensure settings are configured
    if not hasattr(settings, '_wrapped'):
        from django.conf import Settings
        settings._wrapped = Settings('test')
    
    with override_settings(MESSAGE_TAGS={20: 'café'}):
        msg = Message(20, "test")
        return msg.level_tag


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
