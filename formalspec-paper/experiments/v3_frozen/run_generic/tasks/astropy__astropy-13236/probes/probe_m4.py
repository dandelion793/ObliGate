import warnings
import numpy as np

def probe_01_structured_array_warning():
    """O01: _convert_data_to_col issues FutureWarning when data is structured numpy array"""
    # Import inside function to avoid import errors in unchanged code
    from astropy.table.table import _convert_data_to_col
    
    # Create structured array
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    structured_arr = np.array([(1, 2.5), (3, 4.5)], dtype=dtype)
    
    # Capture warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = _convert_data_to_col(structured_arr)
        # Check if FutureWarning was issued
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0 and "structured" in str(future_warnings[0].message).lower()

def probe_02_structured_array_no_ndarraymixin():
    """O05: structured numpy arrays are not auto-converted to NdarrayMixin after change"""
    from astropy.table.table import _convert_data_to_col
    from astropy.table.ndarray_mixin import NdarrayMixin
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    structured_arr = np.array([(1, 2.5), (3, 4.5)], dtype=dtype)
    
    result = _convert_data_to_col(structured_arr)
    # Check if result is NOT an NdarrayMixin instance
    return not isinstance(result, NdarrayMixin)

def probe_03_non_structured_array_unchanged():
    """PRESERVE: non-structured numpy arrays (len(dtype) <= 1) preserve existing behavior"""
    from astropy.table.table import _convert_data_to_col
    
    # Regular 1D int array
    arr = np.array([1, 2, 3], dtype='i4')
    result = _convert_data_to_col(arr)
    return type(result).__name__

def probe_04_column_instance_unchanged():
    """PRESERVE: Column instances preserve existing behavior"""
    from astropy.table.table import _convert_data_to_col
    from astropy.table.column import Column
    
    col = Column([1, 2, 3])
    result = _convert_data_to_col(col)
    return isinstance(result, Column)

def probe_05_mixin_class_unchanged():
    """PRESERVE: mixin classes preserve existing behavior"""
    from astropy.table.table import _convert_data_to_col
    from astropy.table.ndarray_mixin import NdarrayMixin
    
    # Create NdarrayMixin instance
    arr = np.array([1, 2, 3])
    mixin = arr.view(NdarrayMixin)
    result = _convert_data_to_col(mixin)
    return isinstance(result, NdarrayMixin)

def probe_06_string_input_unchanged():
    """PRESERVE: string inputs preserve existing behavior"""
    from astropy.table.table import _convert_data_to_col
    
    result = _convert_data_to_col("hello")
    return type(result).__name__

def probe_07_list_input_unchanged():
    """PRESERVE: list inputs preserve existing behavior"""
    from astropy.table.table import _convert_data_to_col
    
    result = _convert_data_to_col([1, 2, 3])
    return type(result).__name__

def probe_08_empty_structured_array_warning():
    """O01: FutureWarning issued for empty structured array"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    empty_structured = np.array([], dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(empty_structured)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0

def probe_09_scalar_structured_array_warning():
    """O01: FutureWarning issued for scalar structured array (single element)"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    scalar_structured = np.array((1, 2.5), dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(scalar_structured)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0

def probe_10_structured_array_dtype_length_check():
    """O01: Warning only when len(data.dtype) > 1 (not for len=0 or len=1)"""
    from astropy.table.table import _convert_data_to_col
    
    # Test with len=0 (void dtype)
    void_dtype = np.dtype([])
    void_arr = np.array((), dtype=void_dtype)
    
    # Test with len=1 (single field)
    single_dtype = np.dtype([('a', 'i4')])
    single_arr = np.array([(1,)], dtype=single_dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(void_arr)
        _convert_data_to_col(single_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) == 0

def probe_11_structured_array_result_type():
    """O02/O05: structured array returns Column (not NdarrayMixin) after change"""
    from astropy.table.table import _convert_data_to_col
    from astropy.table.column import Column
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    structured_arr = np.array([(1, 2.5), (3, 4.5)], dtype=dtype)
    
    result = _convert_data_to_col(structured_arr)
    return isinstance(result, Column) and not hasattr(result, 'view')  # Not ndarray subclass

def probe_12_structured_array_dtype_preserved():
    """O02: structured array's dtype is preserved in resulting Column"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    structured_arr = np.array([(1, 2.5), (3, 4.5)], dtype=dtype)
    
    result = _convert_data_to_col(structured_arr)
    return result.dtype == dtype

def probe_13_nested_structured_array():
    """O01: nested structured array (with subarrays) still triggers warning"""
    from astropy.table.table import _convert_data_to_col
    
    # Nested structured dtype
    nested_dtype = np.dtype([('a', 'i4'), ('b', 'f8', (2,))])
    nested_arr = np.array([(1, [2.5, 3.5]), (3, [4.5, 5.5])], dtype=nested_dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(nested_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0

def probe_14_structured_array_with_masked():
    """O01: structured array with masked elements still triggers warning"""
    from astropy.table.table import _convert_data_to_col
    import numpy.ma as ma
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    # Create masked array with structured dtype
    data = np.array([(1, 2.5), (3, 4.5)], dtype=dtype)
    mask = np.array([(False, False), (True, False)])
    masked_structured = ma.array(data, mask=mask)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(masked_structured)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0

def probe_15_structured_array_warning_message():
    """O01: FutureWarning message contains expected text"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    structured_arr = np.array([(1, 2.5), (3, 4.5)], dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(structured_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        if future_warnings:
            msg = str(future_warnings[0].message)
            return ("wrap" in msg.lower() and "column" in msg.lower() and 
                   "5.2" in msg and "future" in msg.lower())
        return False

def probe_16_structured_array_shape_preserved():
    """O02: structured array's shape is preserved in resulting Column"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    # 2D structured array
    structured_arr = np.array([[(1, 2.5), (3, 4.5)], 
                               [(5, 6.5), (7, 8.5)]], dtype=dtype)
    
    result = _convert_data_to_col(structured_arr)
    return result.shape == structured_arr.shape

def probe_17_structured_array_with_unicode_fields():
    """O01: structured array with unicode fields triggers warning"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('name', 'U10'), ('value', 'f8')])
    structured_arr = np.array([('test', 1.5), ('data', 2.5)], dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(structured_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0

def probe_18_structured_array_with_bytes_fields():
    """O01: structured array with bytes fields triggers warning"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('name', 'S10'), ('value', 'f8')])
    structured_arr = np.array([(b'test', 1.5), (b'data', 2.5)], dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(structured_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0

def probe_19_structured_array_warning_once():
    """O01: FutureWarning is issued only once per structured array call (not per element)"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'f8')])
    structured_arr = np.array([(1, 2.5), (3, 4.5), (5, 6.5)], dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(structured_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) == 1

def probe_20_structured_array_with_object_dtype():
    """O01: structured array with object fields triggers warning"""
    from astropy.table.table import _convert_data_to_col
    
    dtype = np.dtype([('a', 'i4'), ('b', 'O')])
    structured_arr = np.array([(1, "hello"), (2, [1, 2, 3])], dtype=dtype)
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        _convert_data_to_col(structured_arr)
        future_warnings = [warning for warning in w if issubclass(warning.category, FutureWarning)]
        return len(future_warnings) > 0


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
