import json
from django.db import models
from django.db.models import Q
from django.db.models.lookups import In
from django.db.models.fields.json import JSONField, KeyTransform, compile_json_path


def probe_01_mysql_in_lookup():
    """O01: In lookup handles key transforms on JSONField correctly on MySQL.
    Tests basic functionality with single value.
    """
    # Simulate MySQL connection vendor
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('mysql')
    
    # Create a mock KeyTransform instance representing field__key
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    
    # Create In lookup for field__key__in=[0]
    in_lookup = In(key_transform, [0])
    
    # Try to process RHS - this should not crash and should use JSON_EXTRACT
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'vendor': conn.vendor}
    except Exception as e:
        return {'error': str(e), 'vendor': conn.vendor}


def probe_02_oracle_in_lookup():
    """O01: In lookup handles key transforms on JSONField correctly on Oracle.
    Tests basic functionality with single value.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('oracle')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    in_lookup = In(key_transform, [0])
    
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'vendor': conn.vendor}
    except Exception as e:
        return {'error': str(e), 'vendor': conn.vendor}


def probe_03_sqlite_in_lookup():
    """O01: In lookup handles key transforms on JSONField correctly on SQLite.
    Tests basic functionality with single value.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('sqlite')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    in_lookup = In(key_transform, [0])
    
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'vendor': conn.vendor}
    except Exception as e:
        return {'error': str(e), 'vendor': conn.vendor}


def probe_04_compile_json_path_basic():
    """O03: compile_json_path function generates correct JSON path for key transforms.
    Tests basic path compilation.
    """
    result = compile_json_path(['key'])
    return result


def probe_05_compile_json_path_nested():
    """O03: compile_json_path function generates correct JSON path for nested key transforms.
    Tests nested path compilation.
    """
    result = compile_json_path(['key', 'subkey'])
    return result


def probe_06_compile_json_path_numeric():
    """O03: compile_json_path function handles numeric keys correctly.
    Tests numeric key compilation.
    """
    result = compile_json_path(['0', '1'])
    return result


def probe_07_non_json_in_lookup():
    """PRESERVE: Existing __in lookups on non-JSON fields must continue to work unchanged.
    Tests that regular field __in works without JSON-specific logic.
    """
    # Simulate a regular field lookup (not JSON)
    class MockField:
        def get_internal_type(self):
            return 'CharField'
    
    field = MockField()
    in_lookup = In(field, ['a', 'b'])
    
    try:
        # This should work with standard In behavior
        rhs, params = in_lookup.process_rhs(None, None)
        return {'rhs': rhs, 'params': params, 'field_type': field.get_internal_type()}
    except Exception as e:
        return {'error': str(e), 'field_type': field.get_internal_type()}


def probe_08_json_exact_preserve():
    """PRESERVE: Existing JSON field lookups (JSONExact) must continue to work unchanged.
    Tests that JSONExact still works.
    """
    from django.db.models.fields.json import JSONExact
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    json_exact = JSONExact(lhs, 'value')
    
    try:
        # Should not crash
        result = json_exact.process_rhs(None, None)
        return {'processed': True}
    except Exception as e:
        return {'error': str(e)}


def probe_09_has_key_preserve():
    """PRESERVE: Existing JSON field lookups (HasKey) must continue to work unchanged.
    Tests that HasKey still works.
    """
    from django.db.models.fields.json import HasKey
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    has_key = HasKey(lhs, 'key')
    
    try:
        # Should not crash
        result = has_key.as_sql(None, None)
        return {'has_key_works': True}
    except Exception as e:
        return {'error': str(e)}


def probe_10_postgresql_in_lookup():
    """O08: Fix should not break existing functionality for PostgreSQL JSONField lookups.
    Tests that PostgreSQL vendor doesn't trigger JSON-specific In logic.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('postgresql')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    in_lookup = In(key_transform, [0])
    
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'vendor': conn.vendor}
    except Exception as e:
        return {'error': str(e), 'vendor': conn.vendor}


def probe_11_in_single_value_consistency():
    """O07: field__key__in=[value] should return same results as field__key=value for single-value cases.
    Tests the expected equivalence.
    """
    # This tests the logical equivalence by checking if the same SQL structure would be generated
    # for both cases (we can't execute queries here, but we can check the lookup setup)
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('mysql')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    
    # Exact lookup: field__key=value
    from django.db.models.fields.json import JSONExact
    exact_lookup = JSONExact(key_transform, 0)
    
    # In lookup: field__key__in=[0]
    in_lookup = In(key_transform, [0])
    
    try:
        exact_rhs, exact_params = exact_lookup.process_rhs(None, conn)
        in_rhs, in_params = in_lookup.process_rhs(None, conn)
        
        # Check if they produce similar patterns (both should involve JSON_EXTRACT for MySQL)
        return {
            'exact_rhs_contains_json_extract': 'JSON_EXTRACT' in str(exact_rhs),
            'in_rhs_contains_json_extract': 'JSON_EXTRACT' in str(in_rhs),
            'exact_params_count': len(exact_params) if isinstance(exact_params, (list, tuple)) else 0,
            'in_params_count': len(in_params) if isinstance(in_params, (list, tuple)) else 0,
        }
    except Exception as e:
        return {'error': str(e)}


def probe_12_in_multiple_values():
    """O06: Behavior should be consistent across MySQL, Oracle, and SQLite for multiple values.
    Tests __in with multiple values [0, 1, 2].
    """
    vendors = ['mysql', 'oracle', 'sqlite']
    results = {}
    
    for vendor in vendors:
        class MockConnection:
            def __init__(self, vendor):
                self.vendor = vendor
        
        conn = MockConnection(vendor)
        
        class MockLHS:
            pass
        
        lhs = MockLHS()
        key_transform = KeyTransform('key', lhs)
        in_lookup = In(key_transform, [0, 1, 2])
        
        try:
            rhs, params = in_lookup.process_rhs(None, conn)
            results[vendor] = {'rhs': str(rhs), 'param_count': len(params) if hasattr(params, '__len__') else 0}
        except Exception as e:
            results[vendor] = {'error': str(e)}
    
    return results


def probe_13_in_null_handling():
    """O01: In lookup handles key transforms correctly including null/None cases.
    Tests __in with None value.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('mysql')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    in_lookup = In(key_transform, [None])
    
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'contains_null': 'null' in str(params).lower()}
    except Exception as e:
        return {'error': str(e)}


def probe_14_in_empty_list():
    """O01: In lookup handles edge case of empty list [].
    Tests __in with empty list.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('mysql')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    in_lookup = In(key_transform, [])
    
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'param_count': len(params) if hasattr(params, '__len__') else 0}
    except Exception as e:
        return {'error': str(e)}


def probe_15_in_string_values():
    """O01: In lookup handles string values correctly in JSON context.
    Tests __in with string values.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('mysql')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    in_lookup = In(key_transform, ['test', 'value'])
    
    try:
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'rhs': rhs, 'params': params, 'param_count': len(params) if hasattr(params, '__len__') else 0}
    except Exception as e:
        return {'error': str(e)}


def probe_16_in_nested_key_transform():
    """O03: compile_json_path used correctly for nested key transforms in __in lookups.
    Tests nested key path compilation.
    """
    # Test that compile_json_path is used in the right context
    # We'll test the path generation for nested keys
    result = compile_json_path(['user', 'profile', 'age'])
    return result


def probe_17_in_json_field_registration():
    """O02: JSONField class supports __in lookups on key transforms by registering the lookup.
    Tests that KeyTransformIn is registered (if it exists).
    """
    # Check if KeyTransformIn is available in the module
    try:
        from django.db.models.fields.json import KeyTransformIn
        return {'has_KeyTransformIn': True}
    except ImportError:
        return {'has_KeyTransformIn': False}


def probe_18_in_lookup_subclass():
    """O01: In lookup subclassing behavior differences between patches.
    Tests the inheritance chain of KeyTransformIn.
    """
    try:
        from django.db.models.fields.json import KeyTransformIn
        # Check if it inherits from KeyTransformNumericLookupMixin (Patch B) or just lookups.In (Patches A,C,D)
        bases = KeyTransformIn.__bases__
        base_names = [base.__name__ for base in bases]
        return {'bases': base_names}
    except ImportError:
        return {'has_KeyTransformIn': False}


def probe_19_in_process_rhs_method():
    """O01: Differences in process_rhs implementation between patches.
    Tests whether process_rhs handles KeyTransform RHS correctly.
    """
    class MockConnection:
        def __init__(self, vendor):
            self.vendor = vendor
    
    conn = MockConnection('mysql')
    
    class MockLHS:
        pass
    
    lhs = MockLHS()
    key_transform = KeyTransform('key', lhs)
    
    # Test with KeyTransform as RHS (should bypass JSON processing)
    try:
        from django.db.models.fields.json import KeyTransformIn
        in_lookup = KeyTransformIn(key_transform, key_transform)
        # This should not crash and should handle KeyTransform RHS specially
        rhs, params = in_lookup.process_rhs(None, conn)
        return {'handles_keytransform_rhs': True}
    except ImportError:
        return {'has_KeyTransformIn': False}
    except Exception as e:
        return {'error_handling_keytransform_rhs': str(e)}


def probe_20_in_batch_processing():
    """O01: Differences in batch_process_rhs vs process_rhs usage (Patch C uses batch_process_rhs).
    Tests if batch_process_rhs method exists and is used.
    """
    try:
        from django.db.models.fields.json import KeyTransformIn
        has_batch_method = hasattr(KeyTransformIn, 'batch_process_rhs')
        return {'has_batch_process_rhs': has_batch_method}
    except ImportError:
        return {'has_KeyTransformIn': False}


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
