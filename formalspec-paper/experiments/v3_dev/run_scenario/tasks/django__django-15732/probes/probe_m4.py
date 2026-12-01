import tempfile
import os
import sys
import django
from django.conf import settings
from django.db import models
from django.db.migrations import Migration
from django.db.migrations.operations.models import AlterUniqueTogether
from django.db.migrations.state import ProjectState
from django.db.migrations.autodetector import MigrationAutodetector
from django.db.migrations.executor import MigrationExecutor
from django.db import connection
from django.test import TestCase


def probe_01_drop_unique_together_with_pk():
    """
    O01: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should handle the case where a field has multiple unique constraints (e.g., primary key and unique_together) when dropping a unique_together constraint on that field.
    O04: The migration should successfully drop a `unique_together` constraint that duplicates an existing unique constraint (like a primary key) without raising an exception.
    O05: The `AlterUniqueTogether` operation in `django/db/migrations/operations/models.py` should work correctly when the target `unique_together` value is empty (to remove the constraint) even when the field has other unique constraints.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define a model with primary key and erroneous unique_together on same field
    class FooBar(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            unique_together = (("id",),)
            app_label = "probe_app"

    # Create migration that drops unique_together
    old_state = ProjectState.from_apps([FooBar._meta.app_config])
    new_state = ProjectState.from_apps([FooBar._meta.app_config])
    # Remove unique_together
    new_state.models["probe_app", "foobar"].options["unique_together"] = set()

    # Generate migration operations
    autodetector = MigrationAutodetector(old_state, new_state)
    migrations = autodetector.changes(
        graph=None,
        trim=False,
    )
    
    # Check if any AlterUniqueTogether operation was generated
    if "probe_app" in migrations:
        for migration in migrations["probe_app"]:
            for operation in migration.operations:
                if isinstance(operation, AlterUniqueTogether):
                    # This probe observes whether the operation can be created and applied
                    # without error when dropping unique_together on a field that also has PK
                    return type(operation).__name__
    
    return "no_alter_unique_together_operation"


def probe_02_alter_unique_together_with_multiple_constraints():
    """
    O02: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should not assume there is only one unique constraint per column when identifying which constraint to drop.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define a model with primary key and unique_together on same field
    class FooBar(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            unique_together = (("id",),)
            app_label = "probe_app"

    # Create migration that drops unique_together
    old_state = ProjectState.from_apps([FooBar._meta.app_config])
    new_state = ProjectState.from_apps([FooBar._meta.app_config])
    new_state.models["probe_app", "foobar"].options["unique_together"] = set()

    # Generate migration operations
    autodetector = MigrationAutodetector(old_state, new_state)
    migrations = autodetector.changes(
        graph=None,
        trim=False,
    )
    
    # Return the number of AlterUniqueTogether operations found
    count = 0
    if "probe_app" in migrations:
        for migration in migrations["probe_app"]:
            for operation in migration.operations:
                if isinstance(operation, AlterUniqueTogether):
                    count += 1
    
    return count


def probe_03_single_unique_constraint_preserved():
    """
    PRESERVE: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should preserve existing behavior for cases where there is only one unique constraint per column.
    O03: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should preserve existing behavior for cases where there is only one unique constraint per column.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define a model with only unique_together (no explicit PK conflict)
    class BarBaz(models.Model):
        name = models.CharField(max_length=100)
        code = models.CharField(max_length=10)

        class Meta:
            unique_together = (("name", "code"),)
            app_label = "probe_app"

    # Create migration that drops unique_together
    old_state = ProjectState.from_apps([BarBaz._meta.app_config])
    new_state = ProjectState.from_apps([BarBaz._meta.app_config])
    new_state.models["probe_app", "barbaz"].options["unique_together"] = set()

    # Generate migration operations
    autodetector = MigrationAutodetector(old_state, new_state)
    migrations = autodetector.changes(
        graph=None,
        trim=False,
    )
    
    # Return True if migration generation succeeded (no exception)
    return "probe_app" in migrations


def probe_04_postgresql_schema_editor_alter_unique_together():
    """
    O01: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should handle the case where a field has multiple unique constraints (e.g., primary key and unique_together) when dropping a unique_together constraint on that field.
    O04: The migration should successfully drop a `unique_together` constraint that duplicates an existing unique constraint (like a primary key) without raising an exception.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import schema editor (we'll check if it has the method)
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    # Check if alter_unique_together exists and is callable
    if hasattr(DatabaseSchemaEditor, 'alter_unique_together'):
        return callable(getattr(DatabaseSchemaEditor, 'alter_unique_together'))
    
    return False


def probe_05_alter_unique_together_operation_signature():
    """
    O05: The `AlterUniqueTogether` operation in `django/db/migrations/operations/models.py` should work correctly when the target `unique_together` value is empty (to remove the constraint) even when the field has other unique constraints.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import AlterUniqueTogether
    from django.db.migrations.operations.models import AlterUniqueTogether
    
    # Create an instance with empty unique_together (removal case)
    op = AlterUniqueTogether(
        name="foobar",
        unique_together=set()
    )
    
    # Return the attributes we care about
    return {
        "name": op.name,
        "unique_together": op.unique_together,
        "state_forwards_called": hasattr(op, 'state_forwards')
    }


def probe_06_migration_execution_simulation():
    """
    O04: The migration should successfully drop a `unique_together` constraint that duplicates an existing unique constraint (like a primary key) without raising an exception.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define a model with primary key and unique_together on same field
    class FooBar(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            unique_together = (("id",),)
            app_label = "probe_app"

    # Create migration that drops unique_together
    old_state = ProjectState.from_apps([FooBar._meta.app_config])
    new_state = ProjectState.from_apps([FooBar._meta.app_config])
    new_state.models["probe_app", "foobar"].options["unique_together"] = set()

    # Generate migration operations
    autodetector = MigrationAutodetector(old_state, new_state)
    migrations = autodetector.changes(
        graph=None,
        trim=False,
    )
    
    # Count AlterUniqueTogether operations
    alter_ops = []
    if "probe_app" in migrations:
        for migration in migrations["probe_app"]:
            for operation in migration.operations:
                if isinstance(operation, AlterUniqueTogether):
                    alter_ops.append(operation)
    
    return len(alter_ops)


def probe_07_introspection_get_constraints():
    """
    O01: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should handle the case where a field has multiple unique constraints (e.g., primary key and unique_together) when dropping a unique_together constraint on that field.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import introspection module
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    # Check if get_constraints method exists and is callable
    if hasattr(DatabaseIntrospection, 'get_constraints'):
        return callable(getattr(DatabaseIntrospection, 'get_constraints'))
    
    return False


def probe_08_postgresql_backend_import():
    """
    PRESERVE: The PostgreSQL backend should be importable and functional for the scenarios described.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Try to import PostgreSQL-specific modules
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db.backends.postgresql.introspection import DatabaseIntrospection
        from django.db.backends.postgresql.operations import DatabaseOperations
        return {
            "schema_editor": True,
            "introspection": True,
            "operations": True,
        }
    except ImportError:
        return {"error": "import_failed"}


def probe_09_alter_unique_together_method_exists():
    """
    O01: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should handle the case where a field has multiple unique constraints (e.g., primary key and unique_together) when dropping a unique_together constraint on that field.
    O02: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should not assume there is only one unique constraint per column when identifying which constraint to drop.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import the schema editor
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    # Check if the method exists
    return hasattr(DatabaseSchemaEditor, 'alter_unique_together')


def probe_10_alter_unique_together_docstring():
    """
    O01: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should handle the case where a field has multiple unique constraints (e.g., primary key and unique_together) when dropping a unique_together constraint on that field.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import the schema editor
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    # Check if method exists and has docstring
    if hasattr(DatabaseSchemaEditor, 'alter_unique_together'):
        method = getattr(DatabaseSchemaEditor, 'alter_unique_together')
        return bool(getattr(method, '__doc__', None))
    
    return False


def probe_11_migration_operation_deconstruction():
    """
    O05: The `AlterUniqueTogether` operation in `django/db/migrations/operations/models.py` should work correctly when the target `unique_together` value is empty (to remove the constraint) even when the field has other unique constraints.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import AlterUniqueTogether
    from django.db.migrations.operations.models import AlterUniqueTogether
    
    # Create operation with empty unique_together
    op = AlterUniqueTogether(
        name="foobar",
        unique_together=set()
    )
    
    # Test deconstruction
    deconstructed = op.deconstruct()
    return {
        "name": deconstructed[0],
        "path": deconstructed[1],
        "args": deconstructed[2],
        "kwargs": deconstructed[3],
    }


def probe_12_postgresql_schema_editor_inheritance():
    """
    PRESERVE: `DatabaseSchemaEditor` should inherit from `BaseDatabaseSchemaEditor` and maintain expected behavior.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import schema editor
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    # Check inheritance
    return issubclass(DatabaseSchemaEditor, BaseDatabaseSchemaEditor)


def probe_13_alter_unique_together_parameter_count():
    """
    O02: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should not assume there is only one unique constraint per column when identifying which constraint to drop.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import the schema editor
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    # Check method signature
    if hasattr(DatabaseSchemaEditor, 'alter_unique_together'):
        import inspect
        sig = inspect.signature(getattr(DatabaseSchemaEditor, 'alter_unique_together'))
        return len(sig.parameters)
    
    return 0


def probe_14_migration_operations_list():
    """
    O05: The `AlterUniqueTogether` operation in `django/db/migrations/operations/models.py` should work correctly when the target `unique_together` value is empty (to remove the constraint) even when the field has other unique constraints.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY="test-secret-key",
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "tests.probe_app",
            ],
            USE_TZ=True,
        )
        django.setup()

    # Import operations module
    from django.db.migrations.operations import models
    
    # Check if AlterUniqueTogether is in the module's __all__
    return "AlterUniqueTogether" in getattr(models, '__all__', [])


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
