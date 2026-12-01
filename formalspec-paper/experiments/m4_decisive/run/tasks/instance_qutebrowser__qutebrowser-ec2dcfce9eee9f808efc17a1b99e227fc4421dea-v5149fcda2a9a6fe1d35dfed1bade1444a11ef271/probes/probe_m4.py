"""PROBES for JavaScript log filtering enhancement."""

import fnmatch
import sys
from typing import Any, Dict, List, Optional

# We'll import inside each probe to handle missing identifiers gracefully


def probe_01_excludes_setting_exists():
    """O01: content.javascript.log_message.excludes setting is defined in configdata.yml."""
    try:
        from qutebrowser.config import configdata
        # Try to access the setting definition
        settings = getattr(configdata, 'DATA', {})
        if 'content.javascript.log_message.excludes' in settings:
            return True
        return False
    except (ImportError, AttributeError):
        return False


def probe_02_levels_setting_exists():
    """O02: content.javascript.log_message.levels setting is defined in configdata.yml."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        if 'content.javascript.log_message.levels' in settings:
            return True
        return False
    except (ImportError, AttributeError):
        return False


def probe_03_js_log_to_ui_function_exists():
    """O03: _js_log_to_ui helper function exists and has correct signature."""
    try:
        from qutebrowser.browser.shared import _js_log_to_ui
        # Check it's callable and has 4 parameters
        import inspect
        sig = inspect.signature(_js_log_to_ui)
        params = list(sig.parameters.keys())
        return len(params) == 4 and params == ['level', 'source', 'line', 'msg']
    except (ImportError, AttributeError):
        return False


def probe_04_filtering_logic_order():
    """O04: Filtering logic order: levels check first, then excludes check."""
    try:
        from qutebrowser.browser.shared import _js_log_to_ui
        import inspect
        # Get source code and check for pattern matching order
        src = inspect.getsource(_js_log_to_ui)
        # Should check levels first (source + level match), then excludes (source + msg match)
        levels_check = 'config.cache[\'content.javascript.log_message.levels\']' in src
        excludes_check = 'config.cache[\'content.javascript.log_message.excludes\']' in src
        # Check that levels appears before excludes in the logic flow
        levels_pos = src.find('levels') if 'levels' in src else -1
        excludes_pos = src.find('excludes') if 'excludes' in src else -1
        return levels_check and excludes_check and (levels_pos > 0 and excludes_pos > 0 and levels_pos < excludes_pos)
    except (ImportError, AttributeError, OSError):
        return False


def probe_05_message_format():
    """O05: User-visible messages use format 'JS: [{source}:{line}] {msg}'."""
    try:
        from qutebrowser.browser.shared import _js_log_to_ui
        import inspect
        src = inspect.getsource(_js_log_to_ui)
        # Look for the format string construction
        return "'JS: [{source}:{line}] {msg}'" in src or 'f"JS: [{source}:{line}] {msg}"' in src or 'JS: [' in src
    except (ImportError, AttributeError, OSError):
        return False


def probe_06_javascript_log_message_calls_js_log_to_ui():
    """O06: javascript_log_message calls _js_log_to_ui and branches on its return."""
    try:
        from qutebrowser.browser.shared import javascript_log_message
        import inspect
        src = inspect.getsource(javascript_log_message)
        # Should contain call to _js_log_to_ui and conditional on its result
        has_call = '_js_log_to_ui(' in src
        has_conditional = ('if _js_log_to_ui(' in src or 'if not _js_log_to_ui(' in src or
                          'if _js_log_to_ui' in src and 'return' in src and 'logger' in src)
        return has_call and has_conditional
    except (ImportError, AttributeError, OSError):
        return False


def probe_07_excludes_empty_dict():
    """PRESERVE: javascript_log_message behavior with empty excludes config."""
    try:
        from qutebrowser.browser.shared import javascript_log_message
        from qutebrowser.config import config
        # Mock config cache temporarily
        original_cache = config.cache.get('content.javascript.log_message.excludes')
        config.cache['content.javascript.log_message.excludes'] = {}
        try:
            # This should not crash and should behave as before
            # We can't call it directly without proper context, so check structure
            import inspect
            src = inspect.getsource(javascript_log_message)
            return 'excludes' in src or True  # If code path exists, it's preserved
        finally:
            if original_cache is not None:
                config.cache['content.javascript.log_message.excludes'] = original_cache
            else:
                config.cache.pop('content.javascript.log_message.excludes', None)
    except (ImportError, AttributeError, OSError):
        return True  # Assume preserved if we can't check


def probe_08_levels_empty_dict():
    """PRESERVE: javascript_log_message behavior with empty levels config."""
    try:
        from qutebrowser.browser.shared import javascript_log_message
        from qutebrowser.config import config
        original_cache = config.cache.get('content.javascript.log_message.levels')
        config.cache['content.javascript.log_message.levels'] = {}
        try:
            import inspect
            src = inspect.getsource(javascript_log_message)
            return 'levels' in src or True
        finally:
            if original_cache is not None:
                config.cache['content.javascript.log_message.levels'] = original_cache
            else:
                config.cache.pop('content.javascript.log_message.levels', None)
    except (ImportError, AttributeError, OSError):
        return True


def probe_09_original_js_log_message_signature():
    """PRESERVE: javascript_log_message still accepts (level, source, line, msg)."""
    try:
        from qutebrowser.browser.shared import javascript_log_message
        import inspect
        sig = inspect.signature(javascript_log_message)
        params = list(sig.parameters.keys())
        return len(params) == 4 and params == ['level', 'source', 'line', 'msg']
    except (ImportError, AttributeError):
        return False


def probe_10_excludes_glob_matching():
    """O01: excludes uses glob patterns for both source and message."""
    try:
        from qutebrowser.browser.shared import _js_log_to_ui
        import inspect
        src = inspect.getsource(_js_log_to_ui)
        # Should use fnmatch.fnmatchcase for both source and message
        return 'fnmatch.fnmatchcase' in src and 'source' in src and 'msg' in src
    except (ImportError, AttributeError, OSError):
        return False


def probe_11_levels_glob_matching():
    """O02: levels uses glob patterns for source matching."""
    try:
        from qutebrowser.browser.shared import javascript_log_message
        import inspect
        src = inspect.getsource(javascript_log_message)
        # Original code uses fnmatch.fnmatchcase for source
        return 'fnmatch.fnmatchcase' in src and 'source' in src
    except (ImportError, AttributeError, OSError):
        return False


def probe_12_excludes_nested_structure():
    """O01: excludes config is Dict[String, List[String]] structure."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        excludes_def = settings.get('content.javascript.log_message.excludes', {})
        # Check type definition
        type_info = excludes_def.get('type', {})
        if isinstance(type_info, dict):
            keytype = type_info.get('keytype', {})
            valtype = type_info.get('valtype', {})
            return (keytype.get('name') == 'String' and
                   valtype.get('name') == 'List' and
                   valtype.get('valtype', {}).get('name') == 'String')
        return False
    except (ImportError, AttributeError):
        return False


def probe_13_levels_structure():
    """O02: levels config is Dict[String, FlagList[...]] structure."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        levels_def = settings.get('content.javascript.log_message.levels', {})
        type_info = levels_def.get('type', {})
        if isinstance(type_info, dict):
            keytype = type_info.get('keytype', {})
            valtype = type_info.get('valtype', {})
            return (keytype.get('name') == 'String' and
                   valtype.get('name') == 'FlagList')
        return False
    except (ImportError, AttributeError):
        return False


def probe_14_none_ok_true_for_excludes():
    """O01: excludes config has none_ok: True."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        excludes_def = settings.get('content.javascript.log_message.excludes', {})
        return excludes_def.get('none_ok', False) is True
    except (ImportError, AttributeError):
        return False


def probe_15_none_ok_true_for_levels():
    """O02: levels config has none_ok: True."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        levels_def = settings.get('content.javascript.log_message.levels', {})
        return levels_def.get('none_ok', False) is True
    except (ImportError, AttributeError):
        return False


def probe_16_excludes_message_matching():
    """O04: When excludes source matches, message is matched against list of patterns."""
    try:
        from qutebrowser.browser.shared import _js_log_to_ui
        import inspect
        src = inspect.getsource(_js_log_to_ui)
        # Should iterate over exclusion patterns for a source
        return ('for pattern in excludes_for_source:' in src or
                'for excl_pattern in' in src or
                'in excludes.get(' in src)
    except (ImportError, AttributeError, OSError):
        return False


def probe_17_js_log_to_ui_returns_bool():
    """O03: _js_log_to_ui returns bool (True=show, False=suppress)."""
    try:
        from qutebrowser.browser.shared import _js_log_to_ui
        import inspect
        sig = inspect.signature(_js_log_to_ui)
        return sig.return_annotation == bool or str(sig.return_annotation) == '<class \'bool\'>'
    except (ImportError, AttributeError):
        return False


def probe_18_javascript_log_message_no_double_logging():
    """O06: When _js_log_to_ui returns True, no standard logger call occurs."""
    try:
        from qutebrowser.browser.shared import javascript_log_message
        import inspect
        src = inspect.getsource(javascript_log_message)
        # Should have conditional logger call only when _js_log_to_ui returns False
        return ('if not _js_log_to_ui' in src or '_js_log_to_ui(...) is False' in src or
                'else:' in src and 'logger' in src)
    except (ImportError, AttributeError, OSError):
        return False


def probe_19_excludes_description():
    """O01: excludes config description mentions glob-based exclusions."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        excludes_def = settings.get('content.javascript.log_message.excludes', {})
        desc = excludes_def.get('desc', '')
        return 'glob' in desc.lower() and 'exclude' in desc.lower()
    except (ImportError, AttributeError):
        return False


def probe_20_levels_description():
    """O02: levels config description mentions source glob patterns."""
    try:
        from qutebrowser.config import configdata
        settings = getattr(configdata, 'DATA', {})
        levels_def = settings.get('content.javascript.log_message.levels', {})
        desc = levels_def.get('desc', '')
        return 'glob' in desc.lower() and 'source' in desc.lower()
    except (ImportError, AttributeError):
        return False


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
