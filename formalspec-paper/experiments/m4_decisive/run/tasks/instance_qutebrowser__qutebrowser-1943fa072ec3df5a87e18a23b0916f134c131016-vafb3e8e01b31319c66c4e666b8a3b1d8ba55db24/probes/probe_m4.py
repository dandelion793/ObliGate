"""PROBES for tab pinned status handling in AbstractTab change request."""

import sys
import typing

def probe_01_abstracttab_has_pinned_changed_signal():
    """O01: AbstractTab class must emit a public signal pinned_changed: bool."""
    try:
        from qutebrowser.browser.browsertab import AbstractTab
        # Check if the signal is defined on the class
        if hasattr(AbstractTab, 'pinned_changed'):
            sig = getattr(AbstractTab, 'pinned_changed')
            # Check it's a pyqtSignal and has correct signature
            if hasattr(sig, 'sig') and 'bool' in sig.sig:
                return {'has_signal': True, 'signature': sig.sig}
        return {'has_signal': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_02_abstracttab_has_set_pinned_method():
    """O02: AbstractTab must have set_pinned method that sets state and emits signal."""
    try:
        from qutebrowser.browser.browsertab import AbstractTab
        # Check method exists and is callable
        if hasattr(AbstractTab, 'set_pinned'):
            method = getattr(AbstractTab, 'set_pinned')
            if callable(method):
                return {'has_method': True, 'is_callable': True}
        return {'has_method': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_03_tabbedbrowser_listens_to_pinned_changed():
    """O03: TabbedBrowser must listen for tab-level pinned-state notifications."""
    try:
        from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser
        # Check if _connect_tab_signals connects to pinned_changed
        # We'll look for the signal connection pattern in the method source
        import inspect
        source = inspect.getsource(TabbedBrowser._connect_tab_signals)
        if 'pinned_changed' in source or 'set_pinned' in source:
            return {'listens_to_pinned_changed': True}
        return {'listens_to_pinned_changed': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_04_tabwidget_no_set_tab_pinned_method():
    """O04: TabWidget must no longer have set_tab_pinned method."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        # Check if set_tab_pinned is absent
        if not hasattr(TabWidget, 'set_tab_pinned'):
            return {'has_set_tab_pinned': False}
        # If present, check if it's deprecated or removed
        return {'has_set_tab_pinned': True}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_05_tabwidget_validates_tab_before_update():
    """O05: TabWidget must validate tab existence before updating title/favicon."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        # Check update_tab_favicon method for validation logic
        import inspect
        source = inspect.getsource(TabWidget.update_tab_favicon)
        # Look for checks like 'if tab is None' or 'indexOf' guard
        if 'tab is None' in source or 'self.widget(idx)' in source or 'self.indexOf(tab)' in source:
            return {'has_validation': True}
        return {'has_validation': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_06_undo_restores_pinned_without_error():
    """O06: Tab restored via :undo after tabs.tabs_are_windows=true must restore pinned without errors."""
    try:
        # Simulate the undo scenario by checking if _UndoEntry stores pinned state
        from qutebrowser.mainwindow.tabbedbrowser import _UndoEntry
        # Check if _UndoEntry has pinned attribute
        if hasattr(_UndoEntry, 'pinned'):
            return {'has_pinned_in_undo': True}
        return {'has_pinned_in_undo': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_07_abstracttab_data_pinned_attribute():
    """PRESERVE: TabData.pinned attribute exists and is boolean."""
    try:
        from qutebrowser.browser.browsertab import TabData
        # Check TabData has pinned attribute with default False
        if hasattr(TabData, 'pinned'):
            # Get the attr.ib default value
            import attr
            field = attr.fields_dict(TabData).get('pinned')
            if field and field.default == attr.NOTHING:
                return {'pinned_default': 'NOTHING'}
            elif field and field.default is False:
                return {'pinned_default': False}
        return {'pinned_exists': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_08_tabwidget_update_tab_title_uses_pinned():
    """PRESERVE: TabWidget.update_tab_title uses tab.data.pinned to select format."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        import inspect
        source = inspect.getsource(TabWidget.update_tab_title)
        if 'tab.data.pinned' in source or '.pinned' in source:
            return {'uses_pinned_field': True}
        return {'uses_pinned_field': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_09_tabwidget_update_tab_favicon_uses_pinned():
    """PRESERVE: TabWidget.update_tab_favicon uses tab.data.should_show_icon() which depends on pinned."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        import inspect
        source = inspect.getsource(TabWidget.update_tab_favicon)
        if 'should_show_icon' in source or 'tab.data.pinned' in source:
            return {'uses_should_show_icon': True}
        return {'uses_should_show_icon': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_10_abstracttab_inheritance_structure():
    """PRESERVE: AbstractTab is base class for concrete tab implementations."""
    try:
        from qutebrowser.browser.browsertab import AbstractTab
        # Check it's an abstract base class
        if hasattr(AbstractTab, '__abstractmethods__'):
            return {'is_abstract': len(AbstractTab.__abstractmethods__) > 0}
        return {'is_abstract': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_11_tabbedbrowser_undo_stack_structure():
    """PRESERVE: TabbedBrowser.undo_stack contains _UndoEntry objects with pinned field."""
    try:
        from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser, _UndoEntry
        # Check _UndoEntry has pinned field
        import attr
        fields = attr.fields(_UndoEntry)
        pinned_field = next((f for f in fields if f.name == 'pinned'), None)
        if pinned_field:
            return {'undo_entry_has_pinned': True, 'pinned_type': str(pinned_field.type)}
        return {'undo_entry_has_pinned': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_12_abstracttab_set_pinned_signature():
    """O02: set_pinned method signature must be (self, pinned: bool)."""
    try:
        from qutebrowser.browser.browsertab import AbstractTab
        import inspect
        sig = inspect.signature(getattr(AbstractTab, 'set_pinned'))
        params = list(sig.parameters.values())
        if len(params) == 2 and params[1].name == 'pinned' and params[1].annotation == bool:
            return {'correct_signature': True, 'params': [p.name for p in params]}
        return {'correct_signature': False, 'params': [p.name for p in params]}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_13_tabwidget_set_tab_pinned_removed():
    """O04: TabWidget.set_tab_pinned must be completely removed (not just deprecated)."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        # Check if method is present and if it raises NotImplementedError or is absent
        if not hasattr(TabWidget, 'set_tab_pinned'):
            return {'removed': True}
        method = getattr(TabWidget, 'set_tab_pinned')
        # Check if it's a stub that raises error
        import inspect
        try:
            source = inspect.getsource(method)
            if 'NotImplementedError' in source or 'Removed' in source or 'deprecated' in source.lower():
                return {'removed_or_stub': True}
        except (OSError, TypeError):
            pass
        return {'removed_or_stub': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_14_abstracttab_pinned_changed_emission():
    """O01: pinned_changed signal must be emitted with bool argument."""
    try:
        from qutebrowser.browser.browsertab import AbstractTab
        # Check signal signature
        if hasattr(AbstractTab, 'pinned_changed'):
            sig = AbstractTab.pinned_changed
            if hasattr(sig, 'sig') and 'bool' in sig.sig:
                return {'emits_bool': True, 'signature': sig.sig}
        return {'emits_bool': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_15_tabbedbrowser_connects_pinned_signal():
    """O03: TabbedBrowser._connect_tab_signals must connect to tab.pinned_changed."""
    try:
        from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser
        import inspect
        source = inspect.getsource(TabbedBrowser._connect_tab_signals)
        # Look for connection to pinned_changed
        if 'pinned_changed' in source and 'connect' in source:
            return {'connects_pinned_changed': True}
        return {'connects_pinned_changed': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_16_tabwidget_update_tab_favicon_safe_access():
    """O05: TabWidget.update_tab_favicon must safely access tab without assuming existence."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        import inspect
        source = inspect.getsource(TabWidget.update_tab_favicon)
        # Look for safe patterns: try/except, if checks, or widget() calls
        if 'self.widget(idx)' in source or 'if tab is None' in source or 'try:' in source:
            return {'has_safe_access': True}
        return {'has_safe_access': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_17_abstracttab_data_pinned_is_public():
    """PRESERVE: TabData.pinned is a public attribute accessible on tab.data."""
    try:
        from qutebrowser.browser.browsertab import TabData
        # Check if pinned is in __slots__ or is a regular attribute
        if hasattr(TabData, 'pinned'):
            return {'pinned_is_attribute': True}
        return {'pinned_is_attribute': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_18_tabwidget_tab_url_safe_access():
    """PRESERVE: TabWidget.tab_url handles None tab safely."""
    try:
        from qutebrowser.mainwindow.tabwidget import TabWidget
        import inspect
        source = inspect.getsource(TabWidget.tab_url)
        if 'if tab is None' in source or 'qtutils.ensure_valid' in source:
            return {'handles_none_safely': True}
        return {'handles_none_safely': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_19_abstracttab_create_returns_instance():
    """PRESERVE: browsertab.create() returns AbstractTab instance."""
    try:
        from qutebrowser.browser.browsertab import create
        # Check function exists and signature
        import inspect
        sig = inspect.signature(create)
        if len(sig.parameters) >= 2:
            return {'create_exists': True, 'param_count': len(sig.parameters)}
        return {'create_exists': False}
    except ImportError:
        return {'error': 'ImportError'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_20_tabbedbrowser_widgets_returns_list():
    """PRESERVE: TabbedBrowser.widgets() returns list of tab widgets."""
    try:
        from qutebrowser.mainwindow.tabbedbrowser import TabbedBrowser
        import inspect
        sig = inspect.signature(TabbedBrowser.widgets)
        if sig.return_annotation in (list, 'list', typing.List, typing.List[typing.Any]):
            return {'returns_list': True}
        return {'returns_list': False}
    except ImportError:
        return {'error': 'ImportError'}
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
