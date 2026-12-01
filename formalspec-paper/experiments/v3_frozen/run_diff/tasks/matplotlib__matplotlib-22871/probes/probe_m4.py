import datetime
import numpy as np
import matplotlib.dates as mdates
from matplotlib import ticker


def probe_01_feb_to_aug_no_jan():
    """O01: ConciseDateFormatter should show year in offset when data spans <12 months but excludes January (Feb 2021-Aug 2021).
    Uses the exact reproduction case from the bug report.
    """
    # Create time array from Feb 14, 2021 for ~200 days (ends around Aug 2021)
    initial = datetime.datetime(2021, 2, 14, 0, 0, 0)
    time_array = [initial + datetime.timedelta(days=x) for x in range(1, 200)]
    
    # Use AutoDateLocator to get ticks that would be used
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    # Convert to datetimes for formatter
    tick_datetimes = [mdates.num2date(tick) for tick in ticks]
    
    # Create formatter and get offset
    formatter = mdates.ConciseDateFormatter(locator)
    # Force formatter to compute labels and offset by calling format_ticks
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_02_jan_to_dec_includes_jan():
    """O01: ConciseDateFormatter should NOT show year in offset when data includes January (Jan 2021-Dec 2021), as year is already visible in labels.
    """
    initial = datetime.datetime(2021, 1, 1, 0, 0, 0)
    time_array = [initial + datetime.timedelta(days=x) for x in range(0, 365)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_03_level0_years_only():
    """O03: ConciseDateFormatter should preserve show_offset=False for level=0 (years only).
    Test with data spanning multiple years but same month/day to force level=0.
    """
    # Data from Jan 1, 2020 to Jan 1, 2025 - all same month/day, so level=0 (years)
    time_array = [datetime.datetime(year, 1, 1) for year in range(2020, 2026)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_04_level2_days_only():
    """O04: ConciseDateFormatter should preserve existing behavior for level>=2 (days).
    Test with data within single month to force level=2 (days).
    """
    time_array = [datetime.datetime(2021, 3, day) for day in range(1, 16)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_05_level3_hours():
    """O04: ConciseDateFormatter should preserve existing behavior for level=3 (hours).
    Test with data within single day to force level=3 (hours).
    """
    base = datetime.datetime(2021, 3, 15, 0, 0, 0)
    time_array = [base + datetime.timedelta(hours=h) for h in range(0, 24)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_06_default_offset_formats():
    """O05: ConciseDateFormatter should preserve default offset_formats values.
    We can't directly access the private offset_formats, but we can verify behavior matches expected defaults.
    Check that level=1 uses '%Y' in offset when shown.
    """
    # Force level=1 (months) with data that should show offset containing year
    time_array = [datetime.datetime(2021, 2, 1), datetime.datetime(2021, 8, 1)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    offset = formatter.get_offset()
    # If offset is shown and contains 4-digit year, it's likely using '%Y'
    return {'offset': offset, 'has_4digit_year': bool(offset and len(offset) >= 4 and offset.isdigit() and len(offset) == 4) or (offset and any(c.isdigit() for c in offset) and '2021' in offset or '2020' in offset)}


def probe_07_level_determination_logic():
    """O06: ConciseDateFormatter should preserve existing logic for determining labeling level.
    Test with data that has unique years but same months/days -> should pick level=0.
    """
    time_array = [datetime.datetime(year, 6, 15) for year in range(2020, 2025)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    # Get tick dates as structured array to check uniqueness per level
    # We'll simulate what the formatter does by extracting year/month info
    tick_datetimes = [mdates.num2date(tick) for tick in ticks]
    years = [dt.year for dt in tick_datetimes]
    months = [dt.month for dt in tick_datetimes]
    
    return {
        'unique_years': len(set(years)),
        'unique_months': len(set(months)),
        'max_level_with_unique': 0 if len(set(years)) > 1 else (1 if len(set(months)) > 1 else 2)
    }


def probe_08_feb_to_jan_crosses_year():
    """O01 [B vs C]: Different behavior when data crosses year boundary but doesn't include January in the displayed range.
    Test Feb 2021 to Feb 2022 (includes Jan 2022 but not Jan 2021 in the range).
    """
    initial = datetime.datetime(2021, 2, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(0, 365)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_09_march_to_november_2021():
    """O01 [A vs C]: Different behavior for March-November 2021 (no January, <12 months).
    Patch A changes level<2 to level<1, which would affect this case differently than Patch C.
    """
    initial = datetime.datetime(2021, 3, 1)
    time_array = [initial + datetime.timedelta(days=x) for x in range(0, 270)]  # ~9 months
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_10_single_month_data():
    """O04 [A vs D]: Different behavior for single-month data (level=2) - Patch A changes level<2 condition, Patch D adds special case for level==1.
    This tests whether level=2 behavior is affected by patches that modify level<2 logic.
    """
    time_array = [datetime.datetime(2021, 5, day) for day in range(1, 16)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_11_january_only_data():
    """O01 [C vs others]: Patch C specifically checks for presence of January (month==1) in tick dates.
    Test data where January ticks are present vs absent.
    """
    # Data that should generate January ticks: Dec 2020 to Feb 2021
    time_array = [datetime.datetime(2020, 12, 15) + datetime.timedelta(days=x) for x in range(0, 60)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    # Extract months from tick datetimes
    tick_datetimes = [mdates.num2date(tick) for tick in ticks]
    has_january_tick = any(dt.month == 1 for dt in tick_datetimes)
    
    return {
        'offset': formatter.get_offset(),
        'has_january_tick': has_january_tick,
        'tick_months': [dt.month for dt in tick_datetimes]
    }


def probe_12_no_january_ticks():
    """O01 [C vs others]: Same as above but for data that shouldn't generate January ticks.
    February to August 2021.
    """
    time_array = [datetime.datetime(2021, 2, 1) + datetime.timedelta(days=x) for x in range(0, 200)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    tick_datetimes = [mdates.num2date(tick) for tick in ticks]
    has_january_tick = any(dt.month == 1 for dt in tick_datetimes)
    
    return {
        'offset': formatter.get_offset(),
        'has_january_tick': has_january_tick,
        'tick_months': [dt.month for dt in tick_datetimes]
    }


def probe_13_preserve_level0_behavior():
    """PRESERVE: Level=0 (years) should always have show_offset=False regardless of patches.
    Test with multi-year data.
    """
    time_array = [datetime.datetime(year, 6, 15) for year in range(2010, 2030)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_14_preserve_level3_behavior():
    """PRESERVE: Level=3 (hours) should behave consistently across patches.
    Test with same-day hourly data.
    """
    base = datetime.datetime(2021, 1, 15, 0, 0, 0)
    time_array = [base + datetime.timedelta(hours=h) for h in range(0, 24)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_15_preserve_offset_formats_default():
    """PRESERVE: Default offset_formats should remain unchanged - verify level=1 uses '%Y' format when offset is shown.
    """
    # Force level=1 with data that should show offset
    time_array = [datetime.datetime(2021, 2, 1), datetime.datetime(2021, 8, 1)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    offset = formatter.get_offset()
    # Check if offset looks like a 4-digit year
    return {
        'offset': offset,
        'is_simple_year': offset and len(offset) == 4 and offset.isdigit()
    }


def probe_16_edge_case_single_tick():
    """O06: Edge case - single tick should still determine level correctly.
    """
    time_array = [datetime.datetime(2021, 5, 15)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_17_edge_case_february_only():
    """O01: Edge case - February only (28/29 days) in non-leap year.
    """
    time_array = [datetime.datetime(2021, 2, day) for day in range(1, 29)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


def probe_18_edge_case_december_to_january():
    """O01: Edge case - December 2020 to January 2021 (crosses year, includes January).
    """
    time_array = [datetime.datetime(2020, 12, 1) + datetime.timedelta(days=x) for x in range(0, 60)]
    
    locator = mdates.AutoDateLocator()
    ticks = locator.tick_values(min(time_array).timestamp(), max(time_array).timestamp())
    
    formatter = mdates.ConciseDateFormatter(locator)
    _ = formatter.format_ticks(ticks)
    
    return formatter.get_offset()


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
