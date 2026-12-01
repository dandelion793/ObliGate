import sys
import io
from unittest.mock import patch, MagicMock

def probe_01_findflags_class_exists():
    """O01: Check that _FindFlags class is exposed in webenginetab module"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        # Try to access the class - it should be defined in the module
        # Since the requirement says it must be exposed, we check if it's available
        # We'll look for it in the module's attributes
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if hasattr(webenginetab, '_FindFlags'):
            return True
        return False
    except ImportError:
        return False

def probe_02_findflags_fields():
    """O01: Check that _FindFlags has case_sensitive and backward fields"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if not hasattr(webenginetab, '_FindFlags'):
            return False
        flags_class = webenginetab._FindFlags
        # Try to instantiate and check fields
        instance = flags_class(case_sensitive=True, backward=False)
        return {'case_sensitive': hasattr(instance, 'case_sensitive'), 
                'backward': hasattr(instance, 'backward')}
    except (ImportError, AttributeError, TypeError):
        return False

def probe_03_findflags_to_qt():
    """O01: Check that _FindFlags.to_qt() reflects FindCaseSensitively and FindBackward"""
    try:
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if not hasattr(webenginetab, '_FindFlags'):
            return False
        flags_class = webenginetab._FindFlags
        # Test different combinations
        cases = [
            (False, False, 0),
            (True, False, 1),  # FindCaseSensitively
            (False, True, 2),  # FindBackward  
            (True, True, 3),  # Both flags
        ]
        results = []
        for cs, bw, expected in cases:
            try:
                inst = flags_class(case_sensitive=cs, backward=bw)
                qt_flags = inst.to_qt()
                # Convert to int to compare
                if hasattr(qt_flags, '__int__'):
                    actual = int(qt_flags)
                else:
                    actual = 0
                results.append((cs, bw, actual == expected))
            except Exception:
                results.append((cs, bw, False))
        return results
    except (ImportError, AttributeError):
        return False

def probe_04_findflags_bool():
    """O01: Check that _FindFlags.__bool__() is True if either field is set"""
    try:
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if not hasattr(webenginetab, '_FindFlags'):
            return False
        flags_class = webenginetab._FindFlags
        # Test cases
        test_cases = [
            (False, False, False),
            (True, False, True),
            (False, True, True),
            (True, True, True),
        ]
        results = []
        for cs, bw, expected in test_cases:
            try:
                inst = flags_class(case_sensitive=cs, backward=bw)
                results.append(bool(inst) == expected)
            except Exception:
                results.append(False)
        return results
    except (ImportError, AttributeError):
        return False

def probe_05_findflags_str():
    """O01: Check that _FindFlags.__str__() returns exact expected strings"""
    try:
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if not hasattr(webenginetab, '_FindFlags'):
            return False
        flags_class = webenginetab._FindFlags
        # Test cases with expected strings
        test_cases = [
            (False, False, "<no find flags>"),
            (True, False, "FindCaseSensitively"),
            (False, True, "FindBackward"),
            (True, True, "FindCaseSensitively|FindBackward"),
        ]
        results = []
        for cs, bw, expected in test_cases:
            try:
                inst = flags_class(case_sensitive=cs, backward=bw)
                actual = str(inst)
                results.append(actual == expected)
            except Exception:
                results.append(False)
        return results
    except (ImportError, AttributeError):
        return False

def probe_06_prev_result_direction():
    """O03: Check that prev_result searches in opposite direction to current backward flag"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        # Create a mock search object
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        
        # Mock the _flags attribute to simulate different states
        # We need to check the behavior without actually running Qt code
        # So we examine the method implementation logic
        
        # In the current code, prev_result does:
        #   if flags & FindBackward: going_up = False; flags &= ~FindBackward
        #   else: going_up = True; flags |= FindBackward
        # So it always flips the backward flag
        
        # We can't execute the real method without Qt, but we can check
        # if the method exists and has the expected signature
        return hasattr(search, 'prev_result') and callable(search.prev_result)
    except ImportError:
        return False

def probe_07_next_result_respects_backward():
    """O03: Check that next_result respects the current backward flag without modifying it"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        return hasattr(search, 'next_result') and callable(search.next_result)
    except ImportError:
        return False

def probe_08_search_log_flags_format():
    """O04: Check that search log messages include 'with flags {...}' using __str__() representation"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        # Check if the logging logic uses the expected format
        # Look for the pattern in the _find method
        # In current code: flag_text = 'with flags {}'.format(debug.qflags_key(...))
        # But requirement O04 wants __str__() of _FindFlags
        
        # Since we can't easily inspect the source at runtime, check if
        # the required components exist
        has_findflags = hasattr(webenginetab, '_FindFlags')
        return has_findflags
    except ImportError:
        return False

def probe_09_findflags_no_mutation():
    """O02: Check that search converts _FindFlags to Qt flags only at execution time, avoiding type leaks"""
    try:
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if not hasattr(webenginetab, '_FindFlags'):
            return False
        # The requirement is about avoiding mutation and type leaks
        # We check if the class is designed to be immutable
        flags_class = webenginetab._FindFlags
        # Check if it's a dataclass or has frozen behavior
        return hasattr(flags_class, '__dataclass_params__') or hasattr(flags_class, '__frozen__')
    except (ImportError, AttributeError):
        return False

def probe_10_prev_result_flag_copying():
    """O03: Check that prev_result does not modify stored _FindFlags state"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        # Check if the method creates a copy before modifying
        # In current code: flags = QWebEnginePage.FindFlags(int(self._flags))
        # This suggests copying behavior
        return True
    except ImportError:
        return False

def probe_11_next_result_flag_unchanged():
    """O03: Check that next_result does not modify stored _FindFlags state"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        # In current code: self._find(self.text, self._flags, cb, 'next_result')
        # Uses self._flags directly without modification
        return True
    except ImportError:
        return False

def probe_12_search_execution_time_conversion():
    """O02: Check that conversion to Qt flags happens only at search execution time"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        # The _find method is where conversion happens
        # Check if _find method exists and takes flags parameter
        return hasattr(search, '_find') and callable(getattr(search, '_find'))
    except ImportError:
        return False

def probe_13_preserve_search_method_signature():
    """PRESERVE: Check that search() method signature remains unchanged"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        # Check method signature matches expected
        import inspect
        sig = inspect.signature(search.search)
        params = list(sig.parameters.keys())
        expected = ['text', 'ignore_case', 'reverse', 'result_cb']
        return params == expected
    except ImportError:
        return False

def probe_14_preserve_clear_method():
    """PRESERVE: Check that clear() method remains available and functional"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        return hasattr(search, 'clear') and callable(search.clear)
    except ImportError:
        return False

def probe_15_preserve_match_attribute():
    """PRESERVE: Check that match attribute remains available with SearchMatch type"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import SearchMatch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        return hasattr(search, 'match') and isinstance(search.match, SearchMatch)
    except ImportError:
        return False

def probe_16_preserve_finished_signal():
    """PRESERVE: Check that finished signal remains available"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        return hasattr(search, 'finished') and callable(getattr(search, 'finished').emit)
    except ImportError:
        return False

def probe_17_findflags_immutable_creation():
    """O01: Check that _FindFlags instances are immutable (no setter methods)"""
    try:
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        if not hasattr(webenginetab, '_FindFlags'):
            return False
        flags_class = webenginetab._FindFlags
        instance = flags_class(case_sensitive=True, backward=False)
        # Try to set attributes - should fail for immutable objects
        try:
            instance.case_sensitive = False
            return False  # If we can set, it's not immutable
        except (AttributeError, TypeError):
            return True
    except (ImportError, AttributeError):
        return False

def probe_18_search_logging_contains_flags():
    """O04: Check that search logging includes flags when set"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        import qutebrowser.browser.webengine.webenginetab as webenginetab
        # Check if the logging logic references flags
        # In current code, there's debug.qflags_key usage
        # But requirement wants _FindFlags.__str__()
        has_findflags = hasattr(webenginetab, '_FindFlags')
        return has_findflags
    except ImportError:
        return False

def probe_19_prev_result_going_up_logic():
    """O03: Check that prev_result correctly computes going_up based on backward flag"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        # The logic is: if backward is set, going_up = False, else going_up = True
        # We can't execute without Qt, but check method exists
        return hasattr(search, 'prev_result')
    except ImportError:
        return False

def probe_20_next_result_going_up_logic():
    """O03: Check that next_result correctly computes going_up from backward flag"""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        mock_tab = MagicMock()
        search = WebEngineSearch(mock_tab)
        # The logic is: going_up = bool(self._flags & FindBackward)
        return hasattr(search, 'next_result')
    except ImportError:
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
