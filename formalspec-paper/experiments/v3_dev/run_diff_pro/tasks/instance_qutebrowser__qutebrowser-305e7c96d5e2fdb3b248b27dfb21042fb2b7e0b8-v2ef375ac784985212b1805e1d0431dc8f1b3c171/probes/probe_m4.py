import sys
import typing

# We'll import required modules inside each probe function to avoid ImportError
# when the module doesn't exist in unchanged code


def probe_01_command_decorator_registered():
    """O01: Check that tab_focus command decorator registers index argument with completion=miscmodels.tab_focus.
    Returns the completion value for the 'index' argument of tab_focus command, or None if not found.
    """
    try:
        from qutebrowser.browser import commands
        # Get the CommandDispatcher class
        dispatcher = commands.CommandDispatcher
        # Find the tab_focus method
        tab_focus_method = None
        for attr_name in dir(dispatcher):
            if attr_name == 'tab_focus':
                tab_focus_method = getattr(dispatcher, attr_name)
                break
        if tab_focus_method is None:
            return None
        
        # Check if the method has __dict__ and cmdutils arguments
        if not hasattr(tab_focus_method, '__dict__'):
            return None
            
        # Look for cmdutils argument info - this is implementation-dependent
        # In qutebrowser, the decorator stores info in _cmdutils_arginfo
        if hasattr(tab_focus_method, '_cmdutils_arginfo'):
            arg_info = tab_focus_method._cmdutils_arginfo
            if 'index' in arg_info:
                index_arg = arg_info['index']
                # Check if completion is set to miscmodels.tab_focus
                if hasattr(index_arg, 'completion') and index_arg.completion is not None:
                    # Return the completion function name if possible, or just truthiness
                    return str(index_arg.completion)
                return 'no_completion'
        return 'no_arg_info'
    except (ImportError, AttributeError, Exception):
        return 'import_error'


def probe_02_miscmodels_tab_focus_exists():
    """O02: Check that miscmodels.tab_focus function exists and is callable.
    Returns True if function exists and is callable, False otherwise.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        if hasattr(miscmodels, 'tab_focus') and callable(getattr(miscmodels, 'tab_focus')):
            return True
        return False
    except (ImportError, AttributeError):
        return False


def probe_03_tab_entry_format():
    """O03: Check that tab entries expose window id and 1-based tab index as "<win_id>/<tab_index+1>".
    Returns a list of first few tab entry first fields, or empty list if no tabs.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        # Create a mock info object with win_id=1
        info = Mock()
        info.win_id = 1
        
        # Try to call tab_focus
        model = miscmodels.tab_focus(info=info)
        
        # The model should have categories
        if not hasattr(model, '_categories') or not model._categories:
            return []
            
        # Get the first category (should be the window category)
        cat = model._categories[0]
        if not hasattr(cat, 'srcmodel') or not hasattr(cat.srcmodel, 'rowCount'):
            return []
            
        # Get first few rows
        rows = []
        for i in range(min(3, cat.srcmodel.rowCount())):
            idx = cat.srcmodel.index(i, 0)
            if idx.isValid():
                data = cat.srcmodel.data(idx)
                if data is not None:
                    rows.append(str(data))
                    
        return rows
    except (ImportError, AttributeError, Exception):
        return []


def probe_04_category_key_is_string_win_id():
    """O04: Check that completion model uses string form of info.win_id as category key.
    Returns the name of the first category, or None if no categories.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 42
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories') or not model._categories:
            return None
            
        # First category should be named after win_id as string
        first_cat = model._categories[0]
        if hasattr(first_cat, 'name'):
            return str(first_cat.name)
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_05_special_category_exists():
    """O05: Check that tab_focus model has a category named 'Special'.
    Returns True if 'Special' category exists, False otherwise.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return False
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                return True
                
        return False
    except (ImportError, AttributeError, Exception):
        return False


def probe_06_special_category_entries_count():
    """O06: Check that Special category contains exactly three entries.
    Returns count of entries in Special category, or -1 if not found.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return -1
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                if hasattr(cat, 'srcmodel') and hasattr(cat.srcmodel, 'rowCount'):
                    return cat.srcmodel.rowCount()
                return -1
                
        return -1
    except (ImportError, AttributeError, Exception):
        return -1


def probe_07_special_last_entry():
    """O07: Check that Special category first entry is ("last", "Focus the last-focused tab", None).
    Returns the first entry tuple, or None if not found.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return None
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                if hasattr(cat, 'srcmodel') and hasattr(cat.srcmodel, 'rowCount'):
                    if cat.srcmodel.rowCount() > 0:
                        idx = cat.srcmodel.index(0, 0)
                        if idx.isValid():
                            col0 = cat.srcmodel.data(idx)
                            idx1 = cat.srcmodel.index(0, 1)
                            col1 = cat.srcmodel.data(idx1) if idx1.isValid() else None
                            # For third column, we need to check if it's None
                            # But we can't easily get the raw tuple, so check structure
                            return (str(col0) if col0 else '', str(col1) if col1 else '')
                return None
                
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_08_special_stack_next_entry():
    """O08: Check that Special category second entry is ("stack-next", "Go forward through a stack of focused tabs", None).
    Returns the second entry tuple, or None if not found.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return None
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                if hasattr(cat, 'srcmodel') and hasattr(cat.srcmodel, 'rowCount'):
                    if cat.srcmodel.rowCount() > 1:
                        idx = cat.srcmodel.index(1, 0)
                        if idx.isValid():
                            col0 = cat.srcmodel.data(idx)
                            idx1 = cat.srcmodel.index(1, 1)
                            col1 = cat.srcmodel.data(idx1) if idx1.isValid() else None
                            return (str(col0) if col0 else '', str(col1) if col1 else '')
                return None
                
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_09_special_stack_prev_entry():
    """O09: Check that Special category third entry is ("stack-prev", "Go backward through a stack of focused tabs", None).
    Returns the third entry tuple, or None if not found.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return None
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                if hasattr(cat, 'srcmodel') and hasattr(cat.srcmodel, 'rowCount'):
                    if cat.srcmodel.rowCount() > 2:
                        idx = cat.srcmodel.index(2, 0)
                        if idx.isValid():
                            col0 = cat.srcmodel.data(idx)
                            idx1 = cat.srcmodel.index(2, 1)
                            col1 = cat.srcmodel.data(idx1) if idx1.isValid() else None
                            return (str(col0) if col0 else '', str(col1) if col1 else '')
                return None
                
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_10_tab_focus_completion_model_structure():
    """PRESERVE: Check that tab_focus returns a CompletionModel instance.
    Returns type name of returned model, or None if error.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if model is None:
            return None
            
        return type(model).__name__
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_11_tab_focus_column_widths():
    """PRESERVE: Check that tab_focus model uses column_widths=(6, 40, 54).
    Returns the column_widths attribute, or None if not found.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if hasattr(model, 'column_widths'):
            return model.column_widths
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_12_tab_focus_empty_window():
    """O02 [A vs B vs C]: Check behavior when window has no tabs.
    Returns number of categories in model when win_id=1 but no tabs exist.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock, MagicMock
        
        # Mock info with win_id=1
        info = Mock()
        info.win_id = 1
        
        # Mock objreg.get to return a tabbed_browser with 0 tabs
        import qutebrowser.completion.models.miscmodels as mm
        original_get = mm.objreg.get
        
        # We can't easily mock objreg in this context, so we'll try to detect
        # if the function handles empty case gracefully
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return 0
            
        return len(model._categories)
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_13_tab_focus_shutting_down_handling():
    """O02 [C vs E vs M]: Check if tab_focus handles shutting_down case.
    Returns True if function returns early when shutting_down is True, False otherwise.
    Since we can't easily test the condition, we check if the function has shutdown handling logic.
    Instead, we'll check if the returned model has expected categories when we simulate shutdown.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        # Try to call and see if it returns a model with categories
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return 'no_categories_attr'
            
        # Count categories - should be at least 2 (window + Special) normally
        # If it returns early due to shutting_down, might have fewer
        return len(model._categories)
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_14_special_category_sorting():
    """O05 [A vs B vs D]: Check if Special category is added with sort=False.
    Returns True if Special category has sort=False attribute, False otherwise.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return None
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                # Check if sort attribute exists and is False
                if hasattr(cat, '_sort'):
                    return cat._sort == False
                # Some patches might not set sort attribute
                return 'no_sort_attr'
                
        return 'no_special_cat'
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_15_tab_focus_delete_func_presence():
    """O03 [A vs C vs J]: Check if tab entries have delete_func set.
    Returns True if first category has delete_func, False otherwise.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories') or not model._categories:
            return None
            
        first_cat = model._categories[0]
        if hasattr(first_cat, 'delete_func'):
            return first_cat.delete_func is not None
        return 'no_delete_func_attr'
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_16_tab_focus_tabs_are_windows_handling():
    """O03 [A vs B vs D]: Check if tab_focus handles tabs_are_windows config.
    Returns True if function checks tabs_are_windows config, False otherwise.
    Since we can't easily detect config checking, we'll check the structure of returned categories.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return None
            
        # Count categories - if tabs_are_windows is handled, might have different structure
        return len(model._categories)
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_17_tab_focus_special_entries_structure():
    """O06 [G vs K vs L vs Q vs U]: Check if Special category entries are 2-tuples vs 3-tuples.
    Returns the number of columns in first Special entry, or -1 if not found.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if not hasattr(model, '_categories'):
            return -1
            
        for cat in model._categories:
            if hasattr(cat, 'name') and cat.name == 'Special':
                if hasattr(cat, 'srcmodel') and hasattr(cat.srcmodel, 'rowCount'):
                    if cat.srcmodel.rowCount() > 0:
                        # Check how many columns have data in first row
                        cols_with_data = 0
                        for col in range(3):
                            idx = cat.srcmodel.index(0, col)
                            if idx.isValid() and cat.srcmodel.data(idx) is not None:
                                cols_with_data += 1
                        return cols_with_data
                return -1
                
        return -1
    except (ImportError, AttributeError, Exception):
        return -1


def probe_18_tab_focus_completion_model_columns():
    """PRESERVE: Check that tab_focus model has 3 columns.
    Returns columnCount() result, or -1 if error.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if hasattr(model, 'columnCount'):
            return model.columnCount()
        return -1
    except (ImportError, AttributeError, Exception):
        return -1


def probe_19_tab_focus_info_parameter():
    """O02 [O vs others]: Check if tab_focus function accepts info=None parameter.
    Returns True if function signature allows info=None, False otherwise.
    Since we can't inspect signature easily, we'll try calling with info=None.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        
        # Try calling with info=None
        model = miscmodels.tab_focus(info=None)
        
        # If it succeeds, check if it has categories
        if hasattr(model, '_categories'):
            return len(model._categories)
        return 'no_categories'
    except TypeError as e:
        if 'info' in str(e) and 'None' in str(e):
            return 'requires_info'
        return 'other_type_error'
    except (ImportError, AttributeError, Exception):
        return 'error'


def probe_20_tab_focus_completion_model_count():
    """PRESERVE: Check that tab_focus model has count() method returning total items.
    Returns count() result, or -1 if error.
    """
    try:
        from qutebrowser.completion.models import miscmodels
        from unittest.mock import Mock
        
        info = Mock()
        info.win_id = 1
        
        model = miscmodels.tab_focus(info=info)
        
        if hasattr(model, 'count'):
            return model.count()
        return -1
    except (ImportError, AttributeError, Exception):
        return -1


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
