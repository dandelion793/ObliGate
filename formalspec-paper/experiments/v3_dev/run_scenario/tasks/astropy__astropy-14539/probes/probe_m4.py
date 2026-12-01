import tempfile
import os
from astropy.io import fits


def probe_01_identical_self_comparison():
    """O03: FITSDiff should return True for the identical attribute when comparing a FITS file to itself, even when it contains VLA columns"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Reproduce the scenario from the change request
        col = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        # Compare the file to itself
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_02_printdiff_self_comparison():
    """O03: FITSDiff should return True for the identical attribute when comparing a FITS file to itself, even when it contains VLA columns (via printdiff)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Reproduce the scenario from the change request
        col = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        # Use printdiff which internally uses FITSDiff
        # We capture the output by redirecting stdout
        import io
        import sys
        old_stdout = sys.stdout
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            fits.printdiff(filename, filename)
            output = captured_output.getvalue()
            # Check if the output contains "identical" or "False" in the context of differences
            # The key indicator is whether it reports differences
            return "Data contains differences" not in output
        finally:
            sys.stdout = old_stdout
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_03_q_format_vla():
    """O06: The comparison logic for VLA columns should handle the 'QD' format correctly as demonstrated in the reproduction case"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test with Q format (similar to QD but simpler)
        col = fits.Column('a', format='QI', array=[[1, 2], [3]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_04_p_format_vla():
    """O01: TableDataDiff._diff should not report differences when comparing identical VLA columns (columns with format containing 'P')"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test with P format (the other VLA format)
        col = fits.Column('a', format='PI', array=[[1, 2], [3]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_05_non_vla_column_preservation():
    """PRESERVE: TableDataDiff._diff should preserve existing behavior for non-VLA columns (columns without 'P' or 'Q' in format)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test with standard non-VLA column (integers)
        col = fits.Column('a', format='J', array=[1, 2, 3])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_06_different_vla_data():
    """O05: TableDataDiff._diff should preserve existing behavior for VLA columns when they actually contain different data"""
    # Create two temporary files
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp1, \
         tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp2:
        filename1 = tmp1.name
        filename2 = tmp2.name
    
    try:
        # Create first file with VLA data
        col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
        hdu1 = fits.BinTableHDU.from_columns([col1])
        hdu1.writeto(filename1, overwrite=True)
        
        # Create second file with different VLA data
        col2 = fits.Column('a', format='QD', array=[[1], [0, 0]])
        hdu2 = fits.BinTableHDU.from_columns([col2])
        hdu2.writeto(filename2, overwrite=True)
        
        # These should be different
        diff = fits.FITSDiff(filename1, filename2)
        return not diff.identical
    finally:
        if os.path.exists(filename1):
            os.unlink(filename1)
        if os.path.exists(filename2):
            os.unlink(filename2)


def probe_07_different_vla_structure():
    """O05: TableDataDiff._diff should preserve existing behavior for VLA columns when they actually contain different data (different structure)"""
    # Create two temporary files
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp1, \
         tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp2:
        filename1 = tmp1.name
        filename2 = tmp2.name
    
    try:
        # Create first file with VLA data
        col1 = fits.Column('a', format='QD', array=[[0, 0], [0]])
        hdu1 = fits.BinTableHDU.from_columns([col1])
        hdu1.writeto(filename1, overwrite=True)
        
        # Create second file with different VLA structure
        col2 = fits.Column('a', format='QD', array=[[0], [0, 0, 0]])
        hdu2 = fits.BinTableHDU.from_columns([col2])
        hdu2.writeto(filename2, overwrite=True)
        
        # These should be different
        diff = fits.FITSDiff(filename1, filename2)
        return not diff.identical
    finally:
        if os.path.exists(filename1):
            os.unlink(filename1)
        if os.path.exists(filename2):
            os.unlink(filename2)


def probe_08_multiple_vla_columns():
    """O02: TableDataDiff._diff should use appropriate comparison logic for VLA columns that correctly identifies identical VLAs as identical (multiple columns)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test with multiple VLA columns
        col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
        col2 = fits.Column('b', format='PI', array=[[1, 2], [3]])
        hdu = fits.BinTableHDU.from_columns([col1, col2])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_09_mixed_vla_non_vla():
    """O04: TableDataDiff._diff should preserve existing behavior for non-VLA columns and O01 for VLA columns (mixed case)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test with mixed VLA and non-VLA columns
        col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])  # VLA
        col2 = fits.Column('b', format='J', array=[1, 2])           # non-VLA
        hdu = fits.BinTableHDU.from_columns([col1, col2])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_10_q_format_with_floats():
    """O06: The comparison logic for VLA columns should handle the 'QD' format correctly (with actual float values)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test QD format with more varied float values
        col = fits.Column('a', format='QD', array=[[1.5, 2.5], [3.14]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_11_p_format_with_ints():
    """O01: TableDataDiff._diff should not report differences when comparing identical VLA columns (P format with integers)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test PI format with integers
        col = fits.Column('a', format='PI', array=[[1, 2, 3], [4, 5]])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_12_empty_vla_column():
    """O02: TableDataDiff._diff should use appropriate comparison logic for VLA columns that correctly identifies identical VLAs as identical (edge case: empty arrays)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test with empty VLA arrays
        col = fits.Column('a', format='QD', array=[[], []])
        hdu = fits.BinTableHDU.from_columns([col])
        hdu.writeto(filename, overwrite=True)
        
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_13_single_element_vla():
    """O06: The comparison logic for VLA columns should handle the 'QD' format correctly (single element arrays)"""
    # Create a temporary file
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as tmp:
        filename = tmp.name
    
    try:
        # Test QD format with single-element arrays
        col = fits.Column('a', format='QD', array=[[1.0], [2.0]])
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
