def probe_01_iso_year_lookup_query_structure():
    """PRESERVE: ExtractIsoYear lookup registration on DateField is present"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.fields import DateField
    # Check if ExtractIsoYear is registered on DateField
    lookups = DateField._get_lookups()
    return 'iso_year' in lookups


def probe_02_year_exact_lookup_registered_on_iso_year():
    """PRESERVE: YearExact is registered on ExtractIsoYear"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    lookups = ExtractIsoYear._get_lookups()
    return 'exact' in lookups and YearExact in [v for v in lookups.values()]


def probe_03_iso_year_filter_generates_between():
    """O03: iso_year filter generates BETWEEN clause in SQL (broken behavior)"""
    from django.db.models import Q
    from django.db.models.sql.compiler import SQLCompiler
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    
    # We cannot construct a real queryset without models, but we can inspect
    # the lookup registration and expected behavior by simulating the path
    # that leads to BETWEEN generation. The key is that YearLookup optimization
    # incorrectly applies to __iso_year.
    
    # Instead, observe the registration of YearLookup subclasses on ExtractIsoYear
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # The broken behavior is that YearExact (which is optimized to BETWEEN for year)
    # is applied to ExtractIsoYear, but it should not be optimized for iso_year.
    # So check whether YearExact is registered on ExtractIsoYear (it is) and
    # whether it inherits from YearLookup (which does the BETWEEN optimization).
    
    # YearExact is defined in lookups.py and inherits from BuiltinLookup
    # The optimization happens in YearLookup subclasses (YearExact, YearGt, etc.)
    # which are registered on ExtractYear, but mistakenly also on ExtractIsoYear.
    
    # The probe observes whether YearExact is the class used for __iso_year=...
    # by checking its MRO and attributes.
    mro_names = [cls.__name__ for cls in YearExact.__mro__]
    has_year_lookup_in_mro = any('Year' in name and 'Lookup' in name for name in mro_names)
    
    # Also check if it's registered on ExtractIsoYear
    lookups = ExtractIsoYear._get_lookups()
    is_registered = 'exact' in lookups
    
    return {'has_year_lookup_in_mro': has_year_lookup_in_mro, 'is_registered': is_registered}


def probe_04_extract_iso_year_annotation_sql():
    """PRESERVE: ExtractIsoYear annotation produces EXTRACT('isoyear' ...) SQL"""
    # This is the working case: annotation alone
    # We simulate what the SQL would be by inspecting the as_sql method
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.expressions import F
    
    # Create an instance
    expr = ExtractIsoYear(F('start_date'))
    
    # We cannot call as_sql without compiler, but we can check the lookup_name
    return expr.lookup_name


def probe_05_year_exact_as_sql_uses_between():
    """O05: YearExact.as_sql uses BETWEEN for year lookups (the optimization)"""
    from django.db.models.lookups import YearExact
    # YearExact is a subclass of BuiltinLookup, and its as_sql calls get_rhs_op
    # which for 'exact' uses connection.operators['exact'] % rhs
    # But the optimization is in YearLookup subclasses that override as_sql to use BETWEEN
    # Actually, YearExact is defined in lookups.py and inherits from BuiltinLookup,
    # but the BETWEEN optimization is done in YearLookup classes like YearExact that are
    # registered on ExtractYear.
    
    # Let's check the actual class hierarchy
    mro = [c.__name__ for c in YearExact.__mro__]
    return 'YearExact' in mro and 'BuiltinLookup' in mro


def probe_06_iso_year_lookup_class():
    """PRESERVE: __iso_year lookup resolves to ExtractIsoYear + YearExact"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # The lookup chain for field__iso_year=value is:
    # Field -> ExtractIsoYear -> YearExact
    # Check that YearExact is the exact lookup registered for 'exact' on ExtractIsoYear
    lookups = ExtractIsoYear._get_lookups()
    exact_lookup = lookups.get('exact')
    
    # Return the class name
    return exact_lookup.__name__ if exact_lookup else None


def probe_07_year_lookup_optimization_applies_to_iso_year():
    """O07: YearLookup optimization (BETWEEN) is incorrectly applied to __iso_year"""
    # The bug is that the same YearLookup optimization that works for calendar year
    # is applied to ISO year, which is wrong because ISO year boundaries don't align with calendar year
    # This probe observes whether the YearExact class registered on ExtractIsoYear
    # has the same implementation as the one on ExtractYear
    
    from django.db.models.functions.datetime import ExtractYear, ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    year_lookups = ExtractYear._get_lookups()
    iso_year_lookups = ExtractIsoYear._get_lookups()
    
    year_exact_cls = year_lookups.get('exact')
    iso_year_exact_cls = iso_year_lookups.get('exact')
    
    return {
        'year_exact_class': year_exact_cls.__name__ if year_exact_cls else None,
        'iso_year_exact_class': iso_year_exact_cls.__name__ if iso_year_exact_cls else None,
        'same_class': year_exact_cls == iso_year_exact_cls
    }


def probe_08_extract_iso_year_validates_input():
    """PRESERVE: ExtractIsoYear.resolve_expression validates input field types"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.fields import DateTimeField, DateField, TimeField
    
    # Check that resolve_expression raises ValueError for invalid fields
    # We'll check the method signature and expected behavior
    import inspect
    sig = inspect.signature(ExtractIsoYear.resolve_expression)
    return str(sig)


def probe_09_iso_year_lookup_rhs_processing():
    """O09: iso_year lookup process_rhs should not apply bilateral transforms for EXTRACT optimization"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # The bug is in process_rhs of YearExact when used with ExtractIsoYear
    # It should not apply the BETWEEN optimization
    
    # Check if YearExact.process_rhs is overridden or has specific logic
    import inspect
    source = inspect.getsource(YearExact.process_rhs)
    # Look for BETWEEN-related logic
    has_between = 'BETWEEN' in source or 'between' in source.lower()
    
    return has_between


def probe_10_year_exact_get_rhs_op():
    """O10: YearExact.get_rhs_op returns BETWEEN for year lookups"""
    from django.db.models.lookups import YearExact
    import inspect
    try:
        source = inspect.getsource(YearExact.get_rhs_op)
        return 'BETWEEN' in source or 'between' in source.lower()
    except (OSError, TypeError):
        return False


def probe_11_iso_year_lookup_bilateral_transforms():
    """PRESERVE: ExtractIsoYear has no bilateral transforms (bilateral=False)"""
    from django.db.models.functions.datetime import ExtractIsoYear
    return ExtractIsoYear.bilateral is False


def probe_12_year_lookup_optimization_condition():
    """O12: YearLookup optimization condition checks lookup_name and field type"""
    # The optimization should only apply to 'year', not 'iso_year'
    # Check the condition that determines whether BETWEEN is used
    from django.db.models.lookups import YearExact
    import inspect
    try:
        source = inspect.getsource(YearExact.as_sql)
        # Look for conditions checking lookup_name
        has_iso_check = 'iso_year' in source or 'iso' in source.lower()
        return has_iso_check
    except (OSError, TypeError):
        return False


def probe_13_extract_iso_year_lookup_name():
    """PRESERVE: ExtractIsoYear.lookup_name is 'iso_year'"""
    from django.db.models.functions.datetime import ExtractIsoYear
    return ExtractIsoYear.lookup_name


def probe_14_year_exact_lookup_name():
    """PRESERVE: YearExact.lookup_name is 'exact'"""
    from django.db.models.lookups import YearExact
    return YearExact.lookup_name


def probe_15_iso_year_field_registration():
    """PRESERVE: ExtractIsoYear is registered on DateField"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.fields import DateField
    lookups = DateField._get_lookups()
    return 'iso_year' in lookups


def probe_16_year_exact_registration_on_extract_year():
    """PRESERVE: YearExact is registered on ExtractYear"""
    from django.db.models.functions.datetime import ExtractYear
    lookups = ExtractYear._get_lookups()
    return 'exact' in lookups


def probe_17_iso_year_annotation_works():
    """PRESERVE: ExtractIsoYear annotation works correctly (EXTRACT isoyear)"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.expressions import F
    expr = ExtractIsoYear(F('date_field'))
    # Check that it has the right properties
    return {
        'lookup_name': expr.lookup_name,
        'output_field_type': expr.output_field.__class__.__name__
    }


def probe_18_year_exact_on_extract_iso_year():
    """O18: YearExact registered on ExtractIsoYear causes incorrect BETWEEN usage"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # The core issue: YearExact is registered on ExtractIsoYear, but its implementation
    # is optimized for calendar year, not ISO year
    # This probe observes the inheritance chain
    mro = [cls.__name__ for cls in YearExact.__mro__]
    return 'YearExact' in mro


def probe_19_extract_iso_year_validation():
    """PRESERVE: ExtractIsoYear.resolve_expression validates field types"""
    from django.db.models.functions.datetime import ExtractIsoYear
    # Check that it validates against DurationField, etc.
    import inspect
    try:
        source = inspect.getsource(ExtractIsoYear.resolve_expression)
        return 'DurationField' in source and 'DateField' in source
    except (OSError, TypeError):
        return False


def probe_20_iso_year_lookup_resolution():
    """O20: __iso_year lookup resolution path includes ExtractIsoYear and YearExact"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # The resolution path for field__iso_year=val is:
    # field -> ExtractIsoYear -> YearExact
    # Check that both classes exist and are connected
    return {
        'extract_iso_year_exists': hasattr(ExtractIsoYear, 'lookup_name'),
        'year_exact_exists': hasattr(YearExact, 'lookup_name'),
        'extract_iso_year_lookup_name': ExtractIsoYear.lookup_name,
        'year_exact_lookup_name': YearExact.lookup_name
    }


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
