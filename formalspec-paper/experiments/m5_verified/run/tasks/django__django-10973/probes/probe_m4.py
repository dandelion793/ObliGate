import os
import signal
import subprocess
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_has_subprocess_run():
    """PRESERVE: subprocess.run is available in the module namespace (as a built-in since 3.5)"""
    return hasattr(subprocess, 'run')

def probe_02_runshell_db_signature():
    """PRESERVE: DatabaseClient.runshell_db accepts exactly one argument (conn_params)"""
    from django.db.backends.postgresql.client import DatabaseClient
    import inspect
    sig = inspect.signature(DatabaseClient.runshell_db)
    return len(list(sig.parameters.keys())) == 1

def probe_03_no_pgpassfile_in_env_before_call():
    """O03: PGPASSWORD environment variable is used instead of PGPASSFILE when password is present"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Mock subprocess.check_call to avoid actual execution
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
        try:
            # Temporarily remove PGPASSFILE if present
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            # Ensure PGPASSWORD is not set initially
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            # Check that subprocess was called with env containing PGPASSWORD
            if mock_check_call.called:
                call_env = mock_check_call.call_args[1].get('env')
                if call_env and 'PGPASSWORD' in call_env:
                    result = call_env['PGPASSWORD']
                else:
                    result = None
            else:
                result = None
        finally:
            # Restore env
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_04_pgpassfile_not_set_when_password_present():
    """O03: PGPASSFILE is not set in environment when password is present (replaced by PGPASSWORD)"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                call_env = mock_check_call.call_args[1].get('env')
                if call_env:
                    result = 'PGPASSFILE' not in call_env
                else:
                    result = True
            else:
                result = True
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_05_pgpassfile_still_used_when_no_password():
    """PRESERVE: When no password is provided, PGPASSFILE mechanism remains unchanged (no PGPASSWORD set)"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': ''}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                call_env = mock_check_call.call_args[1].get('env')
                if call_env:
                    result = 'PGPASSWORD' not in call_env
                else:
                    result = True
            else:
                result = True
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_06_empty_password_handled():
    """O03: Empty string password ('') results in PGPASSWORD='' being set"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': ''}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                call_env = mock_check_call.call_args[1].get('env')
                if call_env and 'PGPASSWORD' in call_env:
                    result = call_env['PGPASSWORD']
                else:
                    result = None
            else:
                result = None
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_07_none_password_handled():
    """O03: None password results in no PGPASSWORD set (fallback to other auth methods)"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': None}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                call_env = mock_check_call.call_args[1].get('env')
                if call_env:
                    result = 'PGPASSWORD' not in call_env
                else:
                    result = True
            else:
                result = True
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_08_subprocess_run_used_instead_of_check_call():
    """O03: subprocess.run is used instead of subprocess.check_call"""
    from django.db.backends.postgresql.client import DatabaseClient
    # We can't easily observe internal calls without patching, so we check for presence of 'run' in source
    import inspect
    source = inspect.getsource(DatabaseClient.runshell_db)
    return 'subprocess.run(' in source or 'subprocess.run(' in source.replace(' ', '').replace('\n', '')

def probe_09_sigint_handler_preserved():
    """PRESERVE: SIGINT handler is restored after runshell_db completes (even on exception)"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Mock subprocess to raise an exception, verify handler restoration
    original_handler = signal.getsignal(signal.SIGINT)
    try:
        with patch('subprocess.check_call') as mock_check_call:
            mock_check_call.side_effect = Exception('simulated failure')
            conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
            try:
                DatabaseClient.runshell_db(conn_params)
                result = False  # Should not reach here
            except Exception:
                # Handler should be restored
                current_handler = signal.getsignal(signal.SIGINT)
                result = (current_handler == original_handler)
    finally:
        # Restore original handler just in case
        signal.signal(signal.SIGINT, original_handler)
    return result

def probe_10_host_port_db_user_passed_to_args():
    """PRESERVE: Host, port, database, and user are correctly passed as args to psql"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'db.example.com', 'port': '5433', 'database': 'mydb', 'user': 'admin', 'password': 'secret'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                args = mock_check_call.call_args[0][0]
                result = {
                    'has_host': '-h' in args and 'db.example.com' in args,
                    'has_port': '-p' in args and '5433' in args,
                    'has_db': 'mydb' in args,
                    'has_user': '-U' in args and 'admin' in args,
                }
            else:
                result = {}
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_11_unicode_password_handled():
    """O03: Unicode password (e.g., non-ASCII) is passed via PGPASSWORD without encoding errors"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'sëcrét'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                call_env = mock_check_call.call_args[1].get('env')
                if call_env and 'PGPASSWORD' in call_env:
                    result = call_env['PGPASSWORD']
                else:
                    result = None
            else:
                result = None
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_12_empty_host_port_db_user():
    """PRESERVE: Empty/missing host, port, db, user still produce correct psql args (e.g., '*' or omitted)"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.check_call') as mock_check_call:
        conn_params = {'host': '', 'port': '', 'database': '', 'user': '', 'password': 'secret'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_check_call.called:
                args = mock_check_call.call_args[0][0]
                result = {
                    'host_flag_absent': '-h' not in args,
                    'port_flag_absent': '-p' not in args,
                    'user_flag_absent': '-U' not in args,
                    'dbname_arg': args[-1] if args else None,
                }
            else:
                result = {}
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_13_environment_isolated():
    """O03: Environment modifications (PGPASSWORD) do not leak to parent process"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Check that PGPASSWORD is not set before or after call
    before = 'PGPASSWORD' in os.environ
    with patch('subprocess.check_call'):
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            after = 'PGPASSWORD' in os.environ
            result = (not before) and (not after)
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_14_subprocess_run_called_with_capture():
    """O03: subprocess.run is called with appropriate arguments including capture_output=False, check=True"""
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('subprocess.run') as mock_run:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            if mock_run.called:
                kwargs = mock_run.call_args[1]
                result = {
                    'check': kwargs.get('check', False),
                    'capture_output': kwargs.get('capture_output', True),
                }
            else:
                result = {}
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_15_no_temporary_file_created_when_password_present():
    """O03: NamedTemporaryFile is not created when password is present (PGPASSWORD path)"""
    from django.db.backends.postgresql.client import DatabaseClient
    from django.core.files.temp import NamedTemporaryFile
    # Mock NamedTemporaryFile to detect creation
    with patch('django.core.files.temp.NamedTemporaryFile') as mock_temp:
        conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
        try:
            orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
            orig_pgpassword = os.environ.pop('PGPASSWORD', None)
            DatabaseClient.runshell_db(conn_params)
            result = not mock_temp.called
        finally:
            if orig_pgpassfile is not None:
                os.environ['PGPASSFILE'] = orig_pgpassfile
            if orig_pgpassword is not None:
                os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_16_unicode_encode_error_fallback():
    """PRESERVE: UnicodeEncodeError during .pgpass writing falls back gracefully (no crash)"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Force UnicodeEncodeError in _escape_pgpass by mocking and raising
    with patch('django.db.backends.postgresql.client._escape_pgpass') as mock_escape:
        mock_escape.side_effect = UnicodeEncodeError('utf-8', b'', 0, 1, 'fake')
        with patch('subprocess.check_call'):
            conn_params = {'host': 'localhost', 'port': '5432', 'database': 'testdb', 'user': 'testuser', 'password': 'secret'}
            try:
                orig_pgpassfile = os.environ.pop('PGPASSFILE', None)
                orig_pgpassword = os.environ.pop('PGPASSWORD', None)
                # This should not raise UnicodeEncodeError due to fallback
                DatabaseClient.runshell_db(conn_params)
                result = True
            except UnicodeEncodeError:
                result = False
            except Exception:
                result = False
            finally:
                if orig_pgpassfile is not None:
                    os.environ['PGPASSFILE'] = orig_pgpassfile
                if orig_pgpassword is not None:
                    os.environ['PGPASSWORD'] = orig_pgpassword
    return result

def probe_17_executable_name_unchanged():
    """PRESERVE: DatabaseClient.executable_name remains 'psql'"""
    from django.db.backends.postgresql.client import DatabaseClient
    return DatabaseClient.executable_name

def probe_18_base_class_unchanged():
    """PRESERVE: DatabaseClient still inherits from BaseDatabaseClient"""
    from django.db.backends.postgresql.client import DatabaseClient
    from django.db.backends.base.client import BaseDatabaseClient
    return issubclass(DatabaseClient, BaseDatabaseClient)

def probe_19_runshell_delegates_to_runshell_db():
    """PRESERVE: DatabaseClient.runshell correctly delegates to runshell_db with connection params"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Mock connection and get_connection_params
    mock_conn = MagicMock()
    mock_conn.get_connection_params.return_value = {'database': 'test'}
    client = DatabaseClient(mock_conn)
    with patch('django.db.backends.postgresql.client.DatabaseClient.runshell_db') as mock_runshell_db:
        client.runshell()
        return mock_runshell_db.called

def probe_20_escaping_function_exists():
    """PRESERVE: _escape_pgpass function is still present and callable"""
    from django.db.backends.postgresql.client import _escape_pgpass
    try:
        result = _escape_pgpass('test:pass')
        return isinstance(result, str)
    except Exception:
        return False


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
