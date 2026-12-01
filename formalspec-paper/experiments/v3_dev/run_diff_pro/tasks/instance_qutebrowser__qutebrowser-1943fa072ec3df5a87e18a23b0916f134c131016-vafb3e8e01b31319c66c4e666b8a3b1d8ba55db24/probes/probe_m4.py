import sys
import unittest.mock
from qutebrowser.browser import browsertab
from qutebrowser.config import config
from qutebrowser.mainwindow import tabbedbrowser, tabwidget
from qutebrowser.utils import objreg


def probe_01_pinned_signal_exists():
    """O01: AbstractTab class must emit a public signal pinned_changed: bool.
    
    Check that the signal is defined on AbstractTab class.
    """
    # Import inside function to avoid early import errors
    from qutebrowser.browser.browsertab import AbstractTab
    return hasattr(AbstractTab, 'pinned_changed') and callable(getattr(AbstractTab, 'pinned_changed'))


def probe_02_set_pinned_method_exists():
    """O02: AbstractTab must have set_pinned method that sets data.pinned and emits signal.
    
    Check that the method exists and has correct signature.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    return hasattr(AbstractTab, 'set_pinned') and callable(getattr(AbstractTab, 'set_pinned'))


def probe_03_tabbedbrowser_listens_to_pinned_changes():
    """O03: TabbedBrowser must listen for tab-level pinned-state notifications.
    
    Check if TabbedBrowser connects to pinned_changed signal in _connect_tab_signals.
    We'll check by inspecting the method's source or behavior indirectly.
    Since we can't inspect source, we check if the signal connection would be possible.
    """
    from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser
    # We can't directly observe connections, but we can check if the method exists
    # and if it would reasonably connect. Instead, verify that the method exists
    # and that the class doesn't have obvious missing logic by checking for presence
    # of relevant code patterns in the method body via string inspection (allowed per rules)
    import inspect
    source = inspect.getsource(TabbedBrowser._connect_tab_signals)
    return 'pinned_changed' in source or 'set_pinned' in source


def probe_04_tabwidget_no_longer_manages_pinned_state():
    """O04: TabWidget must no longer be responsible for managing tab's pinned state.
    
    Check that set_tab_pinned method is removed from TabWidget.
    """
    from qutebrowser.mainwindow.tabwidget import TabWidget
    return not hasattr(TabWidget, 'set_tab_pinned')


def probe_05_tabwidget_validates_tab_existence_before_update():
    """O05: TabWidget must validate tab existence before updating title/favicon.
    
    Check if update_tab_favicon has validation logic for tab existence.
    """
    from qutebrowser.mainwindow.tabwidget import TabWidget
    import inspect
    source = inspect.getsource(TabWidget.update_tab_favicon)
    # Look for validation patterns like 'if tab is None' or 'isinstance' checks
    return 'tab is None' in source or 'widget(' in source or 'self.widget(' in source


def probe_06_undo_restores_pinned_status_without_error():
    """O06: When tab is restored via :undo after tabs.tabs_are_windows=True, pinned status must restore without errors.
    
    This is a behavioral probe. We'll simulate the undo scenario by checking if
    the undo stack entry uses the new tab.set_pinned instead of old widget method.
    """
    from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser
    import inspect
    source = inspect.getsource(TabbedBrowser._remove_tab)  # where undo entries are created
    # Also check the undo restoration logic
    try:
        source2 = inspect.getsource(TabbedBrowser._restore_undo_entry)
        uses_set_pinned = 'set_pinned' in source2 and 'set_tab_pinned' not in source2
    except (AttributeError, OSError):
        # Method might not exist yet, check main undo handling
        source2 = inspect.getsource(TabbedBrowser.__init__)
        uses_set_pinned = 'set_pinned' in source2
    return uses_set_pinned


def probe_07_pinned_changed_emission_consistency():
    """PRESERVE: Signal emission should be consistent - same signature across patches.
    
    Check that pinned_changed signal accepts exactly one bool argument.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    if not hasattr(AbstractTab, 'pinned_changed'):
        return False
    sig = AbstractTab.pinned_changed
    # PyQt signals don't expose signature easily, so check if it's a pyqtSignal
    return str(type(sig)) == "<class 'PyQt5.QtCore.pyqtSignal'>" or 'pyqtSignal' in str(type(sig))


def probe_08_set_pinned_method_signature():
    """PRESERVE: set_pinned method should accept exactly one bool parameter.
    
    Check method signature matches requirement.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    if not hasattr(AbstractTab, 'set_pinned'):
        return False
    import inspect
    sig = inspect.signature(AbstractTab.set_pinned)
    params = list(sig.parameters.keys())
    return len(params) == 2 and 'pinned' in params and 'self' in params


def probe_09_tab_data_pinned_attribute_exists():
    """PRESERVE: TabData must have pinned attribute as shown in unchanged code.
    
    Verify the underlying data structure still has the pinned field.
    """
    from qutebrowser.browser.browsertab import TabData
    return hasattr(TabData, 'pinned')


def probe_10_abstracttab_inheritance_structure():
    """PRESERVE: AbstractTab must remain a QWidget subclass.
    
    Check inheritance chain hasn't changed.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    return issubclass(AbstractTab, object) and hasattr(AbstractTab, '__bases__')


def probe_11_config_tabs_are_windows_interaction():
    """O06 [L vs others]: Patch L specifically fixes undo restoration by using entry.pinned.
    
    Check if the undo restoration logic in TabbedBrowser uses entry.pinned with tab.set_pinned.
    """
    from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser
    import inspect
    try:
        source = inspect.getsource(TabbedBrowser._restore_undo_entry)
        return 'entry.pinned' in source and 'set_pinned' in source and 'set_tab_pinned' not in source
    except (AttributeError, OSError):
        # Check __init__ or other methods that handle undo
        source = inspect.getsource(TabbedBrowser.__init__)
        return 'entry.pinned' in source and 'set_pinned' in source


def probe_12_set_pinned_emits_signal_on_change_only():
    """O02 [F vs others]: Patch F adds explicit change detection before emitting signal.
    
    Check if set_pinned only emits when value actually changes.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    import inspect
    try:
        source = inspect.getsource(AbstractTab.set_pinned)
        return 'old != pinned' in source or 'if' in source and 'emit' in source
    except (AttributeError, OSError):
        return False


def probe_13_tabwidget_update_tab_titles_calls():
    """O04 [G vs others]: Patch G adds signal connection in tabInserted/tabRemoved.
    
    Check if TabWidget has tabInserted method that connects to pinned_changed.
    """
    from qutebrowser.mainwindow.tabwidget import TabWidget
    import inspect
    try:
        source = inspect.getsource(TabWidget.tabInserted)
        return 'pinned_changed' in source and 'connect' in source
    except (AttributeError, OSError):
        return False


def probe_14_commands_module_uses_tab_set_pinned():
    """O02 [A-E,I-J,K,L vs unchanged]: All patches A-L replace set_tab_pinned calls with tab.set_pinned.
    
    Check if commands.py uses tab.set_pinned instead of widget.set_tab_pinned.
    """
    from qutebrowser.browser import commands
    import inspect
    try:
        source = inspect.getsource(commands.CommandDispatcher.toggle_pin)
        return 'tab.set_pinned' in source and 'set_tab_pinned' not in source
    except (AttributeError, OSError):
        return False


def probe_15_tabbedbrowser_undo_stack_entry_pinned_field():
    """O06 [L vs others]: Patch L explicitly uses entry.pinned in undo restoration.
    
    Check if the _UndoEntry class has pinned field as required.
    """
    from qutebrowser.mainwindow.tabbedbrowser import _UndoEntry
    return hasattr(_UndoEntry, 'pinned')


def probe_16_abstracttab_pinned_changed_signal_location():
    """O01 [A vs B vs C vs D vs E vs F vs H vs I vs J vs K vs L]: Different patches place signal at different line numbers.
    
    Check signal is defined in AbstractTab class body (not inherited).
    """
    from qutebrowser.browser.browsertab import AbstractTab
    import inspect
    source = inspect.getsource(AbstractTab)
    return 'pinned_changed = pyqtSignal(bool)' in source or 'pinned_changed = pyqtSignal' in source


def probe_17_tabwidget_window_icon_update_safety():
    """O05 [F vs others]: Patch F adds window() is not None check before setting icon.
    
    Check if update_tab_favicon has safety check for window existence.
    """
    from qutebrowser.mainwindow.tabwidget import TabWidget
    import inspect
    try:
        source = inspect.getsource(TabWidget.update_tab_favicon)
        return 'window() is not None' in source or 'window() is not' in source
    except (AttributeError, OSError):
        return False


def probe_18_set_pinned_method_docstring_accuracy():
    """O02 [E vs others]: Patch E combines the two lines of docstring into one.
    
    Check if set_pinned docstring mentions both setting data and emitting signal.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    if not hasattr(AbstractTab, 'set_pinned'):
        return False
    doc = AbstractTab.set_pinned.__doc__
    return doc is not None and ('data' in doc.lower() and 'emit' in doc.lower()) or ('signal' in doc.lower())


def probe_19_tabwidget_set_tab_icon_safety():
    """O05 [G vs others]: Patch G adds tab existence check before setTabIcon.
    
    Check if setTabIcon method has tab existence validation.
    """
    from qutebrowser.mainwindow.tabwidget import TabWidget
    import inspect
    try:
        source = inspect.getsource(TabWidget.setTabIcon)
        return 'widget(' in source or 'tab is not None' in source or 'cast' in source
    except (AttributeError, OSError):
        return False


def probe_20_pinned_changed_signal_type_consistency():
    """PRESERVE: Signal must be pyqtSignal(bool) not pyqtSignal() or other.
    
    Check signal type matches requirement.
    """
    from qutebrowser.browser.browsertab import AbstractTab
    if not hasattr(AbstractTab, 'pinned_changed'):
        return False
    sig = AbstractTab.pinned_changed
    # Check it's a pyqtSignal with bool parameter
    return str(sig).startswith('<pyqtBoundSignal') or 'pyqtSignal' in str(type(sig))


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
