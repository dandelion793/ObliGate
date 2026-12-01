"""PROBES for tab-focus completion change request."""

import sys
import typing

def probe_01_tab_focus_decorator_registered():
    """O01: Check that tab_focus command decorator registers index argument with miscmodels.tab_focus completion."""
    try:
        from qutebrowser.browser import commands
        # Get the tab_focus command method
        cmd_dispatcher = commands.CommandDispatcher
        # Find the tab_focus method and inspect its decorator args
        # Since we can't easily introspect decorators, check if the method exists and has expected signature
        # and that the completion registration is present in the source (via string inspection of module)
        import inspect
        source = inspect.getsource(cmd_dispatcher.tab_focus) if hasattr(cmd_dispatcher, 'tab_focus') else ""
        # Look for completion registration pattern
        has_completion_arg = 'completion=miscmodels.tab_focus' in source or 'miscmodels.tab_focus' in source
        return {"has_completion_arg": has_completion_arg, "method_exists": hasattr(cmd_dispatcher, 'tab_focus')}
    except (ImportError, AttributeError, OSError):
        return {"has_completion_arg": False, "method_exists": False}


def probe_02_miscmodels_tab_focus_exists():
    """O02: Check that miscmodels.tab_focus function exists and is callable."""
    try:
        from qutebrowser.completion.models import miscmodels
        return {"function_exists": hasattr(miscmodels, 'tab_focus') and callable(getattr(miscmodels, 'tab_focus'))}
    except ImportError:
        return {"function_exists": False}


def probe_03_tab_entry_format():
    """O03: Check that tab entries expose window id and 1-based tab index as '<win_id>/<tab_index+1>' with URL and title."""
    try:
        from qutebrowser.completion.models import miscmodels
        # We need to simulate an info object - create minimal mock
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        # Try to call tab_focus with mock info
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        # Check if model has categories and first category has entries with expected format
        if hasattr(model, '_categories') and model._categories:
            first_cat = model._categories[0]
            if hasattr(first_cat, 'items') and first_cat.items:
                first_item = first_cat.items[0]
                # Expected format: ("<win_id>/<tab_index+1>", url, title)
                if isinstance(first_item, tuple) and len(first_item) >= 3:
                    key_part = first_item[0].split('/')
                    if len(key_part) == 2:
                        return {"format_correct": True, "key_parts": key_part}
        return {"format_correct": False}
    except (ImportError, AttributeError, Exception):
        return {"format_correct": False}


def probe_04_category_key_string_form():
    """O04: Check that completion model uses string form of info.win_id as category key."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            # First category should have name equal to str(win_id)
            first_cat_name = model._categories[0].name if hasattr(model._categories[0], 'name') else None
            return {"category_key_match": first_cat_name == "1"}
        return {"category_key_match": False}
    except (ImportError, AttributeError, Exception):
        return {"category_key_match": False}


def probe_05_special_category_exists():
    """O05: Check that tab_focus model has a 'Special' category with exactly three entries in order."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                # Check number of items
                item_count = getattr(special_cat, 'rowCount', lambda: 0)()
                return {"special_category_exists": True, "item_count": item_count}
        return {"special_category_exists": False, "item_count": 0}
    except (ImportError, AttributeError, Exception):
        return {"special_category_exists": False, "item_count": 0}


def probe_06_special_entries_structure():
    """O06: Check that Special category entries include descriptive label and third field None."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                # Get first item to check structure
                if hasattr(special_cat, 'items') and special_cat.items:
                    first_item = special_cat.items[0]
                    if isinstance(first_item, tuple) and len(first_item) >= 3:
                        return {
                            "has_label": isinstance(first_item[1], str),
                            "third_field_none": first_item[2] is None,
                            "item_length": len(first_item)
                        }
        return {"has_label": False, "third_field_none": False, "item_length": 0}
    except (ImportError, AttributeError, Exception):
        return {"has_label": False, "third_field_none": False, "item_length": 0}


def probe_07_last_entry_label():
    """O07: Check that 'last' entry has exact descriptive label 'Focus the last-focused tab'."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                if hasattr(special_cat, 'items') and special_cat.items:
                    first_item = special_cat.items[0]
                    if isinstance(first_item, tuple) and len(first_item) >= 2:
                        return {"label_matches": first_item[1] == "Focus the last-focused tab"}
        return {"label_matches": False}
    except (ImportError, AttributeError, Exception):
        return {"label_matches": False}


def probe_08_stack_next_entry_label():
    """O08: Check that 'stack-next' entry has exact descriptive label 'Go forward through a stack of focused tabs'."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                if hasattr(special_cat, 'items') and special_cat.items:
                    if len(special_cat.items) >= 2:
                        second_item = special_cat.items[1]
                        if isinstance(second_item, tuple) and len(second_item) >= 2:
                            return {"label_matches": second_item[1] == "Go forward through a stack of focused tabs"}
        return {"label_matches": False}
    except (ImportError, AttributeError, Exception):
        return {"label_matches": False}


def probe_09_stack_prev_entry_label():
    """O09: Check that 'stack-prev' entry has exact descriptive label 'Go backward through a stack of focused tabs'."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                if hasattr(special_cat, 'items') and special_cat.items:
                    if len(special_cat.items) >= 3:
                        third_item = special_cat.items[2]
                        if isinstance(third_item, tuple) and len(third_item) >= 2:
                            return {"label_matches": third_item[1] == "Go backward through a stack of focused tabs"}
        return {"label_matches": False}
    except (ImportError, AttributeError, Exception):
        return {"label_matches": False}


def probe_10_tab_focus_returns_completion_model():
    """PRESERVE: Check that tab_focus returns a CompletionModel instance."""
    try:
        from qutebrowser.completion.models import miscmodels
        from qutebrowser.completion.models.completionmodel import CompletionModel
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        result = miscmodels.tab_focus(info)
        return {"is_completion_model": isinstance(result, CompletionModel)}
    except (ImportError, AttributeError, Exception):
        return {"is_completion_model": False}


def probe_11_buffer_completion_still_works():
    """PRESERVE: Check that buffer completion still works (to ensure no regression)."""
    try:
        from qutebrowser.completion.models import miscmodels
        result = miscmodels.buffer()
        from qutebrowser.completion.models.completionmodel import CompletionModel
        return {"buffer_returns_completion_model": isinstance(result, CompletionModel)}
    except (ImportError, AttributeError, Exception):
        return {"buffer_returns_completion_model": False}


def probe_12_other_buffer_completion_still_works():
    """PRESERVE: Check that other_buffer completion still works."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        result = miscmodels.other_buffer(info=info)
        from qutebrowser.completion.models.completionmodel import CompletionModel
        return {"other_buffer_returns_completion_model": isinstance(result, CompletionModel)}
    except (ImportError, AttributeError, Exception):
        return {"other_buffer_returns_completion_model": False}


def probe_13_window_completion_still_works():
    """PRESERVE: Check that window completion still works."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        result = miscmodels.window(info=info)
        from qutebrowser.completion.models.completionmodel import CompletionModel
        return {"window_returns_completion_model": isinstance(result, CompletionModel)}
    except (ImportError, AttributeError, Exception):
        return {"window_returns_completion_model": False}


def probe_14_command_completion_still_works():
    """PRESERVE: Check that command completion still works."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        result = miscmodels.command(info=info)
        from qutebrowser.completion.models.completionmodel import CompletionModel
        return {"command_returns_completion_model": isinstance(result, CompletionModel)}
    except (ImportError, AttributeError, Exception):
        return {"command_returns_completion_model": False}


def probe_15_tab_focus_with_zero_win_id():
    """O02/O04: Check tab_focus behavior with win_id=0."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=0)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            first_cat_name = model._categories[0].name if hasattr(model._categories[0], 'name') else None
            return {"category_key_for_zero": first_cat_name == "0"}
        return {"category_key_for_zero": False}
    except (ImportError, AttributeError, Exception):
        return {"category_key_for_zero": False}


def probe_16_tab_focus_with_negative_win_id():
    """O02/O04: Check tab_focus behavior with negative win_id."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=-1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            first_cat_name = model._categories[0].name if hasattr(model._categories[0], 'name') else None
            return {"category_key_for_negative": first_cat_name == "-1"}
        return {"category_key_for_negative": False}
    except (ImportError, AttributeError, Exception):
        return {"category_key_for_negative": False}


def probe_17_special_category_order():
    """O05: Check that Special category entries are in exact order: last, stack-next, stack-prev."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                if hasattr(special_cat, 'items') and len(special_cat.items) >= 3:
                    entries = [item[0] for item in special_cat.items[:3]]
                    return {"order_correct": entries == ["last", "stack-next", "stack-prev"]}
        return {"order_correct": False}
    except (ImportError, AttributeError, Exception):
        return {"order_correct": False}


def probe_18_tab_focus_returns_non_empty_model():
    """O02: Check that tab_focus returns a non-empty model (has at least one category)."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        return {"model_has_categories": hasattr(model, '_categories') and len(model._categories) > 0}
    except (ImportError, AttributeError, Exception):
        return {"model_has_categories": False}


def probe_19_special_category_third_field_none():
    """O06/O07/O08/O09: Check that all three Special entries have third field None."""
    try:
        from qutebrowser.completion.models import miscmodels
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if hasattr(model, '_categories') and model._categories:
            special_cat = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_cat = cat
                    break
            if special_cat is not None:
                if hasattr(special_cat, 'items') and len(special_cat.items) >= 3:
                    results = []
                    for i in range(3):
                        item = special_cat.items[i]
                        if isinstance(item, tuple) and len(item) >= 3:
                            results.append(item[2] is None)
                        else:
                            results.append(False)
                    return {"all_third_fields_none": all(results)}
        return {"all_third_fields_none": False}
    except (ImportError, AttributeError, Exception):
        return {"all_third_fields_none": False}


def probe_20_tab_focus_model_column_count():
    """PRESERVE: Check that tab_focus model has correct column count (3)."""
    try:
        from qutebrowser.completion.models import miscmodels
        from qutebrowser.completion.models.completionmodel import CompletionModel
        class MockInfo:
            def __init__(self, win_id):
                self.win_id = win_id
        info = MockInfo(win_id=1)
        model = miscmodels.tab_focus(info)
        if isinstance(model, CompletionModel):
            return {"column_count": model.columnCount()}
        return {"column_count": None}
    except (ImportError, AttributeError, Exception):
        return {"column_count": None}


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
