import tempfile
import os
from astropy.io import fits

def probe_b1g0_01_identical_self_comparison():
    """O03: FITSDiff should return True for identical attribute when comparing a file to itself, even with VLA columns"""
    # Create test file with VLA column (QD format)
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

def probe_b1g0_02_q_format_vla_comparison():
    """O06: Comparison logic should handle 'QD' format correctly as demonstrated in reproduction case"""
    # Reproduce the exact case from the bug report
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

def probe_b1g0_03_p_format_vla_comparison():
    """O01: TableDataDiff._diff should not report differences when comparing identical P-format VLA columns"""
    # Test with P format instead of Q format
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

def probe_b1g0_04_non_vla_column_preservation():
    """PRESERVE: TableDataDiff._diff should preserve existing behavior for non-VLA columns"""
    # Test with regular (non-VLA) column format
    col = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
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

def probe_b1g0_05_different_vla_data():
    """O05: TableDataDiff._diff should preserve existing behavior for VLA columns when they actually contain different data"""
    # Create two files with different VLA data
    col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    col2 = fits.Column('a', format='QD', array=[[1], [0, 0]])  # Different first element
    
    hdu1 = fits.BinTableHDU.from_columns([col1])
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

def probe_b1g0_06_empty_vla_column():
    """O01: TableDataDiff._diff should not report differences when comparing identical empty VLA columns"""
    # Test with empty VLA arrays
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

def probe_b1g0_07_mixed_vla_non_vla():
    """O04: TableDataDiff._diff should preserve existing behavior for non-VLA columns when mixed with VLA columns"""
    # Test table with both VLA and non-VLA columns
    col_vla = fits.Column('vla', format='QD', array=[[0], [0, 0]])
    col_regular = fits.Column('regular', format='D', array=[1.0, 2.0])
    hdu = fits.BinTableHDU.from_columns([col_vla, col_regular])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_b1g0_08_q_format_with_floats():
    """O06 [A vs C]: Different patches may handle Q format comparison differently for floating point VLAs"""
    # Test Q format with floating point data that might trigger different comparison logic
    col = fits.Column('a', format='QE', array=[[1.0, 2.0], [3.0]])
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

def probe_b1g0_09_p_format_with_ints():
    """O01 [A vs C]: Different patches may handle P format comparison differently for integer VLAs"""
    # Test P format with integer data
    col = fits.Column('a', format='PI', array=[[1, 2], [3]])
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

def probe_b1g0_10_vla_comparison_report():
    """O02 [C vs others]: Different patches may produce different diff reports for VLA comparisons"""
    # Capture the actual diff report output to see differences in reported differences
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        # Get the report as string to observe what's reported
        report = diff.report()
        # Look for key indicators in the report
        has_diff_message = "Data contains differences" in report
        has_identical = diff.identical
        return {"identical": has_identical, "has_diff_message": has_diff_message}
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_b1g0_11_multiple_vla_columns():
    """O01 [A vs C]: Different patches may behave differently with multiple VLA columns"""
    # Test with multiple VLA columns of different formats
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

def probe_b1g0_12_vla_with_different_lengths():
    """O05 [C vs others]: Different patches may handle VLA columns with different lengths differently"""
    # Test two files with VLAs that have same content but different array structures
    col1 = fits.Column('a', format='QD', array=[[0, 0], [0]])
    col2 = fits.Column('a', format='QD', array=[[0, 0], [0]])  # Same content
    hdu1 = fits.BinTableHDU.from_columns([col1])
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

def probe_b1g0_13_preserve_non_vla_different_data():
    """PRESERVE [A vs C]: Non-VLA columns with different data should still be detected as different"""
    # Ensure non-VLA behavior is preserved for actually different data
    col1 = fits.Column('a', format='D', array=[1.0, 2.0])
    col2 = fits.Column('a', format='D', array=[1.0, 3.0])  # Different second element
    hdu1 = fits.BinTableHDU.from_columns([col1])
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

def probe_b1g0_14_vla_comparison_with_tolerance():
    """O02 [C vs others]: Different patches may handle tolerance parameters differently for VLA comparisons"""
    # Test with non-zero tolerance to see if patches handle it correctly
    col = fits.Column('a', format='QD', array=[[0.0], [0.0, 0.0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        # Use non-zero tolerance to test comparison logic
        diff = fits.FITSDiff(filename, filename, rtol=1e-10, atol=1e-10)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_b1g0_15_single_element_vla():
    """O01 [A vs C]: Different patches may handle single-element VLA columns differently"""
    # Test with VLA columns containing single elements
    col = fits.Column('a', format='QD', array=[[0.0]])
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

def probe_b1g0_16_vla_with_none_values():
    """O01 [C vs others]: Patch C uses diff_values which may handle None/empty cases differently"""
    # Test edge case with potentially problematic VLA content
    col = fits.Column('a', format='QD', array=[[0.0, 0.0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        # Also check if any diff attributes are populated
        return {
            "identical": diff.identical,
            "diff_data": hasattr(diff, 'diff_data') and bool(diff.diff_data)
        }
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_b1g0_17_preserve_header_comparison():
    """PRESERVE: Header comparison should remain unaffected by VLA changes"""
    # Ensure header-only comparison works as before
    hdu = fits.PrimaryHDU()
    hdu.header['TEST'] = 1
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)

def probe_b1g0_18_vla_comparison_error_handling():
    """O02 [C vs others]: Different patches may have different error handling for malformed VLA data"""
    # Test with VLA that might cause issues in comparison logic
    col = fits.Column('a', format='QD', array=[[0.0], [0.0, 0.0, 0.0]])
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
