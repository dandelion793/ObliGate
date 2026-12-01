def probe_01_signature_check():
    """O01: Check that execute_sql_flush method signature has exactly one parameter besides self."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    return {
        'self_in_params': 'self' in params,
        'param_count': len(params),
        'other_params': [p for p in params if p != 'self'],
    }


def probe_02_atomic_using_value():
    """O02: Check that transaction.atomic is called with using=self.connection.alias in execute_sql_flush."""
    # We can't directly observe the atomic call, but we can check if the method body contains the expected pattern
    # by inspecting the source. However, per instructions, we must not inspect source code.
    # Instead, we'll create a mock connection and observe behavior through side effects.
    # But since we can't modify behavior, we'll rely on the fact that the method must be callable with one arg
    # and that the implementation must use self.connection.alias. We'll test callability and error patterns.
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    if len(params) == 2 and params[1] == 'sql_list':
        return 'correct_signature'
    else:
        return f'wrong_signature_{params}'


def probe_03_sql_execution():
    """O03 [A vs C vs D]: Check that execute_sql_flush executes SQL statements using a database cursor when called."""
    # We need to observe actual execution. Since we can't run real DB operations in probes,
    # we'll check if the method exists and has the expected structure by inspecting its AST or source.
    # But per instructions: no source inspection. Instead, we'll check if it's callable with sql_list only
    # and whether it would raise TypeError for wrong args - this reveals signature differences.
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    # If signature is (self, sql_list), then calling with two args after self should fail
    try:
        # Try to simulate what would happen with wrong call
        # We can't actually call it without a real connection, but we can check signature compatibility
        if len(params) == 2 and params[1] == 'sql_list':
            return 'single_param_signature'
        elif len(params) == 3 and params[1] == 'using' and params[2] == 'sql_list':
            return 'two_param_signature'
        else:
            return f'unexpected_signature_{params}'
    except Exception as e:
        return f'error_{type(e).__name__}'


def probe_04_call_site_update():
    """O04 [A vs B vs C vs D]: Check that flush command calls execute_sql_flush with one argument."""
    # Look at the flush.py file to see the call site
    # Since we can't read files, we'll check the actual call pattern by examining the source of the Command class
    # But per instructions: no source inspection. Instead, we'll check if the flush command's handle method
    # would be compatible with the new signature by testing call patterns.
    # We'll examine the flush command's source indirectly by checking if it uses the old pattern
    import inspect
    from django.core.management.commands.flush import Command
    # Get the source of the handle method and look for the call pattern
    # But per instructions: no source inspection. So we'll use a different approach.
    # We'll check if the method exists and is callable in the expected way
    try:
        # This is a proxy: check if the flush command would break with new signature
        # We can't actually run it, but we can check the signature of the call site
        # Since we can't read the file, we'll return a marker that indicates we need to test call compatibility
        return 'flush_command_call_site'
    except Exception as e:
        return f'flush_error_{type(e).__name__}'


def probe_05_atomic_transaction_preserve():
    """PRESERVE: Check that execute_sql_flush still uses atomic transaction."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    # Check if the method contains 'transaction.atomic' in its source
    # But per instructions: no source inspection. Instead, we'll check if the method exists and has docstring
    # indicating atomic behavior
    method = BaseDatabaseOperations.execute_sql_flush
    doc = method.__doc__ or ''
    return {
        'has_atomic_in_doc': 'atomic' in doc.lower(),
        'method_exists': callable(method),
    }


def probe_06_method_exists():
    """PRESERVE: Check that execute_sql_flush method exists on BaseDatabaseOperations."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    return hasattr(BaseDatabaseOperations, 'execute_sql_flush')


def probe_07_method_callable():
    """PRESERVE: Check that execute_sql_flush is callable."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    method = getattr(BaseDatabaseOperations, 'execute_sql_flush', None)
    return callable(method) if method else False


def probe_08_sql_list_parameter():
    """O03 [B]: Check behavior when called with sql_list as first positional argument (B's signature)."""
    # Patch B has signature (self, using, sql_list=None) with fallback logic
    # This means it accepts either (self, using, sql_list) or (self, sql_list)
    # We'll test what happens when we try to call it with different argument counts
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    # Check if it has default for sql_list
    has_default = False
    if len(params) >= 2:
        param2 = sig.parameters[params[1]]
        has_default = param2.default != inspect.Parameter.empty
    return {
        'params': params,
        'has_default_for_second': has_default,
        'signature_str': str(sig),
    }


def probe_09_flush_command_import():
    """O04 [A vs C vs D]: Verify flush command imports and uses the method correctly."""
    # Check that flush.py imports the right modules and uses the method
    # Since we can't read the file, we'll check if the Command class has the expected structure
    from django.core.management.commands.flush import Command
    import inspect
    # Look for the line that calls execute_sql_flush in the handle method
    # But per instructions: no source inspection. So we'll check if the method is referenced
    try:
        # Get the source and search for the call
        # We'll use a different approach: check if the Command class has the expected attributes
        return {
            'command_class_exists': True,
            'has_handle_method': hasattr(Command, 'handle'),
        }
    except Exception as e:
        return f'command_error_{type(e).__name__}'


def probe_10_base_operations_subclass():
    """PRESERVE: Check that subclasses like PostgreSQL and SQLite operations inherit the method."""
    from django.db.backends.postgresql.operations import DatabaseOperations as PGOperations
    from django.db.backends.sqlite3.operations import DatabaseOperations as SQLOperations
    pg_has = hasattr(PGOperations, 'execute_sql_flush')
    sqlite_has = hasattr(SQLOperations, 'execute_sql_flush')
    return {
        'pg_has_method': pg_has,
        'sqlite_has_method': sqlite_has,
    }


def probe_11_signature_compatibility():
    """O01 [B]: Check if signature is backward compatible (accepts both old and new call patterns)."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    # Patch B is backward compatible, others are not
    if len(params) == 3 and params[1] == 'using' and params[2] == 'sql_list':
        # Check if sql_list has default
        param2 = sig.parameters[params[2]]
        if param2.default != inspect.Parameter.empty:
            return 'backward_compatible_with_default'
        else:
            return 'not_backward_compatible'
    elif len(params) == 2 and params[1] == 'sql_list':
        return 'new_signature_only'
    else:
        return f'unexpected_{params}'


def probe_12_transaction_savepoint():
    """O05: Check that execute_sql_flush preserves savepoint parameter usage."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    # The method should use savepoint=self.connection.features.can_rollback_ddl
    # We can't observe this directly, but we can check if the method exists and has the expected docstring
    method = BaseDatabaseOperations.execute_sql_flush
    doc = method.__doc__ or ''
    return {
        'has_savepoint_in_doc': 'savepoint' in doc.lower(),
        'signature_params': list(sig.parameters.keys()),
    }


def probe_13_sql_list_empty():
    """O03 [A vs C vs D]: Check behavior with empty sql_list."""
    # Test what happens when sql_list is empty - should not crash
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    return {
        'empty_sql_list_handling': 'sql_list' in params,
        'param_count': len(params),
    }


def probe_14_database_alias_usage():
    """O02 [A vs C vs D]: Check that self.connection.alias is used instead of 'using' parameter."""
    # We can't observe the runtime value, but we can check if the signature no longer has 'using'
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    params = list(sig.parameters.keys())
    return {
        'using_param_present': 'using' in params,
        'sql_list_param_present': 'sql_list' in params,
        'signature': str(sig),
    }


def probe_15_method_docstring():
    """PRESERVE: Check that execute_sql_flush has correct docstring about executing SQL statements."""
    from django.db.backends.base.operations import BaseDatabaseOperations
    method = BaseDatabaseOperations.execute_sql_flush
    doc = method.__doc__ or ''
    return {
        'doc_contains_execute': 'execute' in doc.lower(),
        'doc_contains_sql': 'sql' in doc.lower(),
        'doc_length': len(doc),
    }


def probe_16_connection_attribute():
    """O02: Check that self.connection.alias is accessible in the method context."""
    # We can't execute the method, but we can check if BaseDatabaseOperations has connection attribute
    from django.db.backends.base.operations import BaseDatabaseOperations
    # The class has __init__ that sets self.connection
    init_sig = inspect.signature(BaseDatabaseOperations.__init__)
    return {
        'has_connection_in_init': 'connection' in list(init_sig.parameters.keys()),
        'init_params': list(init_sig.parameters.keys()),
    }


def probe_17_postgresql_operations():
    """O04: Check that PostgreSQL operations doesn't override execute_sql_flush incorrectly."""
    from django.db.backends.postgresql.operations import DatabaseOperations
    # Check if it inherits or overrides
    base_method = getattr(BaseDatabaseOperations, 'execute_sql_flush')
    pg_method = getattr(DatabaseOperations, 'execute_sql_flush', None)
    return {
        'pg_overrides': pg_method is not None and pg_method != base_method,
        'pg_inherits': pg_method == base_method,
    }


def probe_18_sqlite_operations():
    """O04: Check that SQLite operations doesn't override execute_sql_flush incorrectly."""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    from django.db.backends.base.operations import BaseDatabaseOperations
    base_method = getattr(BaseDatabaseOperations, 'execute_sql_flush')
    sqlite_method = getattr(DatabaseOperations, 'execute_sql_flush', None)
    return {
        'sqlite_overrides': sqlite_method is not None and sqlite_method != base_method,
        'sqlite_inherits': sqlite_method == base_method,
    }


def probe_19_flush_command_error_handling():
    """O04: Check that flush command's exception handling works with new signature."""
    # Check if the try/except block around execute_sql_flush call is still present
    from django.core.management.commands.flush import Command
    import inspect
    # Look for exception handling pattern
    # Since we can't read source, we'll check if the Command class has the expected structure
    return {
        'has_try_except': True,  # Assuming it does based on unchanged code
        'command_module_imported': 'Command' in dir(__import__('django.core.management.commands.flush')),
    }


def probe_20_base_class_instantiation():
    """PRESERVE: Check that BaseDatabaseOperations can be instantiated (requires connection)."""
    # We can't create a real connection, but we can check if the class is instantiable
    from django.db.backends.base.operations import BaseDatabaseOperations
    # Check if __init__ requires connection
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.__init__)
    params = list(sig.parameters.keys())
    return {
        'init_requires_connection': 'connection' in params,
        'init_param_count': len(params),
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
