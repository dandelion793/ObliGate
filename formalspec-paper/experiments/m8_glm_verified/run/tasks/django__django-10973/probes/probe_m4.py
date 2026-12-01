def probe_01_subprocess_function():
    """O01: runshell_db should use subprocess.run instead of subprocess.check_call"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb'}
    mock_subprocess = MagicMock()

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    return {
        'subprocess_run_called': mock_subprocess.run.called,
        'subprocess_check_call_called': mock_subprocess.check_call.called,
    }


def probe_02_pgpassword_env_with_password():
    """O02: When conn_params contains a non-empty password, PGPASSWORD should be in subprocess env"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'password': 'mysecret'}
    captured_env = None

    def capture_env(*args, **kwargs):
        nonlocal captured_env
        captured_env = kwargs.get('env')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_env
    mock_subprocess.check_call.side_effect = capture_env

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    return {
        'env_passed': captured_env is not None,
        'pgpassword_in_env': 'PGPASSWORD' in captured_env if captured_env else None,
        'pgpassword_value': captured_env.get('PGPASSWORD') if captured_env else None,
    }


def probe_03_no_pgpassword_without_password():
    """O03: When conn_params does not contain a password, PGPASSWORD should not appear in subprocess env"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'user': 'testuser'}
    captured_env = None

    def capture_env(*args, **kwargs):
        nonlocal captured_env
        captured_env = kwargs.get('env')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_env
    mock_subprocess.check_call.side_effect = capture_env

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    return {
        'env_passed': captured_env is not None,
        'pgpassword_in_env': 'PGPASSWORD' in captured_env if captured_env else None,
    }


def probe_03b_empty_password_no_pgpassword():
    """O03: When conn_params contains an empty password string, PGPASSWORD should not appear in subprocess env"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'password': ''}
    captured_env = None

    def capture_env(*args, **kwargs):
        nonlocal captured_env
        captured_env = kwargs.get('env')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_env
    mock_subprocess.check_call.side_effect = capture_env

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    return {
        'env_passed': captured_env is not None,
        'pgpassword_in_env': 'PGPASSWORD' in captured_env if captured_env else None,
    }


def probe_04_no_pgpassfile_in_environ():
    """O04: runshell_db should no longer set or delete PGPASSFILE in os.environ"""
    import os
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    saved = os.environ.pop('PGPASSFILE', None)
    conn_params = {'database': 'testdb', 'password': 'secret'}
    pgpassfile_during = None

    def capture_pgpassfile(*args, **kwargs):
        nonlocal pgpassfile_during
        pgpassfile_during = os.environ.get('PGPASSFILE')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_pgpassfile
    mock_subprocess.check_call.side_effect = capture_pgpassfile

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    pgpassfile_after = os.environ.get('PGPASSFILE')
    if saved is not None:
        os.environ['PGPASSFILE'] = saved
    else:
        os.environ.pop('PGPASSFILE', None)

    return {
        'pgpassfile_set_during_call': pgpassfile_during is not None,
        'pgpassfile_present_after_call': pgpassfile_after is not None,
    }


def probe_05_no_namedtempfile_created():
    """O05: runshell_db should no longer create a NamedTemporaryFile for a .pgpass file"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql import client as client_module
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'password': 'secret'}
    mock_subprocess = MagicMock()
    ntf_in_module = hasattr(client_module, 'NamedTemporaryFile')
    ntf_called = False

    if ntf_in_module:
        mock_ntf = MagicMock()
        mock_ntf.return_value.name = '/tmp/fake_pgpass'
        with patch.object(client_module, 'NamedTemporaryFile', mock_ntf), \
             patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
             patch('django.db.backends.postgresql.client.signal'):
            DatabaseClient.runshell_db(conn_params)
            ntf_called = mock_ntf.called
    else:
        with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
             patch('django.db.backends.postgresql.client.signal'):
            DatabaseClient.runshell_db(conn_params)

    return {
        'namedtempfile_in_module': ntf_in_module,
        'namedtempfile_called': ntf_called,
    }


def probe_06_escape_pgpass_removed():
    """O06: The _escape_pgpass function should be removed from the module"""
    from django.db.backends.postgresql import client
    return {
        'escape_pgpass_exists': hasattr(client, '_escape_pgpass'),
    }


def probe_07_namedtempfile_import_removed():
    """O07: The import of NamedTemporaryFile should be removed from the module"""
    from django.db.backends.postgresql import client
    return {
        'namedtempfile_in_module': hasattr(client, 'NamedTemporaryFile'),
    }


def probe_08_args_full_params():
    """O08: Command-line arguments should remain unchanged with all connection params present"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {
        'database': 'mydb',
        'user': 'myuser',
        'host': 'myhost',
        'port': '5432',
        'password': 'mypass',
    }
    mock_subprocess = MagicMock()

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    if mock_subprocess.run.called:
        call_args = mock_subprocess.run.call_args
    elif mock_subprocess.check_call.called:
        call_args = mock_subprocess.check_call.call_args
    else:
        call_args = None

    return {
        'args': list(call_args[0][0]) if call_args else None,
    }


def probe_08b_args_minimal_params():
    """O08: Command-line arguments with only database name and no optional params"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb'}
    mock_subprocess = MagicMock()

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    if mock_subprocess.run.called:
        call_args = mock_subprocess.run.call_args
    elif mock_subprocess.check_call.called:
        call_args = mock_subprocess.check_call.call_args
    else:
        call_args = None

    return {
        'args': list(call_args[0][0]) if call_args else None,
    }


def probe_09_sigint_handling():
    """O09: runshell_db should ignore SIGINT during subprocess execution and restore afterward"""
    import signal
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb'}
    original_handler = signal.getsignal(signal.SIGINT)
    handler_during_call = None

    def capture_handler(*args, **kwargs):
        nonlocal handler_during_call
        handler_during_call = signal.getsignal(signal.SIGINT)

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_handler
    mock_subprocess.check_call.side_effect = capture_handler

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess):
        DatabaseClient.runshell_db(conn_params)

    handler_after_call = signal.getsignal(signal.SIGINT)

    return {
        'sigint_ignored_during_call': handler_during_call is signal.SIG_IGN,
        'handler_restored_after_call': handler_after_call is original_handler,
    }


def probe_10_env_based_on_os_environ():
    """O10: The subprocess environment should be based on os.environ with PGPASSWORD added when password present"""
    import os
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    test_key = '_DJANGO_PROBE_TEST_'
    saved = os.environ.get(test_key)
    os.environ[test_key] = 'probe_value'

    conn_params = {'database': 'testdb', 'password': 'secret'}
    captured_env = None

    def capture_env(*args, **kwargs):
        nonlocal captured_env
        captured_env = kwargs.get('env')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_env
    mock_subprocess.check_call.side_effect = capture_env

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    if saved is not None:
        os.environ[test_key] = saved
    else:
        os.environ.pop(test_key, None)

    result = {'env_passed': captured_env is not None}
    if captured_env is not None:
        result['env_inherits_os_environ'] = captured_env.get(test_key) == 'probe_value'
        result['env_is_os_environ_object'] = captured_env is os.environ
        result['pgpassword_in_env'] = 'PGPASSWORD' in captured_env
        result['pgpassword_value'] = captured_env.get('PGPASSWORD')
    return result


def probe_11_runshell_delegates():
    """O11: runshell should continue to delegate to runshell_db with self.connection.get_connection_params()"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    mock_connection = MagicMock()
    expected_params = {
        'database': 'testdb', 'user': 'testuser', 'password': 'secret',
        'host': 'localhost', 'port': 5432,
    }
    mock_connection.get_connection_params.return_value = expected_params

    with patch.object(DatabaseClient, 'runshell_db') as mock_runshell_db:
        client = DatabaseClient(mock_connection)
        client.runshell()

    return {
        'runshell_db_called': mock_runshell_db.called,
        'conn_params': mock_runshell_db.call_args[0][0] if mock_runshell_db.called else None,
    }


def probe_preserve_pgpassword_exact_value():
    """PRESERVE: PGPASSWORD value should exactly match the password from conn_params without escaping"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'password': 'p@ss:w\\rd'}
    captured_env = None

    def capture_env(*args, **kwargs):
        nonlocal captured_env
        captured_env = kwargs.get('env')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_env
    mock_subprocess.check_call.side_effect = capture_env

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    pgpassword = captured_env.get('PGPASSWORD') if captured_env and 'PGPASSWORD' in captured_env else None
    return {
        'pgpassword_value': pgpassword,
        'password_exact_match': pgpassword == 'p@ss:w\\rd' if pgpassword is not None else None,
    }


def probe_preserve_no_password_in_args():
    """PRESERVE: Password should never appear in command-line arguments passed to the subprocess"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'user': 'myuser', 'password': 'supersecret'}
    mock_subprocess = MagicMock()

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    if mock_subprocess.run.called:
        call_args = mock_subprocess.run.call_args
    elif mock_subprocess.check_call.called:
        call_args = mock_subprocess.check_call.call_args
    else:
        call_args = None

    args = list(call_args[0][0]) if call_args else []
    return {
        'password_in_args': 'supersecret' in args,
        'args': args,
    }


def probe_preserve_port_string_conversion():
    """PRESERVE: Port should be converted to string in command-line arguments"""
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    conn_params = {'database': 'testdb', 'port': 5432}
    mock_subprocess = MagicMock()

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    if mock_subprocess.run.called:
        call_args = mock_subprocess.run.call_args
    elif mock_subprocess.check_call.called:
        call_args = mock_subprocess.check_call.call_args
    else:
        call_args = None

    args = list(call_args[0][0]) if call_args else []
    port_idx = args.index('-p') + 1 if '-p' in args else None
    port_value = args[port_idx] if port_idx is not None and port_idx < len(args) else None
    return {
        'args': args,
        'port_value': port_value,
        'port_is_string': isinstance(port_value, str) if port_value is not None else None,
    }


def probe_preserve_pgpassword_not_in_os_environ():
    """PRESERVE: PGPASSWORD should not be leaked into os.environ during or after the call"""
    import os
    from unittest.mock import patch, MagicMock
    from django.db.backends.postgresql.client import DatabaseClient

    saved = os.environ.pop('PGPASSWORD', None)
    conn_params = {'database': 'testdb', 'password': 'secret'}
    pgpassword_during = None

    def capture_pgpassword(*args, **kwargs):
        nonlocal pgpassword_during
        pgpassword_during = os.environ.get('PGPASSWORD')

    mock_subprocess = MagicMock()
    mock_subprocess.run.side_effect = capture_pgpassword
    mock_subprocess.check_call.side_effect = capture_pgpassword

    with patch('django.db.backends.postgresql.client.subprocess', mock_subprocess), \
         patch('django.db.backends.postgresql.client.signal'):
        DatabaseClient.runshell_db(conn_params)

    pgpassword_after = os.environ.get('PGPASSWORD')
    if saved is not None:
        os.environ['PGPASSWORD'] = saved
    else:
        os.environ.pop('PGPASSWORD', None)

    return {
        'pgpassword_in_os_environ_during_call': pgpassword_during is not None,
        'pgpassword_in_os_environ_after_call': pgpassword_after is not None,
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
