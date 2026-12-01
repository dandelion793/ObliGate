import sys
from unittest.mock import patch, MagicMock

def probe_01_database_kwarg_in_get_connection_params():
    """O01: get_connection_params should use 'database' instead of 'db' when NAME is truthy"""
    # Import inside to avoid dependency issues in unchanged code
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})  # dummy settings_dict
    # Mock settings_dict with NAME present
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    # Observe whether 'database' is present and 'db' is absent
    return {
        'has_database': 'database' in params,
        'has_db': 'db' in params,
        'database_value': params.get('database'),
        'db_value': params.get('db'),
    }

def probe_02_password_kwarg_in_get_connection_params():
    """O02: get_connection_params should use 'password' instead of 'passwd' when PASSWORD is truthy"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'has_password': 'password' in params,
        'has_passwd': 'passwd' in params,
        'password_value': params.get('password'),
        'passwd_value': params.get('passwd'),
    }

def probe_03_database_fallback_in_settings_to_cmd_args_env():
    """O03: settings_to_cmd_args_env should use 'database' instead of 'db' for fallback"""
    from django.db.backends.mysql.client import DatabaseClient
    client = DatabaseClient({})
    # Mock settings_dict with NAME and no OPTIONS.database
    settings_dict = {
        'NAME': 'testdb',
        'OPTIONS': {},
        'PASSWORD': 'testpass',
    }
    # We need to call the method - but it's not directly accessible without mocking
    # Instead, we'll import and inspect the function directly if possible
    # Since we can't easily call it without full setup, we'll use a different approach:
    # We'll patch the function and observe its behavior by capturing what it would compute
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        # Create a mock that captures the database assignment
        with patch('django.db.backends.mysql.client.settings_to_cmd_args_env') as mock_func:
            # We can't easily call it without proper setup, so instead we'll test via module inspection
            # But per requirements, we must observe behavior. So let's use a more direct approach:
            # We'll import the function and examine its source or behavior through controlled inputs
            # Since we can't execute it safely without Django setup, we'll simulate the logic
            # Actually, let's do this: create a minimal test by importing and calling with mocked dependencies
            pass
    except ImportError:
        pass
    
    # Instead, we'll use a safe approach: import the function and check its behavior via string analysis
    # But per instructions, we must observe runtime behavior. So let's use a different strategy:
    # We'll create a minimal wrapper that exercises the logic path
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        # This function expects settings_dict and returns (args, env)
        # We'll try to call it with minimal safe inputs
        settings_dict = {
            'NAME': 'testdb',
            'OPTIONS': {},
            'USER': 'testuser',
            'PASSWORD': 'testpass',
            'HOST': '',
            'PORT': '',
        }
        # The function may fail without proper environment, but we want to observe the database assignment
        # Let's patch the subprocess call and just capture the env dict construction
        with patch('django.db.backends.mysql.client.subprocess') as mock_subprocess:
            try:
                args, env = settings_to_cmd_args_env(settings_dict)
                # Check if database is set in env
                database_in_env = 'MYSQL_DATABASE' in env and env['MYSQL_DATABASE'] == 'testdb'
                db_in_env = 'MYSQL_DB' in env and env['MYSQL_DB'] == 'testdb'
                return {
                    'database_in_env': database_in_env,
                    'db_in_env': db_in_env,
                    'env_keys': list(env.keys()) if isinstance(env, dict) else [],
                }
            except Exception as e:
                return {'error': str(type(e).__name__)}
    except ImportError:
        return {'import_error': 'settings_to_cmd_args_env not found'}

def probe_04_password_fallback_in_settings_to_cmd_args_env():
    """O04: settings_to_cmd_args_env should use 'password' instead of 'passwd' for fallback"""
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        settings_dict = {
            'NAME': 'testdb',
            'OPTIONS': {},
            'USER': 'testuser',
            'PASSWORD': 'testpass',
            'HOST': '',
            'PORT': '',
        }
        with patch('django.db.backends.mysql.client.subprocess') as mock_subprocess:
            try:
                args, env = settings_to_cmd_args_env(settings_dict)
                password_in_env = 'MYSQL_PWD' in env and env['MYSQL_PWD'] == 'testpass'
                passwd_in_env = 'MYSQL_PASSWD' in env and env['MYSQL_PASSWD'] == 'testpass'
                return {
                    'password_in_env': password_in_env,
                    'passwd_in_env': passwd_in_env,
                    'env_keys': list(env.keys()) if isinstance(env, dict) else [],
                }
            except Exception as e:
                return {'error': str(type(e).__name__)}
    except ImportError:
        return {'import_error': 'settings_to_cmd_args_env not found'}

def probe_05_user_host_port_preserved_in_get_connection_params():
    """PRESERVE: user, host, port parameters continue to work exactly as before"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'user': params.get('user'),
        'host': params.get('host'),
        'port': params.get('port'),
        'unix_socket': params.get('unix_socket'),
        'client_flag': params.get('client_flag'),
    }

def probe_06_ssl_options_preserved_in_get_connection_params():
    """PRESERVE: ssl options continue to work exactly as before"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'ssl': {'ca': '/path/to/ca.pem', 'cert': '/path/to/cert.pem'},
        },
    }
    params = wrapper.get_connection_params()
    ssl_in_params = 'ssl' in params and isinstance(params['ssl'], dict)
    return {
        'has_ssl': ssl_in_params,
        'ssl_ca': params.get('ssl', {}).get('ca'),
        'ssl_cert': params.get('ssl', {}).get('cert'),
    }

def probe_07_options_fallback_behavior_preserved():
    """PRESERVE: OPTIONS values as fallbacks for database connection parameters should be preserved"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'defaultdb',
        'PASSWORD': 'defaultpass',
        'HOST': 'defaulthost',
        'PORT': '3306',
        'OPTIONS': {
            'database': 'overriddenb',
            'password': 'overridepass',
            'host': 'overridehost',
            'port': 3307,
        },
    }
    params = wrapper.get_connection_params()
    return {
        'database_overridden': params.get('database') == 'overriddenb',
        'password_overridden': params.get('password') == 'overridepass',
        'host_overridden': params.get('host') == 'overridehost',
        'port_overridden': params.get('port') == 3307,
        'fallback_used': params.get('database') != 'defaultdb',  # indicates override worked
    }

def probe_08_empty_name_handling():
    """O01: get_connection_params handles empty/None NAME correctly"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': '',  # empty string
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'has_database_when_empty': 'database' in params,
        'has_db_when_empty': 'db' in params,
        'database_value': params.get('database'),
        'db_value': params.get('db'),
    }

def probe_09_none_name_handling():
    """O01: get_connection_params handles None NAME correctly"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': None,
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'has_database_when_none': 'database' in params,
        'has_db_when_none': 'db' in params,
        'database_value': params.get('database'),
        'db_value': params.get('db'),
    }

def probe_10_empty_password_handling():
    """O02: get_connection_params handles empty/None PASSWORD correctly"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': '',  # empty string
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'has_password_when_empty': 'password' in params,
        'has_passwd_when_empty': 'passwd' in params,
        'password_value': params.get('password'),
        'passwd_value': params.get('passwd'),
    }

def probe_11_none_password_handling():
    """O02: get_connection_params handles None PASSWORD correctly"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': None,
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'has_password_when_none': 'password' in params,
        'has_passwd_when_none': 'passwd' in params,
        'password_value': params.get('password'),
        'passwd_value': params.get('passwd'),
    }

def probe_12_unix_socket_handling():
    """PRESERVE: unix_socket parameter continues to work exactly as before"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '/var/run/mysqld/mysqld.sock',  # unix socket path
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'unix_socket': params.get('unix_socket'),
        'host': params.get('host'),
        'port': params.get('port'),
    }

def probe_13_client_flag_preserved():
    """PRESERVE: client_flag parameter continues to work exactly as before"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'client_flag': params.get('client_flag'),
        'has_found_rows': bool(params.get('client_flag') & 2),  # CLIENT.FOUND_ROWS is 2
    }

def probe_14_options_override_database():
    """O03: settings_to_cmd_args_env respects OPTIONS.database over NAME"""
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        settings_dict = {
            'NAME': 'defaultdb',
            'OPTIONS': {'database': 'overriddenb'},
            'USER': 'testuser',
            'PASSWORD': 'testpass',
            'HOST': '',
            'PORT': '',
        }
        with patch('django.db.backends.mysql.client.subprocess') as mock_subprocess:
            try:
                args, env = settings_to_cmd_args_env(settings_dict)
                return {
                    'database_from_options': env.get('MYSQL_DATABASE') == 'overriddenb',
                    'database_from_name': env.get('MYSQL_DATABASE') == 'defaultdb',
                }
            except Exception as e:
                return {'error': str(type(e).__name__)}
    except ImportError:
        return {'import_error': 'settings_to_cmd_args_env not found'}

def probe_15_options_override_password():
    """O04: settings_to_cmd_args_env respects OPTIONS.password over PASSWORD"""
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        settings_dict = {
            'NAME': 'testdb',
            'OPTIONS': {'password': 'overridenpass'},
            'USER': 'testuser',
            'PASSWORD': 'defaultpass',
            'HOST': '',
            'PORT': '',
        }
        with patch('django.db.backends.mysql.client.subprocess') as mock_subprocess:
            try:
                args, env = settings_to_cmd_args_env(settings_dict)
                return {
                    'password_from_options': env.get('MYSQL_PWD') == 'overridenpass',
                    'password_from_settings': env.get('MYSQL_PWD') == 'defaultpass',
                }
            except Exception as e:
                return {'error': str(type(e).__name__)}
    except ImportError:
        return {'import_error': 'settings_to_cmd_args_env not found'}

def probe_16_no_options_database_fallback():
    """O03: settings_to_cmd_args_env uses NAME as fallback when OPTIONS.database not present"""
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        settings_dict = {
            'NAME': 'fallbackdb',
            'OPTIONS': {},
            'USER': 'testuser',
            'PASSWORD': 'testpass',
            'HOST': '',
            'PORT': '',
        }
        with patch('django.db.backends.mysql.client.subprocess') as mock_subprocess:
            try:
                args, env = settings_to_cmd_args_env(settings_dict)
                return {
                    'database_fallback_used': env.get('MYSQL_DATABASE') == 'fallbackdb',
                    'database_from_options': 'MYSQL_DATABASE' in env and env['MYSQL_DATABASE'] != 'fallbackdb',
                }
            except Exception as e:
                return {'error': str(type(e).__name__)}
    except ImportError:
        return {'import_error': 'settings_to_cmd_args_env not found'}

def probe_17_no_options_password_fallback():
    """O04: settings_to_cmd_args_env uses PASSWORD as fallback when OPTIONS.password not present"""
    try:
        from django.db.backends.mysql.client import settings_to_cmd_args_env
        settings_dict = {
            'NAME': 'testdb',
            'OPTIONS': {},
            'USER': 'testuser',
            'PASSWORD': 'fallbackpass',
            'HOST': '',
            'PORT': '',
        }
        with patch('django.db.backends.mysql.client.subprocess') as mock_subprocess:
            try:
                args, env = settings_to_cmd_args_env(settings_dict)
                return {
                    'password_fallback_used': env.get('MYSQL_PWD') == 'fallbackpass',
                    'password_from_options': 'MYSQL_PWD' in env and env['MYSQL_PWD'] != 'fallbackpass',
                }
            except Exception as e:
                return {'error': str(type(e).__name__)}
    except ImportError:
        return {'import_error': 'settings_to_cmd_args_env not found'}

def probe_18_isolation_level_preserved():
    """PRESERVE: isolation_level handling continues to work exactly as before"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {'isolation_level': 'repeatable read'},
    }
    params = wrapper.get_connection_params()
    return {
        'isolation_level_in_options': 'isolation_level' in wrapper.settings_dict['OPTIONS'],
        'isolation_level_set': hasattr(wrapper, 'isolation_level') and wrapper.isolation_level == 'repeatable read',
    }

def probe_19_conv_charset_preserved():
    """PRESERVE: conv and charset parameters continue to work exactly as before"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    params = wrapper.get_connection_params()
    return {
        'has_conv': 'conv' in params,
        'has_charset': 'charset' in params,
        'charset_value': params.get('charset'),
    }

def probe_20_empty_options_handling():
    """PRESERVE: empty OPTIONS dictionary handled correctly"""
    from django.db.backends.mysql.base import DatabaseWrapper
    wrapper = DatabaseWrapper({})
    wrapper.settings_dict = {
        'USER': 'testuser',
        'NAME': 'testdb',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},  # empty dict
    }
    params = wrapper.get_connection_params()
    return {
        'options_applied': len([k for k in params.keys() if k not in ['conv', 'charset', 'user', 'db', 'passwd', 'host', 'port', 'unix_socket', 'client_flag']]) == 0,
        'param_count': len(params),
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
