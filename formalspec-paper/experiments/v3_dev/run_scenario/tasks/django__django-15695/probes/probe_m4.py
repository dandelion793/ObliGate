import tempfile
import os
import sys
import django
from django.conf import settings
from django.db import connection
from django.db.models import Model, CharField, Index
from django.db.migrations.operations.models import RenameIndex
from django.test import TestCase


def probe_01_unnamed_index_backward_forward():
    """
    O01: RenameIndex.database_backwards should restore the original auto-generated name when old_fields is used and the index is unnamed
    O02: RenameIndex.database_backwards should handle the case where an unnamed index is renamed backward and then forward again without creating duplicate indexes
    O05: The behavior of RenameIndex.database_backwards when old_fields is used should be modified to properly handle the case where the index name was auto-generated and needs to be restored to its original state for subsequent forward operations
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Create a simple model with unique_together that will generate an unnamed index
    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'test')]

    # Create the table and initial index
    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    # Get the auto-generated index name for the unique_together
    # In SQLite, the auto-generated name follows pattern like 'app_label_pony_name_test_..._uniq'
    # But we'll use the actual mechanism: get the index name from the model's meta
    table_name = Pony._meta.db_table
    # We'll simulate the scenario: rename an unnamed index (using old_fields) to "new_pony_test_idx"
    # Then do database_backwards (should restore original auto-generated name)
    # Then do database_forwards again (should not crash with 'relation already exists')

    # Create RenameIndex operation for unnamed index using old_fields
    operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'test'],
        new_name='new_pony_test_idx'
    )

    # Get initial state
    from_state = connection.introspection.get_introspection_state()
    # For simplicity, we'll use a mock state structure similar to what Django uses
    # In real Django, this would come from MigrationState, but we'll create minimal equivalents
    
    # Simulate project_state (before rename) and new_state (after rename)
    # We'll use simple dicts to represent states
    project_state = {'model': Pony, 'table': table_name}
    new_state = {'model': Pony, 'table': table_name, 'renamed': True}

    # First, apply forwards to rename to new name
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    # Then apply backwards - this should restore the original auto-generated name
    # We need to observe what happens, so we'll check if the index exists with original name after backwards
    # But since we can't easily get the original auto-generated name in SQLite,
    # we'll rely on the fact that the operation should not crash and should allow re-application

    # Apply backwards
    with connection.schema_editor() as editor:
        operation.database_backwards('test_app', editor, new_state, project_state)

    # Now try to re-apply forwards - this should not crash with 'relation already exists'
    # If it succeeds, the probe passes (no exception raised)
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    # Return success indicator
    return True


def probe_02_named_index_still_works():
    """
    PRESERVE: RenameIndex.database_forwards should continue to work correctly for named indexes (when old_name is provided) as before
    O03: RenameIndex.database_forwards should continue to work correctly for named indexes (when old_name is provided) as before
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)

        class Meta:
            indexes = [Index(fields=['name'], name='original_pony_name_idx')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    # Create RenameIndex operation for named index
    operation = RenameIndex(
        model_name='Pony',
        old_name='original_pony_name_idx',
        new_name='renamed_pony_name_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    # Apply forwards
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    # Apply backwards
    with connection.schema_editor() as editor:
        operation.database_backwards('test_app', editor, new_state, project_state)

    # Re-apply forwards - should work without issues
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    return True


def probe_03_unnamed_index_still_works():
    """
    PRESERVE: RenameIndex.database_forwards should continue to work correctly for unnamed indexes (when old_fields is provided) as before
    O04: RenameIndex.database_forwards should continue to work correctly for unnamed indexes (when old_fields is provided) as before
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'test')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    # Create RenameIndex operation for unnamed index using old_fields
    operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'test'],
        new_name='new_pony_test_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    # Apply forwards - should work
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    # Apply backwards - should restore original name
    with connection.schema_editor() as editor:
        operation.database_backwards('test_app', editor, new_state, project_state)

    return True


def probe_04_postgresql_crash_scenario():
    """
    O01: RenameIndex.database_backwards should restore the original auto-generated name when old_fields is used and the index is unnamed
    This probe specifically tests the PostgreSQL crash scenario mentioned in the change request
    Since we can't run PostgreSQL in this environment, we'll simulate the condition that causes the crash
    by checking if the operation would attempt to create a duplicate index
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'test')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'test'],
        new_name='new_pony_test_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    # Apply forwards
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    # Apply backwards - this should restore the original auto-generated name
    # so that the next forwards doesn't crash with 'relation already exists'
    with connection.schema_editor() as editor:
        operation.database_backwards('test_app', editor, new_state, project_state)

    # Now try the critical step: re-applying forwards
    # If the backwards operation properly restored the original state,
    # this should succeed without raising ProgrammingError
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    return True


def probe_05_unique_together_index_restoration():
    """
    O05: The behavior of RenameIndex.database_backwards when old_fields is used should be modified to properly handle the case where the index name was auto-generated and needs to be restored to its original state for subsequent forward operations
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'test')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'test'],
        new_name='new_pony_test_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    # Forward -> Backward -> Forward sequence
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)
    
    with connection.schema_editor() as editor:
        operation.database_backwards('test_app', editor, new_state, project_state)
    
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    return True


def probe_06_multiple_backward_forward_cycles():
    """
    O02: RenameIndex.database_backwards should handle the case where an unnamed index is renamed backward and then forward again without creating duplicate indexes
    Testing multiple cycles to ensure robustness
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'test')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'test'],
        new_name='new_pony_test_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    # Perform multiple forward-backward-forward cycles
    for _ in range(3):
        with connection.schema_editor() as editor:
            operation.database_forwards('test_app', editor, project_state, new_state)
        
        with connection.schema_editor() as editor:
            operation.database_backwards('test_app', editor, new_state, project_state)
        
        with connection.schema_editor() as editor:
            operation.database_forwards('test_app', editor, project_state, new_state)

    return True


def probe_07_different_field_combination():
    """
    O01: RenameIndex.database_backwards should restore the original auto-generated name when old_fields is used and the index is unnamed
    Testing with a different field combination as implied by the change request
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        age = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'age')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'age'],
        new_name='new_pony_age_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)
    
    with connection.schema_editor() as editor:
        operation.database_backwards('test_app', editor, new_state, project_state)
    
    with connection.schema_editor() as editor:
        operation.database_forwards('test_app', editor, project_state, new_state)

    return True


def probe_08_mixed_operations():
    """
    PRESERVE: RenameIndex.database_forwards should continue to work correctly for named indexes (when old_name is provided) as before
    PRESERVE: RenameIndex.database_forwards should continue to work correctly for unnamed indexes (when old_fields is provided) as before
    Testing both named and unnamed operations in sequence
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Pony(Model):
        name = CharField(max_length=100)
        test = CharField(max_length=100)
        age = CharField(max_length=100)

        class Meta:
            unique_together = [('name', 'test')]
            indexes = [Index(fields=['age'], name='original_pony_age_idx')]

    with connection.schema_editor() as editor:
        editor.create_model(Pony)

    # Unnamed index operation
    unnamed_operation = RenameIndex(
        model_name='Pony',
        old_fields=['name', 'test'],
        new_name='new_pony_test_idx'
    )

    # Named index operation
    named_operation = RenameIndex(
        model_name='Pony',
        old_name='original_pony_age_idx',
        new_name='renamed_pony_age_idx'
    )

    project_state = {'model': Pony, 'table': Pony._meta.db_table}
    new_state = {'model': Pony, 'table': Pony._meta.db_table, 'renamed': True}

    # Test unnamed operation
    with connection.schema_editor() as editor:
        unnamed_operation.database_forwards('test_app', editor, project_state, new_state)
    
    with connection.schema_editor() as editor:
        unnamed_operation.database_backwards('test_app', editor, new_state, project_state)
    
    with connection.schema_editor() as editor:
        unnamed_operation.database_forwards('test_app', editor, project_state, new_state)

    # Test named operation
    with connection.schema_editor() as editor:
        named_operation.database_forwards('test_app', editor, project_state, new_state)
    
    with connection.schema_editor() as editor:
        named_operation.database_backwards('test_app', editor, new_state, project_state)
    
    with connection.schema_editor() as editor:
        named_operation.database_forwards('test_app', editor, project_state, new_state)

    return True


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
