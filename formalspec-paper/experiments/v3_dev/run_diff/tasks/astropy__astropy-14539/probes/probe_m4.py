import tempfile
import os
from astropy.io import fits

def probe_01_identical_self_comparison():
    """O03: FITSDiff should return True for identical attribute when comparing a file to itself, even with VLA columns.
    Also exercises O01 and O02: TableDataDiff._diff should not report differences for identical VLA columns.
    """
    # Create a FITS file with a VLA column (QD format as in the reproduction case)
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_02_q_format_vla_comparison():
    """O06: The comparison logic for VLA columns should handle 'QD' format correctly.
    This is the exact reproduction case from the bug report.
    """
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_03_p_format_vla_comparison():
    """O01/O02/O06: Test P format VLA columns (not just Q) to ensure both are handled.
    """
    col = fits.Column('a', format='PD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_04_mixed_vla_nonvla_columns():
    """O04: Preserve existing behavior for non-VLA columns when VLA columns are present.
    Test that non-VLA columns still work correctly alongside VLA columns.
    """
    # Create table with both VLA (Q) and non-VLA (I) columns
    col_q = fits.Column('q_col', format='QI', array=[[1, 2], [3]])
    col_i = fits.Column('i_col', format='I', array=[10, 20])
    hdu = fits.BinTableHDU.from_columns([col_q, col_i])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_05_different_vla_data():
    """O05: Preserve existing behavior for VLA columns when they actually contain different data.
    Create two files with different VLA data to ensure differences are still detected.
    """
    # First file: [[0], [0, 0]]
    col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    
    # Second file: [[1], [0, 0]] - different first element
    col2 = fits.Column('a', format='QD', array=[[1], [0, 0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f1:
        filename1 = f1.name
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f2:
        filename2 = f2.name
    
    try:
        hdu1.writeto(filename1, overwrite=True)
        hdu2.writeto(filename2, overwrite=True)
        diff = fits.FITSDiff(filename1, filename2)
        return diff.identical
    finally:
        if os.path.exists(filename1):
            os.unlink(filename1)
        if os.path.exists(filename2):
            os.unlink(filename2)

def probe_06_empty_vla_column():
    """O01/O02: Test edge case of empty VLA column (empty arrays).
    """
    col = fits.Column('a', format='QD', array=[[], []])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_07_single_element_vla():
    """O06: Test VLA with single-element arrays to ensure 'QD' format handling works for minimal case.
    """
    col = fits.Column('a', format='QD', array=[[42.0], [3.14]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_08_nested_vla_structure():
    """O01/O02: Test more complex nested VLA structure to stress the comparison logic.
    """
    # Array with varying lengths: [ [], [1], [2,3], [4,5,6] ]
    col = fits.Column('a', format='QD', array=[[], [1.0], [2.0, 3.0], [4.0, 5.0, 6.0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_09_non_vla_column_still_works():
    """PRESERVE: Non-VLA columns should continue to work correctly (no change requested).
    Test standard integer column comparison.
    """
    col = fits.Column('a', format='I', array=[1, 2, 3, 4])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_10_float_column_still_works():
    """PRESERVE: Float columns should continue to work correctly (no change requested).
    """
    col = fits.Column('a', format='D', array=[1.1, 2.2, 3.3])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_11_string_column_still_works():
    """PRESERVE: String columns should continue to work correctly (no change requested).
    """
    col = fits.Column('a', format='A10', array=['hello', 'world'])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_12_vla_with_nan_values():
    """O01/O02: Test VLA columns containing NaN values to ensure proper comparison handling.
    """
    import numpy as np
    # Create array with NaN in VLA
    arr = np.array([np.array([1.0, np.nan]), np.array([2.0, 3.0])], dtype=object)
    col = fits.Column('a', format='QD', array=arr)
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_13_vla_comparison_report_output():
    """O03: Check that the textual report output shows no differences for identical VLA files.
    """
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        report = diff.report()
        # Look for absence of "Data contains differences" in report
        has_differences = "Data contains differences" in report
        return not has_differences
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_14_two_different_vla_files_report():
    """O05: Verify that genuinely different VLA files produce a difference report.
    """
    # File 1: [[0], [0, 0]]
    col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    
    # File 2: [[0], [0, 1]] - different second element in second row
    col2 = fits.Column('a', format='QD', array=[[0], [0, 1]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f1:
        filename1 = f1.name
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f2:
        filename2 = f2.name
    
    try:
        hdu1.writeto(filename1, overwrite=True)
        hdu2.writeto(filename2, overwrite=True)
        diff = fits.FITSDiff(filename1, filename2)
        report = diff.report()
        has_differences = "Data contains differences" in report
        return has_differences
    finally:
        if os.path.exists(filename1):
            os.unlink(filename1)
        if os.path.exists(filename2):
            os.unlink(filename2)

def probe_15_vla_column_name_case_insensitive():
    """O01/O02: Test that VLA detection works regardless of case in format string.
    Though FITS format is typically uppercase, test robustness.
    """
    # Format strings are usually uppercase but test lowercase for robustness
    col = fits.Column('a', format='qd', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_16_multiple_vla_columns():
    """O01/O02: Test multiple VLA columns in same table.
    """
    col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    col2 = fits.Column('b', format='PD', array=[[1], [1, 1]])
    hdu = fits.BinTableHDU.from_columns([col1, col2])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_17_vla_with_scalar_comparison():
    """O06: Test VLA column where some rows have scalar values (single-element arrays).
    """
    col = fits.Column('a', format='QD', array=[[42.0], [3.14159], [1.0, 2.0, 3.0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_18_vla_comparison_with_tolerance():
    """O01/O02: Test that VLA comparison respects rtol/atol parameters when needed.
    Though identical files should always be identical, test parameter passing.
    """
    col = fits.Column('a', format='QD', array=[[0.0], [0.0, 0.0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        # Use non-zero tolerances to ensure they don't break identical comparison
        diff = fits.FITSDiff(filename, filename, rtol=1e-5, atol=1e-8)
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
