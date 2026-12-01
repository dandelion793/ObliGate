import tempfile
import os
import sys
from unittest import TestCase

def probe_01_override_settings_works():
    """O01: Message.level_tag should return correct tag value based on current settings.MESSAGE_TAGS when using @override_settings"""
    # Import inside function to avoid early Django settings access
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure settings first
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            MESSAGE_TAGS={
                constants.DEBUG: 'debug-custom',
                constants.INFO: 'info-custom',
                constants.WARNING: 'warning-custom',
                constants.ERROR: 'error-custom',
                constants.SUCCESS: 'success-custom',
            }
        )
    
    # Create a message with INFO level
    msg = Message(constants.INFO, "test message")
    
    # Get level_tag before override
    original_tag = msg.level_tag
    
    # Use override_settings context manager
    with override_settings(MESSAGE_TAGS={constants.INFO: 'overridden-info'}):
        # Create new message inside override context
        overridden_msg = Message(constants.INFO, "test message")
        overridden_tag = overridden_msg.level_tag
    
    # Return both for comparison - the probe observes the behavior
    return {
        'original_tag': original_tag,
        'overridden_tag': overridden_tag,
        'expected_overridden': 'overridden-info'
    }

def probe_02_default_tags_work():
    """O02: Message.level_tag should return default tag (e.g., 'info') for standard message levels when no custom MESSAGE_TAGS is set"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure settings without MESSAGE_TAGS to use defaults
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            # Don't set MESSAGE_TAGS to use defaults
        )
    
    # Create messages for standard levels
    info_msg = Message(constants.INFO, "info message")
    warning_msg = Message(constants.WARNING, "warning message")
    error_msg = Message(constants.ERROR, "error message")
    success_msg = Message(constants.SUCCESS, "success message")
    debug_msg = Message(constants.DEBUG, "debug message")
    
    return {
        'info_tag': info_msg.level_tag,
        'warning_tag': warning_msg.level_tag,
        'error_tag': error_msg.level_tag,
        'success_tag': success_msg.level_tag,
        'debug_tag': debug_msg.level_tag,
    }

def probe_03_no_tag_returns_empty():
    """O03: Message.level_tag should return an empty string when the message level has no corresponding tag in either DEFAULT_TAGS or settings.MESSAGE_TAGS"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure basic settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
        )
    
    # Create a message with a non-standard level (1000) that won't have a tag
    custom_level_msg = Message(1000, "custom level message")
    
    # Also test with override_settings that doesn't include all levels
    with override_settings(MESSAGE_TAGS={constants.INFO: 'info-custom'}):
        missing_level_msg = Message(constants.ERROR, "error message")
    
    return {
        'custom_level_tag': custom_level_msg.level_tag,
        'missing_level_tag': missing_level_msg.level_tag,
    }

def probe_04_level_tags_updated_dynamically():
    """O04: LEVEL_TAGS variable should be updated dynamically to reflect changes to settings.MESSAGE_TAGS made via @override_settings"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message, LEVEL_TAGS
    from django.contrib.messages import constants
    
    # Configure basic settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
        )
    
    # Get original LEVEL_TAGS
    original_level_tags = dict(LEVEL_TAGS)
    
    # Test with override_settings
    with override_settings(MESSAGE_TAGS={constants.INFO: 'info-overridden', constants.ERROR: 'error-overridden'}):
        # Create message to trigger potential update
        msg = Message(constants.INFO, "test")
        # Get LEVEL_TAGS inside override context
        overridden_level_tags = dict(LEVEL_TAGS)
    
    return {
        'original_level_tags': original_level_tags,
        'overridden_level_tags': overridden_level_tags,
        'info_in_overridden': constants.INFO in overridden_level_tags,
        'error_in_overridden': constants.ERROR in overridden_level_tags,
    }

def probe_05_preserve_existing_behavior():
    """PRESERVE: Existing behavior for message tags must be preserved for all cases not involving @override_settings(MESSAGE_TAGS=...)"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure basic settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
        )
    
    # Test standard behavior without any overrides
    info_msg = Message(constants.INFO, "info message")
    warning_msg = Message(constants.WARNING, "warning message")
    error_msg = Message(constants.ERROR, "error message")
    
    # Test with explicit MESSAGE_TAGS setting (not override)
    settings.MESSAGE_TAGS = {
        constants.INFO: 'info-explicit',
        constants.WARNING: 'warning-explicit',
        constants.ERROR: 'error-explicit',
    }
    
    explicit_info_msg = Message(constants.INFO, "info message")
    explicit_warning_msg = Message(constants.WARNING, "warning message")
    explicit_error_msg = Message(constants.ERROR, "error message")
    
    return {
        'standard_info_tag': info_msg.level_tag,
        'standard_warning_tag': warning_msg.level_tag,
        'standard_error_tag': error_msg.level_tag,
        'explicit_info_tag': explicit_info_msg.level_tag,
        'explicit_warning_tag': explicit_warning_msg.level_tag,
        'explicit_error_tag': explicit_error_msg.level_tag,
    }

def probe_06_override_settings_context_manager():
    """O01: Verify @override_settings works as context manager for MESSAGE_TAGS"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure basic settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
        )
    
    # Test the context manager behavior
    with override_settings(MESSAGE_TAGS={constants.DEBUG: 'debug-test'}):
        debug_msg = Message(constants.DEBUG, "debug message")
        debug_tag = debug_msg.level_tag
    
    # Also test that it reverts outside context
    outside_msg = Message(constants.DEBUG, "debug message")
    outside_tag = outside_msg.level_tag
    
    return {
        'inside_context_tag': debug_tag,
        'outside_context_tag': outside_tag,
        'inside_is_debug_test': debug_tag == 'debug-test',
    }

def probe_07_multiple_override_scenarios():
    """O01, O04: Test multiple override scenarios including nested and sequential"""
    # Import inside function
    from django.conf import settings
    from django.test.utils import override_settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure basic settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
        )
    
    # First override
    with override_settings(MESSAGE_TAGS={constants.INFO: 'first-info'}):
        first_msg = Message(constants.INFO, "first")
        first_tag = first_msg.level_tag
    
    # Second override
    with override_settings(MESSAGE_TAGS={constants.WARNING: 'second-warning'}):
        second_msg = Message(constants.WARNING, "second")
        second_tag = second_msg.level_tag
    
    # Nested override
    with override_settings(MESSAGE_TAGS={constants.ERROR: 'nested-error'}):
        with override_settings(MESSAGE_TAGS={constants.SUCCESS: 'nested-success'}):
            nested_msg = Message(constants.SUCCESS, "nested")
            nested_tag = nested_msg.level_tag
    
    return {
        'first_tag': first_tag,
        'second_tag': second_tag,
        'nested_tag': nested_tag,
    }

def probe_08_default_constants_preserved():
    """PRESERVE: Default constants behavior must be preserved"""
    # Import inside function
    from django.conf import settings
    from django.contrib.messages.storage.base import Message
    from django.contrib.messages import constants
    
    # Configure basic settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
        )
    
    # Test that standard constants work as expected
    info_msg = Message(constants.INFO, "info")
    warning_msg = Message(constants.WARNING, "warning")
    error_msg = Message(constants.ERROR, "error")
    success_msg = Message(constants.SUCCESS, "success")
    debug_msg = Message(constants.DEBUG, "debug")
    
    return {
        'info_level': info_msg.level,
        'warning_level': warning_msg.level,
        'error_level': error_msg.level,
        'success_level': success_msg.level,
        'debug_level': debug_msg.level,
        'info_tag': info_msg.level_tag,
        'warning_tag': warning_msg.level_tag,
        'error_tag': error_msg.level_tag,
        'success_tag': success_msg.level_tag,
        'debug_tag': debug_msg.level_tag,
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
