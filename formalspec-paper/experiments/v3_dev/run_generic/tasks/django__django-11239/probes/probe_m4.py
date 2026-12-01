import os
import signal
from unittest.mock import patch, MagicMock

def probe_01_sslmode_present():
    """O02: runshell_db adds -c sslmode=... when sslmode is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'verify-full'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslmode_args = [arg for arg in args if arg.startswith('-c sslmode=')]
    return sslmode_args

def probe_02_sslrootcert_present():
    """O03: runshell_db adds -c sslrootcert=... when sslrootcert is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslrootcert': '/path/to/ca.crt'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslrootcert_args = [arg for arg in args if arg.startswith('-c sslrootcert=')]
    return sslrootcert_args

def probe_03_sslcert_present():
    """O04: runshell_db adds -c sslcert=... when sslcert is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslcert': '/path/to/client.crt'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslcert_args = [arg for arg in args if arg.startswith('-c sslcert=')]
    return sslcert_args

def probe_04_sslkey_present():
    """O05: runshell_db adds -c sslkey=... when sslkey is present in connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslkey': '/path/to/client.key'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslkey_args = [arg for arg in args if arg.startswith('-c sslkey=')]
    return sslkey_args

def probe_05_all_ssl_params_present():
    """O01: runshell_db includes all SSL certificate and key parameters from connection options"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'sslmode': 'require',
        'sslrootcert': '/ca.crt',
        'sslcert': '/client.crt',
        'sslkey': '/client.key'
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
    return sorted(ssl_args)

def probe_06_no_ssl_params():
    """PRESERVE: runshell_db preserves existing behavior when no SSL params are present"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'user': 'testuser', 'host': 'localhost', 'port': '5432'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    # Check non-SSL args are present and correct
    result = {
        'has_user': '-U' in args and 'testuser' in args,
        'has_host': '-h' in args and 'localhost' in args,
        'has_port': '-p' in args and '5432' in args,
        'has_dbname': 'testdb' in args,
        'ssl_args_count': len([a for a in args if a.startswith('-c ssl')])
    }
    return result

def probe_07_empty_ssl_params():
    """O02-O05: runshell_db handles empty string SSL parameters (edge case)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'sslmode': '',
        'sslrootcert': '',
        'sslcert': '',
        'sslkey': ''
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
    return len(ssl_args)

def probe_08_none_ssl_params():
    """O02-O05: runshell_db handles None SSL parameters (edge case)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'sslmode': None,
        'sslrootcert': None,
        'sslcert': None,
        'sslkey': None
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
    return len(ssl_args)

def probe_09_mixed_ssl_params():
    """O01-O05: runshell_db handles partial SSL parameters (only some present)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'sslmode': 'verify-ca',
        'sslcert': '/client.crt'
        # missing sslrootcert and sslkey
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
    return sorted(ssl_args)

def probe_10_preserve_password_handling():
    """PRESERVE: runshell_db preserves existing password handling behavior"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'password': 'secret123'}
    with patch('os.environ.copy') as mock_env_copy, \
         patch('subprocess.run') as mock_run:
        mock_env_copy.return_value = {}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    env = mock_env_copy.return_value
    return 'PGPASSWORD' in env

def probe_11_preserve_signal_handling():
    """PRESERVE: runshell_db preserves existing signal handling behavior"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb'}
    with patch('signal.getsignal') as mock_getsignal, \
         patch('signal.signal') as mock_signal, \
         patch('subprocess.run') as mock_run:
        mock_getsignal.return_value = signal.SIG_DFL
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    # Check that SIGINT was set to SIG_IGN and then restored
    calls = mock_signal.call_args_list
    sigint_calls = [call for call in calls if call[0][0] == signal.SIGINT]
    return len(sigint_calls)

def probe_12_sslmode_verify_ca():
    """O02: runshell_db correctly formats sslmode=verify-ca"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'verify-ca'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslmode_arg = next((arg for arg in args if arg.startswith('-c sslmode=')), None)
    return sslmode_arg

def probe_13_sslrootcert_with_spaces():
    """O03: runshell_db handles sslrootcert path with spaces (edge case)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslrootcert': '/path/with spaces/ca.crt'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslrootcert_arg = next((arg for arg in args if arg.startswith('-c sslrootcert=')), None)
    return sslrootcert_arg

def probe_14_sslcert_absolute_path():
    """O04: runshell_db handles absolute sslcert path"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslcert': '/etc/ssl/certs/client.crt'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslcert_arg = next((arg for arg in args if arg.startswith('-c sslcert=')), None)
    return sslcert_arg

def probe_15_sslkey_permissions():
    """O05: runshell_db handles sslkey parameter without modifying permissions (behavior observation)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslkey': '/private/key.pem'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslkey_arg = next((arg for arg in args if arg.startswith('-c sslkey=')), None)
    return sslkey_arg

def probe_16_preserve_host_port_user_db():
    """PRESERVE: runshell_db preserves existing behavior for non-SSL connection parameters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'mydb',
        'user': 'myuser',
        'host': 'db.example.com',
        'port': '5433',
        'password': 'mypass'
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    result = {
        'dbname': 'mydb' in args,
        'user_flag': '-U' in args and 'myuser' in args,
        'host_flag': '-h' in args and 'db.example.com' in args,
        'port_flag': '-p' in args and '5433' in args,
        'password_env': 'PGPASSWORD' in (mock_run.call_args[1].get('env', {}) if mock_run.called else {})
    }
    return result

def probe_17_sslmode_disable():
    """O02: runshell_db handles sslmode=disable correctly"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': 'testdb', 'sslmode': 'disable'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    sslmode_arg = next((arg for arg in args if arg.startswith('-c sslmode=')), None)
    return sslmode_arg

def probe_18_empty_database_name():
    """PRESERVE: runshell_db handles empty database name correctly"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'database': '', 'user': 'testuser'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    # Should still include the empty database name
    return 'database' in args or '' in args

def probe_19_ssl_params_with_special_chars():
    """O01-O05: runshell_db handles SSL parameters with special characters"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'sslmode': 'verify-full',
        'sslrootcert': '/path/to/ca.crt',
        'sslcert': '/path/to/client.crt',
        'sslkey': '/path/to/client.key'
    }
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    ssl_args = [arg for arg in args if arg.startswith('-c ssl')]
    # Check that all expected SSL args are present
    expected_ssl_keys = ['sslmode', 'sslrootcert', 'sslcert', 'sslkey']
    found_keys = [arg.split('=')[0].split(' ')[-1] for arg in ssl_args]
    return sorted(found_keys)

def probe_20_no_database_param():
    """PRESERVE: runshell_db handles missing database parameter"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {'user': 'testuser'}
    with patch('subprocess.run') as mock_run:
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
    args = mock_run.call_args[0][0] if mock_run.called else []
    # Should have empty string as database name
    return args[-1] if args else None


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
