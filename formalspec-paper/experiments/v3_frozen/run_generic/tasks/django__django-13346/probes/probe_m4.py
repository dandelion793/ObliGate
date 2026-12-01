import json
from django.db import models
from django.db.models import Q
from django.db.models.fields.json import JSONField, compile_json_path
from django.db.models.lookups import In
from django.test import TestCase


def probe_01_in_lookup_handles_json_key_transforms():
    """O01: The `In` lookup in `django/db/models/lookups.py` should handle key transforms on JSONField correctly when used with database backends that support JSON fields (MySQL, Oracle, and SQLite)."""
    # Simulate the In lookup being applied to a KeyTransform
    # We can't instantiate real DB connections here, but we can check if the lookup
    # has the expected behavior for JSON key transforms by inspecting its structure
    # and whether it would delegate appropriately
    from django.db.models.lookups import In
    from django.db.models.fields.json import KeyTransform
    
    # Create a mock field and transform chain
    class MockField:
        def get_internal_type(self):
            return 'JSONField'
    
    class MockKeyTransform(KeyTransform):
        def __init__(self, key_name, lhs=None):
            self.key_name = str(key_name)
            self.lhs = lhs or MockField()
    
    # Create an In lookup with a KeyTransform as lhs
    transform = MockKeyTransform('key')
    lookup = In(transform, [1, 2, 3])
    
    # Return observable properties that indicate JSON-aware handling
    return {
        'has_json_handling': hasattr(lookup, 'as_mysql') or hasattr(lookup, 'as_oracle') or hasattr(lookup, 'as_sqlite'),
        'lhs_is_keytransform': isinstance(lookup.lhs, KeyTransform),
        'rhs': lookup.rhs,
    }


def probe_02_jsonfield_supports_key_in_lookup():
    """O02: The `JSONField` class in `django/db/models/fields/json.py` should support `__in` lookups on key transforms (e.g., `field__key__in`) by properly generating SQL that extracts the JSON path and applies the IN condition."""
    # Check if JSONField registers or supports __in lookup on key transforms
    # We can inspect the registered lookups and see if In is handled
    from django.db.models.fields.json import JSONField
    
    # Get all registered lookups for JSONField
    lookups = []
    for cls in JSONField.__dict__.get('_lookups', {}).values():
        lookups.append(cls.__name__)
    
    # Also check if In lookup is specifically handled in JSONField's as_* methods
    # We'll simulate what would happen in as_mysql for a key__in scenario
    return {
        'registered_lookups': sorted(lookups),
        'has_in_lookup': 'In' in lookups or any('in' in name.lower() for name in lookups),
    }


def probe_03_compile_json_path_used_in_in_lookup():
    """O03: The `compile_json_path` function in `django/db/models/fields/json.py` should be used to generate the correct JSON path for key transforms in `__in` lookups, similar to how it's used in other JSON lookups like `JSONExact`."""
    # Test compile_json_path directly with various key transform scenarios
    # This verifies the function exists and behaves as expected
    from django.db.models.fields.json import compile_json_path
    
    # Test cases from the existing usage patterns
    test_cases = [
        (['key'], '$."key"'),
        (['0'], '$[0]'),
        (['key', '0'], '$."key"[0]'),
        (['nested', 'key', '0'], '$."nested"."key"[0]'),
        ([], '$'),
    ]
    
    results = {}
    for keys, expected in test_cases:
        try:
            result = compile_json_path(keys)
            results[str(keys)] = {'result': result, 'expected': expected, 'matches': result == expected}
        except Exception as e:
            results[str(keys)] = {'error': str(e)}
    
    return results


def probe_04_non_json_in_lookup_unchanged():
    """PRESERVE: Existing `__in` lookups on non-JSON fields must continue to work unchanged."""
    # Test In lookup on a regular CharField to ensure it still works
    from django.db.models.lookups import In
    
    class MockCharField:
        def get_internal_type(self):
            return 'CharField'
    
    # Create In lookup on non-JSON field
    field = MockCharField()
    lookup = In(field, ['a', 'b', 'c'])
    
    return {
        'field_type': field.get_internal_type(),
        'rhs_type': type(lookup.rhs).__name__,
        'rhs_length': len(lookup.rhs),
    }


def probe_05_existing_json_lookups_unchanged():
    """PRESERVE: Existing JSON field lookups (`DataContains`, `ContainedBy`, `HasKey`, `HasKeys`, `HasAnyKeys`, `JSONExact`) must continue to work unchanged."""
    # Check that the existing JSON lookups are still available and have expected attributes
    from django.db.models.fields.json import DataContains, ContainedBy, HasKey, HasKeys, HasAnyKeys, JSONExact
    
    lookups = [
        ('DataContains', DataContains),
        ('ContainedBy', ContainedBy),
        ('HasKey', HasKey),
        ('HasKeys', HasKeys),
        ('HasAnyKeys', HasAnyKeys),
        ('JSONExact', JSONExact),
    ]
    
    results = {}
    for name, cls in lookups:
        try:
            # Check basic attributes exist
            results[name] = {
                'lookup_name': getattr(cls, 'lookup_name', None),
                'has_as_sql': hasattr(cls, 'as_sql'),
                'has_as_mysql': hasattr(cls, 'as_mysql'),
                'has_as_oracle': hasattr(cls, 'as_oracle'),
                'has_as_sqlite': hasattr(cls, 'as_sqlite'),
            }
        except Exception as e:
            results[name] = {'error': str(e)}
    
    return results


def probe_06_consistent_across_backends():
    """O06: The behavior should be consistent across MySQL, Oracle, and SQLite database backends as mentioned in the issue description."""
    # Check that the JSONField has consistent backend-specific methods
    from django.db.models.fields.json import JSONField
    
    # Look for backend-specific method patterns
    methods = [m for m in dir(JSONField) if m.startswith('as_')]
    
    # Check for presence of mysql/oracle/sqlite methods in key classes
    backend_methods = {}
    for cls_name in ['DataContains', 'HasKey', 'JSONExact']:
        try:
            cls = getattr(__import__('django.db.models.fields.json', fromlist=[cls_name]), cls_name)
            backend_methods[cls_name] = {
                'has_mysql': hasattr(cls, 'as_mysql'),
                'has_oracle': hasattr(cls, 'as_oracle'),
                'has_sqlite': hasattr(cls, 'as_sqlite'),
            }
        except (ImportError, AttributeError):
            backend_methods[cls_name] = {'error': 'not found'}
    
    return {
        'jsonfield_methods': methods,
        'backend_methods_by_class': backend_methods,
    }


def probe_07_single_value_in_equals_exact():
    """O07: When using `field__key__in=[value]` on a JSONField, it should return the same results as `field__key=value` for single-value cases, as expected by the user."""
    # Test the equivalence of field__key__in=[val] and field__key=val
    # We'll check the SQL generation patterns that would make them equivalent
    from django.db.models.fields.json import KeyTransform, JSONExact
    from django.db.models.lookups import In
    
    # Simulate both lookups
    class MockField:
        def get_internal_type(self):
            return 'JSONField'
    
    transform = KeyTransform('key', MockField())
    
    # Exact lookup: field__key=val
    exact_lookup = JSONExact(transform, 42)
    
    # In lookup: field__key__in=[val]
    in_lookup = In(transform, [42])
    
    return {
        'exact_rhs': exact_lookup.rhs,
        'in_rhs': in_lookup.rhs,
        'in_rhs_length': len(in_lookup.rhs) if hasattr(in_lookup.rhs, '__len__') else None,
        'both_rhs_equal': exact_lookup.rhs == in_lookup.rhs[0] if hasattr(in_lookup.rhs, '__getitem__') else False,
    }


def probe_08_postgresql_json_in_not_broken():
    """O08: The fix should not break existing functionality for PostgreSQL JSONField lookups, which already have native support for JSON operations."""
    # Check that PostgreSQL-specific JSON lookups still exist and have expected attributes
    # Since we can't import postgres-specific modules without Django settings,
    # we'll check for patterns that indicate PostgreSQL compatibility
    from django.db.models.fields.json import JSONField
    
    # Look for PostgreSQL-specific methods or attributes
    pg_attrs = []
    for attr in dir(JSONField):
        if 'postgres' in attr.lower() or 'pg' in attr.lower():
            pg_attrs.append(attr)
    
    # Also check if JSONField has postgres_operator attributes in its transforms
    from django.db.models.fields.json import KeyTransform
    key_transform_attrs = [attr for attr in dir(KeyTransform) if 'postgres' in attr.lower()]
    
    return {
        'pg_attributes_in_jsonfield': pg_attrs,
        'pg_attributes_in_keytransform': key_transform_attrs,
        'has_postgres_operator': hasattr(KeyTransform, 'postgres_operator'),
    }


def probe_09_keytransform_preprocess_lhs_returns_path():
    """O03: The `compile_json_path` function in `django/db/models/fields/json.py` should be used to generate the correct JSON path for key transforms in `__in` lookups..."""
    # Test KeyTransform.preprocess_lhs to see if it uses compile_json_path
    from django.db.models.fields.json import KeyTransform
    
    class MockField:
        def get_internal_type(self):
            return 'JSONField'
    
    # Create a nested key transform: field__a__b__c
    transform_c = KeyTransform('c', None)
    transform_b = KeyTransform('b', transform_c)
    transform_a = KeyTransform('a', transform_b)
    
    # Mock a compiler and connection
    class MockCompiler:
        def compile(self, expr):
            return 'mock_sql', []
    
    class MockConnection:
        vendor = 'mysql'
    
    # Try to call preprocess_lhs - this will fail without proper setup,
    # so we'll check if the method exists and what it expects
    return {
        'has_preprocess_lhs': hasattr(KeyTransform, 'preprocess_lhs'),
        'preprocess_lhs_signature': str(KeyTransform.preprocess_lhs.__code__.co_varnames[:3]) if hasattr(KeyTransform.preprocess_lhs, '__code__') else 'unknown',
    }


def probe_10_jsonfield_register_lookup_in():
    """O02: The `JSONField` class in `django/db/models/fields/json.py` should support `__in` lookups on key transforms..."""
    # Check if JSONField has registered In lookup
    from django.db.models.fields.json import JSONField
    
    # Get the _lookups dictionary
    lookups_dict = getattr(JSONField, '_lookups', {})
    
    # Check for 'in' lookup
    in_lookup_found = False
    for key, value in lookups_dict.items():
        if key == 'in' or key.endswith('__in'):
            in_lookup_found = True
            break
    
    return {
        'lookups_dict_keys': list(lookups_dict.keys()),
        'in_lookup_registered': in_lookup_found,
        'total_lookups': len(lookups_dict),
    }


def probe_11_empty_in_list_handling():
    """O07: When using `field__key__in=[value]` on a JSONField, it should return the same results as `field__key=value` for single-value cases... (edge case: empty list)"""
    # Test behavior with empty list for __in
    from django.db.models.lookups import In
    
    class MockField:
        def get_internal_type(self):
            return 'JSONField'
    
    transform = type('MockKeyTransform', (), {'lhs': MockField(), 'key_name': 'key'})()
    
    # Empty list case
    try:
        empty_lookup = In(transform, [])
        empty_result = {
            'empty_rhs': empty_lookup.rhs,
            'empty_rhs_len': len(empty_lookup.rhs),
        }
    except Exception as e:
        empty_result = {'error': str(e)}
    
    return {'empty_in_list': empty_result}


def probe_12_nested_key_transforms_in_path():
    """O03: The `compile_json_path` function... should be used to generate the correct JSON path for key transforms in `__in` lookups..."""
    # Test compile_json_path with nested keys including numbers and strings
    from django.db.models.fields.json import compile_json_path
    
    test_cases = [
        (['user', 'profile', 'age'], '$."user"."profile"."age"'),
        (['data', '0', 'name'], '$."data"[0]."name"'),
        (['items', '1', 'details', '0'], '$."items"[1]."details"[0]'),
        (['root', 'nested', '0', 'deep'], '$."root"."nested"[0]."deep"'),
    ]
    
    results = {}
    for keys, expected in test_cases:
        try:
            result = compile_json_path(keys)
            results[str(keys)] = {
                'result': result,
                'expected': expected,
                'correct': result == expected,
            }
        except Exception as e:
            results[str(keys)] = {'error': str(e)}
    
    return results


def probe_13_jsonfield_get_transform_returns_keytransform():
    """O02: The `JSONField` class... should support `__in` lookups on key transforms..."""
    # Test JSONField.get_transform method
    from django.db.models.fields.json import JSONField
    
    # Create a JSONField instance
    field = JSONField()
    
    # Test get_transform with various names
    transforms = {}
    for name in ['key', '0', 'nested__key', '']:
        try:
            transform = field.get_transform(name)
            transforms[name] = {
                'transform_type': type(transform).__name__ if transform else None,
                'has_preprocess_lhs': hasattr(transform, 'preprocess_lhs') if transform else False,
            }
        except Exception as e:
            transforms[name] = {'error': str(e)}
    
    return transforms


def probe_14_in_lookup_process_rhs_for_json():
    """O01: The `In` lookup... should handle key transforms on JSONField correctly..."""
    # Check if In lookup has JSON-specific process_rhs behavior
    from django.db.models.lookups import In
    
    # Get the process_rhs method
    process_rhs = getattr(In, 'process_rhs', None)
    
    return {
        'has_process_rhs': process_rhs is not None,
        'process_rhs_type': type(process_rhs).__name__ if process_rhs else None,
        'process_rhs_is_bound': hasattr(process_rhs, '__func__') if process_rhs else False,
    }


def probe_15_json_exact_vs_in_equivalence():
    """O07: When using `field__key__in=[value]` on a JSONField, it should return the same results as `field__key=value` for single-value cases..."""
    # Compare JSONExact and In lookup structures for equivalence
    from django.db.models.fields.json import JSONExact
    from django.db.models.lookups import In
    
    class MockField:
        def get_internal_type(self):
            return 'JSONField'
    
    # Create transforms
    transform = type('MockKeyTransform', (), {'lhs': MockField(), 'key_name': 'test'})()
    
    # Create both lookups
    exact = JSONExact(transform, 'test_value')
    in_lookup = In(transform, ['test_value'])
    
    return {
        'exact_lookup_type': type(exact).__name__,
        'in_lookup_type': type(in_lookup).__name__,
        'exact_has_process_rhs': hasattr(exact, 'process_rhs'),
        'in_has_process_rhs': hasattr(in_lookup, 'process_rhs'),
        'exact_rhs': getattr(exact, 'rhs', None),
        'in_rhs': getattr(in_lookup, 'rhs', None),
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
