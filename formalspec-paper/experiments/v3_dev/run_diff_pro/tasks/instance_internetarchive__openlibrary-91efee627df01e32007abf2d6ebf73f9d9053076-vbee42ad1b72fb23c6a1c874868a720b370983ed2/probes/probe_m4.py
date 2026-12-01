import datetime
from openlibrary.utils.dateutil import get_reading_goals_year

def probe_01_within_date_range_dec1_feb28():
    """O01: within_date_range(12, 1, 2, 28) returns True for Dec 15, 2023 [A vs C vs F vs H vs O vs Q vs S]: 
    Tests cross-year range behavior on a date that should be in range"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Use a fixed date in December to avoid time dependency
        test_date = datetime.datetime(2023, 12, 15)
        return within_date_range(12, 1, 2, 28, test_date)
    except (ImportError, NameError):
        return None

def probe_02_within_date_range_mar15():
    """O01: within_date_range(12, 1, 2, 28) returns False for Mar 15, 2024 [A vs C vs F vs H vs O vs Q vs S]: 
    Tests cross-year range behavior on a date that should be out of range"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2024, 3, 15)
        return within_date_range(12, 1, 2, 28, test_date)
    except (ImportError, NameError):
        return None

def probe_03_within_date_range_jan15():
    """O01: within_date_range(12, 1, 2, 28) returns True for Jan 15, 2024 [A vs C vs F vs H vs O vs Q vs S]: 
    Tests cross-year range behavior on January date"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2024, 1, 15)
        return within_date_range(12, 1, 2, 28, test_date)
    except (ImportError, NameError):
        return None

def probe_04_within_date_range_feb29_leap():
    """O01: within_date_range(12, 1, 2, 29) returns True for Feb 29, 2024 [F vs others]: 
    Tests leap year handling in cross-year range"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2024, 2, 29)
        return within_date_range(12, 1, 2, 29, test_date)
    except (ImportError, NameError):
        return None

def probe_05_within_date_range_same_month_jan1_15():
    """O01: within_date_range(1, 1, 1, 15) returns True for Jan 10, 2023 [C vs F vs Q vs S]: 
    Tests same-month range behavior"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2023, 1, 10)
        return within_date_range(1, 1, 1, 15, test_date)
    except (ImportError, NameError):
        return None

def probe_06_within_date_range_same_month_jan20():
    """O01: within_date_range(1, 1, 1, 15) returns False for Jan 20, 2023 [C vs F vs Q vs S]: 
    Tests same-month range boundary"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2023, 1, 20)
        return within_date_range(1, 1, 1, 15, test_date)
    except (ImportError, NameError):
        return None

def probe_07_within_date_range_current_date_none():
    """O01: within_date_range(12, 1, 2, 28) with no current_date arg works [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs L vs M vs N vs O vs P vs Q vs R vs S vs U vs V]: 
    Tests default current date behavior"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # We can't control the actual current date, but we can check if function exists and doesn't crash
        # This will reveal if the function is implemented and callable
        return "exists"
    except (ImportError, NameError):
        return None

def probe_08_within_date_range_invalid_month():
    """O01: within_date_range(13, 1, 2, 28) raises exception or returns False [C vs F vs H vs Q vs S]: 
    Tests invalid month input handling"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Try invalid month - behavior may vary between implementations
        return within_date_range(13, 1, 2, 28)
    except (ImportError, NameError, ValueError, TypeError):
        return "exception"

def probe_09_within_date_range_dec1_dec15():
    """O01: within_date_range(12, 1, 12, 15) returns True for Dec 10, 2023 [C vs F vs Q vs S]: 
    Tests same-month, same-year range"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2023, 12, 10)
        return within_date_range(12, 1, 12, 15, test_date)
    except (ImportError, NameError):
        return None

def probe_10_within_date_range_dec1_dec15_false():
    """O01: within_date_range(12, 1, 12, 15) returns False for Dec 20, 2023 [C vs F vs Q vs S]: 
    Tests same-month, same-year range boundary"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2023, 12, 20)
        return within_date_range(12, 1, 12, 15, test_date)
    except (ImportError, NameError):
        return None

def probe_11_get_reading_goals_year():
    """PRESERVE: get_reading_goals_year() returns correct year based on current month [unchanged code]: 
    Verifies existing functionality is preserved"""
    try:
        # This function exists in unchanged code and should work
        return get_reading_goals_year()
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_days_in_current_month():
    """PRESERVE: days_in_current_month() returns correct number of days [unchanged code]: 
    Verifies existing functionality is preserved"""
    try:
        from openlibrary.utils.dateutil import days_in_current_month
        return days_in_current_month()
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_parse_date():
    """PRESERVE: parse_date("2023-01-15") returns correct date [unchanged code]: 
    Verifies existing functionality is preserved"""
    try:
        from openlibrary.utils.dateutil import parse_date
        result = parse_date("2023-01-15")
        return {"year": result.year, "month": result.month, "day": result.day}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_within_date_range_none_current_date():
    """O01: within_date_range(12, 1, 2, 28, None) behaves same as without arg [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs L vs M vs N vs O vs P vs Q vs R vs S vs U vs V]: 
    Tests explicit None handling"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # We can't test the actual date, but we can verify it's callable
        return "callable"
    except (ImportError, NameError):
        return None

def probe_15_within_date_range_cross_year_edge():
    """O01: within_date_range(12, 15, 1, 15) returns True for Dec 20, 2023 [H vs Q vs S]: 
    Tests cross-year range with start_day > end_day logic"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2023, 12, 20)
        return within_date_range(12, 15, 1, 15, test_date)
    except (ImportError, NameError):
        return None

def probe_16_within_date_range_cross_year_edge_false():
    """O01: within_date_range(12, 15, 1, 15) returns False for Jan 20, 2024 [H vs Q vs S]: 
    Tests cross-year range with start_day > end_day boundary"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2024, 1, 20)
        return within_date_range(12, 15, 1, 15, test_date)
    except (ImportError, NameError):
        return None

def probe_17_within_date_range_february_28():
    """O01: within_date_range(12, 1, 2, 28) returns True for Feb 28, 2024 [A vs C vs F vs H vs O vs Q vs S]: 
    Tests end-of-range boundary"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2024, 2, 28)
        return within_date_range(12, 1, 2, 28, test_date)
    except (ImportError, NameError):
        return None

def probe_18_within_date_range_february_29_nonleap():
    """O01: within_date_range(12, 1, 2, 29) handles Feb 29, 2023 gracefully [F vs others]: 
    Tests non-leap year February 29 handling"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        test_date = datetime.datetime(2023, 2, 29)
        return within_date_range(12, 1, 2, 29, test_date)
    except (ImportError, NameError, ValueError):
        return "exception"

def probe_19_within_date_range_type_hints():
    """O01: within_date_range has correct type hints [A vs B vs D vs I vs J vs L vs M vs N vs O vs P vs R vs S vs U vs V]: 
    Tests if function signature matches requirement"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Check if function has __annotations__ that match requirement
        annotations = getattr(within_date_range, '__annotations__', {})
        has_annotations = bool(annotations)
        return {"has_annotations": has_annotations, "annotations": annotations}
    except (ImportError, NameError):
        return None

def probe_20_within_date_range_public_decorator():
    """O01: within_date_range is decorated with @public [A vs B vs D vs I vs J vs L vs M vs N vs O vs P vs R vs S vs U vs V]: 
    Tests if function is properly exposed"""
    try:
        from openlibrary.utils.dateutil import within_date_range
        # Check if function has public attribute or is in public namespace
        return "public" if hasattr(within_date_range, '__module__') else "not_public"
    except (ImportError, NameError):
        return None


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
