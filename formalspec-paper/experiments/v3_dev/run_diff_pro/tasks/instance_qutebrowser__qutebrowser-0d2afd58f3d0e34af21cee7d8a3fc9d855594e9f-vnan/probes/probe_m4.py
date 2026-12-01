import sys
from typing import Optional

# PRESERVE probes for existing behavior that must remain unchanged
def probe_01_preserve_none_input() -> str:
    """PRESERVE: qobj_repr(None) must return exactly repr(None) and not raise exceptions."""
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(None)

def probe_02_preserve_non_qobject() -> str:
    """PRESERVE: qobj_repr on non-QObject must return exactly repr(obj) and not raise exceptions."""
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr("hello")

def probe_03_preserve_regular_object() -> str:
    """PRESERVE: qobj_repr on regular object must return exactly repr(obj) and not raise exceptions."""
    from qutebrowser.utils.qtutils import qobj_repr
    class RegularObj:
        pass
    return qobj_repr(RegularObj())

def probe_04_preserve_original_repr_format() -> str:
    """PRESERVE: When obj has custom __repr__, it must be used as original representation."""
    from qutebrowser.utils.qtutils import qobj_repr
    class CustomRepr:
        def __repr__(self):
            return "CustomRepr<instance>"
    return qobj_repr(CustomRepr())

def probe_05_preserve_angle_bracket_stripping() -> str:
    """PRESERVE: For QObject, output must start with original repr with single pair of angle brackets stripped."""
    from qutebrowser.utils.qtutils import qobj_repr
    # We'll test with a mock-like approach using what we know exists
    # Since we can't create real QObjects without Qt, we rely on the fact that
    # the requirement is about formatting logic that should handle various repr forms
    # We'll use a string that mimics typical QObject repr to test the stripping logic
    # But since we can't create real QObjects in this probe, we'll test the function's behavior
    # on a string that would be produced by a QObject's repr
    # However, the actual implementation must handle real QObjects, so we need to test with real ones
    # But we can't import Qt here without risking ImportError in non-Qt environments
    # So we'll test the edge case that the requirement describes: when repr has angle brackets
    class MockQObject:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
    return qobj_repr(MockQObject())

# Obligation O01: qobj_repr must exist and be callable
def probe_06_o01_function_exists() -> bool:
    """O01: qobj_repr function must be available in qtutils module."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        return callable(qobj_repr)
    except ImportError:
        return False

# Obligation O01: qobj_repr must handle None safely
def probe_07_o01_none_safe() -> str:
    """O01: qobj_repr(None) must return exactly repr(None) and must not raise exceptions."""
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(None)

# Obligation O01: qobj_repr must handle non-QObject safely
def probe_08_o01_non_qobject_safe() -> str:
    """O01: qobj_repr on non-QObject must return exactly repr(obj) and must not raise exceptions."""
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(42)

# Obligation about objectName inclusion
def probe_09_o01_objectname_inclusion() -> str:
    """O01: For QObject with non-empty objectName, output must append objectName='...'."""
    # We need to test with a real QObject, but we can't create one without Qt
    # Instead, we'll test the behavior on a mock that has objectName method
    # Since we can't import Qt in this probe environment, we'll use a duck-typed mock
    class MockQObjectWithName:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            return "test_name"
        def metaObject(self):
            # This is needed for className to be checked
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(MockQObjectWithName())

# Obligation about className inclusion (only when not already in py_repr)
def probe_10_o01_classname_inclusion() -> str:
    """O01: className must be included only if not already in py_repr (memory-style pattern)."""
    class MockQObjectWithClassName:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            return ""
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(MockQObjectWithClassName())

# Obligation about className exclusion when already in py_repr
def probe_11_o01_classname_exclusion() -> str:
    """O01: className must NOT be included if py_repr contains '.<ClassName> object at 0x' pattern."""
    class MockQObjectWithClassNameInRepr:
        def __repr__(self):
            return "<MockClass object at 0x12345678>"
        def objectName(self):
            return ""
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(MockQObjectWithClassNameInRepr())

# Obligation about ordering: objectName first, then className
def probe_12_o01_ordering() -> str:
    """O01: When both present, objectName must appear first, followed by className."""
    class MockQObjectBoth:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            return "test_name"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(MockQObjectBoth())

# Obligation about exception safety for objectName/metaObject access
def probe_13_o01_exception_safety() -> str:
    """O01: If accessing objectName() or metaObject() is not possible, must return repr(obj)."""
    class MockQObjectExceptional:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            raise AttributeError("No objectName")
        def metaObject(self):
            raise AttributeError("No metaObject")
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(MockQObjectExceptional())

# Obligation about single quotes for values
def probe_14_o01_single_quotes() -> str:
    """O01: objectName and className values must be enclosed in single quotes."""
    class MockQObjectQuotes:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            return "test_name"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    result = qobj_repr(MockQObjectQuotes())
    # Check if it contains single quotes around the values
    return result

# Obligation about comma and space separation
def probe_15_o01_comma_space_separation() -> str:
    """O01: objectName and className must be separated by comma and single space."""
    class MockQObjectComma:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            return "test_name"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    result = qobj_repr(MockQObjectComma())
    return result

# Obligation about wrapping in angle brackets
def probe_16_o01_angle_bracket_wrapping() -> str:
    """O01: Final result must be wrapped in only one pair of angle brackets."""
    class MockQObjectBrackets:
        def __repr__(self):
            return "<MockQObject object at 0x12345678>"
        def objectName(self):
            return "test_name"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    result = qobj_repr(MockQObjectBrackets())
    return result

# Test logging usage in app.py - focus object changed
def probe_17_app_focus_logging() -> str:
    """O01: Log messages in app.py should use qobj_repr for focus object."""
    # We can't actually trigger the signal, but we can check if the function is called correctly
    # in the context where it would be used. Since we can't run Qt event loop here,
    # we'll test the function that would be called with a mock object.
    from qutebrowser.utils.qtutils import qobj_repr
    class MockFocusObject:
        def __repr__(self):
            return "<MockFocusObject object at 0x12345678>"
        def objectName(self):
            return "focus_widget"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"QWidget"
            return MockMetaObject()
    return qobj_repr(MockFocusObject())

# Test logging usage in eventfilter.py - child events
def probe_18_eventfilter_child_logging() -> str:
    """O01: Log messages in eventfilter.py should use qobj_repr for child objects."""
    from qutebrowser.utils.qtutils import qobj_repr
    class MockChildObject:
        def __repr__(self):
            return "<MockChildObject object at 0x12345678>"
        def objectName(self):
            return "child_widget"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"QChildWidget"
            return MockMetaObject()
    return qobj_repr(MockChildObject())

# Test logging usage in modeman.py - focused widget
def probe_19_modeman_focus_logging() -> str:
    """O01: Log messages in modeman.py should use qobj_repr for focused widget."""
    from qutebrowser.utils.qtutils import qobj_repr
    class MockFocusedWidget:
        def __repr__(self):
            return "<MockFocusedWidget object at 0x12345678>"
        def objectName(self):
            return "focused_widget"
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"QWidget"
            return MockMetaObject()
    return qobj_repr(MockFocusedWidget())

# Test edge case: empty objectName
def probe_20_empty_objectname() -> str:
    """O01: objectName='' (empty) must not be included in output."""
    class MockEmptyName:
        def __repr__(self):
            return "<MockEmptyName object at 0x12345678>"
        def objectName(self):
            return ""
        def metaObject(self):
            class MockMetaObject:
                def className(self):
                    return b"MockClass"
            return MockMetaObject()
    from qutebrowser.utils.qtutils import qobj_repr
    return qobj_repr(MockEmptyName())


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
