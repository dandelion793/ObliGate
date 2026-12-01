def probe_01_qd_vla_self_identical():
    """O03: FITSDiff should report identical=True when comparing QD VLA column data to itself."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_02_qd_vla_self_report():
    """O04: FITSDiff.report should contain no 'Data contains differences' for QD VLA self-comparison."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    report = diff.report()
    return 'Data contains differences' not in report


def probe_03_qi_vla_self_identical():
    """O03: FITSDiff should report identical=True when comparing QI VLA column data to itself."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QI', array=[[1], [2, 3]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QI', array=[[1], [2, 3]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_04_qe_vla_self_identical():
    """O03: FITSDiff should report identical=True when comparing QE VLA column data to itself."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QE', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QE', array=[[1.0], [2.0, 3.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_05_qj_vla_self_identical():
    """O03: FITSDiff should report identical=True when comparing QJ VLA column data to itself."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QJ', array=[[10], [20, 30]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QJ', array=[[10], [20, 30]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_06_pd_vla_self_identical():
    """PRESERVE: PD (P-format) VLA self-comparison should report identical=True."""
    from astropy.io import fits
    col1 = fits.Column('a', format='PD', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='PD', array=[[1.0], [2.0, 3.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_07_nonvla_self_identical():
    """PRESERVE: Non-VLA fixed-length column self-comparison should report identical=True."""
    from astropy.io import fits
    col1 = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_08_qd_vla_different_data():
    """O01: QD VLA columns with genuinely different data should report not identical."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QD', array=[[1.0], [2.0, 9.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_09_pd_vla_different_data():
    """PRESERVE: PD VLA columns with genuinely different data should report not identical."""
    from astropy.io import fits
    col1 = fits.Column('a', format='PD', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='PD', array=[[1.0], [2.0, 9.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_10_nonvla_different_data():
    """PRESERVE: Non-VLA columns with genuinely different data should report not identical."""
    from astropy.io import fits
    col1 = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='D', array=[1.0, 2.0, 9.0])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_11_mixed_qd_nonvla_self():
    """O03: Mixed QD VLA and non-VLA columns self-comparison should report identical=True."""
    from astropy.io import fits
    cols1 = [
        fits.Column('vla_col', format='QD', array=[[1.0], [2.0, 3.0]]),
        fits.Column('fixed_col', format='D', array=[4.0, 5.0]),
    ]
    hdu1 = fits.BinTableHDU.from_columns(cols1)
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    cols2 = [
        fits.Column('vla_col', format='QD', array=[[1.0], [2.0, 3.0]]),
        fits.Column('fixed_col', format='D', array=[4.0, 5.0]),
    ]
    hdu2 = fits.BinTableHDU.from_columns(cols2)
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_12_qd_format_check():
    """O02: QD format string does not contain 'P', so current condition misses Q-format VLA columns."""
    from astropy.io import fits
    col = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    fmt = col.format
    return {
        'format_str': str(fmt),
        'P_in_format': 'P' in str(fmt),
        'Q_in_format': 'Q' in str(fmt),
    }


def probe_13_pd_format_check():
    """O02: PD format string contains 'P', so current condition correctly matches P-format VLA columns."""
    from astropy.io import fits
    col = fits.Column('a', format='PD', array=[[1.0], [2.0, 3.0]])
    fmt = col.format
    return {
        'format_str': str(fmt),
        'P_in_format': 'P' in str(fmt),
        'Q_in_format': 'Q' in str(fmt),
    }


def probe_14_nonvla_float_close():
    """PRESERVE: Non-VLA float columns within rtol/atol tolerance should report identical=True."""
    from astropy.io import fits
    col1 = fits.Column('a', format='D', array=[1.0, 2.0, 3.0])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='D', array=[1.0, 2.0, 3.0 + 1e-10])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2, rtol=1e-5, atol=1e-5)
    return diff.identical


def probe_15_qd_vla_single_row():
    """O03: QD VLA with a single-row table self-comparison should report identical=True."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QD', array=[[1.0, 2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QD', array=[[1.0, 2.0, 3.0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_16_multiple_qd_columns():
    """O03: Multiple Q-format VLA columns (QD + QI) self-comparison should report identical=True."""
    from astropy.io import fits
    cols1 = [
        fits.Column('dbl_vla', format='QD', array=[[1.0], [2.0, 3.0]]),
        fits.Column('int_vla', format='QI', array=[[4], [5, 6]]),
    ]
    hdu1 = fits.BinTableHDU.from_columns(cols1)
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    cols2 = [
        fits.Column('dbl_vla', format='QD', array=[[1.0], [2.0, 3.0]]),
        fits.Column('int_vla', format='QI', array=[[4], [5, 6]]),
    ]
    hdu2 = fits.BinTableHDU.from_columns(cols2)
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_17_exact_bug_repro():
    """O03: Exact reproduction from bug report - QD VLA with [[0],[0,0]] self-comparison."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QD', array=[[0], [0, 0]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2)
    return diff.identical


def probe_18_qd_vla_rtol():
    """O01: QD VLA columns with tiny float differences within tolerance should report identical=True."""
    from astropy.io import fits
    col1 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0]])
    hdu1 = fits.BinTableHDU.from_columns([col1])
    hdul1 = fits.HDUList([fits.PrimaryHDU(), hdu1])
    col2 = fits.Column('a', format='QD', array=[[1.0], [2.0, 3.0 + 1e-10]])
    hdu2 = fits.BinTableHDU.from_columns([col2])
    hdul2 = fits.HDUList([fits.PrimaryHDU(), hdu2])
    diff = fits.FITSDiff(hdul1, hdul2, rtol=1e-5, atol=1e-5)
    return diff.identical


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
