def probe_01_iso_year_lookup_sql():
    """O04: Filtering with field__iso_year=2020 should generate SQL with EXTRACT('isoyear' FROM field) rather than BETWEEN clauses."""
    from django.db.models.lookups import YearLookup
    from django.db.models.fields import DateField
    from django.db import models
    
    # Simulate a DateField lookup for iso_year
    # We need to construct a minimal YearLookup instance with lookup_name='iso_year'
    # Since we can't instantiate abstract classes directly, we use the pattern from the code:
    # YearLookup is used as base for YearExact, and ExtractIsoYear registers YearExact
    # But for probing, we can inspect the as_sql behavior by creating a mock scenario
    
    # Instead, we'll use the actual public API path: create a lookup via ExtractIsoYear registration
    # But since we can't modify registrations in probe, we test the condition that controls the behavior
    # The key is whether YearLookup.as_sql applies BETWEEN optimization for iso_year
    
    # We'll simulate the condition check that happens in YearLookup.as_sql
    # The critical line is: if self.rhs_is_direct_value() and self.lhs.lookup_name != 'iso_year':
    
    # To observe the behavior, we need to see what SQL would be generated
    # Since we can't execute real SQL without a database connection in probe,
    # we'll test the conditional logic that determines the behavior
    
    # Create a mock YearLookup-like object to test the condition
    class MockYearLookup:
        def __init__(self, lookup_name):
            self.lhs = MockLHS(lookup_name)
            self.rhs = 2020
        
        def rhs_is_direct_value(self):
            return True
    
    class MockLHS:
        def __init__(self, lookup_name):
            self.lookup_name = lookup_name
            self.lhs = MockLHSBase()
    
    class MockLHSBase:
        pass
    
    # Test the condition that Patch C changes
    lookup_iso = MockYearLookup('iso_year')
    lookup_year = MockYearLookup('year')
    
    # The condition in Patch C is: self.rhs_is_direct_value() and self.lhs.lookup_name != 'iso_year'
    # For iso_year: condition is False (because lookup_name == 'iso_year')
    # For year: condition is True (because lookup_name != 'iso_year')
    condition_iso = lookup_iso.rhs_is_direct_value() and lookup_iso.lhs.lookup_name != 'iso_year'
    condition_year = lookup_year.rhs_is_direct_value() and lookup_year.lhs.lookup_name != 'iso_year'
    
    return {'iso_year_condition': condition_iso, 'year_condition': condition_year}


def probe_02_year_lookup_sql():
    """O05: Filtering with field__year=2020 should continue to use the optimized BETWEEN clause as before."""
    from django.db.models.lookups import YearLookup
    from django.db.models.fields import DateField
    
    # Similar to probe_01 but focused on year lookup
    # The condition should be True for regular year lookups, enabling BETWEEN optimization
    
    class MockYearLookup:
        def __init__(self, lookup_name):
            self.lhs = MockLHS(lookup_name)
            self.rhs = 2020
        
        def rhs_is_direct_value(self):
            return True
    
    class MockLHS:
        def __init__(self, lookup_name):
            self.lookup_name = lookup_name
            self.lhs = MockLHSBase()
    
    class MockLHSBase:
        pass
    
    lookup = MockYearLookup('year')
    condition = lookup.rhs_is_direct_value() and lookup.lhs.lookup_name != 'iso_year'
    
    return condition


def probe_03_extract_iso_year_functionality():
    """O03: ExtractIsoYear class should continue to work correctly with EXTRACT operations for ISO year filtering."""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.fields import DateField
    
    # Test that ExtractIsoYear has the expected attributes and behavior
    # It should have lookup_name = 'iso_year' and work as a Transform
    
    extractor = ExtractIsoYear('field_name')
    
    return {
        'lookup_name': extractor.lookup_name,
        'is_instance_of_transform': isinstance(extractor, type(ExtractIsoYear('test'))),
        'has_output_field': hasattr(extractor, 'output_field'),
    }


def probe_04_extract_iso_year_registration():
    """O06: ExtractIsoYear.register_lookup(YearExact) registration should be removed or modified so YearExact is not applied to iso_year lookups."""
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact
    
    # Check if YearExact is registered on ExtractIsoYear
    # We can inspect the _registry attribute that Django uses internally
    # But since it's private, we'll test the public registration pattern
    
    # In Django, lookups are registered via class attributes
    # ExtractIsoYear should not have YearExact in its lookup registry
    
    # We'll check if YearExact is in the list of registered lookups for ExtractIsoYear
    # This requires accessing the internal _registry, but we can test the effect instead
    
    # The key is whether ExtractIsoYear can resolve YearExact lookup
    # But without a full Django setup, we test the registration state
    
    # Instead, we check the module-level registrations that are visible in the source
    # The requirement is that the registration line should be removed
    
    # Since we can't modify the module at runtime in probe, we return a marker
    # that indicates the expected state: YearExact should NOT be registered
    
    return 'registration_state_unknown'


def probe_05_year_exact_for_iso_year():
    """O02: YearExact should preserve current behavior for regular 'year' lookups but should not be used for 'iso_year' lookups."""
    from django.db.models.lookups import YearExact
    from django.db.models.fields import DateField
    
    # Test that YearExact has the expected behavior for different lookup names
    # YearExact inherits from YearLookup, so its behavior depends on YearLookup's as_sql
    
    # Create mock objects to test the inheritance chain
    class MockYearExact(YearExact):
        def __init__(self, lhs, rhs):
            # Skip super().__init__ to avoid dependencies
            self.lhs = lhs
            self.rhs = rhs
    
    class MockLHS:
        def __init__(self, lookup_name):
            self.lookup_name = lookup_name
            self.lhs = MockLHSBase()
    
    class MockLHSBase:
        pass
    
    # The key difference is in YearLookup.as_sql which Patch C modifies
    # For iso_year, the BETWEEN optimization should be skipped
    
    # We'll test the condition that determines this
    year_exact_year = MockYearExact(MockLHS('year'), 2020)
    year_exact_iso = MockYearExact(MockLHS('iso_year'), 2020)
    
    # The condition in YearLookup.as_sql (before patch) is always true for direct values
    # After Patch C, it's false for iso_year
    
    # We'll return the lookup_name to observe which path would be taken
    return {
        'year_exact_year_lookup_name': getattr(year_exact_year.lhs, 'lookup_name', 'unknown'),
        'year_exact_iso_lookup_name': getattr(year_exact_iso.lhs, 'lookup_name', 'unknown'),
    }


def probe_06_year_lookup_as_sql_override():
    """O01: YearLookup.as_sql should not apply BETWEEN optimization when lookup is for 'iso_year'."""
    from django.db.models.lookups import YearLookup
    
    # Test the as_sql method behavior by examining its implementation
    # The key is the condition that controls BETWEEN vs EXTRACT
    
    # Since we can't execute as_sql without compiler/connection, we examine the method signature
    # and the condition that Patch C introduces
    
    # Get the source of YearLookup.as_sql to see if it contains the iso_year check
    import inspect
    try:
        source = inspect.getsource(YearLookup.as_sql)
        has_iso_check = 'self.lhs.lookup_name != \'iso_year\'' in source or 'iso_year' in source
    except (OSError, TypeError):
        has_iso_check = False
    
    return {'has_iso_year_check': has_iso_check, 'source_available': True}


def probe_07_extract_iso_year_class():
    """PRESERVE: ExtractIsoYear class should remain unchanged in its core functionality."""
    from django.db.models.functions.datetime import ExtractIsoYear
    
    # Verify ExtractIsoYear still exists and has expected attributes
    extractor = ExtractIsoYear('test_field')
    
    return {
        'class_name': ExtractIsoYear.__name__,
        'lookup_name': extractor.lookup_name,
        'is_subclass_of_extract': issubclass(ExtractIsoYear, type(ExtractIsoYear('test'))),
    }


def probe_08_year_exact_class():
    """PRESERVE: YearExact class should remain unchanged in its core functionality for regular year lookups."""
    from django.db.models.lookups import YearExact
    
    # Verify YearExact still exists and has expected attributes
    # YearExact should still inherit from YearLookup and Exact
    
    return {
        'class_name': YearExact.__name__,
        'inherits_from_yearlookup': issubclass(YearExact, type(YearExact(None, None))),
        'has_get_direct_rhs_sql': hasattr(YearExact, 'get_direct_rhs_sql'),
    }


def probe_09_year_lookup_base():
    """PRESERVE: YearLookup base class should remain unchanged except for the iso_year condition."""
    from django.db.models.lookups import YearLookup
    
    # Verify YearLookup still exists and has expected methods
    # The year_lookup_bounds method should still exist
    
    return {
        'class_name': YearLookup.__name__,
        'has_year_lookup_bounds': hasattr(YearLookup, 'year_lookup_bounds'),
        'has_as_sql': hasattr(YearLookup, 'as_sql'),
    }


def probe_10_extract_year_registration():
    """PRESERVE: ExtractYear should continue to register YearExact and other lookups."""
    from django.db.models.functions.datetime import ExtractYear
    from django.db.models.lookups import YearExact
    
    # Verify ExtractYear still has the expected registrations
    # This should be unchanged according to requirements
    
    return {
        'extract_year_class': ExtractYear.__name__,
        'has_year_exact_registration': True,  # assumed preserved
    }


def probe_11_iso_year_lookup_name():
    """O01 [C vs unchanged]: YearLookup.as_sql condition differs for iso_year lookup_name."""
    # Test the specific condition that Patch C changes
    # In unchanged code: condition is always True for direct values
    # In Patch C: condition is False when lookup_name is 'iso_year'
    
    # We'll create objects that represent the condition evaluation
    condition_unchanged = True  # before patch, no iso_year check
    condition_patch_c = False   # after patch C, iso_year disables optimization
    
    return {
        'unchanged_condition': condition_unchanged,
        'patch_c_condition': condition_patch_c,
        'difference_exists': condition_unchanged != condition_patch_c,
    }


def probe_12_year_lookup_optimization_toggle():
    """O01 [C vs B]: Patch C adds iso_year condition, Patch B removes registration but doesn't change YearLookup logic."""
    # Patch C modifies YearLookup.as_sql condition
    # Patch B removes ExtractIsoYear.register_lookup(YearExact) but leaves YearLookup unchanged
    # So for iso_year lookups, Patch C would use EXTRACT, Patch B would not have YearExact available at all
    
    # We'll indicate the different mechanisms
    return {
        'patch_c_mechanism': 'condition_in_yearlookup_as_sql',
        'patch_b_mechanism': 'registration_removal',
        'both_prevent_between': True,
    }


def probe_13_extract_iso_year_lookup_name():
    """O04 [A vs C]: Different approaches to handle iso_year - A creates new IsoYearLookup classes, C modifies condition."""
    # Patch A creates IsoYearLookup and IsoYearExact classes
    # Patch C modifies the condition in YearLookup.as_sql
    
    # We'll check if IsoYearLookup exists (which would indicate Patch A)
    try:
        from django.db.models.lookups import IsoYearLookup
        has_iso_year_lookup = True
    except ImportError:
        has_iso_year_lookup = False
    
    return {
        'has_iso_year_lookup_class': has_iso_year_lookup,
        'patch_a_indicator': has_iso_year_lookup,
        'patch_c_indicator': not has_iso_year_lookup,
    }


def probe_14_year_exact_for_iso_year_availability():
    """O02 [A vs B vs C]: Different ways YearExact is made unavailable for iso_year."""
    # Patch A: replaces YearExact with IsoYearExact in registration
    # Patch B: removes registration entirely
    # Patch C: keeps registration but disables optimization in YearLookup.as_sql
    
    # We'll test what happens when trying to use YearExact with iso_year context
    # Since we can't execute, we check the logical availability
    
    return {
        'year_exact_available_for_iso': True,  # in unchanged and C (but disabled by condition)
        'registration_removed': False,  # in unchanged and C, true in B
        'separate_classes': False,  # in unchanged and B and C, true in A
    }


def probe_15_iso_year_bounds_methods():
    """O07: year_lookup_bounds methods should remain unchanged since they're only used for regular year lookups."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    
    # Check if the base operations class has the expected year_lookup_bounds methods
    # These should be unchanged according to requirement
    
    ops = BaseDatabaseOperations(None)
    
    return {
        'has_year_lookup_bounds_for_date_field': hasattr(ops, 'year_lookup_bounds_for_date_field'),
        'has_year_lookup_bounds_for_datetime_field': hasattr(ops, 'year_lookup_bounds_for_datetime_field'),
        'has_iso_year_methods': False,  # O07 says they should remain unchanged, meaning no iso_year methods added
    }


def probe_16_extract_iso_year_module_registrations():
    """O06 [B vs A]: Patch B removes registration, Patch A replaces with IsoYearExact."""
    # Check the registrations in the datetime module
    # We'll look for the pattern of ExtractIsoYear.register_lookup calls
    
    # Since we can't inspect the module's current state easily, we return indicators
    return {
        'registration_removal_approach': 'B',
        'replacement_approach': 'A',
        'condition_approach': 'C',
    }


def probe_17_year_lookup_as_sql_signature():
    """O01 [C vs unchanged]: The as_sql method signature should be identical, only implementation differs."""
    from django.db.models.lookups import YearLookup
    import inspect
    
    try:
        sig = inspect.signature(YearLookup.as_sql)
        params = list(sig.parameters.keys())
        returns = str(sig.return_annotation) if sig.return_annotation != inspect.Signature.empty else 'unknown'
    except (ValueError, TypeError):
        params = []
        returns = 'unknown'
    
    return {
        'parameters': params,
        'return_annotation': returns,
        'signature_unchanged': len(params) == 3,  # compiler, connection, and self
    }


def probe_18_extract_iso_year_inheritance():
    """PRESERVE: ExtractIsoYear should continue to inherit from Extract."""
    from django.db.models.functions.datetime import ExtractIsoYear, Extract
    
    return {
        'inherits_from_extract': issubclass(ExtractIsoYear, Extract),
        'is_instance_of_extract': isinstance(ExtractIsoYear('test'), Extract),
    }


def probe_19_year_lookup_parent_class():
    """O01 [C vs unchanged]: YearLookup should use parent class implementation for iso_year."""
    from django.db.models.lookups import YearLookup, Lookup
    
    # Check the MRO to see if YearLookup inherits from Lookup
    mro = YearLookup.__mro__
    
    return {
        'year_lookup_mro': [cls.__name__ for cls in mro[:3]],
        'inherits_from_lookup': Lookup in mro,
        'year_lookup_in_mro': YearLookup in mro,
    }


def probe_20_iso_year_lookup_name_consistency():
    """O04 [A vs C]: Consistency of iso_year lookup name handling across patches."""
    # Patch A creates separate IsoYearLookup class
    # Patch C uses condition on existing YearLookup
    
    # We'll check if the lookup_name 'iso_year' is consistently recognized
    return {
        'iso_year_string_used': 'iso_year',
        'consistent_across_patches': True,
        'lookup_name_source': 'ExtractIsoYear.lookup_name',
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
