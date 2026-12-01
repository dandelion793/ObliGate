import sys
import unittest.mock
from typing import Any, Optional

def probe_01_findflags_exists():
    """O01: _FindFlags class is available in webenginetab module."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        return True
    except ImportError:
        return False

def probe_02_findflags_instantiation():
    """O01: _FindFlags can be instantiated with default args."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        flags = _FindFlags()
        return {'case_sensitive': flags.case_sensitive, 'backward': flags.backward}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_03_findflags_fields():
    """O01: _FindFlags has case_sensitive and backward attributes as bool."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        flags = _FindFlags(case_sensitive=True, backward=False)
        return {'case_sensitive': type(flags.case_sensitive), 'backward': type(flags.backward)}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_findflags_to_qt_signature():
    """O01: _FindFlags.to_qt() returns QWebEnginePage.FindFlags."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        from PyQt5.QtWebEngineWidgets import QWebEnginePage
        flags = _FindFlags()
        qt_flags = flags.to_qt()
        # Check it's a FindFlags instance (or compatible int-like object)
        return type(qt_flags).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_05_findflags_bool():
    """O01: __bool__ returns True when either flag is set."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        return {
            'neither': bool(_FindFlags()),
            'case': bool(_FindFlags(case_sensitive=True)),
            'backward': bool(_FindFlags(backward=True)),
            'both': bool(_FindFlags(case_sensitive=True, backward=True)),
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_06_findflags_str_representation():
    """O01: __str__ returns exact expected strings."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        return {
            'none': str(_FindFlags()),
            'case': str(_FindFlags(case_sensitive=True)),
            'backward': str(_FindFlags(backward=True)),
            'both': str(_FindFlags(case_sensitive=True, backward=True)),
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_07_webenginesearch_flags_type():
    """O01: WebEngineSearch._flags is _FindFlags instance after init."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        # Mock tab to avoid real initialization
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        return type(search._flags).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_search_method_flags_conversion():
    """O02: search() method converts _FindFlags to Qt flags only at execution time."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        # Call search to trigger _args_to_flags and flag assignment
        # We don't need real Qt, just check that _flags is _FindFlags
        search.search("test", reverse=True, ignore_case=0)
        return type(search._flags).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_09_prev_result_direction_logic():
    """O03: prev_result uses opposite direction to current _flags.backward without modifying stored state."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        # Set initial state: backward=True means we're in ? search
        search.search("test", reverse=True)
        # Store original backward value
        original_backward = search._flags.backward
        # Now call prev_result - should use opposite direction but not change _flags
        # We'll mock _find to avoid actual Qt calls
        with unittest.mock.patch.object(search, '_find') as mock_find:
            search.prev_result()
        # Check _flags.backward unchanged
        return {'original': original_backward, 'after': search._flags.backward}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_10_next_result_direction_respect():
    """O03: next_result respects current _flags.backward without modifying stored state."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        # Set initial state: backward=False means we're in / search
        search.search("test", reverse=False)
        original_backward = search._flags.backward
        with unittest.mock.patch.object(search, '_find') as mock_find:
            search.next_result()
        return {'original': original_backward, 'after': search._flags.backward}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_11_search_log_format_flags():
    """O04: Search log messages include 'with flags {...}' using __str__ representation."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        import logging
        # Capture log output
        log_records = []
        class MockHandler(logging.Handler):
            def emit(self, record):
                log_records.append(record.getMessage())
        handler = MockHandler()
        logger = logging.getLogger('qutebrowser.webview')
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        
        # Force a search with flags to trigger logging
        with unittest.mock.patch.object(search, '_widget'):
            # Mock page to avoid real Qt
            search._widget.page = unittest.mock.Mock()
            search._widget.page.findText = unittest.mock.Mock()
            search.search("test", reverse=True)
        
        # Look for log message with 'with flags'
        flag_logs = [msg for msg in log_records if 'with flags' in msg]
        if flag_logs:
            # Extract the flags part
            for msg in flag_logs:
                if 'with flags' in msg:
                    parts = msg.split('with flags')
                    if len(parts) > 1:
                        flags_part = parts[1].strip().rstrip('.')
                        return flags_part
            return "no flags found"
        return "no flag logs"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_empty_flags_str():
    """PRESERVE: _empty_flags() returns appropriate empty flags representation."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        empty = search._empty_flags()
        return type(empty).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_search_with_case_sensitive():
    """O01/O02: search with ignore_case=never sets case_sensitive flag correctly."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        from qutebrowser.utils import usertypes
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        search.search("test", ignore_case=usertypes.IgnoreCase.never)
        return {'case_sensitive': search._flags.case_sensitive, 'backward': search._flags.backward}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_search_with_ignore_case():
    """O01/O02: search with ignore_case=always sets case_sensitive=False."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        from qutebrowser.utils import usertypes
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        search.search("test", ignore_case=usertypes.IgnoreCase.always)
        return {'case_sensitive': search._flags.case_sensitive, 'backward': search._flags.backward}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_prev_result_flag_copying():
    """O03 [A vs C vs J]: prev_result creates new flags without mutating original _flags."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        # Start with backward=True
        search.search("test", reverse=True)
        original_flags = search._flags
        # Call prev_result - should create new flags for opposite direction
        with unittest.mock.patch.object(search, '_find') as mock_find:
            search.prev_result()
        # Check original _flags still exists and is same instance or equivalent
        return {'original_id': id(original_flags), 'current_id': id(search._flags), 'equal': original_flags == search._flags}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_16_next_result_flag_usage():
    """O03 [B vs D vs F]: next_result uses _flags.backward directly without modification."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        search.search("test", reverse=False)
        original_backward = search._flags.backward
        with unittest.mock.patch.object(search, '_find') as mock_find:
            search.next_result()
        return {'original': original_backward, 'used_in_call': mock_find.called}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_17_findflags_str_consistency():
    """O01 [I vs L vs N]: __str__ returns exactly specified strings including spacing."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        cases = [
            _FindFlags(),
            _FindFlags(case_sensitive=True),
            _FindFlags(backward=True),
            _FindFlags(case_sensitive=True, backward=True),
        ]
        return [str(f) for f in cases]
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_findflags_to_qt_return_type():
    """O01 [E vs G vs M]: to_qt() returns QWebEnginePage.FindFlags type."""
    try:
        from qutebrowser.browser.webengine.webenginetab import _FindFlags
        from PyQt5.QtWebEngineWidgets import QWebEnginePage
        flags = _FindFlags()
        result = flags.to_qt()
        # Check it's an instance of FindFlags or compatible
        return isinstance(result, QWebEnginePage.FindFlags)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_webenginesearch_init_flags():
    """O01 [C vs J vs K]: WebEngineSearch.__init__ sets _flags to _FindFlags instance."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        return type(search._flags).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_search_log_no_flags():
    """O04: Search log messages omit 'with flags' when no flags are set."""
    try:
        from qutebrowser.browser.webengine.webenginetab import WebEngineSearch
        from qutebrowser.browser.browsertab import AbstractTab
        import logging
        log_records = []
        class MockHandler(logging.Handler):
            def emit(self, record):
                log_records.append(record.getMessage())
        handler = MockHandler()
        logger = logging.getLogger('qutebrowser.webview')
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
        
        class MockTab(AbstractTab):
            def __init__(self):
                super().__init__(win_id=0, mode_manager=None, private=False)
        tab = MockTab()
        search = WebEngineSearch(tab)
        
        with unittest.mock.patch.object(search, '_widget'):
            search._widget.page = unittest.mock.Mock()
            search._widget.page.findText = unittest.mock.Mock()
            search.search("test", reverse=False, ignore_case=0)  # no flags
        
        flag_logs = [msg for msg in log_records if 'with flags' in msg]
        return len(flag_logs)
    except Exception as e:
        return f"error: {type(e).__name__}"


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
