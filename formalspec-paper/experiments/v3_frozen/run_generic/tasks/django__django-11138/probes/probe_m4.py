def probe_01_mysql_convert_field_to_tz_uses_db_timezone():
    """O01: _convert_field_to_tz in mysql/operations.py should use database-specific TIME_ZONE instead of hardcoded 'UTC'"""
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    # Mock a connection with database-specific TIME_ZONE
    class MockConnection:
        def __init__(self, timezone):
            self.timezone = timezone
    
    # Create operations instance
    ops = DatabaseOperations()
    
    # Test with database-specific timezone
    field_name = "my_datetime_field"
    db_timezone = "Europe/Paris"
    
    # We need to test the method behavior - but since we can't easily mock settings.USE_TZ
    # and the method is internal, we'll check what SQL it would generate
    # by temporarily patching the method to capture behavior
    original_method = ops._convert_field_to_tz
    
    # Since we can't modify settings in probe, we'll test the logic structure
    # The key observation is whether the method uses 'UTC' or database timezone
    # We'll check the source code pattern by examining the method's source
    import inspect
    source = inspect.getsource(original_method)
    
    # Look for hardcoded 'UTC' string in the method
    has_hardcoded_utc = "'UTC'" in source or '"UTC"' in source
    
    return {
        'has_hardcoded_utc': has_hardcoded_utc,
        'method_source_contains_utc': 'UTC' in source,
        'method_signature': str(inspect.signature(original_method))
    }


def probe_02_mysql_datetime_cast_date_sql_passes_db_timezone():
    """O02: datetime_cast_date_sql should pass database-specific TIME_ZONE to _convert_field_to_tz"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_cast_date_sql
    
    # Check if the method signature includes tzname parameter
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    # Check if it calls _convert_field_to_tz with tzname
    source = inspect.getsource(method)
    calls_convert_field = '_convert_field_to_tz' in source
    passes_tzname_param = 'tzname' in source or 'timezone' in source
    
    return {
        'has_tzname_param': 'tzname' in params,
        'calls_convert_field_to_tz': calls_convert_field,
        'passes_tzname_to_convert': passes_tzname_param,
        'method_source': source[:200] + '...' if len(source) > 200 else source
    }


def probe_03_mysql_datetime_cast_time_sql_passes_db_timezone():
    """O03: datetime_cast_time_sql should pass database-specific TIME_ZONE to _convert_field_to_tz"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_cast_time_sql
    
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    source = inspect.getsource(method)
    calls_convert_field = '_convert_field_to_tz' in source
    
    return {
        'has_tzname_param': 'tzname' in params,
        'calls_convert_field_to_tz': calls_convert_field,
        'method_has_tzname_in_call': 'tzname' in source,
        'signature_params': params
    }


def probe_04_mysql_datetime_extract_sql_passes_db_timezone():
    """O04: datetime_extract_sql should pass database-specific TIME_ZONE to _convert_field_to_tz"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_extract_sql
    
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    source = inspect.getsource(method)
    calls_convert_field = '_convert_field_to_tz' in source
    
    return {
        'has_tzname_param': 'tzname' in params,
        'calls_convert_field_to_tz': calls_convert_field,
        'signature_params': params,
        'source_length': len(source)
    }


def probe_05_sqlite_convert_field_to_tz_uses_db_timezone():
    """O05: _convert_field_to_tz in sqlite3/operations.py should use database-specific TIME_ZONE"""
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations as SqliteOperations
        import inspect
        
        ops = SqliteOperations()
        method = ops._convert_field_to_tz
        
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        source = inspect.getsource(method)
        
        return {
            'has_tzname_param': 'tzname' in params,
            'method_exists': True,
            'source_contains_timezone': 'timezone' in source.lower(),
            'signature': str(sig)
        }
    except ImportError:
        return {'method_exists': False, 'error': 'sqlite3 operations not available'}


def probe_06_sqlite_datetime_cast_date_sql_passes_db_timezone():
    """O06: datetime_cast_date_sql in sqlite3/operations.py should pass database-specific TIME_ZONE to _convert_tzname_to_sql"""
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations as SqliteOperations
        import inspect
        
        ops = SqliteOperations()
        method = ops.datetime_cast_date_sql
        
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        source = inspect.getsource(method)
        
        return {
            'has_tzname_param': 'tzname' in params,
            'method_exists': True,
            'calls_convert_tzname_to_sql': '_convert_tzname_to_sql' in source,
            'signature_params': params
        }
    except ImportError:
        return {'method_exists': False, 'error': 'sqlite3 operations not available'}


def probe_07_oracle_convert_field_to_tz_uses_db_timezone():
    """O07: _convert_field_to_tz in oracle/operations.py should use database-specific TIME_ZONE"""
    try:
        from django.db.backends.oracle.operations import DatabaseOperations as OracleOperations
        import inspect
        
        # Since oracle may not be available, we'll try to import safely
        ops = OracleOperations()
        method = getattr(ops, '_convert_field_to_tz', None)
        
        if method is None:
            return {'method_exists': False, 'error': '_convert_field_to_tz not found'}
        
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        source = inspect.getsource(method)
        
        return {
            'has_tzname_param': 'tzname' in params,
            'method_exists': True,
            'source_contains_timezone': 'timezone' in source.lower(),
            'signature': str(sig)
        }
    except (ImportError, Exception):
        return {'method_exists': False, 'error': 'oracle operations not available'}


def probe_08_oracle_datetime_cast_date_sql_passes_db_timezone():
    """O08: datetime_cast_date_sql in oracle/operations.py should pass database-specific TIME_ZONE to _convert_field_to_tz"""
    try:
        from django.db.backends.oracle.operations import DatabaseOperations as OracleOperations
        import inspect
        
        ops = OracleOperations()
        method = getattr(ops, 'datetime_cast_date_sql', None)
        
        if method is None:
            return {'method_exists': False, 'error': 'datetime_cast_date_sql not found'}
        
        sig = inspect.signature(method)
        params = list(sig.parameters.keys())
        
        source = inspect.getsource(method)
        
        return {
            'has_tzname_param': 'tzname' in params,
            'method_exists': True,
            'calls_convert_field_to_tz': '_convert_field_to_tz' in source,
            'signature_params': params
        }
    except (ImportError, Exception):
        return {'method_exists': False, 'error': 'oracle operations not available'}


def probe_09_mysql_no_convert_tz_when_equal_timezones():
    """O09: When database-specific TIME_ZONE equals global TIME_ZONE, MySQL should avoid CONVERT_TZ"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops._convert_field_to_tz
    
    # Check if the method contains logic to skip CONVERT_TZ when timezones are equal
    source = inspect.getsource(method)
    
    # Look for patterns that suggest conditional logic based on timezone equality
    has_timezone_comparison = ('tzname' in source and '==' in source) or ('if' in source and 'tzname' in source)
    has_no_convert_tz_logic = 'CONVERT_TZ' in source and ('if' in source or 'else' in source)
    
    return {
        'has_timezone_comparison_logic': has_timezone_comparison,
        'has_convert_tz_avoidance': has_no_convert_tz_logic,
        'source_contains_convert_tz': 'CONVERT_TZ' in source,
        'source_lines': len(source.split('\n'))
    }


def probe_10_fallback_to_global_timezone():
    """O10: Existing behavior for databases without TIME_ZONE setting should be preserved (fall back to global TIME_ZONE)"""
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops._convert_field_to_tz
    
    # Check if the method has fallback logic
    source = inspect.getsource(method)
    
    # Look for patterns that suggest using settings.TIME_ZONE as fallback
    uses_settings_timezone = 'settings.TIME_ZONE' in source or 'TIME_ZONE' in source
    
    return {
        'uses_settings_timezone_as_fallback': uses_settings_timezone,
        'has_fallback_logic': 'if' in source and ('settings.' in source or 'TIME_ZONE' in source),
        'source_contains_settings': 'settings' in source
    }


def probe_11_no_timezone_conversion_when_use_tz_false():
    """O11: Existing behavior for databases with USE_TZ=False should be preserved (no timezone conversion)"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops._convert_field_to_tz
    
    source = inspect.getsource(method)
    
    # Check if method respects settings.USE_TZ flag
    uses_use_tz_flag = 'settings.USE_TZ' in source or 'USE_TZ' in source
    
    return {
        'uses_use_tz_flag': uses_use_tz_flag,
        'has_use_tz_condition': 'if settings.USE_TZ:' in source or 'if USE_TZ' in source,
        'source_contains_use_tz': 'USE_TZ' in source
    }


def probe_12_mysql_datetime_cast_date_sql_structure():
    """PRESERVE: Verify existing structure of datetime_cast_date_sql for backward compatibility"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_cast_date_sql
    
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    source = inspect.getsource(method)
    
    return {
        'signature_params_count': len(params),
        'has_field_name_and_tzname': len(params) >= 2 and 'field_name' in params and 'tzname' in params,
        'returns_string': 'return' in source and 'DATE(' in source,
        'source_length': len(source)
    }


def probe_13_mysql_datetime_cast_time_sql_structure():
    """PRESERVE: Verify existing structure of datetime_cast_time_sql for backward compatibility"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_cast_time_sql
    
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    source = inspect.getsource(method)
    
    return {
        'signature_params_count': len(params),
        'has_field_name_and_tzname': len(params) >= 2 and 'field_name' in params and 'tzname' in params,
        'returns_string': 'return' in source and 'TIME(' in source,
        'source_length': len(source)
    }


def probe_14_mysql_datetime_extract_sql_structure():
    """PRESERVE: Verify existing structure of datetime_extract_sql for backward compatibility"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_extract_sql
    
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    source = inspect.getsource(method)
    
    return {
        'signature_params_count': len(params),
        'has_lookup_type_field_name_tzname': len(params) >= 3 and 'lookup_type' in params and 'field_name' in params and 'tzname' in params,
        'returns_string': 'return' in source and 'EXTRACT' in source or 'date_extract_sql' in source,
        'source_length': len(source)
    }


def probe_15_mysql_convert_field_to_tz_signature():
    """PRESERVE: Verify _convert_field_to_tz signature remains compatible"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops._convert_field_to_tz
    
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    return {
        'param_count': len(params),
        'first_param': params[0] if params else None,
        'second_param': params[1] if len(params) > 1 else None,
        'param_names': params,
        'return_annotation': str(sig.return_annotation)
    }


def probe_16_sqlite_operations_exist():
    """PRESERVE: Verify sqlite3 operations module exists and has expected methods"""
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations as SqliteOperations
        import inspect
        
        ops = SqliteOperations()
        methods = ['_convert_field_to_tz', 'datetime_cast_date_sql', 'datetime_cast_time_sql']
        
        method_info = {}
        for method_name in methods:
            method = getattr(ops, method_name, None)
            if method is not None:
                sig = inspect.signature(method)
                method_info[method_name] = {
                    'exists': True,
                    'param_count': len(list(sig.parameters.keys())),
                    'signature': str(sig)
                }
            else:
                method_info[method_name] = {'exists': False}
        
        return {
            'sqlite_operations_exists': True,
            'method_info': method_info
        }
    except ImportError:
        return {'sqlite_operations_exists': False, 'error': 'sqlite3 not available'}


def probe_17_mysql_operations_methods_exist():
    """PRESERVE: Verify mysql operations methods exist with expected names"""
    from django.db.backends.mysql.operations import DatabaseOperations
    
    ops = DatabaseOperations()
    expected_methods = [
        '_convert_field_to_tz',
        'datetime_cast_date_sql',
        'datetime_cast_time_sql',
        'datetime_extract_sql',
        'datetime_trunc_sql'
    ]
    
    method_info = {}
    for method_name in expected_methods:
        method = getattr(ops, method_name, None)
        method_info[method_name] = {
            'exists': method is not None,
            'callable': callable(method) if method else False
        }
    
    return {
        'all_methods_exist': all(info['exists'] for info in method_info.values()),
        'method_info': method_info
    }


def probe_18_mysql_convert_field_to_tz_behavior():
    """PRESERVE: Verify _convert_field_to_tz behavior with USE_TZ=True"""
    from django.conf import settings
    from django.db.backends.mysql.operations import DatabaseOperations
    
    # Temporarily save original settings
    original_use_tz = getattr(settings, 'USE_TZ', None)
    
    # We can't modify settings in probe, so we'll check the method's conditional logic
    ops = DatabaseOperations()
    method = ops._convert_field_to_tz
    
    import inspect
    source = inspect.getsource(method)
    
    # Check if method has the expected conditional structure
    has_if_statement = 'if settings.USE_TZ:' in source or 'if USE_TZ' in source
    has_convert_tz_call = 'CONVERT_TZ' in source
    
    return {
        'has_use_tz_condition': has_if_statement,
        'has_convert_tz_call': has_convert_tz_call,
        'source_contains_utc': 'UTC' in source,
        'method_body': source.strip().split('\n')[1:] if '\n' in source else []
    }


def probe_19_mysql_datetime_cast_date_sql_calls_convert():
    """PRESERVE: Verify datetime_cast_date_sql calls _convert_field_to_tz"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_cast_date_sql
    
    source = inspect.getsource(method)
    
    return {
        'calls_convert_field_to_tz': '_convert_field_to_tz' in source,
        'contains_date_function': 'DATE(' in source,
        'source_lines': len(source.split('\n')),
        'has_field_name_usage': 'field_name' in source
    }


def probe_20_mysql_datetime_cast_time_sql_calls_convert():
    """PRESERVE: Verify datetime_cast_time_sql calls _convert_field_to_tz"""
    from django.db.backends.mysql.operations import DatabaseOperations
    import inspect
    
    ops = DatabaseOperations()
    method = ops.datetime_cast_time_sql
    
    source = inspect.getsource(method)
    
    return {
        'calls_convert_field_to_tz': '_convert_field_to_tz' in source,
        'contains_time_function': 'TIME(' in source,
        'source_lines': len(source.split('\n')),
        'has_field_name_usage': 'field_name' in source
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
