"""Behaviour probes for PostgreSQL client certificate support in dbshell."""


def _capture_psql_invocation(DatabaseClient, conn_params):
    """
    Mock subprocess.run and os.environ, call runshell_db,
    and return the psql invocation details.
    Returns dict with 'args' (list of str) and 'pg_env' (dict of PG* env vars).
    An exception raised by runshell_db propagates as an observation.
    """
    import subprocess
    import os

    captured = {}
    original_run = subprocess.run
    original_environ = os.environ
    clean_env = {}

    def mock_run(args, **kwargs):
        captured['args'] = list(args)
        captured['env'] = dict(kwargs.get('env', {}))
        class _OK:
            returncode = 0
        return _OK()

    subprocess.run = mock_run
    os.environ = clean_env
    try:
        DatabaseClient.runshell_db(conn_params)
    finally:
        subprocess.run = original_run
        os.environ = original_environ

    args = captured.get('args', [])
    env = captured.get('env', {})
    pg_env = {k: v for k, v in sorted(env.items()) if k.startswith('PG')}
    return {'args': args, 'pg_env': pg_env}


def probe_01_sslcert_present():
    """O01: sslcert option from conn_params['OPTIONS'] is passed to psql subprocess"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslcert': '/etc/ssl/client.crt'}
    })


def probe_02_sslcert_empty_string():
    """O01: sslcert as empty string in OPTIONS should not be passed to psql"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslcert': ''}
    })


def probe_03_sslkey_present():
    """O02: sslkey option from conn_params['OPTIONS'] is passed to psql subprocess"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslkey': '/etc/ssl/client.key'}
    })


def probe_04_sslkey_empty_string():
    """O02: sslkey as empty string in OPTIONS should not be passed to psql"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslkey': ''}
    })


def probe_05_sslrootcert_present():
    """O03: sslrootcert option from conn_params['OPTIONS'] is passed to psql subprocess"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslrootcert': '/etc/ssl/ca.crt'}
    })


def probe_06_sslrootcert_empty_string():
    """O03: sslrootcert as empty string in OPTIONS should not be passed to psql"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslrootcert': ''}
    })


def probe_07_sslmode_present():
    """O04: sslmode option from conn_params['OPTIONS'] is passed to psql subprocess"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslmode': 'verify-ca'}
    })


def probe_08_sslmode_empty_string():
    """O04: sslmode as empty string in OPTIONS should not be passed to psql"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslmode': ''}
    })


def probe_09_all_ssl_options():
    """O01-O04: All four SSL options together are passed to psql subprocess"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'mydb',
        'OPTIONS': {
            'sslmode': 'verify-full',
            'sslrootcert': '/etc/ssl/ca.crt',
            'sslcert': '/etc/ssl/client.crt',
            'sslkey': '/etc/ssl/client.key'
        }
    })


def probe_10_partial_ssl_mode_and_rootcert():
    """O01-O04: Only sslmode and sslrootcert present, sslcert and sslkey absent"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'mydb',
        'OPTIONS': {
            'sslmode': 'require',
            'sslrootcert': '/etc/ssl/ca.crt'
        }
    })


def probe_11_options_dict_no_ssl_keys():
    """O05: OPTIONS dict present but contains no SSL-related keys, no extra args or env"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'timeout': 30, 'options': '-c search_path=myschema'}
    })


def probe_12_no_options_basic_params():
    """PRESERVE: No OPTIONS dict, basic connection params produce same psql args as before"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'user': 'testuser',
        'host': 'localhost',
        'port': 5432,
    })


def probe_13_password_env_var():
    """PRESERVE: PGPASSWORD environment variable is still set when password is provided"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'user': 'testuser',
        'password': 'secret123',
    })


def probe_14_all_basic_params_with_password():
    """PRESERVE: All basic connection params including password produce same psql invocation"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'mydb',
        'user': 'myuser',
        'host': 'db.example.com',
        'port': 5433,
        'password': 'pass123',
    })


def probe_15_empty_conn_params():
    """PRESERVE: Empty conn_params produces minimal psql invocation"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {})


def probe_16_ssl_with_all_basic_params():
    """O01-O04 + PRESERVE: SSL options alongside all basic connection params and password"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'mydb',
        'user': 'myuser',
        'host': 'db.example.com',
        'port': 5433,
        'password': 'pass123',
        'OPTIONS': {
            'sslmode': 'verify-ca',
            'sslrootcert': '/etc/ssl/ca.crt',
            'sslcert': '/etc/ssl/client.crt',
            'sslkey': '/etc/ssl/client.key'
        }
    })


def probe_17_options_none_value():
    """O01-O04: OPTIONS key present but value is None (edge case, may raise exception)"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': None
    })


def probe_18_empty_options_dict():
    """O05: OPTIONS key present but empty dict, no extra args or env vars added"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {}
    })


def probe_19_sslcert_none_value():
    """O01: sslcert with None value in OPTIONS (edge case, should not be passed)"""
    from django.db.backends.postgresql.client import DatabaseClient
    return _capture_psql_invocation(DatabaseClient, {
        'database': 'testdb',
        'OPTIONS': {'sslcert': None}
    })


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
