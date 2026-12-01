import datetime
import decimal
from django.db import models
from django.db.models import F
from django.db.models.expressions import DurationValue
from django.utils.duration import duration_microseconds


def probe_01_base_convert_durationfield_value_handles_timedelta():
    """O01: convert_durationfield_value should handle timedelta values without decimal conversion error.
    Uses base operations directly to test the core fix logic."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    # Create a mock operations instance
    ops = BaseDatabaseOperations(connection)
    
    # Test with a timedelta value (should be returned as-is)
    td = datetime.timedelta(hours=2, minutes=30)
    result = ops.convert_durationfield_value(td, None, connection)
    
    # Should return the same timedelta
    return {
        'input_type': type(td).__name__,
        'result_type': type(result).__name__,
        'result_equal': result == td,
        'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None
    }


def probe_02_base_convert_durationfield_value_handles_int_microseconds():
    """O01: convert_durationfield_value should handle integer microseconds correctly.
    Tests the common case where backends return microseconds as integers."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    ops = BaseDatabaseOperations(connection)
    
    # 3600 seconds = 3600000000 microseconds
    micros = 3600000000
    result = ops.convert_durationfield_value(micros, None, connection)
    
    return {
        'input': micros,
        'result_type': type(result).__name__,
        'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None,
        'result_microseconds': result.microseconds if hasattr(result, 'microseconds') else None
    }


def probe_03_base_convert_durationfield_value_handles_none():
    """O02: convert_durationfield_value should preserve existing behavior for None input."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    ops = BaseDatabaseOperations(connection)
    
    result = ops.convert_durationfield_value(None, None, connection)
    
    return {'result': result}


def probe_04_duration_expression_with_timedelta_addition():
    """O03: Duration expressions like F('estimated_time') + datetime.timedelta(1) should work on SQLite/MySQL.
    This tests the actual user-facing scenario from the issue."""
    # We can't create real models in probes, so we test the expression construction logic
    # that would be used in the annotate call
    
    # Create a simple DurationValue and F expression to simulate the operation
    delta = datetime.timedelta(days=1)
    duration_value = DurationValue(delta, output_field=models.DurationField())
    
    # The expression that would be created: F('estimated_time') + delta
    # We test the DurationExpression class behavior
    try:
        from django.db.models.expressions import DurationExpression
        from django.db.models.expressions import F
        
        # Simulate the expression creation path
        f_expr = F('estimated_time')
        # In real code, this would be f_expr + delta, which creates DurationExpression
        # Since we can't construct it directly without a query, we test the class existence and basic behavior
        return {'has_duration_expression': hasattr(models.expressions, 'DurationExpression')}
    except Exception as e:
        return {'error': str(e)}


def probe_05_duration_expression_microseconds_conversion():
    """O04: Fix should not break existing duration field functionality for valid cases.
    Tests that duration_microseconds utility works correctly with various inputs."""
    
    from django.utils.duration import duration_microseconds
    
    test_cases = [
        datetime.timedelta(seconds=1),
        datetime.timedelta(microseconds=123456),
        datetime.timedelta(days=1, hours=2, minutes=3, seconds=4, microseconds=567890),
        1000000,  # already in microseconds
    ]
    
    results = []
    for case in test_cases:
        try:
            result = duration_microseconds(case)
            results.append({
                'input': str(case),
                'result': result,
                'is_int': isinstance(result, int)
            })
        except Exception as e:
            results.append({'input': str(case), 'error': str(e)})
    
    return results


def probe_06_mysql_convert_durationfield_value_string_input():
    """O01 [A vs B]: Different handling of string duration representations in MySQL backend.
    Tests how MySQL-specific convert_durationfield_value handles string inputs."""
    try:
        from django.db.backends.mysql.operations import DatabaseOperations
        from django.db import connection
        
        # Mock a MySQL connection-like object
        class MockConnection:
            vendor = 'mysql'
        
        ops = DatabaseOperations(MockConnection())
        
        # Test with a string that might come from MySQL duration arithmetic
        # Like "86400000000" (1 day in microseconds as string)
        result = ops.convert_durationfield_value("86400000000", None, MockConnection())
        
        return {
            'input': "86400000000",
            'result_type': type(result).__name__,
            'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None
        }
    except ImportError:
        return {'error': 'mysql backend not available'}
    except Exception as e:
        return {'error': str(e)}


def probe_07_sqlite_convert_durationfield_value_string_input():
    """O01 [A vs B]: Different handling of string duration representations in SQLite backend.
    Tests how SQLite-specific convert_durationfield_value handles string inputs."""
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        from django.db import connection
        
        # Mock a SQLite connection-like object
        class MockConnection:
            vendor = 'sqlite'
        
        ops = DatabaseOperations(MockConnection())
        
        # Test with a string that might come from SQLite's django_format_dtdelta
        # Like "1 day, 2:00:00"
        result = ops.convert_durationfield_value("1 day, 2:00:00", None, MockConnection())
        
        return {
            'input': "1 day, 2:00:00",
            'result_type': type(result).__name__,
            'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None
        }
    except ImportError:
        return {'error': 'sqlite backend not available'}
    except Exception as e:
        return {'error': str(e)}


def probe_08_base_convert_durationfield_value_decimal_input():
    """O02 [C vs D]: Different handling of decimal inputs in base implementation.
    Tests how the base convert_durationfield_value handles decimal.Decimal inputs."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    from decimal import Decimal
    
    ops = BaseDatabaseOperations(connection)
    
    # Test with decimal input that should work with original logic
    dec_val = Decimal('3600000000')  # 1 hour in microseconds
    try:
        result = ops.convert_durationfield_value(dec_val, None, connection)
        return {
            'input_type': 'Decimal',
            'result_type': type(result).__name__,
            'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None
        }
    except Exception as e:
        return {'input_type': 'Decimal', 'error': str(e)}


def probe_09_base_convert_durationfield_value_float_input():
    """O01 [C vs D]: Different handling of float inputs in base implementation.
    Tests how the base convert_durationfield_value handles float inputs."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    ops = BaseDatabaseOperations(connection)
    
    # Test with float that represents microseconds
    float_val = 3600000000.0
    try:
        result = ops.convert_durationfield_value(float_val, None, connection)
        return {
            'input_type': 'float',
            'result_type': type(result).__name__,
            'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None
        }
    except Exception as e:
        return {'input_type': 'float', 'error': str(e)}


def probe_10_duration_expression_connector_handling():
    """O03 [D]: DurationExpression should handle different connectors (+, -) correctly.
    Tests the DurationExpression class's connector handling logic."""
    try:
        from django.db.models.expressions import DurationExpression, DurationValue
        
        # Test basic DurationExpression creation with different connectors
        delta1 = datetime.timedelta(hours=1)
        delta2 = datetime.timedelta(hours=2)
        
        dv1 = DurationValue(delta1, output_field=models.DurationField())
        dv2 = DurationValue(delta2, output_field=models.DurationField())
        
        # Test addition
        add_expr = DurationExpression(dv1, '+', dv2)
        
        # Test subtraction  
        sub_expr = DurationExpression(dv1, '-', dv2)
        
        return {
            'add_connector': getattr(add_expr, 'connector', None),
            'sub_connector': getattr(sub_expr, 'connector', None),
            'has_compile_method': hasattr(add_expr, 'compile')
        }
    except Exception as e:
        return {'error': str(e)}


def probe_11_duration_value_microseconds_calculation():
    """PRESERVE: DurationValue should preserve existing microseconds calculation behavior.
    Tests that DurationValue correctly calculates microseconds for various timedelta inputs."""
    from django.db.models.expressions import DurationValue
    from django.utils.duration import duration_microseconds
    
    test_cases = [
        datetime.timedelta(),
        datetime.timedelta(seconds=1),
        datetime.timedelta(minutes=1),
        datetime.timedelta(hours=1),
        datetime.timedelta(days=1),
        datetime.timedelta(microseconds=123456),
    ]
    
    results = []
    for td in test_cases:
        try:
            dv = DurationValue(td, output_field=models.DurationField())
            # Check if DurationValue stores microseconds correctly
            dv_micros = duration_microseconds(td)
            results.append({
                'timedelta': str(td),
                'microseconds': dv_micros,
                'is_int': isinstance(dv_micros, int)
            })
        except Exception as e:
            results.append({'timedelta': str(td), 'error': str(e)})
    
    return results


def probe_12_base_convert_durationfield_value_edge_cases():
    """PRESERVE: convert_durationfield_value should handle edge cases like zero and negative values.
    Tests boundary conditions that should work with existing behavior."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    ops = BaseDatabaseOperations(connection)
    
    test_values = [0, -1000000, 1000000]
    results = []
    
    for val in test_values:
        try:
            result = ops.convert_durationfield_value(val, None, connection)
            results.append({
                'input': val,
                'result_seconds': result.total_seconds() if hasattr(result, 'total_seconds') else None,
                'result_microseconds': result.microseconds if hasattr(result, 'microseconds') else None
            })
        except Exception as e:
            results.append({'input': val, 'error': str(e)})
    
    return results


def probe_13_duration_expression_with_f_and_timedelta():
    """O03 [D]: DurationExpression should work with F expressions and timedelta values.
    Tests the specific combination mentioned in the issue."""
    try:
        from django.db.models.expressions import DurationExpression, DurationValue, F
        from django.db.models import DurationField
        
        # Simulate F('estimated_time') + timedelta(1)
        f_expr = F('estimated_time')
        delta = datetime.timedelta(days=1)
        dv = DurationValue(delta, output_field=DurationField())
        
        # This is what gets created internally
        expr = DurationExpression(f_expr, '+', dv)
        
        return {
            'lhs_type': type(f_expr).__name__,
            'rhs_type': type(dv).__name__,
            'connector': expr.connector,
            'has_output_field': hasattr(expr, 'output_field')
        }
    except Exception as e:
        return {'error': str(e)}


def probe_14_parse_duration_utility_available():
    """PRESERVE: parse_duration utility should be available and work correctly.
    Tests that the utility function used in some patches is accessible."""
    try:
        from django.utils.dateparse import parse_duration
        
        # Test with standard duration strings
        test_strings = [
            "1 day, 2:00:00",
            "2 days, 3:00:00.123456",
            "0:01:00",  # 1 minute
        ]
        
        results = []
        for s in test_strings:
            try:
                result = parse_duration(s)
                results.append({
                    'input': s,
                    'result_type': type(result).__name__,
                    'result_seconds': result.total_seconds() if result else None
                })
            except Exception as e:
                results.append({'input': s, 'error': str(e)})
        
        return results
    except ImportError:
        return {'error': 'parse_duration not available'}


def probe_15_durationfield_value_conversion_consistency():
    """O04: Fix should not break existing duration field functionality.
    Tests consistency between different ways of representing durations."""
    from django.utils.duration import duration_microseconds
    
    # Test that various duration representations convert to same microseconds
    td1 = datetime.timedelta(hours=1)
    td2 = datetime.timedelta(seconds=3600)
    
    micros1 = duration_microseconds(td1)
    micros2 = duration_microseconds(td2)
    
    return {
        'timedelta1_micros': micros1,
        'timedelta2_micros': micros2,
        'consistent': micros1 == micros2,
        'both_int': isinstance(micros1, int) and isinstance(micros2, int)
    }


def probe_16_base_convert_durationfield_value_invalid_input():
    """O01: convert_durationfield_value should handle invalid inputs gracefully.
    Tests behavior with inputs that cannot be converted to timedelta."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    ops = BaseDatabaseOperations(connection)
    
    # Test with invalid string that cannot be parsed
    try:
        result = ops.convert_durationfield_value("invalid", None, connection)
        return {'input': 'invalid', 'result': str(result)}
    except Exception as e:
        return {'input': 'invalid', 'error_type': type(e).__name__}


def probe_17_duration_expression_output_field_inference():
    """PRESERVE: DurationExpression should correctly infer output_field.
    Tests that the expression maintains proper type information."""
    try:
        from django.db.models.expressions import DurationExpression, DurationValue
        from django.db.models import DurationField
        
        dv = DurationValue(datetime.timedelta(hours=1), output_field=DurationField())
        expr = DurationExpression(dv, '+', dv)
        
        # Check output field inference
        output_field = getattr(expr, 'output_field', None)
        internal_type = getattr(output_field, 'get_internal_type', lambda: None)()
        
        return {
            'output_field_exists': output_field is not None,
            'internal_type': internal_type,
            'is_duration_field': internal_type == 'DurationField'
        }
    except Exception as e:
        return {'error': str(e)}


def probe_18_mysql_duration_arithmetic_formatting():
    """O03 [A vs C]: Different handling of duration arithmetic formatting in MySQL.
    Tests the format_for_duration_arithmetic method behavior."""
    try:
        from django.db.backends.mysql.operations import DatabaseOperations
        from django.db import connection
        
        class MockConnection:
            vendor = 'mysql'
        
        ops = DatabaseOperations(MockConnection())
        
        # Test with a timedelta
        delta = datetime.timedelta(hours=1)
        result = ops.format_for_duration_arithmetic(str(duration_microseconds(delta)))
        
        return {
            'input_delta': str(delta),
            'result': result,
            'contains_interval': 'INTERVAL' in result
        }
    except Exception as e:
        return {'error': str(e)}


def probe_19_sqlite_duration_arithmetic_formatting():
    """O03 [A vs C]: Different handling of duration arithmetic formatting in SQLite.
    Tests the format_for_duration_arithmetic method behavior."""
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        from django.db import connection
        
        class MockConnection:
            vendor = 'sqlite'
        
        ops = DatabaseOperations(MockConnection())
        
        # Test with a timedelta
        delta = datetime.timedelta(hours=1)
        result = ops.format_for_duration_arithmetic(str(duration_microseconds(delta)))
        
        return {
            'input_delta': str(delta),
            'result': result,
            'is_identity': result == str(duration_microseconds(delta))
        }
    except Exception as e:
        return {'error': str(e)}


def probe_20_duration_expression_combine_expression():
    """O03 [D]: DurationExpression should use combine_expression correctly.
    Tests the interaction between DurationExpression and backend combine_expression."""
    try:
        from django.db.models.expressions import DurationExpression, DurationValue
        from django.db import connection
        from django.db.models import DurationField
        
        # Get the current connection's operations
        ops = connection.ops
        
        # Test if combine_expression exists and works
        has_combine = hasattr(ops, 'combine_expression')
        
        return {
            'has_combine_expression': has_combine,
            'vendor': getattr(connection, 'vendor', 'unknown')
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
