import numpy as np
import warnings
from astropy.table import Table, Column
from astropy.table.ndarray_mixin import NdarrayMixin


def probe_01_structured_array_warning():
    """O01: _convert_data_to_col should issue a FutureWarning when data is a structured numpy array"""
    # Create structured array
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    # Capture warnings when adding to table
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = structured
        # Check if any FutureWarning about structured arrays was issued
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return len(future_warnings) > 0


def probe_02_non_structured_array_no_warning():
    """O02: _convert_data_to_col should preserve existing behavior for non-structured numpy arrays"""
    # Create non-structured array (scalar dtype)
    non_structured = np.array([1, 2, 3], dtype='i4')
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = non_structured
        # Check no FutureWarning about structured arrays for non-structured input
        structured_warnings = [warning for warning in w 
                             if issubclass(warning.category, FutureWarning) 
                             and "structured" in str(warning.message).lower()]
        return len(structured_warnings) == 0


def probe_03_column_instance_preserved():
    """O03: _convert_data_to_col should preserve existing behavior for Column instances"""
    # Create Column instance
    col = Column([1, 2, 3])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = col
        # Check result type and no structured warnings
        result_type = type(t['col']).__name__
        structured_warnings = [warning for warning in w 
                             if issubclass(warning.category, FutureWarning) 
                             and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'structured_warnings': len(structured_warnings)}


def probe_04_ndarraymixin_instance_preserved():
    """O04: _convert_data_to_col should preserve existing behavior for mixin classes"""
    # Create NdarrayMixin instance
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    mixin = structured.view(NdarrayMixin)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = mixin
        # Check result type and no structured warnings (since it's already a mixin)
        result_type = type(t['col']).__name__
        structured_warnings = [warning for warning in w 
                             if issubclass(warning.category, FutureWarning) 
                             and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'structured_warnings': len(structured_warnings)}


def probe_05_string_input_preserved():
    """O04: _convert_data_to_col should preserve existing behavior for strings"""
    # String input
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = 'test'
        # Check result type and no structured warnings
        result_type = type(t['col']).__name__
        structured_warnings = [warning for warning in w 
                             if issubclass(warning.category, FutureWarning) 
                             and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'structured_warnings': len(structured_warnings)}


def probe_06_list_input_preserved():
    """O04: _convert_data_to_col should preserve existing behavior for lists"""
    # List input
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = [1, 2, 3]
        # Check result type and no structured warnings
        result_type = type(t['col']).__name__
        structured_warnings = [warning for warning in w 
                             if issubclass(warning.category, FutureWarning) 
                             and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'structured_warnings': len(structured_warnings)}


def probe_07_structured_array_result_type():
    """O05: _convert_data_to_col should not auto-convert structured numpy arrays to NdarrayMixin after change"""
    # Create structured array
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    t = Table()
    t['col'] = structured
    # Check what type the column actually is
    return type(t['col']).__name__


def probe_08_structured_array_dtype_preserved():
    """PRESERVE: Structured array dtype should be preserved in resulting column"""
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    t = Table()
    t['col'] = structured
    # Check if dtype is preserved in the column
    return str(t['col'].dtype)


def probe_09_empty_structured_array():
    """O01/O05: Test with empty structured array"""
    # Empty structured array
    empty_structured = np.array([], dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = empty_structured
        result_type = type(t['col']).__name__
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'warnings': len(future_warnings)}


def probe_10_nested_structured_array():
    """O01/O05: Test with nested structured array (2D)"""
    # 2D structured array
    nested_structured = np.array([[(1, 2.5), (2, 3.5)], [(3, 4.5), (4, 5.5)]], 
                                dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = nested_structured
        result_type = type(t['col']).__name__
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'warnings': len(future_warnings)}


def probe_11_structured_array_with_unit():
    """O01/O05: Test structured array with unit (should not trigger warning or conversion)"""
    # Structured array - units don't apply to structured dtypes, but test the path
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = structured
        # Check if warning is issued and what type results
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return {'type': type(t['col']).__name__, 'warnings': len(future_warnings)}


def probe_12_mixed_structured_and_regular():
    """PRESERVE: Behavior when mixing structured and regular arrays in same table"""
    # Add both structured and regular arrays to same table
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    regular = np.array([1, 2, 3])
    
    t = Table()
    t['structured'] = structured
    t['regular'] = regular
    
    # Check types of both columns
    return {
        'structured_type': type(t['structured']).__name__,
        'regular_type': type(t['regular']).__name__
    }


def probe_13_structured_array_warning_message_content():
    """O01: Check specific content of FutureWarning message"""
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = structured
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        if future_warnings:
            msg = str(future_warnings[0].message)
            return {
                'has_wrap_in_column': 'wrap' in msg.lower() and 'column' in msg.lower(),
                'has_version_5_2': '5.2' in msg,
                'has_future_behavior': 'future' in msg.lower() or 'will change' in msg.lower()
            }
        else:
            return {'has_warning': False}


def probe_14_structured_array_stacklevel():
    """O01: Check that warning has appropriate stacklevel (should point to user code)"""
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = structured
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        if future_warnings:
            # The stacklevel=3 means the warning should point to the call site (t['col'] = structured)
            # We can't directly check stacklevel, but we can verify it's not from deep inside astropy
            # by checking the filename contains table.py or similar
            frame = future_warnings[0].filename
            return 'table.py' in frame or 'astropy/table/' in frame
        else:
            return False


def probe_15_structured_array_length_one():
    """O01/O05: Test structured array with length 1"""
    # Single-element structured array
    single_structured = np.array([(1, 2.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = single_structured
        result_type = type(t['col']).__name__
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'warnings': len(future_warnings)}


def probe_16_structured_array_with_void_dtype():
    """O01/O05: Test structured array with void dtype (edge case)"""
    # Void dtype structured array
    void_structured = np.array([(1, 2.5), (2, 3.5)], dtype='V8')
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col'] = void_structured
        result_type = type(t['col']).__name__
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return {'type': result_type, 'warnings': len(future_warnings)}


def probe_17_structured_array_in_table_init():
    """PRESERVE: Behavior when structured array is passed in table initialization"""
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    t = Table({'col': structured})
    return type(t['col']).__name__


def probe_18_structured_array_with_masked_column():
    """O03: Test interaction with MaskedColumn"""
    from astropy.table import MaskedColumn
    
    # Create MaskedColumn with structured data
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    masked_col = MaskedColumn(structured)
    
    t = Table()
    t['col'] = masked_col
    return type(t['col']).__name__


def probe_19_structured_array_warning_repeated():
    """O01: Check that warning is issued each time (not just once)"""
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        t = Table()
        t['col1'] = structured
        t['col2'] = structured
        future_warnings = [warning for warning in w 
                          if issubclass(warning.category, FutureWarning) 
                          and "structured" in str(warning.message).lower()]
        return len(future_warnings)


def probe_20_structured_array_in_append():
    """PRESERVE: Behavior when structured array is appended to existing table"""
    structured = np.array([(1, 2.5), (2, 3.5)], dtype=[('a', 'i4'), ('b', 'f4')])
    
    t = Table()
    t.add_column(structured, name='col')
    return type(t['col']).__name__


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
