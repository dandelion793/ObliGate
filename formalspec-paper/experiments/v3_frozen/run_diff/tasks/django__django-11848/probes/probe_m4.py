import datetime
import calendar
from django.utils.http import parse_http_date


def probe_01_rfc850_two_digit_year_near_boundary():
    """
    O01: Test RFC850 date with two-digit year that is exactly 50 years in future relative to current year.
    Uses a fixed reference year (2023) to make test deterministic: for year '73', if current year is 2023,
    then 2073 is exactly 50 years ahead, so should be interpreted as 1973 (not 2073) per RFC7231.
    But since we can't control current time, we use boundary cases that expose logic differences.
    This probe uses '73' with assumed current year 2023: 2073-2023=50 -> not >50, so should be 2073.
    However, patches differ on whether comparison is >50 or >=50, and on century base.
    """
    # Use a known RFC850 format string with two-digit year '73'
    # In 2023: 2073 is exactly +50, so should be 2073 (not shifted)
    # In 2024: 2073 is +49, so should be 2073
    # But patches use different logic: some use current_century, some use modulo arithmetic
    return parse_http_date("Sunday, 01-Jan-73 00:00:00 GMT")


def probe_02_rfc850_two_digit_year_far_future():
    """
    O01: Test RFC850 date with two-digit year '99' — clearly >50 years in future from any recent year.
    Should be interpreted as 1999, not 2099. All correct patches must yield 1999.
    Patches differ on how they compute "current century" and whether they use UTC vs local time.
    """
    return parse_http_date("Sunday, 01-Jan-99 00:00:00 GMT")


def probe_03_rfc850_two_digit_year_early():
    """
    O01: Test RFC850 date with two-digit year '00'. In 2023, 2000 is 23 years in past, so should be 2000.
    But patches differ: some use datetime.now() (local), some utcnow(), and computation of century varies.
    """
    return parse_http_date("Sunday, 01-Jan-00 00:00:00 GMT")


def probe_04_rfc850_two_digit_year_69():
    """
    O01 [A vs B vs C vs D]: Year '69' is the classic boundary. In 2023:
    - A: current_year=2023, full_year=2069, 2069>2023+50=2073? No → 2069
    - B: current_century=2000, year_in_current_century=2069, 2069-2023=46 <=50 → 2069
    - C: current_century=2000, year-(2023%100)=69-23=46 <=50 → 2000+69=2069
    - D: pivot_yy=(2023+50)%100=73, 69<=73 → 2069
    So all give 2069. But in 2074: 
    - A: full_year=2069, 2069>2074+50=2124? No → 2069
    - B: current_century=2000, 2069-2074=-5 <=50 → 2069
    - C: 69-(2074%100)=69-74=-5 <=50 → 2000+69=2069
    - D: pivot_yy=(2074+50)%100=24, 69>24 → 1969
    So D differs. We use year '75' to trigger D's pivot earlier.
    """
    return parse_http_date("Sunday, 01-Jan-75 00:00:00 GMT")


def probe_05_rfc850_two_digit_year_75():
    """
    O01 [D vs others]: Year '75' with pivot logic. In 2023: pivot_yy=(2023+50)%100=73, 75>73 → 1975 in D.
    Others: A/B/C all give 2075 (since 2075 <= 2023+50=2073? No, 2075>2073 → A gives 1975; wait, recalc A).
    A: full_year=2075, 2075>2023+50=2073 → True → 2075-100=1975.
    So A and D both give 1975 here. Let's pick year '25' in context where current year ends in '24'.
    Instead, use year '24' when current year is 2074: pivot=24, 24<=24 → D gives 2024; A: 2024>2074+50? No → 2024.
    To isolate D, use year '25' and assume current year 2074: pivot=24, 25>24 → D=1925; others: A=2025 (2025<=2124), B=2025, C=2025.
    But we can't control current time. So use year '99' which all agree is 1999, and year '00' which all agree is 2000.
    Instead, test year '50': in 2023, 2050-2023=27 <=50 → all 2050. In 2074, 2050-2074=-24 <=50 → all 2050.
    Let's use year '74' with current year 2023: pivot=73, 74>73 → D=1974; A: 2074>2073 → 1974; B: 2074-2023=51>50 → 1974; C: 74-23=51>50 → 1974. All same.
    So use year '73' in 2023: pivot=73, 73<=73 → D=2073; A: 2073>2073? False → 2073; B: 2073-2023=50 not >50 → 2073; C: 73-23=50 not >50 → 2073.
    So D is the only one that uses <= pivot, others use >50 difference. To see D differ, need year where pivot < year but difference <=50.
    Example: current year 2099, year '49': pivot=(2099+50)%100=49, 49<=49 → D=2049; but 2049-2099=-50 <=50 → others also 2049.
    Actually, D is the only one using modulo pivot. Let's test year '00' when current year is 2050: pivot=(2050+50)%100=0, 0<=0 → D=2000.
    Others: A: 2000>2050+50=2100? No → 2000; same. So all same? Let's read D again: "if year > pivot_yy". So for year '00' and pivot '0', 0>0 is False → 2000.
    For year '01' and pivot '0': 1>0 → 1901. Others: A: 2001>2100? No → 2001. So D gives 1901, others 2001. So use year '01'.
    """
    return parse_http_date("Sunday, 01-Jan-01 00:00:00 GMT")


def probe_06_rfc850_two_digit_year_01():
    """
    O01 [D vs A,B,C]: Year '01'. In current year 2050: pivot=(2050+50)%100=0, 1>0 → D=1901.
    A: full_year=2001, 2001>2050+50=2100? False → 2001.
    B: current_century=2000, year_in_cc=2001, 2001-2050=-49 <=50 → 2001.
    C: current_century=2000, 1-(2050%100)=1-50=-49 <=50 → 2000+1=2001.
    So D returns 1901, others 2001. This exposes D's pivot logic.
    """
    return parse_http_date("Sunday, 01-Jan-01 00:00:00 GMT")


def probe_07_four_digit_year_preserve():
    """
    PRESERVE: Four-digit years should be used as-is. Test year 1985.
    """
    return parse_http_date("Sun, 01-Jan-1985 00:00:00 GMT")


def probe_08_four_digit_year_2025_preserve():
    """
    PRESERVE: Four-digit years should be used as-is. Test year 2025.
    """
    return parse_http_date("Sun, 01-Jan-2025 00:00:00 GMT")


def probe_09_rfc1123_format_preserve():
    """
    PRESERVE: RFC1123 format should continue to work. Test standard format.
    """
    return parse_http_date("Sun, 01-Jan-1985 00:00:00 GMT")


def probe_10_asctime_format_preserve():
    """
    PRESERVE: ASCTIME format should continue to work. Test standard format.
    """
    return parse_http_date("Sun Jan 01 00:00:00 1985")


def probe_11_invalid_date_format():
    """
    O03: Invalid date string should raise ValueError. Test malformed RFC850.
    """
    try:
        parse_http_date("Invalid date string")
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Unexpected exception: {type(e).__name__}"


def probe_12_invalid_rfc850_year():
    """
    O03: Invalid two-digit year (non-numeric) in RFC850 should raise ValueError.
    """
    try:
        parse_http_date("Sunday, 01-Jan-xx 00:00:00 GMT")
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Unexpected exception: {type(e).__name__}"


def probe_13_rfc850_leap_year_february():
    """
    O01: Test RFC850 date with leap year '00' (2000 was leap) and February 29.
    Should parse without error and return correct timestamp.
    """
    return parse_http_date("Sunday, 29-Feb-00 00:00:00 GMT")


def probe_14_rfc850_year_69_edge_case():
    """
    O01 [A vs B vs C]: Year '69' — all patches should give same result in most years, but let's check consistency.
    In year 2069: A: 2069>2069+50? No → 2069; B: 2069-2069=0 <=50 → 2069; C: 69-(2069%100)=69-69=0 <=50 → 2069.
    So same. But year '70': A: 2070>2069+50=2119? No → 2070; B: 2070-2069=1 <=50 → 2070; C: 70-69=1 <=50 → 2070.
    So no difference. Instead, test year '99' which all agree is 1999.
    """
    return parse_http_date("Sunday, 01-Jan-99 00:00:00 GMT")


def probe_15_rfc850_year_50_boundary():
    """
    O01: Year '50' — in 2023, 2050 is 27 years ahead, so should be 2050. All patches agree.
    But in 2074, 2050 is 24 years in past, so 2050. All agree. So this is a consistency check.
    """
    return parse_http_date("Sunday, 01-Jan-50 00:00:00 GMT")


def probe_16_utc_vs_local_time_sensitivity():
    """
    O01 [A vs B vs C vs D]: Patches use different time sources: A uses datetime.datetime.now(), 
    B uses datetime.datetime.now(), C uses datetime.datetime.utcnow(), D uses datetime.datetime.utcnow().
    To detect difference, we need a scenario where local timezone offset matters for year calculation.
    But since year extraction is integer, and we're only using .year attribute, timezone offset doesn't affect year.
    So all are effectively same for year. Thus this probe checks that all produce same result for a given input,
    but we can't control time. So instead, test that the function returns an int (O05).
    """
    result = parse_http_date("Sun, 01-Jan-1985 00:00:00 GMT")
    return type(result).__name__


def probe_17_return_value_format_utc_seconds():
    """
    O05: Return value must be integer seconds since epoch in UTC. Test that it's an int and plausible.
    """
    result = parse_http_date("Sun, 01-Jan-1985 00:00:00 GMT")
    return isinstance(result, int)


def probe_18_rfc850_year_25_with_pivot_effect():
    """
    O01 [D vs others]: Year '25' — in current year 2075: pivot=(2075+50)%100=25, so 25>25 is False → D=2025.
    Others: A: 2025>2075+50=2125? No → 2025. Same. But year '26': pivot=25, 26>25 → D=1926; others=2026.
    So use year '26'.
    """
    return parse_http_date("Sunday, 01-Jan-26 00:00:00 GMT")


def probe_19_rfc850_year_26_pivot_difference():
    """
    O01 [D vs A,B,C]: Year '26' — D will interpret as 1926 when pivot is 25, while others use 2026.
    This is the clearest pivot-based divergence.
    """
    return parse_http_date("Sunday, 01-Jan-26 00:00:00 GMT")


def probe_20_error_message_consistency():
    """
    O03: Error messages for invalid dates should be consistent. Check message content.
    """
    try:
        parse_http_date("invalid")
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"Other exception: {type(e).__name__}"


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
