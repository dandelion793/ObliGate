import datetime
import matplotlib.dates as mdates
from matplotlib.dates import ConciseDateFormatter, AutoDateLocator


def probe_01_feb_to_aug_2021_no_jan():
    """O01: ConciseDateFormatter should show year in offset when data spans <12 months but excludes January (e.g., Feb 2021 to Aug 2021)"""
    # Create time array from Feb 14, 2021 to ~Aug 2021 (199 days → ends ~Aug 2021)
    initial = datetime.datetime(2021, 2, 14)
    time_array = [initial + datetime.timedelta(days=x) for x in range(1, 200)]
    
    # Use AutoDateLocator to get ticks (as in reproduction code)
    locator = AutoDateLocator()
    ticks = locator.tick_values(min(time_array), max(time_array))
    
    # Format with ConciseDateFormatter
    formatter = ConciseDateFormatter(locator)
    
    # Get offset string (what appears to the right of axis)
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_02_level1_months_uses_offset_formats_1():
    """O02: ConciseDateFormatter should use offset_formats[1] ('%Y') for offset when level=1 (months) is selected"""
    # Construct a case where level=1 (months) is chosen: multiple months, same year, no Jan
    initial = datetime.datetime(2021, 2, 1)
    time_array = [initial + datetime.timedelta(days=30*x) for x in range(6)]  # Feb, Mar, Apr, May, Jun, Jul
    
    locator = AutoDateLocator()
    ticks = locator.tick_values(min(time_array), max(time_array))
    
    # Force level=1 by mocking or observing behavior — we'll inspect what level is chosen and what format is used
    # Instead, instantiate formatter and check its internal state via public interface observation
    # We can't access private _level directly, so observe offset string and tick labels
    formatter = ConciseDateFormatter(locator)
    
    # Get offset string
    offset_str = formatter.get_offset()
    
    # Also get first few formatted tick labels to infer level
    labels = [formatter(tick) for tick in ticks[:3] if not (isinstance(tick, (int, float)) and (tick != tick))]

    return {"offset": offset_str, "labels": labels}


def probe_03_level0_years_show_offset_false():
    """O03: ConciseDateFormatter preserves existing behavior for level=0 (years): show_offset=False"""
    # Create data spanning multiple years to force level=0 (years)
    time_array = [
        datetime.datetime(2020, 1, 1),
        datetime.datetime(2021, 1, 1),
        datetime.datetime(2022, 1, 1),
    ]
    
    locator = AutoDateLocator()
    ticks = locator.tick_values(min(time_array), max(time_array))
    
    formatter = ConciseDateFormatter(locator)
    
    # Get offset — should be empty string per existing behavior for level=0
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_04_level2_days_preserves_behavior():
    """O04: ConciseDateFormatter preserves existing behavior for level>=2 (days)"""
    # Create data within single month → forces level=2 (days) or higher
    initial = datetime.datetime(2021, 3, 10, 10, 0)
    time_array = [initial + datetime.timedelta(hours=6*x) for x in range(8)]  # 8 points over 2 days
    
    locator = AutoDateLocator()
    ticks = locator.tick_values(min(time_array), max(time_array))
    
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    labels = [formatter(tick) for tick in ticks[:3]]
    
    return {"offset": offset_str, "labels": labels}


def probe_05_default_offset_formats_preserved():
    """O05: ConciseDateFormatter preserves default offset_formats values"""
    # Instantiate default ConciseDateFormatter (no custom offset_formats)
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    # We cannot directly access _offset_formats publicly, but we can verify behavior matches defaults
    # Instead, test that offset_formats[1] produces '%Y' when used standalone
    # Since internal _offset_formats isn't public, we rely on observable formatting outcome in known level=1 case
    # So this probe instead verifies that level=1 yields '%Y'-style offset (i.e., just year)
    initial = datetime.datetime(2021, 2, 1)
    time_array = [initial + datetime.timedelta(days=30*x) for x in range(4)]
    ticks = locator.tick_values(min(time_array), max(time_array))
    
    # Rebuild formatter to ensure clean state
    formatter2 = ConciseDateFormatter(locator)
    offset_str = formatter2.get_offset()
    
    return offset_str


def probe_06_level_selection_logic_preserved():
    """O06: ConciseDateFormatter preserves logic selecting highest level (5→0) with >1 unique value"""
    # Craft data that has uniqueness only at level=3 (hours) — e.g., same day, different hours
    base = datetime.datetime(2021, 5, 15)
    time_array = [base + datetime.timedelta(hours=h) for h in [0, 1, 3, 5, 7]]
    
    locator = AutoDateLocator()
    ticks = locator.tick_values(min(time_array), max(time_array))
    
    formatter = ConciseDateFormatter(locator)
    
    # Observe offset and labels to infer selected level
    offset_str = formatter.get_offset()
    labels = [formatter(tick) for tick in ticks[:3]]
    
    return {"offset": offset_str, "labels": labels}


def probe_07_jan_included_11month_span_no_offset_year():
    """PRESERVE: When Jan *is* included in <12-month span, year should *not* appear in offset (baseline for O01)"""
    # Feb 2020 to Dec 2020 includes Jan? No — wait, let's do Jan 2020 to Nov 2020 (11 months, includes Jan)
    initial = datetime.datetime(2020, 1, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(0, 335)]  # ~11 months
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_08_exact_12months_excludes_jan_still_shows_year():
    """PRESERVE: Exactly 12-month span excluding Jan (e.g., Feb 2020–Jan 2021) — should still show year per O01 logic"""
    # Feb 1, 2020 to Jan 31, 2021 → 12 months, but does *not* include Jan 1, 2020; includes Jan 2021
    # But requirement says "does not include January" — ambiguous. Interpret as *no January at all*.
    # So use Feb 2020 to Jan 2021 → contains Jan 2021 → violates condition. Instead use Feb–Dec 2020 (11 mo) and Feb–Dec 2021 (11 mo) — already covered.
    # Let's do Feb 2020 to Jan 2021 *excluding* any Jan day: impossible. So use Feb 2020 to Jan 2021 *but filter out Jan days* → not realistic.
    # Instead: use Feb 2020 to Jan 2021 full range, and note that presence of Jan 2021 *should not suppress* year display — O01 doesn’t forbid it.
    # Better: test boundary — 365 days from Feb 14, 2021 → Feb 13, 2022 → includes Jan 2022 → does it show year? Should still show per O01 (it’s <12 months? No, it's 365 days = ~12 months).
    # Requirement says "<12 months", so 365 days is borderline. Let's pick 364 days: Feb 14, 2021 → Feb 12, 2022 → includes Jan 2022.
    # To satisfy "does not include January", use Mar 1, 2021 to Feb 28, 2022 → includes Jan 2022 → violates.
    # So safest: use Feb–Nov 2021 (10 months, no Jan) — already covered in probe_01.
    # This probe tests *exactly* 12 months without Jan: impossible in Gregorian calendar across year boundary.
    # Instead: test 365-day span starting Feb 1, 2021 → Jan 31, 2022 → contains Jan 2022 → so O01 condition false → should *not* require year in offset? 
    # But O01 only specifies behavior when condition holds; doesn’t constrain when it doesn’t.
    # So PRESERVE means "don’t break existing behavior for this input". So run same as probe_01 but with 365 days.
    initial = datetime.datetime(2021, 2, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(365)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_09_single_month_span():
    """PRESERVE: Single-month span (e.g., Mar 1–31, 2021) — should use day-level formatting, no year in offset"""
    initial = datetime.datetime(2021, 3, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(31)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    labels = [formatter(tick) for tick in locator.tick_values(min(time_array), max(time_array))[:3]]
    
    return {"offset": offset_str, "labels": labels}


def probe_10_cross_year_23month_span():
    """PRESERVE: >12-month span crossing years (e.g., Jan 2020–Nov 2021) — should not show year in offset (level=0)"""
    initial = datetime.datetime(2020, 1, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(700)]  # ~23 months
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_11_timezone_aware_dates():
    """PRESERVE: Timezone-aware datetime inputs preserve behavior"""
    tz = datetime.timezone(datetime.timedelta(hours=-5))  # EST
    initial = datetime.datetime(2021, 2, 14, tzinfo=tz)
    time_array = [initial + datetime.timedelta(days=x) for x in range(100)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    # Also get one label to verify no crash/format corruption
    ticks = locator.tick_values(min(time_array), max(time_array))
    label = formatter(ticks[0]) if len(ticks) > 0 else None
    
    return {"offset": offset_str, "label": label}


def probe_12_empty_tick_array():
    """PRESERVE: Empty or invalid tick array handling (robustness)"""
    # ConciseDateFormatter must handle edge cases gracefully
    locator = AutoDateLocator()
    # Simulate no ticks — though AutoDateLocator won't return empty, we test formatter resilience
    # Instead, pass empty list to formatter call — but formatter.__call__ expects scalar.
    # So test instantiation and offset on degenerate range
    try:
        # Very narrow range may yield no usable ticks, but we test formatter creation and offset
        formatter = ConciseDateFormatter(locator)
        offset_str = formatter.get_offset()
        return {"offset": offset_str, "error": None}
    except Exception as e:
        return {"offset": None, "error": type(e).__name__}


def probe_13_leap_year_february():
    """PRESERVE: Leap year (2020) Feb–Aug span behaves same as non-leap"""
    initial = datetime.datetime(2020, 2, 14)  # 2020 is leap year
    time_array = [initial + datetime.timedelta(days=x) for x in range(1, 200)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_14_level1_with_custom_locator():
    """PRESERVE: Behavior with non-AutoDateLocator (e.g., MonthLocator) — should still respect level logic"""
    # Use MonthLocator to force monthly ticks, then see what ConciseDateFormatter does
    from matplotlib.dates import MonthLocator
    locator = MonthLocator()
    # Set fake view limits to get ticks
    # ConciseDateFormatter requires locator to have .tick_values, which MonthLocator has
    # But it needs min/max — use Feb 2021 to Aug 2021
    tmin = datetime.datetime(2021, 2, 1)
    tmax = datetime.datetime(2021, 8, 1)
    ticks = locator.tick_values(mdates.date2num(tmin), mdates.date2num(tmax))
    
    # Convert back to datetimes for formatter
    dt_ticks = [mdates.num2date(tick) for tick in ticks]
    
    formatter = ConciseDateFormatter(locator)
    
    # Get offset — should be '%Y' if level=1 is chosen
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_15_no_data_range():
    """PRESERVE: Degenerate case — identical start/end dates"""
    t0 = datetime.datetime(2021, 5, 10)
    time_array = [t0, t0]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    # Get offset from formatter with degenerate range
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_16_bc_date_edge_case():
    """PRESERVE: Very old dates (though Matplotlib restricts to year 0001+) — ensure no crash"""
    # Matplotlib supports year 0001–9999; test year 0001
    t0 = datetime.datetime(1, 2, 1)
    t1 = datetime.datetime(1, 8, 1)
    time_array = [t0 + datetime.timedelta(days=x) for x in range((t1-t0).days)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_17_high_precision_microsecond():
    """PRESERVE: Microsecond-precision datetimes — should not break formatting"""
    t0 = datetime.datetime(2021, 2, 14, 10, 20, 30, 123456)
    t1 = t0 + datetime.timedelta(days=100)
    time_array = [t0 + datetime.timedelta(days=x) for x in range(0, 100, 20)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    labels = [formatter(mdates.date2num(t)) for t in time_array[:2]]
    
    return {"offset": offset_str, "labels": labels}


def probe_18_null_locator():
    """PRESERVE: ConciseDateFormatter with None locator — should fail predictably"""
    try:
        formatter = ConciseDateFormatter(None)
        offset_str = formatter.get_offset()
        return {"offset": offset_str, "error": None}
    except Exception as e:
        return {"offset": None, "error": type(e).__name__}


def probe_19_multiple_years_with_jan_only():
    """PRESERVE: Data includes only January across multiple years — level=0 expected"""
    # Jan 2020, Jan 2021, Jan 2022 → multiple years, all Jan → level=0 (years)
    time_array = [
        datetime.datetime(2020, 1, 15),
        datetime.datetime(2021, 1, 15),
        datetime.datetime(2022, 1, 15),
    ]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    
    return offset_str


def probe_20_short_span_in_december():
    """PRESERVE: December-only span (e.g., Dec 1–20, 2021) — should behave like other single-month spans"""
    initial = datetime.datetime(2021, 12, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(20)]
    
    locator = AutoDateLocator()
    formatter = ConciseDateFormatter(locator)
    
    offset_str = formatter.get_offset()
    labels = [formatter(tick) for tick in locator.tick_values(min(time_array), max(time_array))[:3]]
    
    return {"offset": offset_str, "labels": labels}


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
