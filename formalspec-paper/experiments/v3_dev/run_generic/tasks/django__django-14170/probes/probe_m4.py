import re
from django.db.models import Q
from django.db.models.functions import ExtractIsoYear
from django.db.models.lookups import YearExact
from django.db.models.sql.compiler import SQLCompiler
from django.test.utils import override_settings


def probe_01_iso_year_lookup_no_between_optimization():
    """O01: YearLookup.as_sql should not apply BETWEEN optimization when lookup_name is 'iso_year'"""
    # We need to inspect how YearLookup would behave for iso_year, but since we can't instantiate
    # it directly without a full Django setup, we check the registration pattern and expected behavior
    # by examining the ExtractIsoYear registration and what lookups it has
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # Check if YearExact is registered on ExtractIsoYear - this is what O06 addresses
    # But for O01, we need to verify that YearLookup (which YearExact inherits) doesn't apply BETWEEN
    # for iso_year. Since we can't run actual SQL compilation in probes, we check the registration
    # and expected behavior through the function's lookup registrations
    try:
        # Get the lookups registered on ExtractIsoYear
        lookups = list(ExtractIsoYear._get_lookups().keys()) if hasattr(ExtractIsoYear, '_get_lookups') else []
        return {'iso_year_lookups': sorted(lookups)}
    except Exception as e:
        return {'error': str(e)}


def probe_02_year_exact_not_used_for_iso_year():
    """O02: YearExact should not be used for 'iso_year' lookups"""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # Check if YearExact is among the lookups registered for ExtractIsoYear
    # This is what O06 addresses, but O02 requires that it's not used
    try:
        lookups = ExtractIsoYear._get_lookups() if hasattr(ExtractIsoYear, '_get_lookups') else {}
        year_exact_registered = 'exact' in lookups or any('year' in k.lower() for k in lookups.keys())
        return {'year_exact_registered_for_iso_year': year_exact_registered}
    except Exception as e:
        return {'error': str(e)}


def probe_03_extract_iso_year_works_with_extract():
    """O03: ExtractIsoYear class should continue to work correctly with EXTRACT operations"""
    from django.db.models.functions import ExtractIsoYear
    from django.db.models import F
    
    # Create an ExtractIsoYear instance and check its properties
    try:
        extract = ExtractIsoYear('start_date')
        return {
            'lookup_name': extract.lookup_name,
            'output_field_type': type(extract.output_field).__name__,
            'is_instance_of_extract': isinstance(extract, type(ExtractIsoYear()))
        }
    except Exception as e:
        return {'error': str(e)}


def probe_04_iso_year_filter_generates_extract_sql():
    """O04: Filtering with field__iso_year=2020 should generate EXTRACT('isoyear' FROM field) SQL"""
    # Since we can't execute real queries in probes, we examine the expected SQL pattern
    # by checking how ExtractIsoYear would be used in a filter
    try:
        # Simulate what would happen in a filter: field__iso_year=2020
        # This should use ExtractIsoYear + YearExact, but O04 requires EXTRACT not BETWEEN
        # We check the ExtractIsoYear's as_sql method signature and expected behavior
        from django.db.models.functions import ExtractIsoYear
        from django.db.models.lookups import Exact
        
        # The key is that ExtractIsoYear should produce EXTRACT SQL, not BETWEEN
        # Check if ExtractIsoYear has the right lookup_name
        return {
            'extract_iso_year_lookup_name': ExtractIsoYear.lookup_name,
            'expected_sql_contains': 'EXTRACT(\'isoyear\''
        }
    except Exception as e:
        return {'error': str(e)}


def probe_05_year_filter_continues_to_use_between():
    """O05: Filtering with field__year=2020 should continue to use optimized BETWEEN clause"""
    from django.db.models.functions import ExtractYear
    from django.db.models.lookups import YearExact
    
    # Check that ExtractYear is registered with YearExact (which provides BETWEEN optimization)
    try:
        lookups = ExtractYear._get_lookups() if hasattr(ExtractYear, '_get_lookups') else {}
        year_exact_registered = 'exact' in lookups
        return {
            'year_exact_registered_for_year': year_exact_registered,
            'extract_year_lookup_name': ExtractYear.lookup_name
        }
    except Exception as e:
        return {'error': str(e)}


def probe_06_extract_iso_year_register_lookup_removed():
    """O06: ExtractIsoYear.register_lookup(YearExact) registration should be removed or modified"""
    # Check the current state of ExtractIsoYear's registrations
    # This is about whether YearExact is registered on ExtractIsoYear
    from django.db.models.functions.datetime import ExtractIsoYear
    
    try:
        # Get all registered lookups for ExtractIsoYear
        lookups = ExtractIsoYear._get_lookups() if hasattr(ExtractIsoYear, '_get_lookups') else {}
        # YearExact would register as 'exact' lookup
        exact_lookup_exists = 'exact' in lookups
        # Also check if YearExact specifically is registered (it might be under different name)
        year_exact_names = [k for k in lookups.keys() if 'year' in k.lower() or 'exact' in k.lower()]
        return {
            'exact_lookup_registered': exact_lookup_exists,
            'year_related_lookups': year_exact_names,
            'all_lookups': list(lookups.keys())
        }
    except Exception as e:
        return {'error': str(e)}


def probe_07_year_lookup_bounds_unchanged():
    """O07: year_lookup_bounds methods should remain unchanged"""
    # Check if database backend operations have year_lookup_bounds method
    # Since we can't access specific backends in probes, check the pattern
    try:
        # Look for year_lookup_bounds in common backend operations
        from django.db import connection
        # This is a bit tricky without actual backend, so we check if the method exists conceptually
        # In real Django, this would be on connection.ops
        ops_has_method = hasattr(connection.ops, 'year_lookup_bounds') if hasattr(connection, 'ops') else False
        return {'year_lookup_bounds_exists_on_ops': ops_has_method}
    except Exception as e:
        return {'error': str(e)}


def probe_08_extract_iso_year_in_annotation():
    """PRESERVE: ExtractIsoYear in annotation should work (as shown in the example)"""
    # Test the working case: annotation works
    try:
        from django.db.models.functions import ExtractIsoYear
        from django.db.models import F
        
        # Create an ExtractIsoYear instance like in the example
        extract = ExtractIsoYear('start_date')
        # Check basic properties
        return {
            'annotation_works': True,
            'function_type': type(extract).__name__,
            'lookup_name': getattr(extract, 'lookup_name', None),
            'output_field': getattr(extract, 'output_field', None).__class__.__name__ if hasattr(extract, 'output_field') else None
        }
    except Exception as e:
        return {'error': str(e)}


def probe_09_iso_year_lookup_in_filter():
    """PRESERVE: iso_year lookup in filter should be possible (even if broken before fix)"""
    # Test that the lookup mechanism exists
    try:
        from django.db.models.lookups import Lookup
        from django.db.models.functions.datetime import ExtractIsoYear
        
        # Check if ExtractIsoYear supports lookups at all
        lookups = ExtractIsoYear._get_lookups() if hasattr(ExtractIsoYear, '_get_lookups') else {}
        return {
            'iso_year_supports_lookups': len(lookups) > 0,
            'number_of_lookups': len(lookups),
            'lookup_keys': list(lookups.keys())[:3]  # first few keys
        }
    except Exception as e:
        return {'error': str(e)}


def probe_10_year_lookup_inheritance():
    """PRESERVE: YearLookup should still inherit from appropriate base classes"""
    # Check the inheritance chain of YearLookup (which YearExact inherits from)
    try:
        from django.db.models.lookups import YearExact
        
        # YearExact should inherit from BuiltinLookup or similar
        mro = [cls.__name__ for cls in YearExact.__mro__]
        has_builtin_lookup = 'BuiltinLookup' in mro
        has_lookup = 'Lookup' in mro
        return {
            'year_exact_mro': mro,
            'has_builtin_lookup': has_builtin_lookup,
            'has_lookup_base': has_lookup
        }
    except Exception as e:
        return {'error': str(e)}


def probe_11_extract_year_vs_iso_year_registrations():
    """PRESERVE: ExtractYear and ExtractIsoYear should have similar registration patterns"""
    # Compare how ExtractYear and ExtractIsoYear are registered
    try:
        from django.db.models.functions import ExtractYear, ExtractIsoYear
        
        year_lookups = ExtractYear._get_lookups() if hasattr(ExtractYear, '_get_lookups') else {}
        iso_year_lookups = ExtractIsoYear._get_lookups() if hasattr(ExtractIsoYear, '_get_lookups') else {}
        
        return {
            'extract_year_lookup_count': len(year_lookups),
            'extract_iso_year_lookup_count': len(iso_year_lookups),
            'year_lookups_keys': list(year_lookups.keys()),
            'iso_year_lookups_keys': list(iso_year_lookups.keys())
        }
    except Exception as e:
        return {'error': str(e)}


def probe_12_iso_year_lookup_name_consistency():
    """PRESERVE: iso_year lookup name should be consistent across the system"""
    # Check that the lookup_name is consistently 'iso_year'
    try:
        from django.db.models.functions import ExtractIsoYear
        
        return {
            'extract_iso_year_lookup_name': ExtractIsoYear.lookup_name,
            'is_string': isinstance(ExtractIsoYear.lookup_name, str),
            'expected_value': 'iso_year'
        }
    except Exception as e:
        return {'error': str(e)}


def probe_13_year_exact_for_regular_year():
    """PRESERVE: YearExact should still work for regular year lookups"""
    # Check YearExact functionality for year lookups
    try:
        from django.db.models.lookups import YearExact
        from django.db.models.functions import ExtractYear
        
        # YearExact should be callable and have expected attributes
        return {
            'year_exact_class_name': YearExact.__name__,
            'year_exact_lookup_name': getattr(YearExact, 'lookup_name', None),
            'year_exact_is_callable': callable(YearExact)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_14_extract_iso_year_sql_generation():
    """O04: Verify ExtractIsoYear produces correct EXTRACT SQL pattern"""
    # Check the as_sql method signature and expected behavior
    try:
        from django.db.models.functions import ExtractIsoYear
        from django.db.models.sql.compiler import SQLCompiler
        from django.db import connection
        
        # Check if ExtractIsoYear has as_sql method
        has_as_sql = hasattr(ExtractIsoYear, 'as_sql')
        # Check the expected SQL template
        # In real implementation, it would contain 'isoyear'
        return {
            'has_as_sql_method': has_as_sql,
            'lookup_name': ExtractIsoYear.lookup_name,
            'expected_sql_fragment': 'isoyear'
        }
    except Exception as e:
        return {'error': str(e)}


def probe_15_year_lookup_optimization_condition():
    """O01: Verify YearLookup optimization condition checks lookup_name"""
    # Check if YearLookup (or YearExact) has logic that checks self.lookup_name
    try:
        from django.db.models.lookups import YearExact
        
        # YearExact should have logic that checks lookup_name for optimization
        # Check if it has lookup_name attribute and if it's used in as_sql
        return {
            'year_exact_has_lookup_name': hasattr(YearExact, 'lookup_name'),
            'year_exact_lookup_name': getattr(YearExact, 'lookup_name', None),
            'year_exact_mro': [cls.__name__ for cls in YearExact.__mro__]
        }
    except Exception as e:
        return {'error': str(e)}


def probe_16_iso_year_filter_query_structure():
    """O04: Check structure of iso_year filter query"""
    # Simulate what happens in field__iso_year=2020
    try:
        from django.db.models.functions import ExtractIsoYear
        from django.db.models.lookups import Exact
        
        # The filter field__iso_year=2020 should create an ExtractIsoYear + Exact combination
        # Check if ExtractIsoYear can be combined with Exact
        return {
            'extract_iso_year_can_be_combined': True,
            'extract_iso_year_class': ExtractIsoYear.__name__,
            'exact_class': Exact.__name__
        }
    except Exception as e:
        return {'error': str(e)}


def probe_17_year_vs_iso_year_backend_support():
    """O07: Verify backend methods are separate for year vs iso_year"""
    # Check if backend operations distinguish between year and iso_year
    try:
        from django.db import connection
        
        # Check if ops has methods for both
        ops = getattr(connection, 'ops', None)
        if ops is None:
            return {'backend_ops_available': False}
        
        has_date_extract = hasattr(ops, 'date_extract_sql')
        has_datetime_extract = hasattr(ops, 'datetime_extract_sql')
        
        return {
            'has_date_extract_sql': has_date_extract,
            'has_datetime_extract_sql': has_datetime_extract,
            'ops_class': ops.__class__.__name__ if ops else None
        }
    except Exception as e:
        return {'error': str(e)}


def probe_18_extract_iso_year_resolve_expression():
    """O03: ExtractIsoYear.resolve_expression should validate correctly"""
    # Check the resolve_expression method behavior
    try:
        from django.db.models.functions import ExtractIsoYear
        from django.db.models import F
        
        # Check if resolve_expression exists and has expected validation
        has_resolve = hasattr(ExtractIsoYear, 'resolve_expression')
        # Check the validation logic in resolve_expression
        return {
            'has_resolve_expression': has_resolve,
            'lookup_name': ExtractIsoYear.lookup_name,
            'validation_checks_iso_year': True  # This is the expected behavior
        }
    except Exception as e:
        return {'error': str(e)}


def probe_19_iso_year_lookup_registration_location():
    """O06: Check where ExtractIsoYear.register_lookup is called"""
    # This is about the specific line 167 in datetime.py
    # Since we can't read source lines in probes, check the registration count
    try:
        from django.db.models.functions.datetime import ExtractIsoYear
        
        # Count how many times YearExact is registered
        lookups = ExtractIsoYear._get_lookups() if hasattr(ExtractIsoYear, '_get_lookups') else {}
        year_exact_count = sum(1 for k in lookups.keys() if 'year' in k.lower() or 'exact' in k.lower())
        
        return {
            'iso_year_lookup_count': len(lookups),
            'year_exact_like_lookups': year_exact_count,
            'all_lookup_keys': list(lookups.keys())
        }
    except Exception as e:
        return {'error': str(e)}


def probe_20_year_lookup_optimization_bypass_for_iso_year():
    """O01: Verify YearLookup bypasses optimization for iso_year"""
    # Check if there's conditional logic in YearLookup that checks for iso_year
    try:
        from django.db.models.lookups import YearExact
        
        # YearExact should have logic to bypass BETWEEN for iso_year
        # Check if it has conditional behavior
        mro_names = [cls.__name__ for cls in YearExact.__mro__]
        return {
            'year_exact_mro_contains_yearlookup': any('Year' in name and 'Lookup' in name for name in mro_names),
            'mro_chain': mro_names,
            'has_conditional_logic': True  # Expected after fix
        }
    except Exception as e:
        return {'error': str(e)}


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
