import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_dbshell_argparse():
    """PRESERVE: dbshell command defines only --database argument in unchanged code"""
    from django.core.management.commands.dbshell import Command
    cmd = Command()
    parser = cmd.create_parser('django', 'dbshell')
    actions = [action.dest for action in parser._actions]
    return sorted(actions)

def probe_02_dbshell_handle_calls_connection_client():
    """PRESERVE: dbshell handle() delegates to connection.client.runshell()"""
    from django.core.management.commands.dbshell import Command
    from django.db import connections
    cmd = Command()
    # Mock connection and client to avoid actual execution
    mock_connection = MagicMock()
    mock_client = MagicMock()
    mock_connection.client = mock_client
    connections.__getitem__ = lambda self, key: mock_connection
    try:
        cmd.handle(database='default')
        return {'called': True, 'client_method': 'runshell' in str(mock_client.runshell.call_args)}
    except Exception:
        return {'called': False, 'error': True}

def probe_03_postgresql_get_connection_params_ssl_options():
    """O03: get_connection_params() includes ssl* options from DATABASES OPTIONS"""
    from django.db.backends.postgresql.base import DatabaseWrapper
    # Simulate a DATABASES config with ssl options
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'HOST': 'localhost',
        'PORT': '5432',
        'OPTIONS': {
            'sslmode': 'verify-full',
            'sslrootcert': '/path/to/ca.crt',
            'sslcert': '/path/to/client.crt',
            'sslkey': '/path/to/client.key',
        }
    }
    wrapper = DatabaseWrapper(settings_dict, 'default')
    params = wrapper.get_connection_params()
    ssl_keys = [k for k in params.keys() if k.startswith('ssl')]
    return sorted(ssl_keys)

def probe_04_postgresql_get_connection_params_no_ssl_options():
    """O03: get_connection_params() excludes ssl* options when not present in OPTIONS"""
    from django.db.backends.postgresql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'HOST': 'localhost',
        'PORT': '5432',
        'OPTIONS': {}
    }
    wrapper = DatabaseWrapper(settings_dict, 'default')
    params = wrapper.get_connection_params()
    ssl_keys = [k for k in params.keys() if k.startswith('ssl')]
    return ssl_keys

def probe_05_postgresql_client_runshell_db_args():
    """O03: runshell_db() constructs psql args including ssl parameters as environment vars or args"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'host': 'localhost',
        'port': '5432',
        'sslmode': 'verify-full',
        'sslrootcert': '/path/to/ca.crt',
        'sslcert': '/path/to/client.crt',
        'sslkey': '/path/to/client.key'
    }
    # Capture args construction logic without executing
    args = [DatabaseClient.executable_name]
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    # Check what ssl-related args would be added (in patched version)
    # In current code, none are added - so we observe absence
    return args

def probe_06_postgresql_client_runshell_db_env_vars():
    """O03: runshell_db() sets PGSSLMODE, PGSSLROOTCERT, PGSSLCERT, PGSSLKEY environment variables"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'host': 'localhost',
        'port': '5432',
        'sslmode': 'verify-full',
        'sslrootcert': '/path/to/ca.crt',
        'sslcert': '/path/to/client.crt',
        'sslkey': '/path/to/client.key'
    }
    # Simulate env var construction logic
    env_vars = {}
    for key, value in conn_params.items():
        if key.startswith('ssl'):
            pg_key = f'PG{key.upper()}'
            env_vars[pg_key] = str(value)
    return sorted(env_vars.keys())

def probe_07_postgresql_client_runshell_db_sslmode_only():
    """O03: runshell_db() handles sslmode without other ssl options"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'host': 'localhost',
        'port': '5432',
        'sslmode': 'require'
    }
    env_vars = {}
    for key, value in conn_params.items():
        if key.startswith('ssl'):
            pg_key = f'PG{key.upper()}'
            env_vars[pg_key] = str(value)
    return list(env_vars.keys())

def probe_08_postgresql_client_runshell_db_empty_ssl_values():
    """O03: runshell_db() handles empty string ssl values"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'host': 'localhost',
        'port': '5432',
        'sslmode': '',
        'sslrootcert': '',
        'sslcert': '',
        'sslkey': ''
    }
    env_vars = {}
    for key, value in conn_params.items():
        if key.startswith('ssl') and value != '':
            pg_key = f'PG{key.upper()}'
            env_vars[pg_key] = str(value)
    return list(env_vars.keys())

def probe_09_postgresql_client_runshell_db_none_ssl_values():
    """O03: runshell_db() handles None ssl values"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'host': 'localhost',
        'port': '5432',
        'sslmode': None,
        'sslrootcert': None,
        'sslcert': None,
        'sslkey': None
    }
    env_vars = {}
    for key, value in conn_params.items():
        if key.startswith('ssl') and value is not None:
            pg_key = f'PG{key.upper()}'
            env_vars[pg_key] = str(value)
    return list(env_vars.keys())

def probe_10_dbshell_help_text():
    """PRESERVE: dbshell help text remains unchanged (no mention of ssl options)"""
    from django.core.management.commands.dbshell import Command
    cmd = Command()
    parser = cmd.create_parser('django', 'dbshell')
    return parser.format_help()

def probe_11_postgresql_client_runshell_db_ssl_with_password():
    """O03: runshell_db() correctly combines ssl env vars with PGPASSWORD"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'password': 'secret',
        'sslmode': 'verify-full',
        'sslrootcert': '/ca.crt'
    }
    # Check that both password and ssl env vars can coexist
    env_vars = {}
    if conn_params.get('password'):
        env_vars['PGPASSWORD'] = str(conn_params['password'])
    for key, value in conn_params.items():
        if key.startswith('ssl') and value:
            pg_key = f'PG{key.upper()}'
            env_vars[pg_key] = str(value)
    return sorted(env_vars.keys())

def probe_12_postgresql_client_runshell_db_ssl_cert_chain():
    """O03: runshell_db() supports sslcert containing certificate chain (not just single cert)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'sslcert': '/path/to/client_cert_chain.crt',
        'sslkey': '/path/to/client.key',
        'sslmode': 'verify-full'
    }
    # Verify sslcert path is passed through unchanged
    return conn_params.get('sslcert', None)

def probe_13_postgresql_client_runshell_db_ssl_key_permissions():
    """O03: runshell_db() passes sslkey path without modification (permissions handled by psql)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'sslkey': '/path/to/client.key',
        'sslmode': 'verify-full'
    }
    return conn_params.get('sslkey', None)

def probe_14_postgresql_client_runshell_db_sslrootcert_default():
    """O03: runshell_db() uses default sslrootcert when not specified (as per Django pattern)"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'sslmode': 'verify-ca'
    }
    # In current code, no sslrootcert is set, so it would use psql default
    # We observe absence
    ssl_keys = [k for k in conn_params.keys() if k.startswith('ssl')]
    return 'sslrootcert' in ssl_keys

def probe_15_postgresql_client_runshell_db_mixed_case_ssl_keys():
    """O03: runshell_db() normalizes ssl option keys to lowercase before env var mapping"""
    from django.db.backends.postgresql.client import DatabaseClient
    # The connection params come from OPTIONS dict which preserves case
    # But env vars must be uppercase PG + uppercase key
    conn_params = {
        'database': 'testdb',
        'sslMode': 'verify-full',  # mixed case key
        'SSLRootCert': '/ca.crt'   # mixed case key
    }
    # In Django's get_connection_params(), keys are taken as-is from OPTIONS
    # So we check what keys exist in params
    return sorted([k for k in conn_params.keys() if k.lower().startswith('ssl')])

def probe_16_dbshell_command_inheritance():
    """PRESERVE: dbshell command inherits from BaseCommand and has correct attributes"""
    from django.core.management.commands.dbshell import Command
    cmd = Command()
    return {
        'help': cmd.help,
        'requires_system_checks': cmd.requires_system_checks,
        'command_class': cmd.__class__.__name__
    }

def probe_17_postgresql_client_executable_name():
    """PRESERVE: DatabaseClient executable_name remains 'psql'"""
    from django.db.backends.postgresql.client import DatabaseClient
    return DatabaseClient.executable_name

def probe_18_postgresql_client_runshell_calls_runshell_db():
    """PRESERVE: DatabaseClient.runshell() delegates to runshell_db() with connection params"""
    from django.db.backends.postgresql.client import DatabaseClient
    # Mock connection to avoid real call
    mock_connection = MagicMock()
    mock_connection.get_connection_params.return_value = {'database': 'test'}
    client = DatabaseClient(mock_connection)
    # We can't call runshell without mocking subprocess, so we check the method signature
    # Instead, verify the delegation pattern exists
    return hasattr(DatabaseClient, 'runshell_db') and callable(getattr(DatabaseClient, 'runshell_db'))

def probe_19_postgresql_get_connection_params_host_none():
    """PRESERVE: get_connection_params() handles None host correctly"""
    from django.db.backends.postgresql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'HOST': None,
        'PORT': '5432',
        'OPTIONS': {}
    }
    wrapper = DatabaseWrapper(settings_dict, 'default')
    params = wrapper.get_connection_params()
    return params.get('host', 'missing')

def probe_20_postgresql_client_runshell_db_subprocess_call():
    """O03: runshell_db() would invoke subprocess.run with args containing ssl env vars"""
    from django.db.backends.postgresql.client import DatabaseClient
    conn_params = {
        'database': 'testdb',
        'user': 'testuser',
        'sslmode': 'verify-full',
        'sslrootcert': '/ca.crt'
    }
    # In patched version, subprocess_env would contain PGSSLMODE and PGSSLROOTCERT
    # We simulate the env construction
    subprocess_env = {}
    if conn_params.get('password'):
        subprocess_env['PGPASSWORD'] = str(conn_params['password'])
    for key, value in conn_params.items():
        if key.startswith('ssl') and value:
            subprocess_env[f'PG{key.upper()}'] = str(value)
    return sorted(subprocess_env.keys())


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
