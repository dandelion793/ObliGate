import datetime
import re
from unittest.mock import patch, MagicMock

def probe_01_mysql_convert_field_to_tz_utc_hardcoded():
    """O01: _convert_field_to_tz should use database-specific TIME_ZONE instead of hardcoded 'UTC'
    Unchanged code uses 'UTC' as source timezone in CONVERT_TZ. This probe observes the generated SQL.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    # Mock connection with specific timezone
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'Europe/Paris'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    # Simulate USE_TZ=True
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/London')
    
    return sql

def probe_02_mysql_datetime_cast_date_sql_passes_db_tz():
    """O02: datetime_cast_date_sql should pass database-specific TIME_ZONE to _convert_field_to_tz
    This probe observes whether the tzname parameter passed to _convert_field_to_tz comes from DB config.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    # Mock connection with specific timezone
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'America/New_York'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    # Mock _convert_field_to_tz to capture what tzname it receives
    captured_tz = []
    original_convert = ops._convert_field_to_tz
    def capturing_convert(field_name, tzname):
        captured_tz.append(tzname)
        return original_convert(field_name, tzname)
    ops._convert_field_to_tz = capturing_convert
    
    with patch('django.conf.settings.USE_TZ', True):
        ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
    
    return captured_tz[0] if captured_tz else None

def probe_03_mysql_no_convert_tz_when_equal():
    """O09: When database-specific TIME_ZONE equals global TIME_ZONE, avoid CONVERT_TZ
    O01 [A vs C]: Patch A adds equality check and returns field_name unchanged; Patch C does same but with different condition.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'Europe/Paris'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
    
    return sql

def probe_04_mysql_fallback_to_global_tz():
    """O10: Preserve behavior for databases without TIME_ZONE setting (fall back to global TIME_ZONE)
    PRESERVE: This tests the fallback behavior that must remain unchanged.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    # Mock connection without timezone_name (simulating missing DB TIME_ZONE)
    mock_connection = MagicMock()
    mock_connection.timezone_name = None
    mock_connection.settings_dict = {'TIME_ZONE': 'UTC'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
    
    return sql

def probe_05_mysql_use_tz_false_no_conversion():
    """O11: Preserve behavior for USE_TZ=False (no timezone conversion)
    PRESERVE: This tests that when USE_TZ is False, no conversion happens.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'Europe/Paris'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', False):
        sql = ops._convert_field_to_tz('my_field', 'Europe/London')
    
    return sql

def probe_06_oracle_convert_field_to_tz_db_tz():
    """O07: _convert_field_to_tz in oracle should use database-specific TIME_ZONE
    This probe observes the generated Oracle SQL expression.
    """
    try:
        from django.db.backends.oracle.operations import DatabaseOperations
        from django.conf import settings
        import django.db.backends.oracle.operations as oracle_ops
        
        # Mock connection
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'America/Chicago'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        # Mock _tzname_re to avoid regex errors
        with patch.object(oracle_ops, '_tzname_re') as mock_re:
            mock_re.match.return_value = True
            
            with patch('django.conf.settings.USE_TZ', True):
                sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "oracle_not_available"

def probe_07_sqlite_datetime_cast_date_db_tz():
    """O05: _convert_field_to_tz in sqlite should use database-specific TIME_ZONE
    Since sqlite operations are more complex, this probes the datetime_cast_date_sql output.
    """
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        from django.conf import settings
        
        # Mock connection
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'Asia/Tokyo'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch('django.conf.settings.USE_TZ', True):
            sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "sqlite_not_available"

def probe_08_mysql_datetime_extract_sql_passes_db_tz():
    """O04: datetime_extract_sql should pass database-specific TIME_ZONE to _convert_field_to_tz
    This probe observes what timezone is passed to _convert_field_to_tz.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'Australia/Sydney'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    captured_tz = []
    original_convert = ops._convert_field_to_tz
    def capturing_convert(field_name, tzname):
        captured_tz.append(tzname)
        return original_convert(field_name, tzname)
    ops._convert_field_to_tz = capturing_convert
    
    with patch('django.conf.settings.USE_TZ', True):
        ops.datetime_extract_sql('year', 'my_field', 'Europe/Paris')
    
    return captured_tz[0] if captured_tz else None

def probe_09_mysql_datetime_cast_time_sql_passes_db_tz():
    """O03: datetime_cast_time_sql should pass database-specific TIME_ZONE to _convert_field_to_tz
    O03 [A vs C]: Patch A and C handle the equality case differently - A checks db_timezone == tzname, C checks db_tzname != tzname.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    from django.db import connection
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'Europe/Berlin'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    captured_tz = []
    original_convert = ops._convert_field_to_tz
    def capturing_convert(field_name, tzname):
        captured_tz.append(tzname)
        return original_convert(field_name, tzname)
    ops._convert_field_to_tz = capturing_convert
    
    with patch('django.conf.settings.USE_TZ', True):
        ops.datetime_cast_time_sql('my_field', 'Europe/Paris')
    
    return captured_tz[0] if captured_tz else None

def probe_10_oracle_datetime_cast_date_sql_passes_db_tz():
    """O08: datetime_cast_date_sql in oracle should pass database-specific TIME_ZONE to _convert_field_to_tz
    This probe observes the SQL generated by datetime_cast_date_sql.
    """
    try:
        from django.db.backends.oracle.operations import DatabaseOperations
        from django.conf import settings
        import django.db.backends.oracle.operations as oracle_ops
        
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'Pacific/Auckland'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch.object(oracle_ops, '_tzname_re') as mock_re:
            mock_re.match.return_value = True
            
            with patch('django.conf.settings.USE_TZ', True):
                sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "oracle_not_available"

def probe_11_sqlite_datetime_cast_date_with_db_tz():
    """O06: datetime_cast_date_sql in sqlite should pass database-specific TIME_ZONE to _convert_tzname_to_sql
    This probe observes the SQL generated by datetime_cast_date_sql.
    """
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        from django.conf import settings
        
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'America/Denver'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch('django.conf.settings.USE_TZ', True):
            sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "sqlite_not_available"

def probe_12_mysql_convert_field_to_tz_empty_db_tz():
    """O10 [A vs B vs C]: Different patches handle missing DB TIME_ZONE differently
    Patch A uses self.connection.timezone_name (could be None), Patch B uses settings_dict.get('TIME_ZONE'), Patch C uses timezone_name with 'and' guard.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    # Mock connection with None timezone_name (like Patch A/C would see)
    mock_connection = MagicMock()
    mock_connection.timezone_name = None
    mock_connection.settings_dict = {'TIME_ZONE': 'UTC'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
    
    return sql

def probe_13_mysql_convert_field_to_tz_none_db_tz():
    """O01 [B vs A/C]: Patch B uses settings_dict.get('TIME_ZONE') which falls back to 'UTC', while A/C use timezone_name which could be None
    This tests behavior when timezone_name is None but settings_dict has TIME_ZONE.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = None
    mock_connection.settings_dict = {'TIME_ZONE': 'America/Los_Angeles'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
    
    return sql

def probe_14_oracle_convert_field_to_tz_utc_handling():
    """O07 [A vs B]: Patch A handles UTC specially for Oracle ('0:00'), Patch B uses db_tz directly
    This probe observes how UTC is represented in the Oracle SQL.
    """
    try:
        from django.db.backends.oracle.operations import DatabaseOperations
        from django.conf import settings
        import django.db.backends.oracle.operations as oracle_ops
        
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'UTC'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch.object(oracle_ops, '_tzname_re') as mock_re:
            mock_re.match.return_value = True
            
            with patch('django.conf.settings.USE_TZ', True):
                sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "oracle_not_available"

def probe_15_mysql_convert_field_to_tz_same_timezone_optimization():
    """O09 [A vs C]: Both patches optimize for same timezone, but A uses 'if db_timezone == tzname', C uses 'if db_tzname and db_tzname != tzname'
    This tests the edge case where db_tzname is empty string or falsy.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = ''  # empty string - falsy but not None
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
    
    return sql

def probe_16_sqlite_datetime_parse_db_tz_handling():
    """O05 [B vs D]: Patch B modifies sqlite functions to take 3 args, Patch D replaces with new functions
    This probe attempts to observe the function signature or behavior difference.
    Since we can't call private functions directly, we observe the SQL generation.
    """
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        from django.conf import settings
        
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'Europe/Moscow'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch('django.conf.settings.USE_TZ', True):
            sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
        
        # Count commas to infer number of arguments in the SQL function call
        if 'django_datetime_cast_date' in sql:
            arg_count = sql.count(',') + 1
            return f"args_{arg_count}"
        return "no_function_call"
    except ImportError:
        return "sqlite_not_available"

def probe_17_mysql_datetime_cast_date_sql_output_format():
    """O02 [A vs B vs C]: Different patches generate different SQL for datetime_cast_date_sql
    Patch A: uses connection.timezone_name, Patch B: uses settings_dict.get, Patch C: uses timezone_name with guard
    This probes the actual SQL output format.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = 'Europe/Amsterdam'
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
    
    return sql

def probe_18_oracle_datetime_cast_date_sql_output_format():
    """O08 [A vs B vs C]: Different patches generate different Oracle SQL
    This probes the actual SQL output format for Oracle datetime_cast_date_sql.
    """
    try:
        from django.db.backends.oracle.operations import DatabaseOperations
        from django.conf import settings
        import django.db.backends.oracle.operations as oracle_ops
        
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'Europe/Helsinki'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch.object(oracle_ops, '_tzname_re') as mock_re:
            mock_re.match.return_value = True
            
            with patch('django.conf.settings.USE_TZ', True):
                sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "oracle_not_available"

def probe_19_mysql_convert_field_to_tz_none_tzname():
    """O01 [A vs C]: Patch A uses timezone_name directly, Patch C uses 'if db_tzname and db_tzname != tzname'
    This tests behavior when timezone_name is None.
    """
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    mock_connection = MagicMock()
    mock_connection.timezone_name = None
    mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
    
    ops = DatabaseOperations()
    ops.connection = mock_connection
    
    with patch('django.conf.settings.USE_TZ', True):
        sql = ops._convert_field_to_tz('my_field', 'Europe/Paris')
    
    return sql

def probe_20_sqlite_datetime_cast_date_fallback_behavior():
    """PRESERVE: Test that sqlite datetime_cast_date_sql still works when USE_TZ=False
    This ensures existing behavior is preserved for sqlite when timezone handling is disabled.
    """
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        from django.conf import settings
        
        mock_connection = MagicMock()
        mock_connection.timezone_name = 'Europe/Paris'
        mock_connection.settings_dict = {'TIME_ZONE': 'Europe/Paris'}
        
        ops = DatabaseOperations()
        ops.connection = mock_connection
        
        with patch('django.conf.settings.USE_TZ', False):
            sql = ops.datetime_cast_date_sql('my_field', 'Europe/Paris')
        
        return sql
    except ImportError:
        return "sqlite_not_available"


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
