import tempfile
import os
from astropy.io import fits


def probe_01_vla_self_compare_identical():
    """O03: FITSDiff should return True for identical when comparing a FITS file to itself with VLA column"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Create VLA column (QD format)
        col = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        # Compare file to itself
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_02_vla_self_compare_report():
    """O03: FITSDiff report should not contain 'Data contains differences' when comparing identical VLA files"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        col = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        # Capture report output
        report = diff.report()
        # Check if report contains difference indicators
        has_diff_section = 'Data contains differences:' in report
        return has_diff_section
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_03_p_format_self_compare():
    """O06: TableDataDiff should handle 'P' format correctly in self-comparison"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # P format (variable length array)
        col = fits.Column('a', format='PJ', array=[[1, 2], [3]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_04_q_format_self_compare():
    """O06: TableDataDiff should handle 'Q' format correctly in self-comparison"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Q format (64-bit variable length array)
        col = fits.Column('a', format='QJ', array=[[1, 2], [3]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_05_mixed_vla_nonvla_self_compare():
    """O04: Preserve behavior for non-VLA columns when VLA columns are present"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Mixed: one VLA (QD) and one non-VLA (D) column
        col1 = fits.Column('a', format='QD', array=[[0.0], [1.0, 2.0]])
        col2 = fits.Column('b', format='D', array=[3.14, 2.71])
        hdu = fits.BinTableHDU.from_columns([col1, col2])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_06_empty_vla_self_compare():
    """O01: TableDataDiff should not report differences for identical empty VLA columns"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Empty VLA arrays
        col = fits.Column('a', format='QD', array=[[], []])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_07_single_element_vla_self_compare():
    """O01: TableDataDiff should not report differences for identical single-element VLA columns"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Single element in each VLA
        col = fits.Column('a', format='QD', array=[[5.0], [10.0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_08_vla_different_data():
    """O05: TableDataDiff should preserve existing behavior for VLA columns with different data"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f1, \
         tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f2:
        filename1 = f1.name
        filename2 = f2.name
    try:
        # Create two files with different VLA data
        col1 = fits.Column('a', format='QD', array=[[0.0], [1.0, 2.0]])
        hdu1 = fits.BinTableHDU.from_columns([col1])
        hdu1.writeto(filename1, overwrite=True)
        
        col2 = fits.Column('a', format='QD', array=[[0.0], [1.0, 3.0]])  # Different last element
        hdu2 = fits.BinTableHDU.from_columns([col2])
        hdu2.writeto(filename2, overwrite=True)
        
        diff = fits.FITSDiff(filename1, filename2)
        return diff.identical
    finally:
        if os.path.exists(filename1):
            os.unlink(filename1)
        if os.path.exists(filename2):
            os.unlink(filename2)


def probe_09_vla_different_length():
    """O05: TableDataDiff should detect VLA columns with different lengths"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f1, \
         tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f2:
        filename1 = f1.name
        filename2 = f2.name
    try:
        # Different number of rows in VLA column
        col1 = fits.Column('a', format='QD', array=[[0.0], [1.0, 2.0]])
        hdu1 = fits.BinTableHDU.from_columns([col1])
        hdu1.writeto(filename1, overwrite=True)
        
        col2 = fits.Column('a', format='QD', array=[[0.0]])  # One row instead of two
        hdu2 = fits.BinTableHDU.from_columns([col2])
        hdu2.writeto(filename2, overwrite=True)
        
        diff = fits.FITSDiff(filename1, filename2)
        return diff.identical
    finally:
        if os.path.exists(filename1):
            os.unlink(filename1)
        if os.path.exists(filename2):
            os.unlink(filename2)


def probe_10_non_vla_self_compare():
    """PRESERVE: Non-VLA columns should continue to work correctly in self-comparison"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Standard non-VLA column (no P/Q in format)
        col = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_11_multiple_non_vla_self_compare():
    """PRESERVE: Multiple non-VLA columns should continue to work correctly"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Multiple standard columns
        col1 = fits.Column('a', format='D', array=[1.0, 2.0])
        col2 = fits.Column('b', format='J', array=[10, 20])
        col3 = fits.Column('c', format='A10', array=['hello', 'world'])
        hdu = fits.BinTableHDU.from_columns([col1, col2, col3])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_12_header_only_self_compare():
    """PRESERVE: FITSDiff should work correctly for header-only comparisons"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Simple primary HDU with header only
        hdu = fits.PrimaryHDU()
        hdu.header['TEST'] = 'value'
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_13_vla_with_null_values():
    """O01: TableDataDiff should handle VLA columns with null values correctly"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # VLA column with null handling
        col = fits.Column('a', format='QD', array=[[0.0], [None]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_14_vla_nested_structure():
    """O02: TableDataDiff should use appropriate comparison logic for nested VLA structures"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Complex nested VLA structure
        col = fits.Column('a', format='QD', array=[[0.0, 1.0], [2.0, 3.0, 4.0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_15_vla_different_formats_same_data():
    """O06: TableDataDiff should handle 'QD' format specifically as in reproduction case"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Exact reproduction case from the bug report
        col = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_16_vla_comparison_details():
    """O01: TableDataDiff should not report differences in diff_hdus when comparing identical VLA files"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        col = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        # Check if there are any HDU differences reported
        return len(diff.diff_hdus) == 0
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_17_vla_column_names():
    """O04: Preserve behavior for column names and attributes in mixed VLA/non-VLA scenarios"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # VLA column with unit and other attributes
        col = fits.Column('a', format='QD', array=[[0.0], [1.0]], unit='m')
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_18_vla_large_arrays():
    """O02: TableDataDiff should handle larger VLA arrays correctly"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Larger VLA arrays to test performance and correctness
        large_array = [[float(i) for i in range(j)] for j in range(5)]
        col = fits.Column('a', format='QD', array=large_array)
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_19_vla_unicode_strings():
    """O02: TableDataDiff should handle VLA columns containing unicode strings"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # VLA with string arrays
        col = fits.Column('a', format='QA', array=[['hello'], ['world', 'test']])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_20_vla_zero_length_arrays():
    """O01: TableDataDiff should handle zero-length VLA arrays correctly"""
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    try:
        # Zero-length VLA arrays
        col = fits.Column('a', format='QD', array=[[], [], []])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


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
