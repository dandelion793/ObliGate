"""PROBES for the reading goal banner date range change request."""

import datetime
from unittest.mock import patch


def probe_01_within_date_range_exists():
    """O01: Check if within_date_range function is defined in dateutil module."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        return True
    except ImportError:
        return False


def probe_02_within_date_range_signature():
    """O01: Check if within_date_range has expected signature (no exception on import)."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        import inspect
        sig = inspect.signature(within_date_range)
        params = list(sig.parameters.keys())
        return {
            'has_params': len(params) >= 4,
            'param_names': params[:5],
            'returns_bool': str(sig.return_annotation) in ('<class \'bool\'>', 'bool')
        }
    except ImportError:
        return {'error': 'import_error'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_03_within_date_range_december_to_february_current():
    """O01: Check behavior for Dec 1 to Feb 28 with current date in December."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Mock current date as Dec 15, 2023
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 12, 15, 10, 30)
            mock_dt.side_effect = lambda *args, **kw: datetime.datetime(*args, **kw)
            result = within_date_range(12, 1, 2, 28)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_04_within_date_range_december_to_february_current_january():
    """O01: Check behavior for Dec 1 to Feb 28 with current date in January."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Mock current date as Jan 15, 2024
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2024, 1, 15, 10, 30)
            mock_dt.side_effect = lambda *args, **kw: datetime.datetime(*args, **kw)
            result = within_date_range(12, 1, 2, 28)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_05_within_date_range_december_to_february_current_february():
    """O01: Check behavior for Dec 1 to Feb 28 with current date in February."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Mock current date as Feb 15, 2024
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2024, 2, 15, 10, 30)
            mock_dt.side_effect = lambda *args, **kw: datetime.datetime(*args, **kw)
            result = within_date_range(12, 1, 2, 28)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_06_within_date_range_december_to_february_current_march():
    """O01: Check behavior for Dec 1 to Feb 28 with current date in March (should be False)."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Mock current date as Mar 15, 2024
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2024, 3, 15, 10, 30)
            mock_dt.side_effect = lambda *args, **kw: datetime.datetime(*args, **kw)
            result = within_date_range(12, 1, 2, 28)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_07_within_date_range_december_to_february_explicit_date():
    """O01: Check behavior for Dec 1 to Feb 28 with explicit date (not current)."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        dt = datetime.datetime(2023, 12, 25, 10, 30)
        result = within_date_range(12, 1, 2, 28, current_date=dt)
        return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_08_within_date_range_single_month_january():
    """O01: Check behavior for single-month range: Jan 1 to Jan 31."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Test with Jan 15
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 1, 15, 10, 30)
            result = within_date_range(1, 1, 1, 31)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_09_within_date_range_cross_year_nov_to_feb():
    """O01: Check behavior for cross-year range: Nov 1 to Feb 28."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Test with Dec 15 (should be True)
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 12, 15, 10, 30)
            result = within_date_range(11, 1, 2, 28)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_10_within_date_range_edge_case_dec1_to_feb1():
    """O01: Check edge case: Dec 1 to Feb 1 (boundary days)."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Test Dec 1
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 12, 1, 0, 0)
            result1 = within_date_range(12, 1, 2, 1)
        # Test Feb 1
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2024, 2, 1, 0, 0)
            result2 = within_date_range(12, 1, 2, 1)
        return {'dec1': result1, 'feb1': result2}
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_11_within_date_range_edge_case_nov30_to_mar1():
    """O01: Check edge case: Nov 30 to Mar 1 (should include Dec, Jan, Feb)."""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Test Jan 1
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2024, 1, 1, 0, 0)
            result = within_date_range(11, 30, 3, 1)
            return result
    except ImportError:
        return None
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_get_reading_goals_year_unchanged():
    """PRESERVE: Ensure get_reading_goals_year still returns same behavior."""
    try:
        from openlibrary.utils.dateutil import get_reading_goals_year
        # Mock Dec 15, 2023 -> should return 2024
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 12, 15, 10, 30)
            result = get_reading_goals_year()
            return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_13_current_year_unchanged():
    """PRESERVE: Ensure current_year still returns same behavior."""
    try:
        from openlibrary.utils.dateutil import current_year
        # Mock year 2023
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 12, 15, 10, 30)
            result = current_year()
            return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_14_days_in_current_month_unchanged():
    """PRESERVE: Ensure days_in_current_month still returns same behavior."""
    try:
        from openlibrary.utils.dateutil import days_in_current_month
        # Mock Dec 2023 (31 days)
        with patch('openlibrary.utils.dateutil.datetime.datetime') as mock_dt:
            mock_dt.now.return_value = datetime.datetime(2023, 12, 15, 10, 30)
            result = days_in_current_month()
            return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_15_parse_date_unchanged():
    """PRESERVE: Ensure parse_date still returns same behavior."""
    try:
        from openlibrary.utils.dateutil import parse_date
        result = parse_date("2023-02-15")
        return {'year': result.year, 'month': result.month, 'day': result.day}
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_16_todays_date_minus_unchanged():
    """PRESERVE: Ensure todays_date_minus still returns same behavior."""
    try:
        from openlibrary.utils.dateutil import todays_date_minus
        # Mock today as 2023-12-15
        with patch('openlibrary.utils.dateutil.datetime.date') as mock_date:
            mock_date.today.return_value = datetime.date(2023, 12, 15)
            result = todays_date_minus(days=1)
            return result.isoformat() if result else None
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
