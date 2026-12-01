import sys
from unittest import TestCase

def probe_01_override_settings_custom_tags():
    """O01: Message.level_tag returns correct tag based on current settings.MESSAGE_TAGS when using @override_settings
    O01 [B vs D]: Patch B recalculates LEVEL_TAGS on every access, Patch D updates LEVEL_TAGS once on setting change
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Create a message with INFO level (default 20)
    msg = Message(20, "test")
    
    # Check default behavior first
    default_tag = msg.level_tag
    
    # Override MESSAGE_TAGS to map INFO to 'custom-info'
    with override_settings(MESSAGE_TAGS={20: 'custom-info'}):
        # Get level_tag after override
        overridden_tag = msg.level_tag
    
    return {
        'default_tag': default_tag,
        'overridden_tag': overridden_tag,
        'is_custom': overridden_tag == 'custom-info',
        'is_default': default_tag == 'info'  # standard default for INFO level
    }

def probe_02_default_tags_no_override():
    """O02: Message.level_tag returns default tag (e.g., 'info') for standard levels when no custom MESSAGE_TAGS is set
    PRESERVE: Existing behavior for standard message levels without override
    """
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Test standard message levels
    info_msg = Message(constants.INFO, "info")
    success_msg = Message(constants.SUCCESS, "success")
    warning_msg = Message(constants.WARNING, "warning")
    error_msg = Message(constants.ERROR, "error")
    
    return {
        'info': info_msg.level_tag,
        'success': success_msg.level_tag,
        'warning': warning_msg.level_tag,
        'error': error_msg.level_tag
    }

def probe_03_unknown_level_no_tag():
    """O03: Message.level_tag returns empty string when message level has no corresponding tag in DEFAULT_TAGS or settings.MESSAGE_TAGS
    O03 [B vs D]: Both patches handle this, but we verify the behavior is consistent
    """
    from django.contrib.messages.storage.base import Message
    from django.conf import settings
    from django.test.utils import override_settings
    
    # Use a level that's not in DEFAULT_TAGS (e.g., 999)
    unknown_msg = Message(999, "unknown")
    
    # Check without override
    no_override_result = unknown_msg.level_tag
    
    # Check with override that doesn't include 999
    with override_settings(MESSAGE_TAGS={20: 'custom'}):
        with_override_result = unknown_msg.level_tag
    
    return {
        'no_override': no_override_result,
        'with_override': with_override_result,
        'both_empty': no_override_result == '' and with_override_result == ''
    }

def probe_04_level_tags_updated_dynamically():
    """O04: LEVEL_TAGS variable should be updated dynamically to reflect changes to settings.MESSAGE_TAGS via @override_settings
    O04 [B vs D]: Patch B recalculates every time, Patch D updates global LEVEL_TAGS once per setting change
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    # Store original LEVEL_TAGS
    original_level_tags = LEVEL_TAGS.copy()
    
    # Create message before override
    msg = Message(constants.INFO, "test")
    
    # Check LEVEL_TAGS before override
    before_override = LEVEL_TAGS.get(constants.INFO, '')
    
    # Override MESSAGE_TAGS
    with override_settings(MESSAGE_TAGS={constants.INFO: 'overridden-info'}):
        # Check LEVEL_TAGS inside override context
        inside_override = LEVEL_TAGS.get(constants.INFO, '')
        
        # Check message level_tag inside override context
        inside_msg_tag = msg.level_tag
    
    # Check LEVEL_TAGS after override (should be restored to original if patch D works correctly)
    after_override = LEVEL_TAGS.get(constants.INFO, '')
    
    return {
        'original_info_tag': original_level_tags.get(constants.INFO, ''),
        'before_override': before_override,
        'inside_override': inside_override,
        'inside_msg_tag': inside_msg_tag,
        'after_override': after_override,
        'level_tags_restored': after_override == original_level_tags.get(constants.INFO, '')
    }

def probe_05_preserve_existing_behavior():
    """PRESERVE: Existing behavior for message tags must be preserved for all cases not involving @override_settings(MESSAGE_TAGS=...)
    PRESERVE [A vs C]: Patches A and C are empty, so they preserve existing behavior exactly
    """
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Test various standard scenarios without any override
    info_msg = Message(constants.INFO, "info")
    debug_msg = Message(constants.DEBUG, "debug")
    success_msg = Message(constants.SUCCESS, "success")
    warning_msg = Message(constants.WARNING, "warning")
    error_msg = Message(constants.ERROR, "error")
    
    return {
        'info': info_msg.level_tag,
        'debug': debug_msg.level_tag,
        'success': success_msg.level_tag,
        'warning': warning_msg.level_tag,
        'error': error_msg.level_tag
    }

def probe_06_multiple_overrides_same_session():
    """O01 [B vs D]: Behavior when multiple @override_settings are applied in sequence
    Tests whether LEVEL_TAGS state persists correctly across multiple overrides
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    msg = Message(constants.INFO, "test")
    
    # First override
    with override_settings(MESSAGE_TAGS={constants.INFO: 'first'}):
        first_tag = msg.level_tag
        first_level_tags = LEVEL_TAGS.get(constants.INFO, '')
        
        # Second override nested
        with override_settings(MESSAGE_TAGS={constants.INFO: 'second'}):
            second_tag = msg.level_tag
            second_level_tags = LEVEL_TAGS.get(constants.INFO, '')
    
    # After both overrides
    after_both = LEVEL_TAGS.get(constants.INFO, '')
    
    return {
        'first_tag': first_tag,
        'first_level_tags': first_level_tags,
        'second_tag': second_tag,
        'second_level_tags': second_level_tags,
        'after_both': after_both
    }

def probe_07_override_with_partial_mapping():
    """O01 [B vs D]: Behavior when MESSAGE_TAGS only maps some levels, others should fall back to defaults
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # INFO is mapped, WARNING is not mapped in override
    with override_settings(MESSAGE_TAGS={constants.INFO: 'custom-info'}):
        info_msg = Message(constants.INFO, "info")
        warning_msg = Message(constants.WARNING, "warning")
        
        info_tag = info_msg.level_tag
        warning_tag = warning_msg.level_tag
    
    return {
        'info_tag': info_tag,
        'warning_tag': warning_tag,
        'info_is_custom': info_tag == 'custom-info',
        'warning_is_default': warning_tag == 'warning'
    }

def probe_08_override_empty_message_tags():
    """O03 [B vs D]: Behavior when MESSAGE_TAGS is overridden to empty dict
    Should result in empty strings for all levels
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    with override_settings(MESSAGE_TAGS={}):
        info_msg = Message(constants.INFO, "info")
        error_msg = Message(constants.ERROR, "error")
        
        info_tag = info_msg.level_tag
        error_tag = error_msg.level_tag
    
    return {
        'info_tag': info_tag,
        'error_tag': error_tag,
        'both_empty': info_tag == '' and error_tag == ''
    }

def probe_09_override_non_standard_levels():
    """O03 [B vs D]: Behavior when MESSAGE_TAGS maps non-standard levels that aren't in DEFAULT_TAGS
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    
    # Use level 999 which is not in DEFAULT_TAGS
    with override_settings(MESSAGE_TAGS={999: 'custom-999'}):
        msg = Message(999, "custom level")
        tag = msg.level_tag
    
    return {
        'custom_level_tag': tag,
        'is_custom': tag == 'custom-999'
    }

def probe_10_concurrent_override_scenarios():
    """O04 [B vs D]: Behavior when multiple threads might access LEVEL_TAGS - test single-threaded but different contexts
    Simulate different override contexts affecting the same global LEVEL_TAGS
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    # Store original state
    original_info = LEVEL_TAGS.get(constants.INFO, '')
    
    # First context
    with override_settings(MESSAGE_TAGS={constants.INFO: 'context1'}):
        context1_tag = LEVEL_TAGS.get(constants.INFO, '')
        msg1 = Message(constants.INFO, "msg1")
        msg1_tag = msg1.level_tag
    
    # Second context with different mapping
    with override_settings(MESSAGE_TAGS={constants.INFO: 'context2'}):
        context2_tag = LEVEL_TAGS.get(constants.INFO, '')
        msg2 = Message(constants.INFO, "msg2")
        msg2_tag = msg2.level_tag
    
    # Back to original
    original_after = LEVEL_TAGS.get(constants.INFO, '')
    
    return {
        'original_before': original_info,
        'context1_tag': context1_tag,
        'msg1_tag': msg1_tag,
        'context2_tag': context2_tag,
        'msg2_tag': msg2_tag,
        'original_after': original_after
    }

def probe_11_override_settings_vs_direct_assignment():
    """PRESERVE: Verify that direct assignment to settings.MESSAGE_TAGS (not via override) behaves consistently
    This tests the baseline behavior that should be preserved
    """
    from django.conf import settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    # Save original
    original_message_tags = getattr(settings, 'MESSAGE_TAGS', None)
    
    try:
        # Direct assignment (not recommended but possible)
        settings.MESSAGE_TAGS = {constants.INFO: 'direct-info'}
        
        # LEVEL_TAGS should not be updated by direct assignment (only by override_settings)
        level_tags_before = LEVEL_TAGS.get(constants.INFO, '')
        
        # Create message
        msg = Message(constants.INFO, "test")
        msg_tag = msg.level_tag
        
        return {
            'level_tags_before': level_tags_before,
            'msg_tag': msg_tag,
            'settings_direct': getattr(settings, 'MESSAGE_TAGS', {}).get(constants.INFO, '')
        }
    finally:
        # Restore
        if original_message_tags is None:
            if hasattr(settings, 'MESSAGE_TAGS'):
                delattr(settings, 'MESSAGE_TAGS')
        else:
            settings.MESSAGE_TAGS = original_message_tags

def probe_12_override_with_none_value():
    """O03 [B vs D]: Behavior when MESSAGE_TAGS maps a level to None
    Should result in empty string according to requirement O03
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Map INFO to None
    with override_settings(MESSAGE_TAGS={constants.INFO: None}):
        msg = Message(constants.INFO, "test")
        tag = msg.level_tag
    
    return {
        'tag_with_none_mapping': tag,
        'is_empty': tag == ''
    }

def probe_13_multiple_message_instances():
    """PRESERVE: Behavior with multiple Message instances - should be consistent across all patches
    """
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Create multiple messages
    msg1 = Message(constants.INFO, "info1")
    msg2 = Message(constants.WARNING, "warning1")
    msg3 = Message(constants.ERROR, "error1")
    msg4 = Message(constants.SUCCESS, "success1")
    
    return {
        'msg1_tag': msg1.level_tag,
        'msg2_tag': msg2.level_tag,
        'msg3_tag': msg3.level_tag,
        'msg4_tag': msg4.level_tag,
        'all_different': len({msg1.level_tag, msg2.level_tag, msg3.level_tag, msg4.level_tag}) == 4
    }

def probe_14_override_nested_contexts():
    """O01 [B vs D]: Behavior with nested @override_settings contexts
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    with override_settings(MESSAGE_TAGS={constants.INFO: 'outer'}):
        outer_msg = Message(constants.INFO, "outer")
        outer_tag = outer_msg.level_tag
        
        with override_settings(MESSAGE_TAGS={constants.INFO: 'inner'}):
            inner_msg = Message(constants.INFO, "inner")
            inner_tag = inner_msg.level_tag
        
        # Back to outer context
        outer_after_inner = outer_msg.level_tag
    
    return {
        'outer_tag': outer_tag,
        'inner_tag': inner_tag,
        'outer_after_inner': outer_after_inner,
        'tags_different': outer_tag != inner_tag
    }

def probe_15_override_then_restore():
    """O04 [B vs D]: Verify that LEVEL_TAGS is properly restored after override_context exits
    """
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    # Store original
    original = LEVEL_TAGS.copy()
    
    with override_settings(MESSAGE_TAGS={constants.INFO: 'temp'}):
        temp_level_tags = LEVEL_TAGS.copy()
    
    # After context exit
    after_exit = LEVEL_TAGS.copy()
    
    return {
        'original_info': original.get(constants.INFO, ''),
        'temp_info': temp_level_tags.get(constants.INFO, ''),
        'after_exit_info': after_exit.get(constants.INFO, ''),
        'restored': original.get(constants.INFO, '') == after_exit.get(constants.INFO, '')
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
