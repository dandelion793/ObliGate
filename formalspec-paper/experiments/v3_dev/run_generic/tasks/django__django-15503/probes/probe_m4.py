def probe_01_has_key_numeric_sqlite():
    """O01: has_key lookup in django/db/models/lookups.py should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys like '1111'"""
    from django.db import models
    from django.db.models.lookups import HasKey
    from django.db.backends.sqlite3.operations import DatabaseOperations
    
    # Simulate the lookup processing for a numeric key on SQLite
    # We need to check how the SQL template is constructed
    # The key observation is whether the JSON path compilation handles numeric strings correctly
    try:
        # Try to import the compile_json_path function which is used in HasKey.as_sqlite
        from django.db.models.fields.json import compile_json_path
        # Test with numeric string key
        path = compile_json_path(['1111'])
        return path
    except ImportError:
        return "compile_json_path_not_available"


def probe_02_has_keys_numeric_sqlite():
    """O02: has_keys lookup in django/db/models/lookups.py should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys"""
    from django.db.models.fields.json import HasKeys
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test path compilation for multiple numeric keys
        path1 = compile_json_path(['1111'])
        path2 = compile_json_path(['2222'])
        return [path1, path2]
    except ImportError:
        return "compile_json_path_not_available"


def probe_03_has_any_keys_numeric_sqlite():
    """O03: has_any_keys lookup in django/db/models/lookups.py should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys"""
    from django.db.models.fields.json import HasAnyKeys
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test path compilation for any keys including numeric ones
        path1 = compile_json_path(['1111'])
        path2 = compile_json_path(['foo'])
        return [path1, path2]
    except ImportError:
        return "compile_json_path_not_available"


def probe_04_sqlite_has_key_sql_generation():
    """O04: has_key lookup in django/db/backends/sqlite3/operations.py should generate SQL that properly handles numeric string keys for JSON containment checks"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db.models.fields.json import HasKey
    
    # Check if the sqlite-specific method exists and what template it uses
    try:
        # Look for the as_sqlite method in HasKey
        if hasattr(HasKey, 'as_sqlite'):
            # Get the template used
            # Since we can't easily instantiate without Django setup, check the method signature
            import inspect
            sig = inspect.signature(HasKey.as_sqlite)
            return str(sig)
        else:
            return "as_sqlite_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_05_mysql_has_key_sql_generation():
    """O05: has_key lookup in django/db/backends/mysql/operations.py should generate SQL that properly handles numeric string keys for JSON containment checks"""
    from django.db.models.fields.json import HasKey
    
    try:
        # Check if the mysql-specific method exists
        if hasattr(HasKey, 'as_mysql'):
            # Get the template used
            import inspect
            sig = inspect.signature(HasKey.as_mysql)
            return str(sig)
        else:
            return "as_mysql_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_06_oracle_has_key_sql_generation():
    """O06: has_key lookup in django/db/backends/oracle/operations.py should generate SQL that properly handles numeric string keys for JSON containment checks"""
    from django.db.models.fields.json import HasKey
    
    try:
        # Check if the oracle-specific method exists
        if hasattr(HasKey, 'as_oracle'):
            # Get the template used
            import inspect
            sig = inspect.signature(HasKey.as_oracle)
            return str(sig)
        else:
            return "as_oracle_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_07_preserve_string_keys_sqlite():
    """PRESERVE: The existing behavior for string keys (like 'foo') must be preserved and continue to work correctly on all backends"""
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test string key compilation
        path = compile_json_path(['foo'])
        return path
    except ImportError:
        return "compile_json_path_not_available"


def probe_08_preserve_string_keys_mysql():
    """PRESERVE: The existing behavior for string keys (like 'foo') must be preserved and continue to work correctly on all backends"""
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test string key compilation for MySQL context
        path = compile_json_path(['bar'])
        return path
    except ImportError:
        return "compile_json_path_not_available"


def probe_09_preserve_string_keys_oracle():
    """PRESERVE: The existing behavior for string keys (like 'foo') must be preserved and continue to work correctly on all backends"""
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test string key compilation for Oracle context
        path = compile_json_path(['baz'])
        return path
    except ImportError:
        return "compile_json_path_not_available"


def probe_10_preserve_postgresql_functionality():
    """PRESERVE: The fix must not break existing functionality for PostgreSQL backend, which already works correctly with numeric keys"""
    from django.db.models.fields.json import HasKey
    
    try:
        # Check if PostgreSQL method exists and is accessible
        if hasattr(HasKey, 'as_postgresql'):
            return "postgresql_method_exists"
        else:
            return "postgresql_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_11_has_key_numeric_edge_cases():
    """O01: Test edge cases for numeric keys - zero, negative, large numbers"""
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test various numeric string edge cases
        paths = []
        for key in ['0', '-1', '999999999999', '123.45']:
            try:
                path = compile_json_path([key])
                paths.append(path)
            except Exception:
                paths.append(f"error_for_{key}")
        return paths
    except ImportError:
        return "compile_json_path_not_available"


def probe_12_has_keys_mixed_types():
    """O02: Test has_keys with mixed numeric and string keys"""
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test mixed key types
        paths = []
        for key in ['123', 'abc', '456', 'def']:
            try:
                path = compile_json_path([key])
                paths.append(path)
            except Exception:
                paths.append(f"error_for_{key}")
        return paths
    except ImportError:
        return "compile_json_path_not_available"


def probe_13_has_any_keys_empty_list():
    """O03: Test has_any_keys with empty list"""
    from django.db.models.fields.json import HasAnyKeys
    
    try:
        # Check behavior with empty rhs
        # This tests the get_prep_lookup method
        lookup = HasAnyKeys(None, None)
        if hasattr(lookup, 'get_prep_lookup'):
            try:
                result = lookup.get_prep_lookup()
                return result
            except Exception as e:
                return f"get_prep_lookup_error: {str(e)}"
        return "get_prep_lookup_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_14_sqlite_json_type_check():
    """O04: Verify SQLite JSON_TYPE usage pattern for numeric keys"""
    # Check the template used in as_sqlite method
    try:
        from django.db.models.fields.json import HasKey
        # The template should be "JSON_TYPE(%s, %%s) IS NOT NULL"
        # We'll check if this pattern appears in the method source
        import inspect
        if hasattr(HasKey, 'as_sqlite'):
            source = inspect.getsource(HasKey.as_sqlite)
            if 'JSON_TYPE' in source and 'IS NOT NULL' in source:
                return "sqlite_json_type_template_found"
            else:
                return "sqlite_json_type_template_not_found"
        return "as_sqlite_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_15_mysql_json_contains_path():
    """O05: Verify MySQL JSON_CONTAINS_PATH usage pattern for numeric keys"""
    try:
        from django.db.models.fields.json import HasKey
        import inspect
        if hasattr(HasKey, 'as_mysql'):
            source = inspect.getsource(HasKey.as_mysql)
            if 'JSON_CONTAINS_PATH' in source and "'one'" in source:
                return "mysql_json_contains_path_template_found"
            else:
                return "mysql_json_contains_path_template_not_found"
        return "as_mysql_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_16_oracle_json_exists():
    """O06: Verify Oracle JSON_EXISTS usage pattern for numeric keys"""
    try:
        from django.db.models.fields.json import HasKey
        import inspect
        if hasattr(HasKey, 'as_oracle'):
            source = inspect.getsource(HasKey.as_oracle)
            if 'JSON_EXISTS' in source and '%%s' in source:
                return "oracle_json_exists_template_found"
            else:
                return "oracle_json_exists_template_not_found"
        return "as_oracle_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_17_has_key_nested_numeric():
    """O01: Test nested numeric keys like '123__456'"""
    from django.db.models.fields.json import compile_json_path
    
    try:
        # Test nested key path with numeric components
        path = compile_json_path(['123', '456'])
        return path
    except ImportError:
        return "compile_json_path_not_available"


def probe_18_has_keys_multiple_numeric():
    """O02: Test has_keys with multiple numeric keys"""
    from django.db.models.fields.json import HasKeys
    
    try:
        # Check the get_prep_lookup method for numeric keys
        lookup = HasKeys(None, ['111', '222', '333'])
        if hasattr(lookup, 'get_prep_lookup'):
            try:
                result = lookup.get_prep_lookup()
                return result
            except Exception as e:
                return f"get_prep_lookup_error: {str(e)}"
        return "get_prep_lookup_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_19_has_any_keys_numeric_string_mixed():
    """O03: Test has_any_keys with mixed numeric strings and regular strings"""
    from django.db.models.fields.json import HasAnyKeys
    
    try:
        # Test the get_prep_lookup method with mixed keys
        lookup = HasAnyKeys(None, ['123', 'abc', '456'])
        if hasattr(lookup, 'get_prep_lookup'):
            try:
                result = lookup.get_prep_lookup()
                return result
            except Exception as e:
                return f"get_prep_lookup_error: {str(e)}"
        return "get_prep_lookup_method_missing"
    except Exception as e:
        return f"error: {str(e)}"


def probe_20_sqlite_jsonfield_datatype_values():
    """O04: Check SQLite jsonfield_datatype_values setting that affects JSON_TYPE usage"""
    try:
        from django.db.backends.sqlite3.operations import DatabaseOperations
        # Check if the jsonfield_datatype_values attribute exists
        ops = DatabaseOperations(None)
        if hasattr(ops, 'jsonfield_datatype_values'):
            return list(ops.jsonfield_datatype_values)
        return "jsonfield_datatype_values_attribute_missing"
    except Exception as e:
        return f"error: {str(e)}"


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
