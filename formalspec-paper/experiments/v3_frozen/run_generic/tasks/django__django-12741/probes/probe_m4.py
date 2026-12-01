import sys
import tempfile
import os
from unittest.mock import patch, MagicMock

def probe_01_signature_base_operations():
    """O01: Check signature of execute_sql_flush in BaseDatabaseOperations"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
    return str(sig)

def probe_02_signature_postgresql_operations():
    """O01: Check signature of execute_sql_flush in DatabaseOperations (PostgreSQL)"""
    from django.db.backends.postgresql.operations import DatabaseOperations
    import inspect
    try:
        sig = inspect.signature(DatabaseOperations.execute_sql_flush)
        return str(sig)
    except AttributeError:
        return "missing"

def probe_03_signature_sqlite_operations():
    """O01: Check signature of execute_sql_flush in DatabaseOperations (SQLite)"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    import inspect
    try:
        sig = inspect.signature(DatabaseOperations.execute_sql_flush)
        return str(sig)
    except AttributeError:
        return "missing"

def probe_04_atomic_usage_in_base():
    """O02: Check if transaction.atomic() call uses self.connection.alias in base implementation"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        source = inspect.getsource(BaseDatabaseOperations.execute_sql_flush)
        # Look for usage of self.connection.alias in transaction.atomic()
        return "self.connection.alias" in source and "transaction.atomic(" in source
    except (OSError, TypeError):
        return False

def probe_05_flush_call_in_flush_command():
    """O04: Check if flush.py calls execute_sql_flush with 2 args or 1 arg"""
    from django.core.management.commands.flush import Command
    import inspect
    source = inspect.getsource(Command.handle)
    # Count occurrences of connection.ops.execute_sql_flush(
    # and check argument count in the call
    import re
    matches = re.findall(r'connection\.ops\.execute_sql_flush\([^)]*\)', source)
    if not matches:
        return "not_found"
    # Extract first call's arguments
    first_call = matches[0]
    # Count commas outside parentheses to estimate arg count
    paren_depth = 0
    comma_count = 0
    for c in first_call:
        if c == '(':
            paren_depth += 1
        elif c == ')':
            paren_depth -= 1
        elif c == ',' and paren_depth == 1:
            comma_count += 1
    return comma_count + 1

def probe_06_flush_call_in_tests_backends():
    """O04: Check if tests/backends/tests.py calls execute_sql_flush with correct args"""
    # Since we can't import the test file directly in all environments,
    # simulate by checking if the pattern exists in source
    try:
        import django.tests.backends.tests as tests_module
        import inspect
        source = inspect.getsource(tests_module)
        import re
        matches = re.findall(r'connection\.ops\.execute_sql_flush\([^)]*\)', source)
        if not matches:
            return "not_found"
        first_call = matches[0]
        paren_depth = 0
        comma_count = 0
        for c in first_call:
            if c == '(':
                paren_depth += 1
            elif c == ')':
                paren_depth -= 1
            elif c == ',' and paren_depth == 1:
                comma_count += 1
        return comma_count + 1
    except (ImportError, OSError, TypeError):
        return "import_error"

def probe_07_flush_call_in_test_operations():
    """O04: Check if tests/backends/base/test_operations.py calls execute_sql_flush with correct args"""
    try:
        import django.tests.backends.base.test_operations as test_ops
        import inspect
        source = inspect.getsource(test_ops)
        import re
        matches = re.findall(r'connection\.ops\.execute_sql_flush\([^)]*\)', source)
        if not matches:
            return "not_found"
        first_call = matches[0]
        paren_depth = 0
        comma_count = 0
        for c in first_call:
            if c == '(':
                paren_depth += 1
            elif c == ')':
                paren_depth -= 1
            elif c == ',' and paren_depth == 1:
                comma_count += 1
        return comma_count + 1
    except (ImportError, OSError, TypeError):
        return "import_error"

def probe_08_execute_sql_flush_called_with_list():
    """O03: Verify execute_sql_flush executes SQL statements using cursor when called with list"""
    # Mock a minimal connection and operations to test behavior
    from unittest.mock import MagicMock
    from django.db.backends.base.operations import BaseDatabaseOperations
    
    # Create mock connection with alias and cursor
    mock_connection = MagicMock()
    mock_connection.alias = 'test_db'
    
    # Create operations instance
    ops = BaseDatabaseOperations(mock_connection)
    
    # Mock the method to capture what happens
    original_method = ops.execute_sql_flush
    # We'll check if it would use cursor by examining the method structure
    import inspect
    try:
        source = inspect.getsource(original_method)
        # Look for cursor usage patterns
        has_cursor = 'cursor' in source or 'self.connection.cursor' in source or 'with self.connection.cursor' in source
        return has_cursor
    except (OSError, TypeError):
        return False

def probe_09_atomic_transaction_preserved():
    """PRESERVE: Verify execute_sql_flush still uses atomic transaction"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        source = inspect.getsource(BaseDatabaseOperations.execute_sql_flush)
        return 'transaction.atomic' in source and ('with' in source or 'atomic(' in source)
    except (OSError, TypeError):
        return False

def probe_10_sql_list_execution_preserved():
    """PRESERVE: Verify execute_sql_flush still iterates over sql_list"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        source = inspect.getsource(BaseDatabaseOperations.execute_sql_flush)
        return 'for sql in sql_list' in source or 'sql_list:' in source or 'in sql_list' in source
    except (OSError, TypeError):
        return False

def probe_11_connection_alias_usage_preserved():
    """PRESERVE: Verify execute_sql_flush uses self.connection.alias somewhere"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        source = inspect.getsource(BaseDatabaseOperations.execute_sql_flush)
        return 'self.connection.alias' in source
    except (OSError, TypeError):
        return False

def probe_12_empty_sql_list_handling():
    """O03: Check behavior with empty sql_list"""
    # Test with mocked operations that has minimal implementation
    from unittest.mock import MagicMock
    from django.db.backends.base.operations import BaseDatabaseOperations
    
    mock_connection = MagicMock()
    mock_connection.alias = 'test_db'
    ops = BaseDatabaseOperations(mock_connection)
    
    # Try to call the method - but since it's not implemented in base,
    # we check if the signature accepts just sql_list
    import inspect
    sig = inspect.signature(ops.execute_sql_flush)
    params = list(sig.parameters.keys())
    return params

def probe_13_method_exists_on_postgresql():
    """O01: Check if execute_sql_flush exists on PostgreSQL operations"""
    from django.db.backends.postgresql.operations import DatabaseOperations
    return hasattr(DatabaseOperations, 'execute_sql_flush')

def probe_14_method_exists_on_sqlite():
    """O01: Check if execute_sql_flush exists on SQLite operations"""
    from django.db.backends.sqlite3.operations import DatabaseOperations
    return hasattr(DatabaseOperations, 'execute_sql_flush')

def probe_15_base_class_method_presence():
    """O01: Check if execute_sql_flush is defined in BaseDatabaseOperations"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    return 'execute_sql_flush' in BaseDatabaseOperations.__dict__

def probe_16_importability_of_modules():
    """PRESERVE: Verify core modules are importable"""
    try:
        import django.db.backends.base.operations
        import django.db.backends.postgresql.operations
        import django.db.backends.sqlite3.operations
        import django.core.management.commands.flush
        return True
    except ImportError as e:
        return f"import_error: {e}"

def probe_17_transaction_atomic_line_405():
    """O02: Check if line 405 (or near) contains transaction.atomic with self.connection.alias"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        source = inspect.getsource(BaseDatabaseOperations.execute_sql_flush)
        lines = source.split('\n')
        # Look for transaction.atomic within ~5 lines of where it might be
        for i, line in enumerate(lines):
            if 'transaction.atomic' in line and 'self.connection.alias' in line:
                return f"line_{i}: {line.strip()}"
        # Also check for pattern where alias is passed separately
        for i, line in enumerate(lines):
            if 'transaction.atomic' in line:
                # Check nearby lines for alias usage
                for j in range(max(0, i-2), min(len(lines), i+3)):
                    if 'self.connection.alias' in lines[j]:
                        return f"near_line_{j}: {lines[j].strip()}"
        return "not_found"
    except (OSError, TypeError):
        return "source_unavailable"

def probe_18_sql_list_parameter_name():
    """O01: Check the parameter name for the SQL list argument"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
        params = list(sig.parameters.keys())
        if len(params) >= 2:
            return params[1] if len(params) > 1 else "only_self"
        elif len(params) == 1:
            return params[0]
        else:
            return "no_params"
    except (OSError, TypeError):
        return "signature_error"

def probe_19_using_parameter_absence():
    """O01: Confirm 'using' parameter is not present in signature"""
    from django.db.backends.base.operations import BaseDatabaseOperations
    import inspect
    try:
        sig = inspect.signature(BaseDatabaseOperations.execute_sql_flush)
        params = list(sig.parameters.keys())
        return "using" not in params
    except (OSError, TypeError):
        return "signature_error"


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
