def probe_01_dtstart_utc_z_suffix():
    """O03: rrule.__str__() emits DTSTART with Z suffix for UTC. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    from dateutil import tz
    rule = rrule(freq=1, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=tz.UTC))
    s = str(rule)
    return s


def probe_02_dtstart_nonutc_tzid():
    """O03: rrule.__str__() emits DTSTART with TZID parameter for non-UTC timezones. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    from dateutil import tz
    nyc = tz.gettz('America/New_York')
    rule = rrule(freq=1, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    s = str(rule)
    return s


def probe_03_until_utc_z_suffix():
    """O03: rrule.__str__() emits UNTIL with Z suffix for UTC. [D vs P vs S]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    from dateutil import tz
    rule = rrule(freq=1, dtstart=datetime(2020, 1, 1, 12, 0, 0), until=datetime(2020, 1, 10, 12, 0, 0, tzinfo=tz.UTC))
    s = str(rule)
    return s


def probe_04_until_nonutc_tzid():
    """O03: rrule.__str__() emits UNTIL with TZID parameter for non-UTC timezones. [D vs P vs S]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    from dateutil import tz
    nyc = tz.gettz('America/New_York')
    rule = rrule(freq=1, dtstart=datetime(2020, 1, 1, 12, 0, 0), until=datetime(2020, 1, 10, 12, 0, 0, tzinfo=nyc))
    s = str(rule)
    return s


def probe_05_rrulestr_tzids_parameter():
    """O04: rrulestr accepts optional tzids parameter (mapping/callable/None). [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rrulestr
    # This probes that the parameter exists and doesn't crash
    try:
        rrulestr("FREQ=DAILY", tzids={})
        return "has_tzids_param"
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            return "no_tzids_param"
        else:
            raise
    except Exception:
        return "other_error"


def probe_06_rrulestr_vcalendar_detection():
    """O05: rrulestr auto-detects BEGIN:VCALENDAR and parses VTIMEZONE. [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rrulestr
    # Minimal VCALENDAR input with VTIMEZONE and VEVENT
    ical_input = """BEGIN:VCALENDAR
BEGIN:VTIMEZONE
TZID:America/New_York
END:VTIMEZONE
BEGIN:VEVENT
DTSTART;TZID=America/New_York:20200101T120000
RRULE:FREQ=DAILY;COUNT=3
END:VEVENT
END:VCALENDAR"""
    try:
        result = rrulestr(ical_input)
        return type(result).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_07_rrule_roundtrip_str():
    """O06: rrulestr(str(rule)) round-trips correctly including auto-generated timezone-aware dtstart. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule, rrulestr
    from datetime import datetime
    from dateutil import tz
    nyc = tz.gettz('America/New_York')
    original = rrule(freq=1, count=3, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    s = str(original)
    try:
        reconstructed = rrulestr(s)
        # Check if they have same dtstart timezone info
        orig_tz = original.dtstart.tzinfo if hasattr(original, 'dtstart') else None
        recon_tz = reconstructed.dtstart.tzinfo if hasattr(reconstructed, 'dtstart') else None
        return (orig_tz is not None) == (recon_tz is not None)
    except Exception:
        return False


def probe_08_rruleset_str_order():
    """O07: rruleset.__str__() outputs DTSTART, RRULE, RDATE, EXRULE, EXDATE in order. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rruleset, rrule, datetime
    from dateutil import tz
    set_obj = rruleset()
    nyc = tz.gettz('America/New_York')
    set_obj.rrule(rrule(DAILY, count=1, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc)))
    set_obj.rdate(datetime(2020, 1, 2, 12, 0, 0, tzinfo=nyc))
    set_obj.exrule(rrule(WEEKLY, count=1, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc)))
    set_obj.exdate(datetime(2020, 1, 3, 12, 0, 0, tzinfo=nyc))
    s = str(set_obj)
    lines = s.strip().split('\n')
    # Check order of property types
    prop_order = []
    for line in lines:
        if line.startswith('DTSTART'):
            prop_order.append('DTSTART')
        elif line.startswith('RRULE'):
            prop_order.append('RRULE')
        elif line.startswith('RDATE'):
            prop_order.append('RDATE')
        elif line.startswith('EXRULE'):
            prop_order.append('EXRULE')
        elif line.startswith('EXDATE'):
            prop_order.append('EXDATE')
    return prop_order


def probe_09_rrule_eq_comparisons():
    """O08: rrule.__eq__ compares all recurrence parameters. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    from dateutil import tz
    nyc = tz.gettz('America/New_York')
    rule1 = rrule(freq=1, count=5, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    rule2 = rrule(freq=1, count=5, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    rule3 = rrule(freq=1, count=3, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    return (rule1 == rule2, rule1 == rule3)


def probe_10_rrule_hash_consistency():
    """O08: rrule.__hash__ is consistent with equality. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    from dateutil import tz
    nyc = tz.gettz('America/New_York')
    rule1 = rrule(freq=1, count=5, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    rule2 = rrule(freq=1, count=5, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    rule3 = rrule(freq=1, count=3, dtstart=datetime(2020, 1, 1, 12, 0, 0, tzinfo=nyc))
    return (hash(rule1) == hash(rule2), hash(rule1) == hash(rule3))


def probe_11_rrule_repr_reconstructable():
    """O09: rrule.__repr__ produces reconstructable expression using symbolic names. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule, YEARLY, WEEKLY, DAILY
    from datetime import datetime
    rule = rrule(YEARLY, count=3, dtstart=datetime(2020, 1, 1))
    r = repr(rule)
    # Check if it contains symbolic names
    has_symbolic = any(name in r for name in ['YEARLY', 'WEEKLY', 'DAILY'])
    return has_symbolic


def probe_12_rrule_properties_readonly():
    """O10: rrule.dtstart, .freq, .interval, .until are read-only properties. [P vs U vs others]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    rule = rrule(DAILY, count=3, dtstart=datetime(2020, 1, 1))
    props = {}
    for attr in ['dtstart', 'freq', 'interval', 'until']:
        try:
            val = getattr(rule, attr)
            props[attr] = val is not None
        except AttributeError:
            props[attr] = False
    return props


def probe_13_rrule_count_direct():
    """O11: rrule.count() returns count parameter directly when set. [A vs C vs D vs E vs F vs G vs I vs N vs O vs P vs S vs U]"""
    from dateutil.rrule import rrule
    from datetime import datetime
    rule = rrule(DAILY, count=5, dtstart=datetime(2020, 1, 1))
    # This should return 5 directly, not iterate
    return rule.count()


def probe_14_rruleset_components_tuples():
    """O12: rruleset.rrules, .rdates, .exrules, .exdates are read-only tuples in insertion order. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rruleset, rrule, datetime
    set_obj = rruleset()
    set_obj.rrule(rrule(DAILY, count=1))
    set_obj.rdate(datetime(2020, 1, 2))
    set_obj.exrule(rrule(WEEKLY, count=1))
    set_obj.exdate(datetime(2020, 1, 3))
    return {
        'rrules': type(set_obj.rrules).__name__,
        'rdates': type(set_obj.rdates).__name__,
        'exrules': type(set_obj.exrules).__name__,
        'exdates': type(set_obj.exdates).__name__
    }


def probe_15_rruleset_eq_order_independence():
    """O13: rruleset.__eq__ compares dates sorted for order-independence. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rruleset, rrule, datetime
    set1 = rruleset()
    set1.rdate(datetime(2020, 1, 1))
    set1.rdate(datetime(2020, 1, 2))
    set2 = rruleset()
    set2.rdate(datetime(2020, 1, 2))
    set2.rdate(datetime(2020, 1, 1))
    return set1 == set2


def probe_16_rruleset_union_typecheck():
    """O14: rruleset.union(other) raises TypeError for non-rruleset. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rruleset, rrule, datetime
    set_obj = rruleset()
    try:
        set_obj.union("not a rruleset")
        return "no_error"
    except TypeError:
        return "type_error"
    except Exception as e:
        return f"other_error: {type(e).__name__}"


def probe_17_rruleset_subtract_typecheck():
    """O15: rruleset.subtract(other) raises TypeError for non-rruleset. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rruleset, rrule, datetime
    set_obj = rruleset()
    try:
        set_obj.subtract("not a rruleset")
        return "no_error"
    except TypeError:
        return "type_error"
    except Exception as e:
        return f"other_error: {type(e).__name__}"


def probe_18_rruleset_from_str_classmethod():
    """O16: rruleset.from_str(s) is a classmethod wrapping rrulestr with forceset=True. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rruleset
    try:
        result = rruleset.from_str("FREQ=DAILY;COUNT=3")
        return type(result).__name__
    except AttributeError:
        return "no_from_str"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_19_rrulestr_rfc5545_comment():
    """PRESERVE: A comment references 'RFC 5445' instead of 'RFC 5545'. [All patches should preserve this error]"""
    # This probes the unchanged behavior - the incorrect RFC number in comments
    # Since we can't inspect comments at runtime, we probe the error message that's specified
    # The requirement says the error becomes "date property specifies multiple timezones"
    # So we check if that exact string appears in any error raised by rrulestr
    from dateutil.rrule import rrulestr
    try:
        # Try to trigger the error - need malformed input with both TZID and Z
        rrulestr("DTSTART;TZID=UTC:20200101T120000Z")
        return "no_error"
    except ValueError as e:
        if "date property specifies multiple timezones" in str(e):
            return "correct_error_message"
        else:
            return f"wrong_message: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"


def probe_20_rrulestr_vtimezone_priority():
    """PRESERVE: Inline VTIMEZONE definitions take priority over tzids lookups. [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]"""
    from dateutil.rrule import rrulestr
    # This probes that VTIMEZONE parsing works and takes priority
    # We'll use a minimal VCALENDAR with VTIMEZONE and check if it's parsed
    ical_input = """BEGIN:VCALENDAR
BEGIN:VTIMEZONE
TZID:TestZone
END:VTIMEZONE
BEGIN:VEVENT
DTSTART;TZID=TestZone:20200101T120000
RRULE:FREQ=DAILY;COUNT=1
END:VEVENT
END:VCALENDAR"""
    try:
        result = rrulestr(ical_input)
        return type(result).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"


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
