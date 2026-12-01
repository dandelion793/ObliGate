import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_sslmode_arg():
    """O02: runshell_db should add -c sslmode=... argument when sslmode is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'verify-full'}
    # Mock subprocess.run to capture args instead of executing
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            # Look for -c sslmode=... in the args
            sslmode_args = [arg for arg in args if arg.startswith('-c sslmode=')]
            return sslmode_args
        return []

def probe_02_sslrootcert_arg():
    """O03: runshell_db should add -c sslrootcert=... argument when sslrootcert is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslrootcert': '/path/to/ca.crt'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            sslrootcert_args = [arg for arg in args if arg.startswith('-c sslrootcert=')]
            return sslrootcert_args
        return []

def probe_03_sslcert_arg():
    """O04: runshell_db should add -c sslcert=... argument when sslcert is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslcert': '/path/to/client.crt'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            sslcert_args = [arg for arg in args if arg.startswith('-c sslcert=')]
            return sslcert_args
        return []

def probe_04_sslkey_arg():
    """O05: runshell_db should add -c sslkey=... argument when sslkey is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslkey': '/path/to/client.key'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            sslkey_args = [arg for arg in args if arg.startswith('-c sslkey=')]
            return sslkey_args
        return []

def probe_05_ssl_all_present():
    """O01-O05: runshell_db should include all SSL certificate and key parameters when present"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'sslmode': 'verify-full',
        'sslrootcert': '/ca.crt',
        'sslcert': '/client.crt',
        'sslkey': '/client.key'
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            # Count how many -c ssl* arguments are present
            ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
            return len(ssl_args)
        return 0

def probe_06_no_ssl_params():
    """PRESERVE: runshell_db should preserve existing behavior for non-SSL parameters when no SSL params present"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'host': 'localhost', 'port': '5432', 'user': 'postgres'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            # Check basic args are present
            has_host = '-h' in args and 'localhost' in args
            has_port = '-p' in args and '5432' in args
            has_user = '-U' in args and 'postgres' in args
            has_db = 'testdb' in args
            return {'has_host': has_host, 'has_port': has_port, 'has_user': has_user, 'has_db': has_db}
        return {}

def probe_07_empty_ssl_params():
    """O02-O05: runshell_db should not add SSL arguments when ssl parameters are empty strings"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': '', 'sslrootcert': '', 'sslcert': '', 'sslkey': ''}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
            return len(ssl_args)
        return 0

def probe_08_none_ssl_params():
    """O02-O05: runshell_db should not add SSL arguments when ssl parameters are None"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': None, 'sslrootcert': None, 'sslcert': None, 'sslkey': None}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
            return len(ssl_args)
        return 0

def probe_09_sslmode_only():
    """O02: runshell_db should add only sslmode argument when only sslmode is present"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'require'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
            return ssl_args
        return []

def probe_10_ssl_env_vars():
    """O02-O05 [A vs B vs C]: Check if patches use environment variables (PGSSLMODE etc.) instead of -c args"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'verify-full', 'sslrootcert': '/ca.crt'}
    with patch('subprocess.run') as mock_run, patch('os.environ.copy') as mock_env_copy:
        mock_env = {'PATH': '/usr/bin'}
        mock_env_copy.return_value = mock_env.copy()
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        # Check if environment variables were set
        if mock_env_copy.called:
            # We can't directly observe env changes in this mock setup, so we check if the mock was called
            # with expected side effects by inspecting the mock's call count and args
            # Instead, we'll check what args were passed to subprocess.run to infer the approach
            if mock_run.called:
                args = mock_run.call_args[0][0] if mock_run.call_args else []
                ssl_c_args = [arg for arg in args if arg.startswith('-c ssl')]
                # If no -c ssl args but env vars might be set, we need another approach
                # Since we can't easily observe env in this context, we'll rely on args presence
                return {'c_args_count': len(ssl_c_args), 'args': args}
        return {'c_args_count': 0, 'args': []}

def probe_11_ssl_with_password():
    """PRESERVE: runshell_db should preserve existing behavior for password handling when SSL is present"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'password': 'secret', 'sslmode': 'require'}
    with patch('subprocess.run') as mock_run, patch('os.environ.copy') as mock_env_copy:
        mock_env = {'PATH': '/usr/bin'}
        mock_env_copy.return_value = mock_env.copy()
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_env_copy.called:
            # Check if PGPASSWORD was set in env
            env_calls = mock_env_copy.call_args_list
            # We can't easily observe the modified env, so check if the call happened
            # and look for password-related behavior in args
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            has_password_arg = 'PGPASSWORD' in str(mock_env_copy.return_value) or any('PGPASSWORD' in str(call) for call in env_calls)
            return {'has_password_handling': True, 'args': args}
        return {'has_password_handling': False, 'args': []}

def probe_12_ssl_crl_param():
    """O05 [D]: Check if patch D adds support for sslcrl parameter (not required by spec but present in D)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslcrl': '/path/to/crl.pem'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            sslcrl_args = [arg for arg in args if arg.startswith('--sslcrl') or arg.startswith('-c sslcrl=')]
            return len(sslcrl_args)
        return 0

def probe_13_ssl_mode_values():
    """O02: runshell_db should handle various sslmode values correctly"""
    from django.db.backends.postgresql.client import DatabaseClient
    modes = ['disable', 'allow', 'prefer', 'require', 'verify-ca', 'verify-full']
    results = {}
    for mode in modes:
        conn_params = {'database': 'testdb', 'sslmode': mode}
        with patch('subprocess.run') as mock_run:
            try:
                DatabaseClient.runshell_db(conn_params)
            except Exception:
                pass
            if mock_run.called:
                args = mock_run.call_args[0][0] if mock_run.call_args else []
                sslmode_args = [arg for arg in args if arg.startswith('-c sslmode=')]
                results[mode] = len(sslmode_args)
            else:
                results[mode] = 0
    return results

def probe_14_ssl_cert_paths():
    """O03-O05: runshell_db should handle various ssl cert/key path formats"""
    from django.db.backends.postgresql.client import DatabaseClient
    paths = ['/etc/ssl/certs/ca.crt', 'relative/path.crt', 'C:\\Windows\\cert.crt', '']
    results = {}
    for path in paths:
        conn_params = {'database': 'testdb', 'sslcert': path}
        with patch('subprocess.run') as mock_run:
            try:
                DatabaseClient.runshell_db(conn_params)
            except Exception:
                pass
            if mock_run.called:
                args = mock_run.call_args[0][0] if mock_run.call_args else []
                sslcert_args = [arg for arg in args if arg.startswith('-c sslcert=')]
                results[path] = len(sslcert_args) if path else 0
            else:
                results[path] = 0
    return results

def probe_15_signal_handling_preserved():
    """PRESERVE: runshell_db should preserve existing behavior for signal handling"""
    from django.db.backends.postgresql.client import DatabaseClient
    import signal
    # Save original handler
    orig_handler = signal.getsignal(signal.SIGINT)
    conn_params = {'database': 'testdb'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        # Check if SIGINT handler was temporarily changed and restored
        # We can't directly observe the handler state after, but we can check the flow
        # Instead, verify that the function attempts to restore the handler
        # This is structural - we'll check that the code path exists by looking at args
        if mock_run.called:
            return {'signal_handling_attempted': True}
        return {'signal_handling_attempted': False}

def probe_16_error_handling_preserved():
    """PRESERVE: runshell_db should preserve existing behavior for error handling"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Test with invalid executable to trigger OSError
    original_executable = DatabaseClient.executable_name
    DatabaseClient.executable_name = 'nonexistent_executable_12345'
    try:
        conn_params = {'database': 'testdb'}
        with patch('subprocess.run') as mock_run:
            try:
                DatabaseClient.runshell_db(conn_params)
                return {'error_handled': False}
            except OSError:
                return {'error_handled': True}
            except Exception as e:
                return {'error_handled': False, 'other_error': type(e).__name__}
    finally:
        DatabaseClient.executable_name = original_executable

def probe_17_ssl_options_in_env():
    """O02-O05 [A,B,C]: Check if patches A,B,C set SSL environment variables"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'verify-full', 'sslrootcert': '/ca.crt'}
    with patch('subprocess.run') as mock_run, patch('os.environ.copy') as mock_env_copy:
        mock_env = {'PATH': '/usr/bin'}
        mock_env_copy.return_value = mock_env.copy()
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        # Check if environment variables were set by examining the mock
        # Since we can't observe the actual env modification, we'll check if the code path
        # that sets PGSSLMODE etc. was taken by looking at whether the env copy was modified
        # We'll simulate by checking if the mock_env_copy was called and then check for expected keys
        if mock_env_copy.called:
            # In patches A,B,C, they set env vars, so we expect the mock_env to have those keys
            # But we can't see the modifications in this mock setup, so we'll return a marker
            return {'env_vars_set': True, 'env_keys': list(mock_env.keys())}
        return {'env_vars_set': False, 'env_keys': list(mock_env.keys())}

def probe_18_ssl_with_host_port_user():
    """O06: runshell_db should preserve existing behavior for non-SSL parameters when SSL params also present"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'host': 'db.example.com',
        'port': '5433',
        'user': 'myuser',
        'sslmode': 'verify-full',
        'sslcert': '/certs/client.crt'
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            # Check for expected non-SSL args
            has_host = '-h' in args and 'db.example.com' in args
            has_port = '-p' in args and '5433' in args
            has_user = '-U' in args and 'myuser' in args
            has_db = 'testdb' in args
            # Check for SSL args
            ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
            return {
                'has_host': has_host,
                'has_port': has_port,
                'has_user': has_user,
                'has_db': has_db,
                'ssl_args_count': len(ssl_args)
            }
        return {}

def probe_19_ssl_mode_none():
    """O02: runshell_db should not add sslmode argument when sslmode is None"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': None}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            sslmode_args = [arg for arg in args if arg.startswith('-c sslmode=')]
            return len(sslmode_args)
        return 0

def probe_20_ssl_cert_empty_string():
    """O04: runshell_db should not add sslcert argument when sslcert is empty string"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslcert': ''}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            args = mock_run.call_args[0][0] if mock_run.call_args else []
            sslcert_args = [arg for arg in args if arg.startswith('-c sslcert=')]
            return len(sslcert_args)
        return 0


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
