"""Behaviour probes for the unique_together + primary key constraint fix."""


def _ensure_django_settings():
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
            INSTALLED_APPS=[],
        )


def probe_01_delete_composed_index_primary_key_in_source():
    """O01: _delete_composed_index should exclude primary key constraints when searching for unique constraints to delete."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    source = inspect.getsource(BaseDatabaseSchemaEditor._delete_composed_index)
    return 'primary_key' in source


def probe_02_constraint_names_primary_key_param():
    """O02: _constraint_names should accept primary_key as a filter argument."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    sig = inspect.signature(BaseDatabaseSchemaEditor._constraint_names)
    return 'primary_key' in sig.parameters


def probe_03_alter_unique_together_primary_key_in_source():
    """O02: alter_unique_together should reference primary_key when calling _delete_composed_index."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    source = inspect.getsource(BaseDatabaseSchemaEditor.alter_unique_together)
    return 'primary_key' in source


def probe_04_delete_composed_index_unique_passes_pk_false():
    """O02: When _delete_composed_index is called with unique=True, it should pass primary_key=False to _constraint_names."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    recorded_kwargs = []
    def mock_constraint_names(model, columns, **kwargs):
        recorded_kwargs.append(kwargs.copy())
        return ['test_constraint']
    editor._constraint_names = mock_constraint_names

    field = MagicMock()
    field.column = 'id'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    try:
        editor._delete_composed_index(model, ['id'], {'unique': True})
    except Exception:
        pass

    if recorded_kwargs:
        return recorded_kwargs[0].get('primary_key', 'NOT_PASSED')
    return 'NO_CALLS_RECORDED'


def probe_05_delete_composed_index_index_no_pk_filter():
    """O04: _delete_composed_index should not add primary_key filter when called with index=True, unique=False."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    recorded_kwargs = []
    def mock_constraint_names(model, columns, **kwargs):
        recorded_kwargs.append(kwargs.copy())
        return ['test_index']
    editor._constraint_names = mock_constraint_names

    field = MagicMock()
    field.column = 'field1'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    try:
        editor._delete_composed_index(model, ['field1'], {'index': True, 'unique': False})
    except Exception:
        pass

    if recorded_kwargs:
        return recorded_kwargs[0].get('primary_key', 'NOT_PASSED')
    return 'NO_CALLS_RECORDED'


def probe_06_pk_and_unique_together_no_value_error():
    """O01: Dropping unique_together on a PK field should not raise ValueError when both constraints exist."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    def mock_constraint_names(model, columns, **kwargs):
        if kwargs.get('unique') and kwargs.get('primary_key') is False:
            return ['unique_together_constraint']
        elif kwargs.get('unique'):
            return ['pk_constraint', 'unique_together_constraint']
        return []
    editor._constraint_names = mock_constraint_names

    field = MagicMock()
    field.column = 'id'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    try:
        editor._delete_composed_index(model, ['id'], {'unique': True})
        return 'SUCCESS'
    except ValueError as e:
        return f'ValueError: {e}'
    except Exception as e:
        return f'{type(e).__name__}: {e}'


def probe_07_pk_constraint_preserved_on_unique_together_drop():
    """O05: Removing unique_together on PK field should drop only the unique_together constraint, not the PK."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    def mock_constraint_names(model, columns, **kwargs):
        if kwargs.get('unique') and kwargs.get('primary_key') is False:
            return ['unique_together_constraint']
        elif kwargs.get('unique'):
            return ['pk_constraint', 'unique_together_constraint']
        return []
    editor._constraint_names = mock_constraint_names

    field = MagicMock()
    field.column = 'id'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    dropped_constraints = []
    def mock_execute(sql, params=()):
        dropped_constraints.append(str(sql))
    editor.execute = mock_execute

    try:
        editor._delete_composed_index(model, ['id'], {'unique': True})
        if dropped_constraints:
            sql = dropped_constraints[0]
            if 'unique_together_constraint' in sql and 'pk_constraint' not in sql:
                return 'DROPPED_ONLY_UNIQUE_TOGETHER'
            elif 'pk_constraint' in sql:
                return 'DROPPED_PK'
            return f'DROPPED_OTHER: {sql[:80]}'
        return 'NO_DROP_EXECUTED'
    except ValueError as e:
        return f'ValueError: {e}'
    except Exception as e:
        return f'{type(e).__name__}: {e}'


def probe_08_normal_multi_field_unique_together_removal():
    """O03: alter_unique_together should continue to correctly delete unique_together constraints on non-PK fields."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    def mock_constraint_names(model, columns, **kwargs):
        if kwargs.get('unique'):
            return ['normal_unique_constraint']
        return []
    editor._constraint_names = mock_constraint_names

    field1 = MagicMock()
    field1.column = 'field1'
    field2 = MagicMock()
    field2.column = 'field2'

    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'

    def get_field(name):
        if name == 'field1':
            return field1
        return field2
    model._meta.get_field = get_field

    try:
        editor._delete_composed_index(model, ['field1', 'field2'], {'unique': True})
        return 'SUCCESS'
    except ValueError as e:
        return f'ValueError: {e}'
    except Exception as e:
        return f'{type(e).__name__}: {e}'


def probe_09_alter_index_together_source_structure():
    """O04: alter_index_together should continue to reference _delete_composed_index with index constraints."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    source = inspect.getsource(BaseDatabaseSchemaEditor.alter_index_together)
    has_delete_composed = '_delete_composed_index' in source
    has_index = 'index' in source
    return {'has_delete_composed_index': has_delete_composed, 'has_index_keyword': has_index}


def probe_10_constraint_names_primary_key_default_value():
    """PRESERVE: _constraint_names primary_key parameter default value should remain None."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    sig = inspect.signature(BaseDatabaseSchemaEditor._constraint_names)
    pk_param = sig.parameters.get('primary_key')
    if pk_param is not None:
        if pk_param.default is inspect.Parameter.empty:
            return 'NO_DEFAULT'
        return pk_param.default
    return 'PARAM_NOT_FOUND'


def probe_11_mysql_delete_composed_index_calls_super():
    """PRESERVE: MySQL _delete_composed_index should still call super()._delete_composed_index."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.mysql.schema import DatabaseSchemaEditor
    source = inspect.getsource(DatabaseSchemaEditor._delete_composed_index)
    return 'super()' in source


def probe_12_delete_composed_index_value_error_preserved():
    """PRESERVE: _delete_composed_index should still raise ValueError for wrong number of constraints."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    source = inspect.getsource(BaseDatabaseSchemaEditor._delete_composed_index)
    return 'Found wrong number' in source


def probe_13_alter_unique_together_still_adds():
    """PRESERVE: alter_unique_together should still handle adding unique_together constraints."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    source = inspect.getsource(BaseDatabaseSchemaEditor.alter_unique_together)
    return '_create_unique_sql' in source


def probe_14_delete_composed_index_signature():
    """PRESERVE: _delete_composed_index method signature parameters should remain compatible."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    sig = inspect.signature(BaseDatabaseSchemaEditor._delete_composed_index)
    return list(sig.parameters.keys())


def probe_15_constraint_names_unique_param_exists():
    """PRESERVE: _constraint_names should still accept unique as a filter argument."""
    _ensure_django_settings()
    import inspect
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    sig = inspect.signature(BaseDatabaseSchemaEditor._constraint_names)
    return 'unique' in sig.parameters


def probe_16_alter_unique_together_end_to_end_pk_field():
    """O05: alter_unique_together should successfully remove unique_together on a PK field end-to-end."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    def mock_constraint_names(model, columns, **kwargs):
        if kwargs.get('unique') and kwargs.get('primary_key') is False:
            return ['unique_together_constraint']
        elif kwargs.get('unique'):
            return ['pk_constraint', 'unique_together_constraint']
        return []
    editor._constraint_names = mock_constraint_names
    editor._create_unique_sql = lambda model, fields: 'CREATE UNIQUE SQL'

    field = MagicMock()
    field.column = 'id'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    old_ut = {('id',)}
    new_ut = set()

    try:
        editor.alter_unique_together(model, old_ut, new_ut)
        return 'SUCCESS'
    except ValueError as e:
        return f'ValueError: {e}'
    except Exception as e:
        return f'{type(e).__name__}: {e}'


def probe_17_delete_composed_index_explicit_pk_false_succeeds():
    """O05: _delete_composed_index should succeed when primary_key=False is explicitly passed alongside unique=True."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    def mock_constraint_names(model, columns, **kwargs):
        if kwargs.get('unique') and kwargs.get('primary_key') is False:
            return ['unique_together_constraint']
        elif kwargs.get('unique'):
            return ['pk_constraint', 'unique_together_constraint']
        return []
    editor._constraint_names = mock_constraint_names

    field = MagicMock()
    field.column = 'id'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    try:
        editor._delete_composed_index(model, ['id'], {'unique': True, 'primary_key': False})
        return 'SUCCESS'
    except ValueError as e:
        return f'ValueError: {e}'
    except Exception as e:
        return f'{type(e).__name__}: {e}'


def probe_18_alter_unique_together_kwargs_recorded():
    """O02: alter_unique_together should pass primary_key=False in constraint_kwargs to _delete_composed_index."""
    _ensure_django_settings()
    from unittest.mock import MagicMock
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor

    connection = MagicMock()
    connection.features.can_rollback_ddl = False
    connection.ops.quote_name = lambda n: f'"{n}"'
    editor = BaseDatabaseSchemaEditor(connection, collect_sql=True, atomic=False)

    recorded_kwargs = []
    def mock_constraint_names(model, columns, **kwargs):
        recorded_kwargs.append(kwargs.copy())
        return ['test_constraint']
    editor._constraint_names = mock_constraint_names
    editor._create_unique_sql = lambda model, fields: 'CREATE UNIQUE SQL'

    field = MagicMock()
    field.column = 'id'
    model = MagicMock()
    model._meta.db_table = 'test_table'
    model._meta.label = 'app_model'
    model._meta.get_field.return_value = field

    old_ut = {('id',)}
    new_ut = set()

    try:
        editor.alter_unique_together(model, old_ut, new_ut)
    except Exception:
        pass

    if recorded_kwargs:
        return recorded_kwargs[0].get('primary_key', 'NOT_PASSED')
    return 'NO_CALLS_RECORDED'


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
