"""PROBES for KeySequence Type Safety and Qt6 Compatibility Changes."""

import sys
from typing import Union

def probe_01_internal_representation_type():
    """O01: Check that KeyInfo is a dataclass with key and modifiers attributes."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    # Observe the type and structure, not assert
    return {
        'type': type(KeyInfo).__name__,
        'frozen': getattr(KeyInfo, 'frozen', None),
        'order': getattr(KeyInfo, 'order', None),
        'fields': [f.name for f in KeyInfo.__dataclass_fields__.values()]
    }

def probe_02_keyinfo_from_event_returns_instance():
    """O01: Check that KeyInfo.from_event returns a KeyInfo instance with expected attributes."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.gui import QKeyEvent
    from qutebrowser.qt.core import Qt
    # Create minimal mock event-like object for observation
    class MockEvent:
        def __init__(self):
            self._key = Qt.Key.Key_A
            self._modifiers = Qt.KeyboardModifier.NoModifier
            self._text = 'a'
        def key(self): return self._key
        def modifiers(self): return self._modifiers
        def text(self): return self._text
    try:
        instance = KeyInfo.from_event(MockEvent())
        return {
            'is_instance': isinstance(instance, KeyInfo),
            'key_type': type(instance.key).__name__,
            'modifiers_type': type(instance.modifiers).__name__,
            'key_value': int(instance.key),
            'modifiers_value': int(instance.modifiers)
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_03_qt5_vs_qt6_to_qt_return_type():
    """O03: Observe return type of to_qt() method across Qt versions."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    # Try to import QKeyCombination to infer Qt version
    try:
        from qutebrowser.qt.core import QKeyCombination
        has_qkeycombination = True
    except ImportError:
        has_qkeycombination = False
    # Create a simple KeyInfo
    info = KeyInfo(key=Qt.Key.Key_A, modifiers=Qt.KeyboardModifier.ControlModifier)
    # Observe if to_qt exists and its behavior
    if hasattr(info, 'to_qt'):
        try:
            result = info.to_qt()
            return {
                'has_qkeycombination': has_qkeycombination,
                'result_type': type(result).__name__,
                'result_is_int': isinstance(result, int),
                'result_is_qkeycombination': hasattr(result, '__class__') and 'QKeyCombination' in str(type(result))
            }
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}
    else:
        return {'to_qt_method_exists': False}

def probe_04_with_stripped_modifiers_returns_instance():
    """O02: Observe that with_stripped_modifiers returns a KeyInfo instance."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    info = KeyInfo(key=Qt.Key.Key_B, modifiers=Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
    if hasattr(info, 'with_stripped_modifiers'):
        try:
            result = info.with_stripped_modifiers(Qt.KeyboardModifier.ControlModifier)
            return {
                'returned_instance': isinstance(result, KeyInfo),
                'result_modifiers': int(result.modifiers),
                'result_key': int(result.key)
            }
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}
    else:
        return {'method_exists': False}

def probe_05_from_qt_int_input():
    """O04: Observe KeyInfo.from_qt behavior with integer input (Qt5 style)."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    # Qt5-style combined int: Ctrl+A = 0x00000001 | 0x00000041 = 65
    qt5_combo = int(Qt.Key.Key_A) | int(Qt.KeyboardModifier.ControlModifier)
    try:
        info = KeyInfo.from_qt(qt5_combo)
        return {
            'key': int(info.key),
            'modifiers': int(info.modifiers),
            'key_is_a': info.key == Qt.Key.Key_A,
            'has_ctrl': bool(info.modifiers & Qt.KeyboardModifier.ControlModifier)
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_06_from_qt_qkeycombination_input():
    """O04: Observe KeyInfo.from_qt behavior with QKeyCombination input (Qt6 style)."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    try:
        from qutebrowser.qt.core import QKeyCombination
        combo = QKeyCombination(Qt.KeyboardModifier.ControlModifier, Qt.Key.Key_A)
        info = KeyInfo.from_qt(combo)
        return {
            'key': int(info.key),
            'modifiers': int(info.modifiers),
            'key_is_a': info.key == Qt.Key.Key_A,
            'has_ctrl': bool(info.modifiers & Qt.KeyboardModifier.ControlModifier)
        }
    except ImportError:
        return {'qkeycombination_available': False}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_07_parse_keystring_empty_string():
    """PRESERVE: Observe _parse_keystring behavior on empty string."""
    from qutebrowser.keyinput.keyutils import _parse_keystring
    try:
        result = list(_parse_keystring(""))
        return {'result': result, 'length': len(result)}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_08_parse_keystring_simple_letter():
    """PRESERVE: Observe _parse_keystring behavior on single letter."""
    from qutebrowser.keyinput.keyutils import _parse_keystring
    try:
        result = list(_parse_keystring("a"))
        return {'result': result, 'length': len(result)}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_09_parse_keystring_modifier_combo():
    """PRESERVE: Observe _parse_keystring behavior on modifier combo."""
    from qutebrowser.keyinput.keyutils import _parse_keystring
    try:
        result = list(_parse_keystring("<Ctrl-a>"))
        return {'result': result, 'length': len(result)}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_10_key_to_string_shift_a():
    """PRESERVE: Observe _key_to_string behavior for Shift+A."""
    from qutebrowser.keyinput.keyutils import _key_to_string
    from qutebrowser.qt.core import Qt
    try:
        # Note: _key_to_string takes only Qt.Key, not combination
        result = _key_to_string(Qt.Key.Key_A)
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_11_modifiers_to_string_ctrl_shift():
    """PRESERVE: Observe _modifiers_to_string behavior for Ctrl+Shift."""
    from qutebrowser.keyinput.keyutils import _modifiers_to_string
    from qutebrowser.qt.core import Qt
    try:
        mods = Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier
        result = _modifiers_to_string(mods)
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_12_is_modifier_key_ctrl():
    """PRESERVE: Observe is_modifier_key behavior for Ctrl key."""
    from qutebrowser.keyinput.keyutils import is_modifier_key
    from qutebrowser.qt.core import Qt
    try:
        result = is_modifier_key(Qt.Key.Key_Control)
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_13_is_special_ctrl_a():
    """O02: Observe is_special behavior for Ctrl+A combination."""
    from qutebrowser.keyinput.keyutils import is_special
    from qutebrowser.qt.core import Qt
    try:
        result = is_special(Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_14_is_special_plain_a():
    """O02: Observe is_special behavior for plain 'a'."""
    from qutebrowser.keyinput.keyutils import is_special
    from qutebrowser.qt.core import Qt
    try:
        result = is_special(Qt.Key.Key_A, Qt.KeyboardModifier.NoModifier)
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_15_keyinfo_str_representation():
    """O02: Observe __str__ representation of KeyInfo instance."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    info = KeyInfo(key=Qt.Key.Key_X, modifiers=Qt.KeyboardModifier.AltModifier)
    try:
        result = str(info)
        return {'result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_16_keyinfo_frozen_behavior():
    """O01: Observe that KeyInfo instances are frozen (immutable)."""
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    info = KeyInfo(key=Qt.Key.Key_Y, modifiers=Qt.KeyboardModifier.NoModifier)
    # Try to observe mutability by attempting assignment (will raise if frozen)
    try:
        # This should fail for frozen dataclass
        info.key = Qt.Key.Key_Z
        return {'frozen': False, 'key_after_assign': int(info.key)}
    except (AttributeError, TypeError, Exception) as e:
        return {'frozen': True, 'error_type': type(e).__name__}

def probe_17_nil_key_special_name():
    """PRESERVE: Observe _SPECIAL_NAMES mapping for _NIL_KEY."""
    from qutebrowser.keyinput.keyutils import _SPECIAL_NAMES, _NIL_KEY
    return {'nil_key_mapped_to': _SPECIAL_NAMES.get(_NIL_KEY, 'not_found')}

def probe_18_modifier_map_contains_shift():
    """PRESERVE: Observe _MODIFIER_MAP contains Key_Shift."""
    from qutebrowser.keyinput.keyutils import _MODIFIER_MAP
    from qutebrowser.qt.core import Qt
    return {'shift_in_map': Qt.Key.Key_Shift in _MODIFIER_MAP}

def probe_19_assert_plain_key_no_modifier():
    """O01: Observe _assert_plain_key behavior on plain key."""
    from qutebrowser.keyinput.keyutils import _assert_plain_key
    from qutebrowser.qt.core import Qt
    try:
        _assert_plain_key(Qt.Key.Key_Tab)
        return {'no_exception': True}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_20_assert_plain_modifier_no_key():
    """O01: Observe _assert_plain_modifier behavior on plain modifier."""
    from qutebrowser.keyinput.keyutils import _assert_plain_modifier
    from qutebrowser.qt.core import Qt
    try:
        _assert_plain_modifier(Qt.KeyboardModifier.ControlModifier)
        return {'no_exception': True}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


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
