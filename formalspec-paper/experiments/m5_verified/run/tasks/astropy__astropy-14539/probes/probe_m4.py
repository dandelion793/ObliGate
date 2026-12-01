import os
import tempfile
import numpy as np
from astropy.io import fits


def probe_01_vla_self_compare_identical():
    """O03: FITSDiff of identical VLA file to itself should return identical=True"""
    # Create minimal VLA file with QD format (variable-length double)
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


def probe_02_vla_self_compare_report():
    """O03: FITSDiff report for identical VLA files should be empty of data differences"""
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        report = diff.report()
        # Look for data difference indicators in report
        has_data_diff = 'Data contains differences:' in report or 'Column a data differs' in report
        return has_data_diff
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_03_p_format_self_compare():
    """O03: FITSDiff of identical P-format (VLA) file to itself should return identical=True"""
    col = fits.Column('a', format='PJ', array=[[1, 2], [3]])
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


def probe_04_empty_vla_self_compare():
    """O03: FITSDiff of identical empty VLA file to itself should return identical=True"""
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


def probe_05_single_row_vla_self_compare():
    """O03: FITSDiff of identical single-row VLA file to itself should return identical=True"""
    col = fits.Column('a', format='QD', array=[[1, 2, 3]])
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


def probe_06_mixed_vla_columns_self_compare():
    """O03: FITSDiff of identical file with mixed VLA columns to itself should return identical=True"""
    col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    col2 = fits.Column('b', format='PJ', array=[[1], [2, 3]])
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


def probe_07_vla_with_header_self_compare():
    """O03: FITSDiff of identical VLA file with non-trivial header to itself should return identical=True"""
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    hdu.header['TESTKEY'] = 'testvalue'
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_08_vla_comparison_with_tolerance():
    """O03: FITSDiff with rtol/atol on identical VLA files should still return identical=True"""
    col = fits.Column('a', format='QD', array=[[0.0], [1.0, 2.0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename, rtol=1e-5, atol=1e-8)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_09_vla_ignore_fields_self_compare():
    """O03: FITSDiff with ignore_fields on identical VLA files should still return identical=True"""
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename, ignore_fields=['a'])
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_10_vla_multiple_hdu_self_compare():
    """O03: FITSDiff of identical multi-HDU file with VLA in second HDU to itself should return identical=True"""
    primary = fits.PrimaryHDU()
    col = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu = fits.BinTableHDU.from_columns([col], name='TABLE')
    hdul = fits.HDUList([primary, hdu])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdul.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_11_vla_unicode_string_array():
    """O03: FITSDiff of identical VLA file with unicode strings to itself should return identical=True"""
    # Create VLA column with unicode strings
    arr = np.array([['hello'], ['world', 'test']], dtype=object)
    col = fits.Column('a', format='QA', array=arr)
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


def probe_12_vla_zero_length_array():
    """O03: FITSDiff of identical VLA file with zero-length array to itself should return identical=True"""
    col = fits.Column('a', format='QD', array=[])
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


def probe_13_preserve_non_vla_self_compare():
    """PRESERVE: FITSDiff of identical non-VLA file to itself should return identical=True"""
    # Standard non-VLA column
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


def probe_14_preserve_primary_hdu_self_compare():
    """PRESERVE: FITSDiff of identical PrimaryHDU to itself should return identical=True"""
    hdu = fits.PrimaryHDU(np.array([1, 2, 3]))
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_15_preserve_header_only_self_compare():
    """PRESERVE: FITSDiff of identical header-only file to itself should return identical=True"""
    hdu = fits.PrimaryHDU()
    hdu.header['TEST'] = 'value'
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_16_preserve_ascii_table_self_compare():
    """PRESERVE: FITSDiff of identical ASCII table to itself should return identical=True"""
    # ASCII table (not binary, so no VLAs possible)
    col = fits.Column('a', format='F10.3', array=[1.1, 2.2, 3.3])
    hdu = fits.TableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_17_preserve_empty_file_self_compare():
    """PRESERVE: FITSDiff of identical empty FITS file to itself should return identical=True"""
    hdu = fits.PrimaryHDU()
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename)
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_18_preserve_hdulist_objects():
    """PRESERVE: FITSDiff of identical HDUList objects should return identical=True"""
    hdu = fits.PrimaryHDU(np.array([1, 2, 3]))
    hdul1 = fits.HDUList([hdu])
    hdul2 = fits.HDUList([hdu.copy()])
    
    # Use in-memory comparison to avoid file I/O
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_19_preserve_ignore_keywords():
    """PRESERVE: FITSDiff with ignore_keywords on identical files should return identical=True"""
    hdu = fits.PrimaryHDU()
    hdu.header['TESTKEY'] = 'testvalue'
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename, ignore_keywords=['TESTKEY'])
        return diff.identical
    finally:
        if os.path.exists(filename):
            os.unlink(filename)


def probe_20_preserve_numdiffs_parameter():
    """PRESERVE: FITSDiff with numdiffs parameter on identical files should return identical=True"""
    col = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
    hdu = fits.BinTableHDU.from_columns([col])
    
    with tempfile.NamedTemporaryFile(suffix='.fits', delete=False) as f:
        filename = f.name
    
    try:
        hdu.writeto(filename, overwrite=True)
        diff = fits.FITSDiff(filename, filename, numdiffs=100)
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
