import os
import signal
import subprocess
from unittest.mock import patch, MagicMock

def probe_01_uses_subprocess_run():
    """O01: runshell_db should use subprocess.run() instead of subprocess.check_call()
    Observes whether subprocess.run is called (via mock) vs subprocess.check_call.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call:
        # Mock connection params without password to avoid side effects
        conn_params = {'database': 'testdb'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass  # Ignore errors; we only care about which subprocess function was called
        return {
            'run_called': mock_run.called,
            'check_call_called': mock_check_call.called
        }

def probe_02_sets_pgpw_with_password():
    """O02: runshell_db should set PGPASSWORD environment variable when password is present
    Observes whether PGPASSWORD is set in the env passed to subprocess.run.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'password': 'secret123'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env', {})
            return {'pgpassword_set': 'PGPASSWORD' in env and env['PGPASSWORD'] == 'secret123'}
        return {'pgpassword_set': False}

def probe_03_no_pgpw_without_password():
    """O03: runshell_db should not set PGPASSWORD when no password is present
    O03 [A vs C]: Patch C sets env=None when no password, which may cause subprocess to inherit no env;
    Patch A/D set env=os.environ.copy() always, so PGPASSWORD won't be set but env is full.
    This probe observes the env's PGPASSWORD presence and whether env is None or a dict.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env')
            return {
                'env_is_none': env is None,
                'pgpassword_in_env': isinstance(env, dict) and 'PGPASSWORD' in env
            }
        return {'env_is_none': None, 'pgpassword_in_env': None}

def probe_04_preserves_sigint_handling():
    """PRESERVE: runshell_db should preserve existing signal handling for SIGINT
    Observes the SIGINT handler before and after runshell_db call.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    original_handler = signal.getsignal(signal.SIGINT)
    conn_params = {'database': 'testdb'}
    try:
        DatabaseClient.runshell_db(conn_params)
    except Exception:
        pass
    final_handler = signal.getsignal(signal.SIGINT)
    return {
        'original_handler': original_handler,
        'final_handler': final_handler,
        'handlers_equal': original_handler == final_handler
    }

def probe_05_preserves_all_conn_params():
    """PRESERVE: runshell_db should preserve behavior for all connection parameter combinations
    Tests with host, port, user, database, password — observes args passed to subprocess.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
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
        if mock_run.called and mock_run.call_args:
            args = mock_run.call_args.args[0] if mock_run.call_args.args else []
            return {
                'has_host_flag': '-h' in args and 'localhost' in args,
                'has_port_flag': '-p' in args and '5433' in args,
                'has_user_flag': '-U' in args and 'myuser' in args,
                'database_arg': 'mydb' in args,
                'arg_count': len(args)
            }
        return {'args': []}

def probe_06_no_pgpass_files_created():
    """O06: runshell_db should not create or use temporary .pgpass files when PGPASSWORD is used
    Observes whether NamedTemporaryFile is instantiated (which would indicate .pgpass usage).
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.core.files.temp.NamedTemporaryFile') as mock_tempfile:
        conn_params = {'database': 'testdb', 'password': 'secret'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        return {'tempfile_created': mock_tempfile.called}

def probe_07_env_copy_vs_none_with_password():
    """O02 [C vs A/B/D]: Patch C uses `env = os.environ.copy()` only when passwd exists;
    Patches A/B/D always copy env (even without password). This probe observes env type and keys count.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'password': 'secret'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env')
            if env is None:
                return {'env_type': 'None'}
            elif isinstance(env, dict):
                return {
                    'env_type': 'dict',
                    'env_keys_count': len(env),
                    'pgpassword_in_env': 'PGPASSWORD' in env
                }
        return {'env_type': 'unknown'}

def probe_08_env_copy_vs_none_without_password():
    """O03 [C vs A/B/D]: When no password, Patch C sets env=None; others set env=os.environ.copy().
    This probe distinguishes them by observing env type and size.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env')
            if env is None:
                return {'env_type': 'None'}
            elif isinstance(env, dict):
                return {
                    'env_type': 'dict',
                    'env_keys_count': len(env),
                    'pgpassword_in_env': 'PGPASSWORD' in env
                }
        return {'env_type': 'unknown'}

def probe_09_unicode_error_fallback_behavior():
    """O02/O03 [A vs B/C/D]: Original code has UnicodeEncodeError fallback that skips .pgpass.
    With PGPASSWORD, no such fallback is needed — but patches don’t change error handling logic.
    This probe observes whether UnicodeEncodeError is raised *during* runshell_db (not caught).
    Since we can’t trigger real UnicodeEncodeError safely in probe, we test with invalid UTF-8 byte string
    in password — but Python subprocess env requires str. So instead, observe behavior with non-ASCII password
    (e.g., 'café') — patches should handle it fine via env, while original would try .pgpass and possibly fail.
    We observe whether subprocess.run is called (success) vs exception before it.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        # Non-ASCII password — valid in env, problematic for .pgpass in some locales
        conn_params = {'database': 'testdb', 'password': 'café'}
        try:
            DatabaseClient.runshell_db(conn_params)
            ran_successfully = True
        except UnicodeEncodeError:
            ran_successfully = False
        except Exception:
            ran_successfully = False  # other errors mean something else broke
        return {'ran_successfully': ran_successfully, 'run_called': mock_run.called}

def probe_10_empty_string_password():
    """O02/O03: Behavior with empty string password ('') — should set PGPASSWORD='' if present.
    Distinguishes patches: all should set it, but Patch C’s env=None branch doesn’t trigger here.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'password': ''}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env', {})
            return {
                'pgpassword_set': 'PGPASSWORD' in env,
                'pgpassword_value': env.get('PGPASSWORD', None)
            }
        return {'pgpassword_set': False, 'pgpassword_value': None}

def probe_11_none_password():
    """O03: Behavior with password=None — should not set PGPASSWORD.
    Original code treats None like empty string? But get() returns None if key missing.
    conn_params.get('password') returns None if 'password' absent — must not set PGPASSWORD.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb'}  # no 'password' key → get returns None
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env', {})
            return {
                'pgpassword_in_env': 'PGPASSWORD' in env,
                'env_type': type(env).__name__
            }
        return {'pgpassword_in_env': False, 'env_type': 'unknown'}

def probe_12_preserves_executable_name():
    """PRESERVE: executable_name should remain 'psql' — no change requested.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    return {'executable_name': DatabaseClient.executable_name}

def probe_13_no_pgpwfile_env_var_set():
    """O06: Should not set or modify PGPASSFILE in os.environ.
    Observes os.environ state before/after for PGPASSFILE.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    original_pgpassfile = os.environ.get('PGPASSFILE')
    conn_params = {'database': 'testdb', 'password': 'secret'}
    try:
        DatabaseClient.runshell_db(conn_params)
    except Exception:
        pass
    final_pgpassfile = os.environ.get('PGPASSFILE')
    return {
        'pgpassfile_before': original_pgpassfile,
        'pgpassfile_after': final_pgpassfile,
        'pgpassfile_unset': final_pgpassfile is None or final_pgpassfile == original_pgpassfile
    }

def probe_14_check_true_for_subprocess_run():
    """O01: subprocess.run must be called with check=True to match check_call semantics.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            kwargs = mock_run.call_args.kwargs
            return {'check_true': kwargs.get('check') is True}
        return {'check_true': False}

def probe_15_host_empty_string():
    """PRESERVE: Empty host string should produce '-h' flag with empty arg (or omitted?).
    Original code does: if host: args += ['-h', host] → so '' is falsy → omitted.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'host': ''}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            args = mock_run.call_args.args[0] if mock_run.call_args.args else []
            return {'h_flag_present': '-h' in args}
        return {'h_flag_present': False}

def probe_16_port_zero():
    """PRESERVE: Port 0 is falsy in original code → should omit -p flag.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'port': 0}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            args = mock_run.call_args.args[0] if mock_run.call_args.args else []
            return {'p_flag_present': '-p' in args}
        return {'p_flag_present': False}

def probe_17_user_none():
    """PRESERVE: User=None should omit -U flag (since None is falsy).
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'user': None}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            args = mock_run.call_args.args[0] if mock_run.call_args.args else []
            return {'u_flag_present': '-U' in args}
        return {'u_flag_present': False}

def probe_18_password_none_explicit():
    """O03: Explicit password=None should not set PGPASSWORD.
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'password': None}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called and mock_run.call_args:
            env = mock_run.call_args.kwargs.get('env', {})
            return {
                'pgpassword_in_env': 'PGPASSWORD' in env,
                'env_is_none': env is None
            }
        return {'pgpassword_in_env': False, 'env_is_none': False}

def probe_19_subprocess_run_kwargs():
    """O01/O02/O03: Observes exact kwargs passed to subprocess.run — especially env and check.
    Critical for distinguishing Patch C (env=None without password) vs others (env=dict always).
    """
    from django.db.backends.postgresql.client import DatabaseClient
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        conn_params = {'database': 'testdb', 'password': 'x'}
        try:
            DatabaseClient.runshell_db(conn_params)
        except Exception:
            pass
        if mock_run.called:
            call = mock_run.call_args
            return {
                'args': call.args[0] if call.args else [],
                'kwargs': {k: v for k, v in call.kwargs.items() if k in ('env', 'check')}
            }
        return {'args': [], 'kwargs': {}}

def probe_20_no_tempfile_import():
    """PRESERVE: The removal of NamedTemporaryFile import should not break functionality.
    This probe doesn’t execute runshell_db but checks module-level imports are resolved.
    Since we’re importing inside functions, and NamedTemporaryFile is unused in patched versions,
    absence of ImportError on import indicates it’s not required at runtime anymore.
    But we can’t test import absence directly. Instead: verify DatabaseClient class exists and is usable.
    """
    try:
        from django.db.backends.postgresql.client import DatabaseClient
        return {'class_exists': True, 'class_name': DatabaseClient.__name__}
    except ImportError as e:
        return {'class_exists': False, 'import_error': str(e)}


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
