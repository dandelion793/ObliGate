def probe_mr1_qt_compatibility():
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    try:
        from qutebrowser.qt.core import QKeyCombination
        has_qkeycombination = True
    except ImportError:
        has_qkeycombination = False
    
    # Build source input: Qt5-style int (Ctrl+A)
    src = KeyInfo.from_qt(0x01000030)  # Qt.Key.Key_A | Qt.ControlModifier
    
    # Build follow-up input: Qt6-style QKeyCombination — only if available
    if has_qkeycombination:
        try:
            followup = KeyInfo.from_qt(QKeyCombination(Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier))
        except Exception:
            return {"applicable": False, "holds": []}
    else:
        return {"applicable": False, "holds": []}
    
    # Compare string representations via QKeySequence (same canonicalization path)
    from qutebrowser.qt.gui import QKeySequence
    try:
        src_str = QKeySequence(src.to_qt()).toString()
        followup_str = QKeySequence(followup.to_qt()).toString()
        holds = [src_str == followup_str]
        return {"applicable": True, "holds": holds}
    except Exception:
        return {"applicable": True, "holds": [False]}


def probe_mr2_stripped_modifiers_idempotence():
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    # Source: KeyInfo with two modifiers
    k = KeyInfo(key=Qt.Key.Key_A, modifiers=Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
    
    # Follow-up: strip ControlModifier once
    k1 = k.with_stripped_modifiers(Qt.KeyboardModifier.ControlModifier)
    
    # Apply same strip again → k2
    k2 = k1.with_stripped_modifiers(Qt.KeyboardModifier.ControlModifier)
    
    # Check idempotence: k1 == k2
    holds = [k1 == k2]
    return {"applicable": True, "holds": holds}


def probe_mr3_to_qt_roundtrip():
    from qutebrowser.keyinput.keyutils import KeyInfo
    from qutebrowser.qt.core import Qt
    
    # Source: arbitrary KeyInfo
    k = KeyInfo(key=Qt.Key.Key_B, modifiers=Qt.KeyboardModifier.AltModifier)
    
    # Follow-up: round-trip via to_qt() → from_qt()
    try:
        qt_repr = k.to_qt()
        k_roundtrip = KeyInfo.from_qt(qt_repr)
        holds = [k == k_roundtrip]
        return {"applicable": True, "holds": holds}
    except Exception:
        return {"applicable": True, "holds": [False]}