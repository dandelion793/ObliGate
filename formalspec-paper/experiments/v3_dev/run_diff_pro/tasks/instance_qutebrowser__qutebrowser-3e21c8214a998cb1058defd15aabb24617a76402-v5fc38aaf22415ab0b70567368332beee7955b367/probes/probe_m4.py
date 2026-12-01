def probe_01_internal_representation():
    """O01: Check that KeyInfo stores key and modifiers as separate structured fields, not raw int.
    
    Returns the type and structure of a KeyInfo instance's attributes.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_A, modifiers=Qt.KeyboardModifier.ControlModifier)
    return {
        'key_type': type(ki.key).__name__,
        'modifiers_type': type(ki.modifiers).__name__,
        'has_key_attr': hasattr(ki, 'key'),
        'has_modifiers_attr': hasattr(ki, 'modifiers'),
        'is_frozen': getattr(ki, '__dataclass_params__', {}).get('frozen', False) if hasattr(ki, '__dataclass_params__') else True
    }


def probe_02_qt5_to_qt_conversion():
    """O04: Check to_qt() returns int on Qt5-like environment (QKeyCombination not available).
    
    Uses mock detection of Qt5 by checking if QKeyCombination is None or unavailable.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_B, modifiers=Qt.KeyboardModifier.AltModifier)
    
    # Try to detect Qt5 behavior by checking for QKeyCombination availability
    try:
        from qutebrowser.qt.core import QKeyCombination
        has_qkc = True
    except ImportError:
        has_qkc = False
    
    # Also check common patterns from patches where QKeyCombination is set to None
    import qutebrowser.keyinput.keyutils as ku
    qkc_in_module = hasattr(ku, 'QKeyCombination') and ku.QKeyCombination is None
    
    # If we can't determine, just call to_qt() and observe return type
    try:
        result = ki.to_qt()
        return {'type': type(result).__name__, 'value': str(result)[:50]}
    except AttributeError:
        return {'error': 'to_qt_not_implemented'}


def probe_03_qt6_to_qt_conversion():
    """O03: Check to_qt() returns QKeyCombination on Qt6-like environment (QKeyCombination available).
    
    O03 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches use different
    detection mechanisms (dir(), machinery.USE_PYQT6, machinery.IS_QT6, _QKeyCombination, etc.)
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_C, modifiers=Qt.KeyboardModifier.ShiftModifier)
    
    try:
        result = ki.to_qt()
        return {
            'type': type(result).__name__,
            'is_int': isinstance(result, int),
            'has_key_method': hasattr(result, 'key') if not isinstance(result, int) else False,
            'has_keyboardModifiers_method': hasattr(result, 'keyboardModifiers') if not isinstance(result, int) else False
        }
    except Exception as e:
        return {'error': type(e).__name__, 'str': str(e)}


def probe_04_stripped_modifiers_basic():
    """O02: Check with_stripped_modifiers() creates new KeyInfo with modifiers removed.
    
    O02 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: All patches implement this,
    but some have different parameter types or modifier handling logic.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_D, modifiers=Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
    
    try:
        stripped = ki.with_stripped_modifiers(Qt.KeyboardModifier.ControlModifier)
        return {
            'original_modifiers': int(ki.modifiers),
            'stripped_modifiers': int(stripped.modifiers),
            'key_unchanged': ki.key == stripped.key,
            'is_new_instance': ki is not stripped
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_05_stripped_modifiers_none():
    """O02: Check with_stripped_modifiers() with NoModifier doesn't change anything.
    
    O02 [B vs E vs G vs I vs K vs L vs M vs N vs O]: Some patches use different modifier types
    (Qt.KeyboardModifier vs _ModifierType) which may affect behavior with NoModifier.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_E, modifiers=Qt.KeyboardModifier.ControlModifier)
    
    try:
        stripped = ki.with_stripped_modifiers(Qt.KeyboardModifier.NoModifier)
        return {
            'original_modifiers': int(ki.modifiers),
            'stripped_modifiers': int(stripped.modifiers),
            'key_unchanged': ki.key == stripped.key,
            'modifiers_unchanged': ki.modifiers == stripped.modifiers
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_06_from_qt_int():
    """O04: Check from_qt() handles integer input correctly (Qt5 style).
    
    O04 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches have
    different type annotations and assertion logic in from_qt().
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    # Qt5-style combined int: Ctrl+A = 0x00000001 | 0x00000041 = 0x42
    qt5_int = int(Qt.Key.Key_A) | int(Qt.KeyboardModifier.ControlModifier)
    
    try:
        ki = KeyInfo.from_qt(qt5_int)
        return {
            'key': int(ki.key),
            'modifiers': int(ki.modifiers),
            'key_is_a': ki.key == Qt.Key.Key_A,
            'has_ctrl': bool(ki.modifiers & Qt.KeyboardModifier.ControlModifier)
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_07_from_qt_qkeycombination():
    """O03: Check from_qt() handles QKeyCombination input correctly (Qt6 style).
    
    O03 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches use
    different import strategies and assertions for QKeyCombination availability.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    try:
        # Try to create QKeyCombination if available
        from qutebrowser.qt.core import QKeyCombination
        combo = QKeyCombination(Qt.Key.Key_F, Qt.KeyboardModifier.AltModifier)
        
        ki = KeyInfo.from_qt(combo)
        return {
            'key': int(ki.key),
            'modifiers': int(ki.modifiers),
            'key_is_f': ki.key == Qt.Key.Key_F,
            'has_alt': bool(ki.modifiers & Qt.KeyboardModifier.AltModifier)
        }
    except ImportError:
        return {'qkeycombination_unavailable': True}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_08_to_qt_roundtrip():
    """O04: Check round-trip conversion: to_qt() then from_qt() preserves identity.
    
    O04 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches may
    have inconsistent bit masking or modifier extraction logic.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    ki = KeyInfo(key=Qt.Key.Key_G, modifiers=Qt.KeyboardModifier.MetaModifier | Qt.KeyboardModifier.ShiftModifier)
    
    try:
        qt_rep = ki.to_qt()
        ki2 = KeyInfo.from_qt(qt_rep)
        
        return {
            'original_key': int(ki.key),
            'original_modifiers': int(ki.modifiers),
            'roundtrip_key': int(ki2.key),
            'roundtrip_modifiers': int(ki2.modifiers),
            'identical': (ki.key == ki2.key and ki.modifiers == ki2.modifiers)
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_09_qkeycombination_import_detection():
    """PRESERVE: Check that QKeyCombination import handling doesn't break existing code.
    
    PRESERVE: The bare 'pass' in original code should not cause NameError when QKeyCombination
    is referenced in type hints or runtime checks. This tests whether patches fix the import issue.
    """
    import qutebrowser.keyinput.keyutils as ku
    # Check if QKeyCombination is defined in the module namespace
    has_qkc = hasattr(ku, 'QKeyCombination')
    if has_qkc:
        qkc_val = getattr(ku, 'QKeyCombination')
        return {'defined': True, 'value': str(qkc_val)[:30] if qkc_val is not None else 'None'}
    else:
        return {'defined': False}


def probe_10_modifier_mask_handling():
    """O03: Check modifier mask handling consistency across Qt versions.
    
    O03 [H]: Patch H modifies _assert_plain_modifier and is_special to handle Qt6 enum values,
    which could affect behavior when modifiers are passed as enums vs ints.
    """
    from qutebrowser.keyinput.keyutils import _assert_plain_modifier, is_special
    from qutebrowser.qt.core import Qt
    
    try:
        # Test with plain int modifier
        _assert_plain_modifier(int(Qt.KeyboardModifier.ControlModifier))
        # Test with enum modifier (Qt6 style)
        _assert_plain_modifier(Qt.KeyboardModifier.ControlModifier)
        special1 = is_special(Qt.Key.Key_H, Qt.KeyboardModifier.ControlModifier)
        special2 = is_special(Qt.Key.Key_H, int(Qt.KeyboardModifier.ControlModifier))
        return {
            'assert_works_int': True,
            'assert_works_enum': True,
            'is_special_consistent': special1 == special2
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_11_to_qt_none_modifiers():
    """O02: Check to_qt() with NoModifier produces correct representation.
    
    O02 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches may
    handle NoModifier differently in QKeyCombination construction (order of args, etc.).
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_I, modifiers=Qt.KeyboardModifier.NoModifier)
    
    try:
        result = ki.to_qt()
        if isinstance(result, int):
            return {'type': 'int', 'value': result, 'no_modifier_bit': result & int(Qt.KeyboardModifier.KeyboardModifierMask) == 0}
        else:
            # For QKeyCombination, check if it has expected properties
            return {
                'type': type(result).__name__,
                'key': int(result.key()) if hasattr(result, 'key') else None,
                'modifiers': int(result.keyboardModifiers()) if hasattr(result, 'keyboardModifiers') else None
            }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_12_stripped_modifiers_all():
    """O02: Check with_stripped_modifiers() with all modifiers removes everything.
    
    O02 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches may
    handle modifier masking differently, especially with GroupSwitchModifier.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    # Combine several modifiers
    all_mods = (Qt.KeyboardModifier.ControlModifier | 
                Qt.KeyboardModifier.AltModifier | 
                Qt.KeyboardModifier.ShiftModifier | 
                Qt.KeyboardModifier.MetaModifier)
    
    ki = KeyInfo(key=Qt.Key.Key_J, modifiers=all_mods)
    
    try:
        # Strip all modifiers
        stripped = ki.with_stripped_modifiers(all_mods)
        return {
            'original_count': bin(int(ki.modifiers)).count('1'),
            'stripped_count': bin(int(stripped.modifiers)).count('1'),
            'key_unchanged': ki.key == stripped.key,
            'all_stripped': int(stripped.modifiers) == 0
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_13_from_qt_invalid_input():
    """PRESERVE: Check that from_qt() raises appropriate error for invalid input.
    
    PRESERVE: Existing error handling behavior should be maintained.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    try:
        # Pass something invalid
        KeyInfo.from_qt("invalid")
        return {'error_expected': False}
    except (TypeError, ValueError, AttributeError) as e:
        return {'error_type': type(e).__name__}
    except Exception as e:
        return {'unexpected_error': type(e).__name__}


def probe_14_to_int_consistency():
    """PRESERVE: Check that to_int() method still works as before.
    
    PRESERVE: The existing to_int() method should continue to work identically.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_K, modifiers=Qt.KeyboardModifier.ControlModifier)
    
    try:
        result = ki.to_int()
        expected = int(Qt.Key.Key_K) | int(Qt.KeyboardModifier.ControlModifier)
        return {
            'result': result,
            'expected': expected,
            'matches': result == expected
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_15_qkeycombination_constructor_args():
    """O03: Check QKeyCombination constructor argument order handling.
    
    O03 [A vs B vs D vs E vs G vs J vs M vs O]: Different patches use different
    argument orders (self.modifiers, self.key) vs (self.key, self.modifiers).
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    try:
        ki = KeyInfo(key=Qt.Key.Key_L, modifiers=Qt.KeyboardModifier.ControlModifier)
        result = ki.to_qt()
        
        if not isinstance(result, int):
            # Check if we can inspect the constructor args indirectly
            # by trying to access key() and keyboardModifiers()
            key_val = result.key() if hasattr(result, 'key') else None
            mods_val = result.keyboardModifiers() if hasattr(result, 'keyboardModifiers') else None
            return {
                'key_method_works': key_val is not None,
                'mods_method_works': mods_val is not None,
                'key_matches': key_val == Qt.Key.Key_L if key_val is not None else None,
                'mods_match': (mods_val & Qt.KeyboardModifier.ControlModifier) != 0 if mods_val is not None else None
            }
        else:
            return {'is_int': True}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_16_empty_modifiers():
    """O01: Check KeyInfo with NoModifier is properly represented.
    
    O01 [G]: Patch G changes the default value for modifiers to NoModifier,
    which could affect construction.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    try:
        # Try constructing with no modifiers specified (if default is set)
        ki = KeyInfo(key=Qt.Key.Key_M)
        return {
            'has_modifiers_attr': hasattr(ki, 'modifiers'),
            'modifiers_value': int(ki.modifiers),
            'is_no_modifier': ki.modifiers == Qt.KeyboardModifier.NoModifier
        }
    except TypeError as e:
        # Constructor requires modifiers
        return {'requires_modifiers': True, 'error': str(e)}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_17_from_event_consistency():
    """PRESERVE: Check that from_event() still works as before.
    
    PRESERVE: Existing public API should be preserved.
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    try:
        # Mock a simple event-like object
        class MockEvent:
            def __init__(self):
                self._key = Qt.Key.Key_N
                self._modifiers = Qt.KeyboardModifier.ControlModifier
                self._text = ""
            
            def key(self):
                return self._key
            
            def modifiers(self):
                return self._modifiers
            
            def text(self):
                return self._text
        
        event = MockEvent()
        ki = KeyInfo.from_event(event)
        return {
            'key': int(ki.key),
            'modifiers': int(ki.modifiers),
            'success': True
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_18_to_qt_type_annotation():
    """O04: Check that to_qt() type annotation matches actual return type.
    
    O04 [A vs B vs D vs E vs G vs I vs K vs L vs M vs N vs O]: Different patches use
    different type annotations (Union[int, 'QKeyCombination'] vs Union[int, QKeyCombination]).
    """
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    ki = KeyInfo(key=Qt.Key.Key_O, modifiers=Qt.KeyboardModifier.ShiftModifier)
    
    try:
        result = ki.to_qt()
        return {
            'return_type': type(result).__name__,
            'is_union_compatible': isinstance(result, (int, type(None))) or hasattr(result, 'key')
        }
    except Exception as e:
        return {'error': type(e).__name__}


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
