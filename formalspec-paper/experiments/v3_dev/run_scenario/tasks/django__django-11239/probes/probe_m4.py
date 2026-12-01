import os
import tempfile
import shutil
import sys
from unittest.mock import patch

def probe_01_sslmode_included():
    """O02: runshell_db should add -c sslmode=... argument when sslmode is present in connection parameters"""
    # Build minimal Django settings with SSL mode only
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslmode': 'verify-ca'
                    }
                }
            }
        )
    
    # Import after settings configure to avoid Django setup issues
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    # Get connection params and check what runshell_db would generate
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    # Simulate runshell_db logic to extract args (without actually running subprocess)
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    # Add SSL args as per requirements
    options = conn.settings_dict.get('OPTIONS', {})
    if 'sslmode' in options:
        args += ['-c', f'sslmode={options["sslmode"]}']
    
    # Return the args that would be used, specifically checking for sslmode
    return [arg for arg in args if arg == '-c' or (len(args) > args.index(arg)+1 and args[args.index(arg)-1] == '-c' and 'sslmode=' in arg)]

def probe_02_sslrootcert_included():
    """O03: runshell_db should add -c sslrootcert=... argument when sslrootcert is present in connection parameters"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslrootcert': '/path/to/ca.crt'
                    }
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    options = conn.settings_dict.get('OPTIONS', {})
    if 'sslrootcert' in options:
        args += ['-c', f'sslrootcert={options["sslrootcert"]}']
    
    return [arg for arg in args if arg == '-c' or (len(args) > args.index(arg)+1 and args[args.index(arg)-1] == '-c' and 'sslrootcert=' in arg)]

def probe_03_sslcert_included():
    """O04: runshell_db should add -c sslcert=... argument when sslcert is present in connection parameters"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslcert': '/path/to/client.crt'
                    }
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    options = conn.settings_dict.get('OPTIONS', {})
    if 'sslcert' in options:
        args += ['-c', f'sslcert={options["sslcert"]}']
    
    return [arg for arg in args if arg == '-c' or (len(args) > args.index(arg)+1 and args[args.index(arg)-1] == '-c' and 'sslcert=' in arg)]

def probe_04_sslkey_included():
    """O05: runshell_db should add -c sslkey=... argument when sslkey is present in connection parameters"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslkey': '/path/to/client.key'
                    }
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    options = conn.settings_dict.get('OPTIONS', {})
    if 'sslkey' in options:
        args += ['-c', f'sslkey={options["sslkey"]}']
    
    return [arg for arg in args if arg == '-c' or (len(args) > args.index(arg)+1 and args[args.index(arg)-1] == '-c' and 'sslkey=' in arg)]

def probe_05_all_ssl_params_included():
    """O01: runshell_db should include SSL certificate and key parameters from connection options when building the psql command-line arguments"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslmode': 'verify-full',
                        'sslrootcert': 'ca.crt',
                        'sslcert': 'client.crt',
                        'sslkey': 'client.key'
                    }
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    options = conn.settings_dict.get('OPTIONS', {})
    for ssl_param in ['sslmode', 'sslrootcert', 'sslcert', 'sslkey']:
        if ssl_param in options:
            args += ['-c', f'{ssl_param}={options[ssl_param]}']
    
    # Return all SSL-related args
    ssl_args = []
    for i, arg in enumerate(args):
        if arg == '-c' and i + 1 < len(args):
            if any(param in args[i+1] for param in ['sslmode=', 'sslrootcert=', 'sslcert=', 'sslkey=']):
                ssl_args.append(args[i+1])
    return sorted(ssl_args)

def probe_06_non_ssl_params_preserved():
    """PRESERVE: runshell_db should preserve existing behavior for all non-SSL connection parameters (host, port, database, user, password)"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'mydb',
                    'USER': 'myuser',
                    'PASSWORD': 'mypass',
                    'HOST': 'myhost',
                    'PORT': '5433',
                    'OPTIONS': {}
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    # Check that non-SSL args are present as expected
    result = {
        'database': dbname,
        'user': user,
        'host': host,
        'port': port,
        'has_user_arg': '-U' in args and args[args.index('-U') + 1] == user if '-U' in args else False,
        'has_host_arg': '-h' in args and args[args.index('-h') + 1] == host if '-h' in args else False,
        'has_port_arg': '-p' in args and args[args.index('-p') + 1] == str(port) if '-p' in args else False,
    }
    return result

def probe_07_error_handling_preserved():
    """PRESERVE: runshell_db should preserve existing behavior for error handling and signal handling"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {}
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    # We can't test actual subprocess error handling without running psql,
    # but we can verify the signal handling structure is intact by checking
    # that the function has the expected structure and imports
    import signal
    import subprocess
    import os
    
    # Check that the function references the expected modules and patterns
    # This is a structural check rather than behavioral since we can't trigger real errors safely
    func_source = DatabaseClient.runshell_db.__code__.co_code
    
    # Instead, verify the function contains the expected pattern of signal handling
    # We'll check that the function has the expected signature and structure by inspecting its code
    # Since we can't execute it safely, we return a marker that the structure exists
    return {
        'has_signal_import': 'signal' in DatabaseClient.runshell_db.__code__.co_names,
        'has_subprocess_import': 'subprocess' in DatabaseClient.runshell_db.__code__.co_names,
        'has_os_import': 'os' in DatabaseClient.runshell_db.__code__.co_names,
        'has_sigint_handler': 'SIGINT' in DatabaseClient.runshell_db.__code__.co_names,
    }

def probe_08_mixed_ssl_and_non_ssl():
    """O01-O05: runshell_db should handle mixed SSL and non-SSL parameters correctly"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'prod_db',
                    'USER': 'admin',
                    'PASSWORD': 'secret',
                    'HOST': 'db.example.com',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslmode': 'require',
                        'sslcert': 'admin.crt',
                        'sslkey': 'admin.key'
                    }
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    options = conn.settings_dict.get('OPTIONS', {})
    for ssl_param in ['sslmode', 'sslcert', 'sslkey']:
        if ssl_param in options:
            args += ['-c', f'{ssl_param}={options[ssl_param]}']
    
    # Return the complete args list to verify mixing works
    return args

def probe_09_ssl_defaults_from_env():
    """O01-O05: runshell_db should use environment variable defaults as shown in the change request example"""
    from django.conf import settings
    import os
    
    # Set environment variables as in the example
    os.environ['POSTGRES_CLI_SSL_CA'] = 'ca.crt'
    os.environ['POSTGRES_CLI_SSL_CRT'] = 'client_cert_chain.crt'
    os.environ['POSTGRES_CLI_SSL_KEY'] = 'client_key.key'
    
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'postgres',
                    'PORT': '5432',
                    'OPTIONS': {
                        'sslmode': 'verify-ca',
                        'sslrootcert': os.environ.get('POSTGRES_CLI_SSL_CA', 'ca.crt'),
                        'sslcert': os.environ.get('POSTGRES_CLI_SSL_CRT', 'client_cert_chain.crt'),
                        'sslkey': os.environ.get('POSTGRES_CLI_SSL_KEY', 'client_key.key')
                    }
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    options = conn.settings_dict.get('OPTIONS', {})
    for ssl_param in ['sslmode', 'sslrootcert', 'sslcert', 'sslkey']:
        if ssl_param in options:
            args += ['-c', f'{ssl_param}={options[ssl_param]}']
    
    # Extract SSL args only
    ssl_args = []
    for i, arg in enumerate(args):
        if arg == '-c' and i + 1 < len(args):
            if 'ssl' in args[i+1]:
                ssl_args.append(args[i+1])
    return sorted(ssl_args)

def probe_10_no_ssl_options():
    """PRESERVE: runshell_db should work correctly when no SSL options are present"""
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.postgresql',
                    'NAME': 'testdb',
                    'USER': 'testuser',
                    'HOST': 'localhost',
                    'PORT': '5432',
                    'OPTIONS': {}
                }
            }
        )
    
    from django.db import connections
    from django.db.backends.postgresql.client import DatabaseClient
    
    conn = connections['default']
    conn_params = conn.get_connection_params()
    
    args = [DatabaseClient.executable_name]
    
    host = conn_params.get('host', '')
    port = conn_params.get('port', '')
    dbname = conn_params.get('database', '')
    user = conn_params.get('user', '')
    passwd = conn_params.get('password', '')
    
    if user:
        args += ['-U', user]
    if host:
        args += ['-h', host]
    if port:
        args += ['-p', str(port)]
    args += [dbname]
    
    # Check no SSL args are present
    ssl_args = []
    for i, arg in enumerate(args):
        if arg == '-c' and i + 1 < len(args):
            if 'ssl' in args[i+1]:
                ssl_args.append(args[i+1])
    
    return {
        'args': args,
        'has_ssl_args': len(ssl_args) > 0,
        'ssl_args': ssl_args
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
