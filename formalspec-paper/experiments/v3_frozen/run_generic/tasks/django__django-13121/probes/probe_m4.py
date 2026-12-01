import datetime
import decimal
from unittest.mock import Mock, patch

def probe_01_convert_durationfield_value_handles_timedelta():
    """O01: convert_durationfield_value should handle timedelta input without raising decimal.InvalidOperation"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    # Create mock connection and operations
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with a timedelta value (should not raise decimal.InvalidOperation)
    td = datetime.timedelta(days=1, seconds=3600)
    try:
        result = ops.convert_durationfield_value(td, None, mock_connection)
        return type(result).__name__
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_02_convert_durationfield_value_handles_integer_microseconds():
    """O01: convert_durationfield_value should handle integer microseconds without raising decimal.InvalidOperation"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with integer representing microseconds (e.g., 86400000000 for 1 day)
    micros = 86400000000
    try:
        result = ops.convert_durationfield_value(micros, None, mock_connection)
        return type(result).__name__
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_03_convert_durationfield_value_preserves_decimal_behavior():
    """O02: convert_durationfield_value should preserve existing behavior for valid decimal-convertible values"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with string that can be converted to decimal (original working case)
    try:
        result = ops.convert_durationfield_value("123456789", None, mock_connection)
        # Should return a timedelta or similar; check if it's a valid duration representation
        return "success_with_string_input"
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_04_convert_durationfield_value_handles_none():
    """PRESERVE: convert_durationfield_value should handle None input gracefully"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    try:
        result = ops.convert_durationfield_value(None, None, mock_connection)
        return result is None
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_05_convert_durationfield_value_handles_zero():
    """PRESERVE: convert_durationfield_value should handle zero value correctly"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    try:
        result = ops.convert_durationfield_value(0, None, mock_connection)
        return type(result).__name__
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_06_duration_expression_mysql_works():
    """O03: Duration expressions like F('estimated_time') + datetime.timedelta(1) should work on MySQL"""
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    mock_connection.mysql_version = (8, 0, 0)
    mock_connection.mysql_is_mariadb = False
    ops = DatabaseOperations(mock_connection)
    
    # Check if the method exists and doesn't immediately fail
    try:
        # This tests the path that would be taken for duration arithmetic
        result = ops.format_for_duration_arithmetic("123456")
        return isinstance(result, str)
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_07_duration_expression_sqlite_works():
    """O03: Duration expressions like F('estimated_time') + datetime.timedelta(1) should work on SQLite"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = DatabaseOperations(mock_connection)
    
    try:
        # This tests the path that would be taken for duration arithmetic
        result = ops.combine_duration_expression('+', ['123', '456'])
        return isinstance(result, str)
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_08_duration_expression_mysql_date_interval():
    """PRESERVE: MySQL date_interval_sql should handle timedelta correctly"""
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    mock_connection.mysql_version = (8, 0, 0)
    mock_connection.mysql_is_mariadb = False
    ops = DatabaseOperations(mock_connection)
    
    try:
        td = datetime.timedelta(hours=1)
        result = ops.date_interval_sql(td)
        return "success" if isinstance(result, str) else f"wrong_type_{type(result)}"
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_09_duration_expression_sqlite_date_interval():
    """PRESERVE: SQLite date_interval_sql should handle timedelta correctly"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = DatabaseOperations(mock_connection)
    
    try:
        td = datetime.timedelta(hours=1)
        result = ops.date_interval_sql(td)
        return "success" if isinstance(result, str) else f"wrong_type_{type(result)}"
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_10_convert_durationfield_value_handles_float_microseconds():
    """O01: convert_durationfield_value should handle float microseconds without raising decimal.InvalidOperation"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with float representing microseconds
    micros = 86400000000.0
    try:
        result = ops.convert_durationfield_value(micros, None, mock_connection)
        return type(result).__name__
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_11_convert_durationfield_value_handles_decimal_microseconds():
    """O02: convert_durationfield_value should preserve behavior for decimal inputs"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    import decimal
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with decimal input (should work as before)
    dec_val = decimal.Decimal('123456789')
    try:
        result = ops.convert_durationfield_value(dec_val, None, mock_connection)
        return "success_with_decimal"
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_12_duration_expression_mysql_format_for_duration_arithmetic():
    """O03: MySQL format_for_duration_arithmetic should handle duration arithmetic correctly"""
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    mock_connection.mysql_version = (8, 0, 0)
    mock_connection.mysql_is_mariadb = False
    ops = DatabaseOperations(mock_connection)
    
    try:
        result = ops.format_for_duration_arithmetic("123456789")
        return result.startswith('INTERVAL ') and ' MICROSECOND' in result
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_13_duration_expression_sqlite_combine_duration_expression():
    """O03: SQLite combine_duration_expression should handle '+' connector correctly"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = DatabaseOperations(mock_connection)
    
    try:
        result = ops.combine_duration_expression('+', ['123', '456'])
        return 'django_format_dtdelta' in result and "'+'" in result
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_14_convert_durationfield_value_handles_negative_integer():
    """O01: convert_durationfield_value should handle negative integer microseconds"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with negative integer (representing negative timedelta)
    micros = -86400000000
    try:
        result = ops.convert_durationfield_value(micros, None, mock_connection)
        return type(result).__name__
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_15_convert_durationfield_value_handles_string_microseconds():
    """O02: convert_durationfield_value should preserve behavior for string microseconds"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with string that represents an integer
    try:
        result = ops.convert_durationfield_value("86400000000", None, mock_connection)
        return "success_with_string_microseconds"
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_16_duration_expression_mysql_subtract_temporals():
    """PRESERVE: MySQL subtract_temporals should work for DurationField arithmetic"""
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    mock_connection.mysql_version = (8, 0, 0)
    mock_connection.mysql_is_mariadb = False
    ops = DatabaseOperations(mock_connection)
    
    try:
        # Test with TimeField (similar path used for durations)
        lhs = ("col1", [])
        rhs = ("col2", [])
        result = ops.subtract_temporals('TimeField', lhs, rhs)
        return isinstance(result, tuple) and len(result) == 2
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_17_duration_expression_sqlite_subtract_temporals():
    """PRESERVE: SQLite subtract_temporals should work for DurationField arithmetic"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = DatabaseOperations(mock_connection)
    
    try:
        # Test with TimeField (similar path used for durations)
        lhs = ("col1", [])
        rhs = ("col2", [])
        result = ops.subtract_temporals('TimeField', lhs, rhs)
        return isinstance(result, tuple) and len(result) == 2
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_18_convert_durationfield_value_handles_large_integer():
    """O01: convert_durationfield_value should handle large integer microseconds without overflow"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    from django.db import connection
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = BaseDatabaseOperations(mock_connection)
    
    # Test with very large integer (exceeding typical int32 but within Python int range)
    large_micros = 10**15
    try:
        result = ops.convert_durationfield_value(large_micros, None, mock_connection)
        return type(result).__name__
    except decimal.InvalidOperation:
        return "decimal.InvalidOperation_raised"
    except OverflowError:
        return "OverflowError_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_19_duration_expression_mysql_get_db_converters():
    """O04: The fix should not break existing duration field functionality"""
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    from django.db.models import DurationField
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    mock_connection.mysql_version = (8, 0, 0)
    mock_connection.mysql_is_mariadb = False
    ops = DatabaseOperations(mock_connection)
    
    # Simulate getting converters for a DurationField
    try:
        # Create a mock expression with DurationField output
        mock_expr = Mock()
        mock_expr.output_field = DurationField()
        converters = ops.get_db_converters(mock_expr)
        # Should include base converters plus any duration-specific ones
        return len(converters)
    except Exception as e:
        return f"exception_{type(e).__name__}"

def probe_20_duration_expression_sqlite_get_db_converters():
    """O04: The fix should not break existing duration field functionality for SQLite"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db import connection
    from django.db.models import DurationField
    
    mock_connection = Mock()
    mock_connection.features = Mock()
    mock_connection.features.supports_microsecond_precision = True
    ops = DatabaseOperations(mock_connection)
    
    try:
        # Create a mock expression with DurationField output
        mock_expr = Mock()
        mock_expr.output_field = DurationField()
        converters = ops.get_db_converters(mock_expr)
        return len(converters)
    except Exception as e:
        return f"exception_{type(e).__name__}"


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
