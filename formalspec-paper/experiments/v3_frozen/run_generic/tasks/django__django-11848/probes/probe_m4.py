import datetime
import calendar
from django.utils.http import parse_http_date


def probe_01_rfc850_two_digit_year_past_boundary():
    """
    O01: Two-digit year 69 should be interpreted as 2069 only if current year + 50 < 2069; otherwise adjust to past.
    Since we need deterministic behavior, test with a fixed reference year logic: for year '69', if current year were 2020,
    then 2069 is 49 years in future → keep 2069. But per RFC, we must observe behavior relative to current time.
    However, probes must be deterministic. So instead, test known boundary case: year '70' when current year is 2020 → 2070 is 50 years ahead,
    so it's *not* >50 → should be 2070? No: RFC says "more than 50 years in the future", so 50 is not included.
    But the spec says "more than 50 years", so 2020+50 = 2070 is *not* more than 50 → 2070 stays.
    However, 2020+51 = 2071 → more than 50 → map to 1971.
    So test '71' — should become 1971 when current year is 2020. But we can't control current year.
    Instead, use the fact that the old code hardcodes 0-69→20xx, 70-99→19xx. So '70' under old code → 1970.
    Under new code, '70' should be 2070 *if* 2070 <= current_year+50, else 1970.
    Since we cannot vary current time, we choose inputs where the outcome differs regardless of current year:
    e.g., year '99': old code → 1999. New code: if current year is Y, then 1999 is always <= Y+50 for any reasonable Y (e.g., Y=2020 → 2070), so 1999 is fine.
    But wait — the rule is: if the parsed two-digit year *appears to be more than 50 years in the future*, i.e., if Y2_parsed_as_20xx > current_year+50, then use 19xx.
    So for '99': 2099 > current_year+50 for any current_year <= 2048. Since we're in 2020s, 2099 is always > current_year+50 → so '99' becomes 1999 in both old and new? No: old code always does 70-99→19xx, so same.
    To get divergence, pick '69': old → 2069. New: 2069 > current_year+50? For current_year=2020 → 2020+50=2070 → 2069 < 2070 → so keep 2069. Same.
    Pick '70': old → 1970. New: 2070 > 2020+50=2070? No, 2070 == 2070 → not > → so 2070. So '70' diverges: old=1970, new=2070.
    So test '70' in RFC850 format. Use fixed date string: 'Sunday, 01-Jan-70 00:00:00 GMT'
    """
    return parse_http_date('Sunday, 01-Jan-70 00:00:00 GMT')


def probe_02_rfc850_two_digit_year_future_boundary():
    """
    O01: Year '99' in RFC850: old code gives 1999. New code: 2099 > current_year+50 (for current_year <= 2048) → so use 1999. Same.
    But year '00': old → 2000. New: 2100 > current_year+50 → yes for any current_year <= 2049 → so 2000? No: 2100 is the interpretation, and 2100 > current_year+50 → so use 2000? Wait no: rule says "interpret as most recent year in the past that had same last two digits". So for '00', candidates are 2000, 1900, 2100. Most recent in past with last two digits '00' is 2000 (if current year >=2000). So '00' → 2000 in both.
    Let's pick '30': old → 2030. New: 2030 > current_year+50? If current_year=2020 → 2070 → 2030 < 2070 → 2030. Same.
    So the divergence occurs only when the two-digit year, when mapped to 20xx, exceeds current_year+50. The smallest such year is when 20xx > current_year+50 → xx > current_year%100 + 50 (mod 100). Since current_year%100 is unknown, we pick extreme: '99' and '00' won't diverge, but '69' and '70' do as above.
    We already have '70'. Now test '99' to confirm it's unchanged (both give 1999) — but wait, new logic for '99': 2099 > current_year+50 → true → so use 1999. So same as old. So no divergence. So '70' is our key divergence.
    This probe tests '70' again but in a different month/day to ensure regex matches.
    """
    return parse_http_date('Monday, 01-Feb-70 12:30:45 GMT')


def probe_03_rfc850_two_digit_year_near_50_years():
    """
    O01: Test year '20': old → 2020. New: 2020 > current_year+50? For current_year=2020 → 2070 → 2020 < 2070 → 2020. Same.
    But what if current_year were 1980? Then 2020 > 1980+50=2030? No, 2020<2030 → still 2020.
    So '20' is safe. Test '71': old → 1971. New: 2071 > current_year+50. For current_year=2020 → 2071>2070 → true → so 1971. Same as old! So '71' is same.
    Actually, old: 70-99 → 19xx, so '71'→1971. New: 2071 > current_year+50 → for current_year=2020 → 2071>2070 → true → use 1971. So same.
    So the only divergence is '70': old=1970, new=2070.
    So we'll use '70' as primary divergence probe. This one tests '70' with leap year day to ensure parsing robustness.
    """
    return parse_http_date('Thursday, 29-Feb-70 00:00:00 GMT')


def probe_04_four_digit_year_preserved():
    """
    O02: Four-digit year should be used as-is. Test year 1970 (four-digit) in RFC1123 format.
    """
    return parse_http_date('Thu, 01 Jan 1970 00:00:00 GMT')


def probe_05_four_digit_year_large_preserved():
    """
    O02: Four-digit year 9999 should be preserved.
    """
    return parse_http_date('Thu, 01 Jan 9999 00:00:00 GMT')


def probe_06_four_digit_year_100_preserved():
    """
    O02: Year 100 is >=100, so must be used as-is.
    """
    return parse_http_date('Thu, 01 Jan 100 00:00:00 GMT')


def probe_07_invalid_date_string_raises_valueerror():
    """
    O03: Invalid date string should raise ValueError.
    """
    try:
        parse_http_date('invalid date')
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Unexpected exception: {type(e).__name__}"


def probe_08_invalid_rfc850_year_raises_valueerror():
    """
    O03: Invalid two-digit year (non-digit) in RFC850 should raise ValueError.
    """
    try:
        parse_http_date('Sunday, 01-Jan-xx 00:00:00 GMT')
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Unexpected exception: {type(e).__name__}"


def probe_09_rfc1123_format_preserved():
    """
    O04: RFC1123 format must continue to work. Test standard example.
    """
    return parse_http_date('Sun, 06 Nov 1994 08:49:37 GMT')


def probe_10_asctime_format_preserved():
    """
    O04: ASCTIME format must continue to work. Test standard example.
    """
    return parse_http_date('Sun Nov  6 08:49:37 1994')


def probe_11_rfc850_format_preserved_four_digit():
    """
    O04: RFC850 format with four-digit year (though non-standard, should still match regex and parse).
    The RFC850 regex expects two-digit year, but if a four-digit year appears, the regex won't match, so it falls back to other regexes.
    But let's test a string that matches RFC850 regex with four-digit year — it won't because __Y2 is \d{2}. So this won't match RFC850.
    Instead, test RFC850 with valid two-digit year to ensure format still works.
    """
    return parse_http_date('Sunday, 01-Jan-20 00:00:00 GMT')


def probe_12_return_format_utc_seconds():
    """
    O05: Return value must be integer seconds since epoch in UTC. Test that result is int and plausible.
    Use a known date: 1970-01-01T00:00:00Z = 0.
    """
    return parse_http_date('Thu, 01 Jan 1970 00:00:00 GMT')


def probe_13_rfc850_two_digit_year_00():
    """
    PRESERVE: Year '00' in RFC850: old code gives 2000. New code: 2100 > current_year+50 → true → so use 2000 (most recent past with '00'). So same.
    But let's verify behavior: '00' → 2000 in both.
    """
    return parse_http_date('Sunday, 01-Jan-00 00:00:00 GMT')


def probe_14_rfc850_two_digit_year_69():
    """
    PRESERVE: Year '69' in RFC850: old code gives 2069. New code: 2069 > current_year+50? For current_year=2020 → 2070 → 2069 < 2070 → 2069. Same.
    """
    return parse_http_date('Sunday, 01-Jan-69 00:00:00 GMT')


def probe_15_rfc850_two_digit_year_99():
    """
    PRESERVE: Year '99' in RFC850: old code gives 1999. New code: 2099 > current_year+50 → true → so 1999. Same.
    """
    return parse_http_date('Sunday, 01-Jan-99 00:00:00 GMT')


def probe_16_rfc1123_four_digit_year_2020():
    """
    PRESERVE: RFC1123 with year 2020 must work and return correct timestamp.
    """
    return parse_http_date('Wed, 01 Jan 2020 00:00:00 GMT')


def probe_17_asctime_four_digit_year_2020():
    """
    PRESERVE: ASCTIME with year 2020 must work.
    """
    return parse_http_date('Wed Jan  1 00:00:00 2020')


def probe_18_rfc850_leap_year_72():
    """
    O01: Year '72' — old code gives 1972. New code: 2072 > current_year+50? For current_year=2020 → 2072>2070 → true → so 1972. Same as old.
    So this is preserved, but also exercises leap year handling in new logic.
    """
    return parse_http_date('Saturday, 29-Feb-72 00:00:00 GMT')


def probe_19_invalid_rfc850_missing_gmt():
    """
    O03: Invalid RFC850 without 'GMT' should raise ValueError.
    """
    try:
        parse_http_date('Sunday, 01-Jan-70 00:00:00 UTC')
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Unexpected exception: {type(e).__name__}"


def probe_20_rfc850_two_digit_year_70_with_different_day():
    """
    O01: Another test of '70' to confirm consistency across different days/months.
    """
    return parse_http_date('Friday, 15-Mar-70 10:20:30 GMT')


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
