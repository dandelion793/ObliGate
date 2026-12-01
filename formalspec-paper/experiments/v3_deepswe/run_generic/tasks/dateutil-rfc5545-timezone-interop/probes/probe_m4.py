def probe_01_rdate_tzid_support():
    """O01: RDATE supports TZID, VALUE=DATE, and VALUE=DATE-TIME parameters"""
    try:
        from dateutil.rrule import rrule, rruleset, RDATE
        # Try to construct an RDATE with TZID — should not raise AttributeError or TypeError
        # if supported; we observe whether the parameter is accepted in constructor or via property
        return hasattr(RDATE, 'tzid') or 'tzid' in RDATE.__dict__ or 'tzid' in str(RDATE.__init__)
    except (ImportError, AttributeError):
        return False


def probe_02_rrulestr_tzids_parameter():
    """O02: rrulestr accepts optional tzids parameter (mapping, callable, or None)"""
    try:
        from dateutil.rrulestr import rrulestr
        sig = getattr(rrulestr, '__signature__', None)
        if sig is None:
            import inspect
            try:
                sig = inspect.signature(rrulestr)
            except (ValueError, TypeError):
                return "no_signature"
        return 'tzids' in str(sig) if sig else False
    except ImportError:
        return False


def probe_03_rrule_str_dtstart_tzid():
    """O03: rrule.__str__() emits DTSTART with TZID for non-UTC, Z for UTC"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        import dateutil.tz
        # Build a simple timezone-aware rrule
        dtstart = datetime(2020, 1, 1, 12, 0, tzinfo=dateutil.tz.UTC)
        r = rrule(freq=rrule.DAILY, count=1, dtstart=dtstart)
        s = str(r)
        return {'str': s, 'has_z': 'Z' in s and 'TZID' not in s}
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_04_rrulestr_roundtrip_utc():
    """O04: rrulestr(str(rule)) round-trips correctly for UTC dtstart"""
    try:
        from dateutil.rrule import rrule
        from dateutil.rrulestr import rrulestr
        from datetime import datetime
        import dateutil.tz
        dtstart = datetime(2020, 1, 1, 12, 0, tzinfo=dateutil.tz.UTC)
        r1 = rrule(freq=rrule.DAILY, count=3, dtstart=dtstart)
        s = str(r1)
        r2 = rrulestr(s)
        # Observe equality or structural similarity
        return {
            'input_str': s,
            'roundtripped_count': getattr(r2, 'count', lambda: None)(),
            'roundtripped_dtstart_utc': getattr(r2, 'dtstart', None) and getattr(r2.dtstart, 'tzinfo', None) == dateutil.tz.UTC
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_05_rruleset_str_order():
    """O05: rruleset.__str__() outputs DTSTART, RRULE, RDATE, EXRULE, EXDATE in order"""
    try:
        from dateutil.rrule import rrule, rruleset
        from datetime import datetime
        import dateutil.tz
        dtstart = datetime(2020, 1, 1, tzinfo=dateutil.tz.UTC)
        rs = rruleset()
        rs.rrule(rrule(DAILY, count=1, dtstart=dtstart))
        rs.rdate(datetime(2020, 1, 2, tzinfo=dateutil.tz.UTC))
        rs.exdate(datetime(2020, 1, 3, tzinfo=dateutil.tz.UTC))
        s = str(rs)
        lines = [line.strip() for line in s.splitlines() if line.strip()]
        return {
            'lines': lines[:5] if len(lines) >= 5 else lines,
            'starts_with_dtstart': any('DTSTART' in line for line in lines[:2]),
            'contains_exrule_prefix': any(line.startswith('EXRULE:') for line in lines)
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_06_rrule_eq_hash_consistency():
    """O06: rrule.__eq__ compares all recurrence parameters; __hash__ consistent"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        r1 = rrule(DAILY, count=5, dtstart=datetime(2020, 1, 1))
        r2 = rrule(DAILY, count=5, dtstart=datetime(2020, 1, 1))
        r3 = rrule(WEEKLY, count=5, dtstart=datetime(2020, 1, 1))
        eq12 = r1 == r2
        eq13 = r1 == r3
        hash1 = hash(r1) if hasattr(r1, '__hash__') and r1.__hash__ is not None else None
        hash2 = hash(r2) if hasattr(r2, '__hash__') and r2.__hash__ is not None else None
        return {
            'r1_eq_r2': eq12,
            'r1_eq_r3': eq13,
            'hashes_equal': hash1 == hash2 if hash1 is not None and hash2 is not None else None,
            'hash_defined': hash1 is not None
        }
    except (ImportError, AttributeError, NameError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_07_rrule_repr_reconstructable():
    """O07: rrule.__repr__() produces reconstructable expression with symbolic freq names"""
    try:
        from dateutil.rrule import rrule, YEARLY, WEEKLY, DAILY, HOURLY
        r = rrule(DAILY, count=3, dtstart=(2020, 1, 1))
        rep = repr(r)
        # Observe presence of symbolic name (not int) and basic structure
        return {
            'repr': rep,
            'has_symbolic_freq': any(kw in rep for kw in ['YEARLY', 'WEEKLY', 'DAILY', 'HOURLY']),
            'starts_with_rrule': rep.startswith('rrule(')
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_08_rrule_properties_readonly():
    """O08: Read-only properties dtstart, freq, interval, until expose parameters"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        r = rrule(DAILY, interval=3, until=datetime(2020, 12, 31), dtstart=datetime(2020, 1, 1))
        props = {}
        for attr in ['dtstart', 'freq', 'interval', 'until']:
            try:
                val = getattr(r, attr)
                props[attr] = type(val).__name__ if val is not None else 'None'
            except Exception as e:
                props[attr] = f"error_{type(e).__name__}"
        return props
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_09_rrule_count_direct():
    """O09: rrule.count() returns count param directly when set, else iterates"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        r_with_count = rrule(DAILY, count=7, dtstart=datetime(2020, 1, 1))
        r_without_count = rrule(DAILY, until=datetime(2020, 1, 7), dtstart=datetime(2020, 1, 1))
        return {
            'count_direct': r_with_count.count(),
            'count_iterative': r_without_count.count(),
            'count_type': type(r_with_count.count()).__name__
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_10_rrule_to_ical_vtimezone():
    """O10: rrule.to_ical() serializes as VCALENDAR/VEVENT with VTIMEZONE for non-UTC"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        import dateutil.tz
        # Non-UTC case
        tz = dateutil.tz.gettz('America/New_York')
        dtstart = datetime(2020, 1, 1, 12, 0, tzinfo=tz)
        r = rrule(DAILY, count=1, dtstart=dtstart)
        ical = r.to_ical()
        return {
            'ical_bytes': ical[:100] if isinstance(ical, bytes) else str(ical)[:100],
            'has_vtimezone': b'VTIMEZONE' in ical if isinstance(ical, bytes) else 'VTIMEZONE' in ical,
            'has_standard': b'STANDARD' in ical if isinstance(ical, bytes) else 'STANDARD' in ical
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_11_rruleset_components_tuples():
    """O11: rruleset.rrules, .rdates, .exrules, .exdates are read-only tuples in insertion order"""
    try:
        from dateutil.rrule import rrule, rruleset, rdate
        from datetime import datetime
        rs = rruleset()
        rs.rrule(rrule(DAILY, count=1))
        rs.rdate(datetime(2020, 1, 2))
        rs.exrule(rrule(WEEKLY, count=1))
        rs.exdate(datetime(2020, 1, 3))
        return {
            'rrules_type': type(rs.rrules).__name__,
            'rdates_type': type(rs.rdates).__name__,
            'exrules_type': type(rs.exrules).__name__,
            'exdates_type': type(rs.exdates).__name__,
            'rrules_len': len(rs.rrules),
            'rdates_len': len(rs.rdates),
            'is_tuple': all(t == tuple for t in [type(rs.rrules), type(rs.rdates), type(rs.exrules), type(rs.exdates)])
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_12_rruleset_eq_order_independent():
    """O12: rruleset.__eq__ compares all four component groups (dates sorted for order-independence)"""
    try:
        from dateutil.rrule import rruleset, rrule, rdate, exdate, exrule
        from datetime import datetime
        rs1 = rruleset()
        rs1.rdate(datetime(2020, 1, 2))
        rs1.rdate(datetime(2020, 1, 1))
        rs2 = rruleset()
        rs2.rdate(datetime(2020, 1, 1))
        rs2.rdate(datetime(2020, 1, 2))
        return {
            'rs1_rdates': [d.isoformat() for d in rs1.rdates],
            'rs2_rdates': [d.isoformat() for d in rs2.rdates],
            'eq_result': rs1 == rs2,
            'rdates_same_set': set(d.isoformat() for d in rs1.rdates) == set(d.isoformat() for d in rs2.rdates)
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_13_rruleset_repr_multiline():
    """O13: rruleset.__repr__() produces multi-line expression with method calls"""
    try:
        from dateutil.rrule import rruleset, rrule, rdate
        from datetime import datetime
        rs = rruleset()
        rs.rrule(rrule(DAILY, count=1))
        rs.rdate(datetime(2020, 1, 1))
        rep = repr(rs)
        lines = rep.strip().split('\n')
        return {
            'repr_lines': len(lines),
            'first_line': lines[0].strip() if lines else '',
            'has_rrule_call': any('.rrule(' in line for line in lines),
            'has_rdate_call': any('.rdate(' in line for line in lines)
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_14_rruleset_copy_shallow():
    """O14: rruleset.copy() creates shallow copy with identical components"""
    try:
        from dateutil.rrule import rruleset, rrule, rdate
        from datetime import datetime
        rs1 = rruleset()
        rs1.rrule(rrule(DAILY, count=1))
        rs1.rdate(datetime(2020, 1, 1))
        rs2 = rs1.copy()
        return {
            'rs1_len_rrules': len(rs1.rrules),
            'rs2_len_rrules': len(rs2.rrules),
            'rs1_len_rdates': len(rs1.rdates),
            'rs2_len_rdates': len(rs2.rdates),
            'copies_equal': rs1 == rs2,
            'copies_not_same_obj': rs1 is not rs2
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_15_rruleset_union_typecheck():
    """O15: rruleset.union(other) raises TypeError for non-rruleset"""
    try:
        from dateutil.rrule import rruleset
        rs = rruleset()
        try:
            rs.union("not a rruleset")
            return "no_error"
        except TypeError:
            return "type_error_raised"
        except Exception as e:
            return f"other_error: {type(e).__name__}"
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_16_rruleset_subtract_exrules():
    """O16: rruleset.subtract(other) adds other's rrules as exrules and rdates as exdates"""
    try:
        from dateutil.rrule import rruleset, rrule, rdate
        from datetime import datetime
        rs1 = rruleset()
        rs1.rrule(rrule(DAILY, count=5))
        rs2 = rruleset()
        rs2.rrule(rrule(WEEKLY, count=1))
        rs2.rdate(datetime(2020, 1, 10))
        rs1.subtract(rs2)
        return {
            'rs1_exrules_count': len(rs1.exrules),
            'rs1_exdates_count': len(rs1.exdates),
            'exrules_from_rs2': len(rs1.exrules) >= 1,
            'exdates_from_rs2': len(rs1.exdates) >= 1
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_17_rruleset_to_ical_multi_tz():
    """O17: rruleset.to_ical() emits VTIMEZONE per unique non-UTC timezone"""
    try:
        from dateutil.rrule import rruleset, rrule, rdate
        from datetime import datetime
        import dateutil.tz
        tz1 = dateutil.tz.gettz('Europe/London')
        tz2 = dateutil.tz.gettz('America/Los_Angeles')
        rs = rruleset()
        rs.rrule(rrule(DAILY, count=1, dtstart=datetime(2020, 1, 1, tzinfo=tz1)))
        rs.rdate(datetime(2020, 1, 2, tzinfo=tz2))
        ical = rs.to_ical()
        return {
            'ical_len': len(ical) if isinstance(ical, (bytes, str)) else 0,
            'vtimezone_count': ical.count(b'VTIMEZONE') if isinstance(ical, bytes) else ical.count('VTIMEZONE')
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_18_rruleset_from_str_forceset():
    """O18: rruleset.from_str(s) is classmethod wrapping rrulestr with forceset=True"""
    try:
        from dateutil.rrule import rruleset
        # Try to access and inspect
        meth = getattr(rruleset, 'from_str', None)
        return {
            'has_from_str': callable(meth),
            'is_classmethod': isinstance(meth, classmethod) or hasattr(meth, '__func__')
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_19_rrulestr_vcalendar_detection():
    """O19: rrulestr auto-detects BEGIN:VCALENDAR, extracts VTIMEZONE and VEVENT"""
    try:
        from dateutil.rrulestr import rrulestr
        # Minimal valid VCALENDAR snippet with VTIMEZONE and RRULE
        vcal = """BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VTIMEZONE
TZID:America/New_York
BEGIN:STANDARD
TZOFFSETFROM:-0400
TZOFFSETTO:-0500
END:STANDARD
END:VTIMEZONE
BEGIN:VEVENT
DTSTART;TZID=America/New_York:20200101T120000
RRULE:FREQ=DAILY;COUNT=3
END:VEVENT
END:VCALENDAR"""
        try:
            result = rrulestr(vcal)
            return {'parsed_successfully': True, 'type': type(result).__name__}
        except Exception as e:
            return {'parsed_successfully': False, 'error': type(e).__name__}
    except ImportError:
        return {'import_failed': True}


def probe_20_timezone_error_message():
    """O20: Error for conflicting timezones (TZID + Z suffix) becomes 'date property specifies multiple timezones'"""
    try:
        # Try to trigger the error by parsing malformed input — but safely
        # We'll look for the string in exception text if raised, or check docstrings/messages
        from dateutil.rrulestr import rrulestr
        # This pattern should trigger the conflict: DTSTART;TZID=...;VALUE=DATE-TIME:...Z
        # But instead of crashing, we probe whether the expected message exists *anywhere*
        import dateutil.rrulestr
        mod_src = getattr(dateutil.rrulestr, '__doc__', '') + str(dir(dateutil.rrulestr))
        return {
            'message_in_source': 'date property specifies multiple timezones' in mod_src,
            'rfc5545_typo': 'RFC 5445' in mod_src and 'RFC 5545' not in mod_src
        }
    except ImportError:
        return {'import_failed': True}


def probe_21_preserve_rrule_base_functionality():
    """PRESERVE: rrule still accepts basic frequency, count, dtstart without timezone changes"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        r = rrule(DAILY, count=3, dtstart=datetime(2020, 1, 1))
        return {
            'count': r.count(),
            'before_change': True,
            'dtstart_date': r.dtstart.date().isoformat()
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_22_preserve_rrulestr_basic_parsing():
    """PRESERVE: rrulestr still parses plain RRULE strings (no VCALENDAR)"""
    try:
        from dateutil.rrulestr import rrulestr
        s = "FREQ=DAILY;COUNT=3"
        r = rrulestr(s)
        return {
            'count': getattr(r, 'count', lambda: None)(),
            'freq': getattr(r, 'freq', None)
        }
    except (ImportError, AttributeError, Exception) as e:
        return f"error: {type(e).__name__}"


def probe_23_preserve_rrule_iter():
    """PRESERVE: rrule iteration yields datetimes as before"""
    try:
        from dateutil.rrule import rrule
        from datetime import datetime
        r = rrule(DAILY, count=3, dtstart=datetime(2020, 1, 1))
        dates = list(r)
        return {
            'first_iso': dates[0].isoformat() if dates else None,
            'length': len(dates)
        }
    except (ImportError, AttributeError, Exception) as e:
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
