def probe_01_database_kwarg_in_get_connection_params():
    """O01: get_connection_params should use 'database' instead of 'db' when NAME is truthy.
    Uses only public API: DatabaseWrapper.get_connection_params() with minimal settings.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    from django.conf import settings
    # Mock settings dict as it would be passed to DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    # Create a minimal DatabaseWrapper instance (bypassing full Django setup)
    # We'll patch the settings_dict attribute directly since __init__ requires full Django config
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    # Observe what's in the returned kwargs
    return {
        'has_db': 'db' in params,
        'has_database': 'database' in params,
        'database_value': params.get('database'),
        'db_value': params.get('db'),
    }


def probe_02_password_kwarg_in_get_connection_params():
    """O02: get_connection_params should use 'password' instead of 'passwd' when PASSWORD is truthy.
    O02 [C vs others]: Patch C handles OPTIONS 'passwd' -> 'password' mapping, others don't.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'has_passwd': 'passwd' in params,
        'has_password': 'password' in params,
        'password_value': params.get('password'),
        'passwd_value': params.get('passwd'),
    }


def probe_03_database_fallback_in_settings_to_cmd_args_env():
    """O03: settings_to_cmd_args_env should use 'database' fallback instead of 'db'.
    O03 [A vs B vs D]: A and B use nested .get() for database, D doesn't change client.py at all.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    # Call the static method directly
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    # The method returns (args, env), and 'db' is used in the args construction
    # But we need to observe how 'db' is derived - we'll check the implementation behavior
    # Since we can't easily capture internal variables, we test with OPTIONS that have both keys
    # This probe focuses on the fallback logic when 'database' is not in OPTIONS
    return args_env


def probe_04_password_fallback_in_settings_to_cmd_args_env():
    """O04: settings_to_cmd_args_env should use 'password' fallback instead of 'passwd'.
    O04 [A vs B vs D]: A and B change password handling, D doesn't touch client.py.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    return args_env


def probe_05_preserve_other_connection_params_in_get_connection_params():
    """PRESERVE: All other connection parameters in get_connection_params should continue to work exactly as before.
    Tests user/host/port/unix_socket/client_flag with various values.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {},
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'user': params.get('user'),
        'host': params.get('host'),
        'port': params.get('port'),
        'client_flag': params.get('client_flag'),
        'conv': params.get('conv') is not None,
        'charset': params.get('charset'),
    }


def probe_06_preserve_other_connection_params_in_settings_to_cmd_args_env():
    """PRESERVE: All other connection parameters in settings_to_cmd_args_env should continue to work exactly as before.
    Tests user/host/port/ssl options.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'ssl': {'ca': '/path/to/ca.pem'},
        },
    }
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    return {
        'args_length': len(args_env[0]),
        'env_present': args_env[1] is not None,
        'has_ssl_in_options': 'ssl' in settings_dict['OPTIONS'],
    }


def probe_07_preserve_options_fallback_behavior():
    """PRESERVE: The behavior of using OPTIONS values as fallbacks for database connection parameters should be preserved.
    Tests that OPTIONS values take precedence over base settings.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'base_db',
        'USER': 'base_user',
        'PASSWORD': 'base_pass',
        'HOST': 'base_host',
        'PORT': '3306',
        'OPTIONS': {
            'database': 'options_db',
            'user': 'options_user',
            'password': 'options_pass',
            'host': 'options_host',
            'port': 3307,
        },
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'database': params.get('database'),
        'user': params.get('user'),
        'password': params.get('password'),
        'host': params.get('host'),
        'port': params.get('port'),
    }


def probe_08_empty_name_and_password():
    """O01/O02: Behavior when NAME and PASSWORD are empty/None.
    O01/O02 [C vs others]: Patch C handles OPTIONS mapping even when base values are empty.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': '',
        'USER': 'testuser',
        'PASSWORD': '',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'has_database': 'database' in params,
        'has_db': 'db' in params,
        'has_password': 'password' in params,
        'has_passwd': 'passwd' in params,
    }


def probe_09_options_contains_both_db_and_database():
    """O03/O04: Behavior when OPTIONS contains both 'db' and 'database'.
    O03 [A vs B vs C vs D]: Different patches handle priority differently.
    A/B use .get('database', ...) so 'database' wins; C maps 'db'->'database' only if 'database' absent; D uses old 'db'.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'fallback_db',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'db': 'options_db_old',
            'database': 'options_db_new',
        },
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'database': params.get('database'),
        'db': params.get('db'),
    }


def probe_10_options_contains_both_passwd_and_password():
    """O02/O04: Behavior when OPTIONS contains both 'passwd' and 'password'.
    O02 [C vs others]: Only Patch C explicitly handles the case where both exist (by popping 'passwd' only if 'password' not present).
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'base_pass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'passwd': 'options_pass_old',
            'password': 'options_pass_new',
        },
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'password': params.get('password'),
        'passwd': params.get('passwd'),
    }


def probe_11_unix_socket_path_handling():
    """O05: Unix socket path handling should be preserved.
    Tests that unix_socket is set correctly when HOST starts with '/'.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '/var/run/mysqld/mysqld.sock',
        'PORT': '',
        'OPTIONS': {},
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'unix_socket': params.get('unix_socket'),
        'host': params.get('host'),
        'has_unix_socket': 'unix_socket' in params,
    }


def probe_12_isolation_level_handling():
    """O05: Isolation level handling should be preserved.
    Tests that isolation_level is processed correctly and doesn't interfere with connection params.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'isolation_level': 'repeatable read',
        },
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'isolation_level': getattr(db_wrapper, 'isolation_level', None),
        'has_client_flag': 'client_flag' in params,
        'params_keys': list(params.keys()),
    }


def probe_13_client_py_database_with_db_in_options():
    """O03: settings_to_cmd_args_env database fallback with 'db' in OPTIONS.
    O03 [A vs B vs D]: A and B change the logic to prefer 'database', D keeps old 'db'.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'fallback_db',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'db': 'options_db',
        },
    }
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    # We need to observe how 'db' is used - but the method doesn't expose it directly
    # Instead, we check the args list for patterns that might contain the db name
    # However, the actual mysql command args don't include the database name in a simple way
    # So we focus on the internal logic by testing with different OPTION combinations
    return {
        'options_keys': list(settings_dict['OPTIONS'].keys()),
        'name': settings_dict['NAME'],
    }


def probe_14_client_py_database_with_database_in_options():
    """O03: settings_to_cmd_args_env database fallback with 'database' in OPTIONS.
    O03 [A vs B vs D]: A and B use 'database' key, D uses 'db' key.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'fallback_db',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'database': 'options_database',
        },
    }
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    return {
        'options_keys': list(settings_dict['OPTIONS'].keys()),
        'name': settings_dict['NAME'],
    }


def probe_15_client_py_password_with_passwd_in_options():
    """O04: settings_to_cmd_args_env password fallback with 'passwd' in OPTIONS.
    O04 [A vs B vs D]: A and B change to use 'password', D keeps 'passwd'.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'base_pass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'passwd': 'options_passwd',
        },
    }
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    return {
        'options_keys': list(settings_dict['OPTIONS'].keys()),
        'password_in_options': 'password' in settings_dict['OPTIONS'],
        'passwd_in_options': 'passwd' in settings_dict['OPTIONS'],
    }


def probe_16_client_py_password_with_password_in_options():
    """O04: settings_to_cmd_args_env password fallback with 'password' in OPTIONS.
    O04 [A vs B vs D]: A and B use 'password', D uses 'passwd'.
    """
    from django.db.backends.mysql.client import DatabaseClient
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'base_pass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'password': 'options_password',
        },
    }
    args_env = DatabaseClient.settings_to_cmd_args_env(settings_dict, {})
    return {
        'options_keys': list(settings_dict['OPTIONS'].keys()),
        'password_in_options': 'password' in settings_dict['OPTIONS'],
        'passwd_in_options': 'passwd' in settings_dict['OPTIONS'],
    }


def probe_17_options_mapping_in_get_connection_params():
    """O02/O03/O07: Behavior when OPTIONS contains deprecated keys but not modern ones.
    O02/O03/O07 [C vs others]: Only Patch C adds mapping logic for 'db'->'database' and 'passwd'->'password' in OPTIONS.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': '',
        'PORT': '',
        'OPTIONS': {
            'db': 'options_db',
            'passwd': 'options_passwd',
        },
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'database': params.get('database'),
        'db': params.get('db'),
        'password': params.get('password'),
        'passwd': params.get('passwd'),
    }


def probe_18_no_options_case():
    """PRESERVE: Behavior when OPTIONS is empty dict.
    Ensures basic functionality remains unchanged.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': 'testdb',
        'USER': 'testuser',
        'PASSWORD': 'testpass',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {},
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'keys': sorted(params.keys()),
        'name_set': 'database' in params or 'db' in params,
        'password_set': 'password' in params or 'passwd' in params,
    }


def probe_19_none_values_in_settings():
    """O01/O02: Behavior when NAME and PASSWORD are None.
    Tests edge case handling.
    """
    from django.db.backends.mysql.base import DatabaseWrapper
    settings_dict = {
        'NAME': None,
        'USER': 'testuser',
        'PASSWORD': None,
        'HOST': '',
        'PORT': '',
        'OPTIONS': {},
    }
    db_wrapper = DatabaseWrapper({})
    db_wrapper.settings_dict = settings_dict
    params = db_wrapper.get_connection_params()
    return {
        'has_database': 'database' in params,
        'has_db': 'db' in params,
        'has_password': 'password' in params,
        'has_passwd': 'passwd' in params,
    }


def probe_20_gis_backend_inheritance():
    """PRESERVE: GIS backend should inherit changes correctly.
    Tests that django.contrib.gis.db.backends.mysql.base.DatabaseWrapper
    inherits the modified get_connection_params behavior.
    """
    try:
        from django.contrib.gis.db.backends.mysql.base import DatabaseWrapper as GISDatabaseWrapper
        settings_dict = {
            'NAME': 'testdb',
            'USER': 'testuser',
            'PASSWORD': 'testpass',
            'HOST': '',
            'PORT': '',
            'OPTIONS': {},
        }
        db_wrapper = GISDatabaseWrapper({})
        db_wrapper.settings_dict = settings_dict
        params = db_wrapper.get_connection_params()
        return {
            'has_database': 'database' in params,
            'has_db': 'db' in params,
            'has_password': 'password' in params,
            'has_passwd': 'passwd' in params,
        }
    except ImportError:
        return {'error': 'gis module not available'}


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
