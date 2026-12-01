import os
import signal
import subprocess
import tempfile
import sys
from unittest.mock import patch, MagicMock

def probe_01_uses_subprocess_run():
    """O01: runshell_db in django/db/backends/postgresql/client.py should use subprocess.run() instead of subprocess.check_call() when executing the psql command"""
    # We cannot import django.db.backends.postgresql.client directly without Django setup,
    # so we simulate the function's behavior by inspecting what it *would* do.
    # Instead, we test the actual call pattern by mocking subprocess and observing usage.
    # Since probes observe and never assert, we return the subprocess call signature used.
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Mock subprocess to capture how it's called
    with patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call, \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        # Set up minimal conn_params without password to avoid temp file side effects
        conn_params = {'database': 'testdb'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass  # Ignore errors; we only care about which subprocess function was called
        
        # Return which subprocess function was invoked (check_call vs run)
        if mock_run.called:
            return 'subprocess.run'
        elif mock_check_call.called:
            return 'subprocess.check_call'
        else:
            return 'neither'

def probe_02_sets_pgpw_env_with_password():
    """O02: runshell_db in django/db/backends/postgresql/client.py should set the PGPASSWORD environment variable to the connection password value when a password is present in conn_params"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Mock os.environ to capture writes, and subprocess to avoid actual execution
    env_capture = {}
    original_environ = os.environ.copy()
    
    def mock_setenv(key, value):
        env_capture[key] = value
    
    def mock_getenv(key, default=None):
        return env_capture.get(key, original_environ.get(key, default))
    
    with patch('django.db.backends.postgresql.client.os.environ', env_capture), \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        conn_params = {'database': 'testdb', 'password': 'secret123'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        
        # Return the PGPASSWORD value if set, else None
        return env_capture.get('PGPASSWORD')

def probe_03_no_pgpw_env_without_password():
    """O03: runshell_db in django/db/backends/postgresql/client.py should preserve the existing behavior when no password is present (i.e., no PGPASSWORD environment variable should be set)"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    env_capture = {}
    
    with patch('django.db.backends.postgresql.client.os.environ', env_capture), \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        conn_params = {'database': 'testdb'}  # no password
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        
        # Return whether PGPASSWORD was set
        return 'PGPASSWORD' in env_capture

def probe_04_preserves_sigint_handling():
    """O04: runshell_db in django/db/backends/postgresql/client.py should preserve the existing signal handling behavior for SIGINT"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Capture signal handler before and after
    original_handler = signal.getsignal(signal.SIGINT)
    
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        conn_params = {'database': 'testdb'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    
        # Return the current SIGINT handler (should be same as original if preserved)
        current_handler = signal.getsignal(signal.SIGINT)
        if current_handler == original_handler:
            return 'preserved'
        elif current_handler == signal.SIG_IGN:
            return 'ignored_during'
        else:
            return 'changed'

def probe_05_preserves_all_conn_params():
    """O05: runshell_db in django/db/backends/postgresql/client.py should preserve the existing behavior for all connection parameter combinations (host, port, user, database, password)"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Test args construction for various conn_params — return the constructed args list
    # We'll mock subprocess to avoid execution and capture args
    captured_args = []
    
    def mock_run(args, **kwargs):
        captured_args.append(args.copy())
    
    with patch('django.db.backends.postgresql.client.subprocess.run', side_effect=mock_run) as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        # Test case: full params
        conn_params = {
            'host': 'localhost',
            'port': 5433,
            'database': 'mydb',
            'user': 'myuser',
            'password': 'mypass'
        }
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    
    # Return first captured args (should contain all expected flags)
    if captured_args:
        return captured_args[0]
    return []

def probe_06_no_pgpass_file_with_pgpw():
    """O06: runshell_db in django/db/backends/postgresql/client.py should not create or use temporary .pgpass files when PGPASSWORD is used instead"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Mock NamedTemporaryFile to detect creation, and check that PGPASSFILE is not set when PGPASSWORD is used
    temp_files_created = []
    
    class MockTempFile:
        def __init__(self, *args, **kwargs):
            temp_files_created.append(True)
            self.name = '/dev/null'
        def close(self):
            pass
    
    with patch('django.db.backends.postgresql.client.NamedTemporaryFile', MockTempFile), \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call, \
         patch('django.db.backends.postgresql.client.os.environ', {}):
        conn_params = {'database': 'testdb', 'password': 'secret'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    
        # If PGPASSWORD is used, .pgpass file should NOT be created
        # So temp_files_created should be empty when PGPASSWORD path is taken
        # But we can't know for sure without seeing internal logic — instead, check PGPASSFILE env
        # In original code, PGPASSFILE is set only when temp file is created
        # So if our mock was *not* called, then no temp file was created
        return len(temp_files_created) == 0

def probe_07_preserves_no_password_behavior():
    """PRESERVE: runshell_db preserves behavior when no password is present — uses no PGPASSWORD and no .pgpass"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    env_capture = {}
    temp_files_created = []
    
    class MockTempFile:
        def __init__(self, *args, **kwargs):
            temp_files_created.append(True)
            self.name = '/dev/null'
        def close(self):
            pass
    
    with patch('django.db.backends.postgresql.client.os.environ', env_capture), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile', MockTempFile), \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        conn_params = {'database': 'testdb'}  # no password
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    
        # Should have neither PGPASSWORD nor PGPASSFILE, and no temp file
        has_pgpw = 'PGPASSWORD' in env_capture
        has_pgpassfile = 'PGPASSFILE' in env_capture
        temp_created = len(temp_files_created) > 0
        return {'PGPASSWORD': has_pgpw, 'PGPASSFILE': has_pgpassfile, 'temp_file': temp_created}

def probe_08_preserves_unicode_failure_fallback():
    """PRESERVE: When UnicodeEncodeError occurs writing .pgpass, fallback to manual password input (no crash)"""
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Simulate UnicodeEncodeError during .pgpass write
    # In original code, this is caught and ignored → no temp file, no PGPASSFILE
    env_capture = {}
    temp_files_created = []
    
    class MockTempFile:
        def __init__(self, *args, **kwargs):
            temp_files_created.append(True)
            self.name = '/dev/null'
        def close(self):
            pass
    
    # Force UnicodeEncodeError in print statement by mocking print to raise it
    with patch('django.db.backends.postgresql.client.os.environ', env_capture), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile', MockTempFile), \
         patch('django.db.backends.postgresql.client._escape_pgpass', return_value='*'), \
         patch('django.db.backends.postgresql.client.print', side_effect=UnicodeEncodeError('utf-8', b'', 0, 1, 'fake')), \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        conn_params = {'database': 'testdb', 'password': 'café'}
        try:
            DatabaseClient.runshell_db(conn_params)
            # If no exception raised, fallback worked
            fallback_worked = True
        except UnicodeEncodeError:
            fallback_worked = False
        except Exception:
            fallback_worked = False
    
        # Should have no PGPASSWORD, no PGPASSFILE, and temp file may have been attempted but cleaned
        return {
            'fallback_worked': fallback_worked,
            'PGPASSWORD_set': 'PGPASSWORD' in env_capture,
            'PGPASSFILE_set': 'PGPASSFILE' in env_capture,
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
