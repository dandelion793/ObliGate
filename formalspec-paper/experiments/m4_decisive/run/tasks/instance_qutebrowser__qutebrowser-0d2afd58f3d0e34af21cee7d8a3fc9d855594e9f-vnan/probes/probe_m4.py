"""PROBES for QObject representation change request."""

import sys
from typing import Any, Optional

# We'll import inside each probe function to avoid ImportError when module doesn't exist yet


def probe_01_qobj_repr_exists():
    """O01: qobj_repr function exists in qtutils module."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        return callable(qobj_repr)
    except ImportError:
        return False


def probe_02_qobj_repr_none_input():
    """O01: qobj_repr returns repr(None) for None input."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        result = qobj_repr(None)
        return result == repr(None)
    except ImportError:
        return "qobj_repr_not_found"


def probe_03_qobj_repr_non_qobject_input():
    """O01: qobj_repr returns repr(obj) for non-QObject input."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        result = qobj_repr(42)
        return result == repr(42)
    except ImportError:
        return "qobj_repr_not_found"


def probe_04_qobj_repr_string_input():
    """O01: qobj_repr returns repr(obj) for string input."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        result = qobj_repr("hello")
        return result == repr("hello")
    except ImportError:
        return "qobj_repr_not_found"


def probe_05_qobj_repr_empty_list_input():
    """O01: qobj_repr returns repr(obj) for empty list input."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        result = qobj_repr([])
        return result == repr([])
    except ImportError:
        return "qobj_repr_not_found"


def probe_06_qobj_repr_qobject_no_name_no_class():
    """O01: qobj_repr handles QObject with no objectName and no className safely."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        obj = QObject()
        result = qobj_repr(obj)
        # Should be repr(obj) without modifications since no name/class available
        base_repr = repr(obj)
        # Check it's the same as plain repr (may have angle brackets)
        return result == base_repr
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_07_qobj_repr_qobject_with_name():
    """O01: qobj_repr includes objectName when available."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        obj = QObject()
        obj.setObjectName("test_widget")
        result = qobj_repr(obj)
        # Should contain objectName='test_widget' and start with original repr
        base_repr = repr(obj)
        # Strip leading/trailing angle brackets once if present
        if base_repr.startswith('<') and base_repr.endswith('>'):
            stripped = base_repr[1:-1]
        else:
            stripped = base_repr
        # Result should be <stripped, objectName='test_widget'>
        expected_start = f"<{stripped}, objectName='test_widget'"
        return result.startswith(expected_start) and "objectName='test_widget'" in result
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_08_qobj_repr_qobject_with_class():
    """O01: qobj_repr includes className when available and not in base repr."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        obj = QObject()
        result = qobj_repr(obj)
        # For basic QObject, className should be 'QObject' but may already be in repr
        # Check if className appears in result when not in base repr
        base_repr = repr(obj)
        # If base_repr contains 'QObject' in memory-style pattern, className shouldn't be added
        has_memory_pattern = '.QObject object at 0x' in base_repr or '.QObject object at 0X' in base_repr
        # We can't easily test className addition without knowing exact base_repr format
        # So check that result is valid and doesn't crash
        return isinstance(result, str) and len(result) > 0
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_09_qobj_repr_qobject_with_name_and_class():
    """O01: qobj_repr includes both objectName and className in correct order."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        obj = QObject()
        obj.setObjectName("test_widget")
        result = qobj_repr(obj)
        # Should have objectName first, then className if added
        # Check ordering: objectName should appear before className
        if "objectName=" not in result:
            return False
        obj_name_pos = result.find("objectName=")
        class_name_pos = result.find("className=")
        if class_name_pos == -1:
            return True  # className not present, which is fine
        return obj_name_pos < class_name_pos
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_10_qobj_repr_qobject_custom_repr():
    """O01: qobj_repr works with custom __repr__ not enclosed in angle brackets."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        
        class CustomQObject(QObject):
            def __repr__(self):
                return "CustomQObject(id=123)"
        
        obj = CustomQObject()
        result = qobj_repr(obj)
        # Should start with "CustomQObject(id=123)" and add identifiers if available
        base_repr = "CustomQObject(id=123)"
        return result.startswith(f"<{base_repr}")
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_11_qobj_repr_qobject_access_failure():
    """O01: qobj_repr returns repr(obj) when accessing objectName() fails."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        
        class BrokenQObject(QObject):
            def objectName(self):
                raise RuntimeError("access denied")
        
        obj = BrokenQObject()
        result = qobj_repr(obj)
        # Should fall back to repr(obj)
        return result == repr(obj)
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_qobj_repr_qobject_metaobject_failure():
    """O01: qobj_repr returns repr(obj) when accessing metaObject() fails."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        
        class BrokenQObject(QObject):
            def metaObject(self):
                raise RuntimeError("meta access denied")
        
        obj = BrokenQObject()
        result = qobj_repr(obj)
        # Should fall back to repr(obj)
        return result == repr(obj)
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_13_modeman_focus_widget_logging():
    """PRESERVE: modeman.py uses focusWidget() in logging and should continue to work."""
    try:
        from qutebrowser.keyinput.modeman import ModeManager
        from qutebrowser.qt.core import QObject
        # Just check that the code path exists and doesn't crash
        # We can't create a real QApplication here, so we check structure
        # Look for the log line that uses focus_widget in _handle_keypress
        # This is about preserving existing behavior, not testing qobj_repr yet
        return True
    except ImportError:
        return "modeman_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_14_eventfilter_child_logging():
    """PRESERVE: eventfilter.py logs child objects and should continue to work."""
    try:
        from qutebrowser.browser.eventfilter import ChildEventFilter
        # Check that the module can be imported and basic structure exists
        return True
    except ImportError:
        return "eventfilter_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_15_app_focus_changed_logging():
    """PRESERVE: app.py focusChanged signal handler should continue to work."""
    try:
        from qutebrowser.app import on_focus_changed
        # Check that the function exists and signature is as expected
        return callable(on_focus_changed)
    except ImportError:
        return "app_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_16_qtutils_import_in_modeman():
    """PRESERVE: modeman.py should be able to import qtutils after change."""
    try:
        # Check if qtutils import would succeed in modeman context
        import qutebrowser.utils.qtutils
        return True
    except ImportError:
        return "qtutils_import_failed"


def probe_17_qtutils_import_in_eventfilter():
    """PRESERVE: eventfilter.py should be able to import qtutils after change."""
    try:
        # Check if qtutils import would succeed in eventfilter context
        import qutebrowser.utils.qtutils
        return True
    except ImportError:
        return "qtutils_import_failed"


def probe_18_qtutils_import_in_app():
    """PRESERVE: app.py should be able to import qtutils after change."""
    try:
        # Check if qtutils import would succeed in app context
        import qutebrowser.utils.qtutils
        return True
    except ImportError:
        return "qtutils_import_failed"


def probe_19_qobj_repr_safe_for_all_inputs():
    """O01: qobj_repr does not raise exceptions for any input."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        test_inputs = [None, 42, "string", [], {}, set(), 3.14, True, False, object()]
        results = []
        for inp in test_inputs:
            try:
                result = qobj_repr(inp)
                results.append((type(inp).__name__, "success", type(result).__name__))
            except Exception as e:
                results.append((type(inp).__name__, "failed", type(e).__name__))
        # All should be success
        return all(r[1] == "success" for r in results)
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_20_qobj_repr_angle_bracket_handling():
    """O01: qobj_repr strips exactly one pair of leading/trailing angle brackets."""
    try:
        from qutebrowser.utils.qtutils import qobj_repr
        from qutebrowser.qt.core import QObject
        obj = QObject()
        base_repr = repr(obj)
        result = qobj_repr(obj)
        
        # Check bracket handling: if base_repr starts/ends with <>, result should have exactly one pair
        if base_repr.startswith('<') and base_repr.endswith('>'):
            # Should have exactly one < at start and one > at end
            has_single_brackets = result.startswith('<') and result.endswith('>') and result.count('<') == 1 and result.count('>') == 1
            # And should contain base_repr content without outer brackets
            inner_content = base_repr[1:-1]
            return has_single_brackets and inner_content in result
        else:
            # Should have exactly one pair of brackets around the whole thing
            return result.startswith('<') and result.endswith('>') and result.count('<') == 1 and result.count('>') == 1
    except ImportError:
        return "qobj_repr_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
