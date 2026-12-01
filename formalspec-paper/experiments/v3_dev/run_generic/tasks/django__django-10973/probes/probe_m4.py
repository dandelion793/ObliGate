import os
import signal
import subprocess
from unittest.mock import patch, MagicMock

def probe_01_uses_subprocess_run():
    """O01: runshell_db should use subprocess.run() instead of subprocess.check_call()"""
    # We cannot directly observe the internal call without patching,
    # but we can detect whether check_call is called (old) vs run (new)
    # by patching both and seeing which is invoked
    with patch('django.db.backends.postgresql.client.subprocess.check_call') as mock_check_call, \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run:
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            # Simulate minimal conn_params without password to avoid side effects
            conn_params = {'database': 'testdb'}
            # This will fail without proper setup, but we only care about which subprocess func is called
            # So we patch the entire flow to avoid actual execution
            with patch('django.db.backends.postgresql.client.signal.getsignal'), \
                 patch('django.db.backends.postgresql.client.signal.signal'), \
                 patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
                try:
                    DatabaseClient.runshell_db(conn_params)
                except Exception:
                    pass  # Expected if setup incomplete; we only care about call counts
        except ImportError:
            return "import_error"
    return {
        "check_call_called": mock_check_call.called,
        "run_called": mock_run.called
    }

def probe_02_sets_pgpw_when_password_present():
    """O02: runshell_db should set PGPASSWORD environment variable when password is present"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': 'secret123'}
            # Mock run to capture env
            def capture_env(*args, **kwargs):
                return MagicMock(returncode=0)
            mock_run.side_effect = capture_env
            # We need to observe the environment passed to subprocess.run
            # So we patch run to record kwargs
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                return {
                    "pgpassword_set": 'PGPASSWORD' in env,
                    "pgpassword_value": env.get('PGPASSWORD'),
                    "env_contains_pgpassfile": 'PGPASSFILE' in env
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_03_no_pgpw_when_no_password():
    """O03: runshell_db should not set PGPASSWORD when no password is present"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'user': 'alice'}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                return {
                    "pgpassword_absent": 'PGPASSWORD' not in env,
                    "pgpassfile_absent": 'PGPASSFILE' not in env
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_04_preserves_sigint_handler():
    """PRESERVE: runshell_db should preserve existing SIGINT handler behavior"""
    with patch('django.db.backends.postgresql.client.signal.getsignal') as mock_getsignal, \
         patch('django.db.backends.postgresql.client.signal.signal') as mock_signal, \
         patch('django.db.backends.postgresql.client.subprocess.run'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            # Set up a known original handler
            original_handler = object()
            mock_getsignal.return_value = original_handler
            conn_params = {'database': 'testdb'}
            DatabaseClient.runshell_db(conn_params)
            # Check that SIGINT was set to SIG_IGN during and restored after
            calls = mock_signal.call_args_list
            # We expect at least two calls: one to set SIG_IGN, one to restore
            sigint_calls = [call for call in calls if call[0][0] == signal.SIGINT]
            if len(sigint_calls) >= 2:
                first_action = sigint_calls[0][0][1]
                last_action = sigint_calls[-1][0][1]
                return {
                    "first_set_to_sigign": first_action == signal.SIG_IGN,
                    "restored_to_original": last_action is original_handler,
                    "total_sigint_calls": len(sigint_calls)
                }
            else:
                return {"sigint_calls": len(sigint_calls)}
        except ImportError:
            return "import_error"

def probe_05_handles_all_conn_params_combinations():
    """O05: runshell_db should preserve behavior for all connection parameter combinations"""
    # Test multiple combinations: with/without host, port, user, dbname, password
    combos = [
        {'database': 'db1'},
        {'database': 'db1', 'host': 'localhost'},
        {'database': 'db1', 'port': '5432'},
        {'database': 'db1', 'user': 'admin'},
        {'database': 'db1', 'password': 'pwd'},
        {'database': 'db1', 'host': 'localhost', 'port': '5433', 'user': 'dev', 'password': 'secret'},
        {'database': 'my_db', 'host': '', 'port': '', 'user': '', 'password': ''},
    ]
    results = []
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            for i, params in enumerate(combos):
                mock_run.reset_mock()
                recorded_args = []
                def capture_args(*a, **kw):
                    recorded_args.append(a[0] if a else [])
                    return MagicMock(returncode=0)
                mock_run.side_effect = capture_args
                try:
                    DatabaseClient.runshell_db(params)
                    if recorded_args:
                        args = recorded_args[0]
                        results.append({
                            "combo_idx": i,
                            "args": args.copy() if hasattr(args, 'copy') else list(args),
                            "has_password": 'password' in params
                        })
                    else:
                        results.append({"combo_idx": i, "error": "no_args"})
                except Exception as e:
                    results.append({"combo_idx": i, "exception": str(e)})
        except ImportError:
            return "import_error"
    return results

def probe_06_no_pgpass_file_created():
    """O06: runshell_db should not create or use temporary .pgpass files when PGPASSWORD is used"""
    with patch('django.db.backends.postgresql.client.NamedTemporaryFile') as mock_tempfile, \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': 'secret'}
            # Mock run to avoid actual execution
            mock_run.return_value = MagicMock(returncode=0)
            DatabaseClient.runshell_db(conn_params)
            # In new implementation, NamedTemporaryFile should NOT be called when using PGPASSWORD
            # But note: the requirement says "should not create or use temporary .pgpass files when PGPASSWORD is used instead"
            # So we expect no tempfile creation
            return {"tempfile_called": mock_tempfile.called}
        except ImportError:
            return "import_error"

def probe_07_empty_password_string():
    """O02/O03: runshell_db handles empty string password correctly"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': ''}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                return {
                    "pgpassword_set": 'PGPASSWORD' in env,
                    "pgpassword_value": env.get('PGPASSWORD'),
                    "pgpassword_empty": env.get('PGPASSWORD') == ''
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_08_none_password():
    """O02/O03: runshell_db handles None password correctly"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': None}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                return {
                    "pgpassword_absent": 'PGPASSWORD' not in env,
                    "pgpassword_none": env.get('PGPASSWORD') is None
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_09_preserves_host_port_user_db():
    """PRESERVE: runshell_db preserves host/port/user/database in command args"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {
                'host': 'db.example.com',
                'port': '5433',
                'user': 'appuser',
                'database': 'myapp',
                'password': 'secret'
            }
            recorded_args = []
            def capture_args(*a, **kw):
                recorded_args.append(a[0] if a else [])
                return MagicMock(returncode=0)
            mock_run.side_effect = capture_args
            DatabaseClient.runshell_db(conn_params)
            if recorded_args:
                args = recorded_args[0]
                return {
                    "args": args,
                    "contains_host": '-h' in args and 'db.example.com' in args,
                    "contains_port": '-p' in args and '5433' in args,
                    "contains_user": '-U' in args and 'appuser' in args,
                    "contains_db": 'myapp' in args
                }
            else:
                return {"error": "no_args"}
        except ImportError:
            return "import_error"

def probe_10_unicode_password():
    """O02: runshell_db handles unicode password in PGPASSWORD"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            # Unicode password
            conn_params = {'database': 'testdb', 'password': 'sécrét'}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                pgpw = env.get('PGPASSWORD', '')
                return {
                    "pgpassword_set": 'PGPASSWORD' in env,
                    "pgpassword_type": type(pgpw).__name__,
                    "pgpassword_length": len(pgpw),
                    "pgpassword_contains_accent": 'é' in pgpw
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_11_no_environment_leak():
    """PRESERVE: runshell_db does not leak PGPASSWORD into parent environment"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            # Capture environment before and after
            orig_env_pgpass = os.environ.get('PGPASSWORD')
            conn_params = {'database': 'testdb', 'password': 'leaktest'}
            mock_run.return_value = MagicMock(returncode=0)
            DatabaseClient.runshell_db(conn_params)
            # Check that PGPASSWORD is not set in the current process env after call
            after_env_pgpass = os.environ.get('PGPASSWORD')
            return {
                "pgpassword_was_unset_before": orig_env_pgpass is None,
                "pgpassword_unset_after": after_env_pgpass is None,
                "pgpassword_never_set_in_parent": orig_env_pgpass is None and after_env_pgpass is None
            }
        except ImportError:
            return "import_error"

def probe_12_subprocess_run_kwargs():
    """O01: runshell_db uses correct subprocess.run kwargs (e.g., check=False, capture_output=False)"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': 'test'}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                kw = recorded_kwargs[0]
                return {
                    "check_not_in_kwargs": 'check' not in kw,
                    "capture_output_false": kw.get('capture_output') is False,
                    "shell_false": kw.get('shell') is False,
                    "text_none": 'text' not in kw  # default is None, which becomes True in py37+
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_13_sigint_handler_restored_after_exception():
    """PRESERVE: SIGINT handler is restored even if subprocess.run raises"""
    with patch('django.db.backends.postgresql.client.signal.getsignal') as mock_getsignal, \
         patch('django.db.backends.postgresql.client.signal.signal') as mock_signal, \
         patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            # Set up known original handler
            original_handler = lambda x,y: None
            mock_getsignal.return_value = original_handler
            # Make subprocess.run raise
            mock_run.side_effect = subprocess.CalledProcessError(1, ['psql'])
            conn_params = {'database': 'testdb', 'password': 'test'}
            try:
                DatabaseClient.runshell_db(conn_params)
            except subprocess.CalledProcessError:
                pass  # expected
            # Check that signal was restored
            calls = mock_signal.call_args_list
            sigint_calls = [call for call in calls if call[0][0] == signal.SIGINT]
            if len(sigint_calls) >= 2:
                last_action = sigint_calls[-1][0][1]
                return {
                    "restored_on_exception": last_action is original_handler,
                    "total_sigint_calls": len(sigint_calls)
                }
            else:
                return {"sigint_calls": len(sigint_calls)}
        except ImportError:
            return "import_error"

def probe_14_password_with_colon():
    """O02: runshell_db handles password containing colon (no .pgpass escaping needed)"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': 'pass:word'}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                pgpw = env.get('PGPASSWORD', '')
                return {
                    "pgpassword_set": 'PGPASSWORD' in env,
                    "pgpassword_contains_colon": ':' in pgpw,
                    "pgpassword_exact": pgpw == 'pass:word'
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"

def probe_15_no_pgpassfile_env_when_using_pgpw():
    """O06: PGPASSFILE is not set in environment when PGPASSWORD is used"""
    with patch('django.db.backends.postgresql.client.subprocess.run') as mock_run, \
         patch('django.db.backends.postgresql.client.signal.getsignal'), \
         patch('django.db.backends.postgresql.client.signal.signal'), \
         patch('django.db.backends.postgresql.client.NamedTemporaryFile'):
        try:
            from django.db.backends.postgresql.client import DatabaseClient
            conn_params = {'database': 'testdb', 'password': 'test'}
            recorded_kwargs = []
            def record_run(*a, **kw):
                recorded_kwargs.append(kw.copy())
                return MagicMock(returncode=0)
            mock_run.side_effect = record_run
            DatabaseClient.runshell_db(conn_params)
            if recorded_kwargs:
                env = recorded_kwargs[0].get('env', {})
                return {
                    "pgpassfile_not_in_env": 'PGPASSFILE' not in env,
                    "pgpassword_in_env": 'PGPASSWORD' in env
                }
            else:
                return {"error": "no_run_call"}
        except ImportError:
            return "import_error"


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
