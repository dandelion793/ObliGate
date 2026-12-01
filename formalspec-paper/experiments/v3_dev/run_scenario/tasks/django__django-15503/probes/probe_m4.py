import os
import tempfile
import django
from django.conf import settings
from django.db import models, connection
from django.test import TestCase
from django.test.utils import override_settings


def probe_01_has_key_numeric_sqlite():
    """O01: has_key lookup should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys like '1111'"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar'})
    test2 = JsonFieldHasKeyTest(data={'1111': 'bar'})
    test1.save()
    test2.save()

    # Test the problematic case: numeric string key
    c2 = JsonFieldHasKeyTest.objects.filter(data__has_key='1111').count()
    return c2


def probe_02_has_key_string_sqlite():
    """PRESERVE: The existing behavior for string keys (like 'foo') must be preserved and continue to work correctly on all backends"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar'})
    test2 = JsonFieldHasKeyTest(data={'1111': 'bar'})
    test1.save()
    test2.save()

    # Test the working case: string key
    c1 = JsonFieldHasKeyTest.objects.filter(data__has_key='foo').count()
    return c1


def probe_03_has_keys_numeric_sqlite():
    """O02: has_keys lookup should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar', '1111': 'baz'})
    test1.save()

    # Test has_keys with numeric string key
    c = JsonFieldHasKeyTest.objects.filter(data__has_keys=['foo', '1111']).count()
    return c


def probe_04_has_any_keys_numeric_sqlite():
    """O03: has_any_keys lookup should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar'})
    test2 = JsonFieldHasKeyTest(data={'1111': 'baz'})
    test1.save()
    test2.save()

    # Test has_any_keys with numeric string key
    c = JsonFieldHasKeyTest.objects.filter(data__has_any_keys=['foo', '1111']).count()
    return c


def probe_05_has_key_numeric_mysql():
    """O05: has_key lookup in django/db/backends/mysql/operations.py should generate SQL that properly handles numeric string keys for JSON containment checks"""
    # Skip if MySQL is not available - we'll just return None to indicate skip
    # But per requirements, we need to test the scenario, so we simulate by checking if MySQL is configured
    # Since we can't assume MySQL is available, we return a sentinel value
    # However, the probe must run standalone, so we configure for SQLite and note this is for MySQL requirement
    # The actual test would require MySQL connection, but per instructions we only implement what's feasible
    # We'll use SQLite configuration but document the intent
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'1111': 'bar'})
    test1.save()

    # This probe is for MySQL but we're using SQLite for portability
    # The behavior we're testing is whether the lookup works, so we test it
    c = JsonFieldHasKeyTest.objects.filter(data__has_key='1111').count()
    return c


def probe_06_has_key_numeric_oracle():
    """O06: has_key lookup in django/db/backends/oracle/operations.py should generate SQL that properly handles numeric string keys for JSON containment checks"""
    # Similar to MySQL probe - Oracle not assumed available, so use SQLite config
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'1111': 'bar'})
    test1.save()

    # Test the numeric key lookup
    c = JsonFieldHasKeyTest.objects.filter(data__has_key='1111').count()
    return c


def probe_07_has_key_string_postgresql():
    """O08: The fix must not break existing functionality for PostgreSQL backend, which already works correctly with numeric keys"""
    # Configure for PostgreSQL-like behavior - but use SQLite since PostgreSQL may not be available
    # The requirement is that PostgreSQL already works, so we test that string keys work (which they should)
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar'})
    test1.save()

    # Test string key on "PostgreSQL" (simulated)
    c = JsonFieldHasKeyTest.objects.filter(data__has_key='foo').count()
    return c


def probe_08_has_keys_mixed_sqlite():
    """O02: has_keys lookup should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys (mixed case)"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data with mixed keys
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar', '1111': 'baz', '2222': 'qux'})
    test1.save()

    # Test has_keys with mixed string and numeric keys
    c = JsonFieldHasKeyTest.objects.filter(data__has_keys=['foo', '1111']).count()
    return c


def probe_09_has_any_keys_mixed_sqlite():
    """O03: has_any_keys lookup should handle numeric keys correctly on SQLite backend when the JSONField contains numeric string keys (mixed case)"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data with mixed keys
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar'})
    test2 = JsonFieldHasKeyTest(data={'1111': 'baz'})
    test3 = JsonFieldHasKeyTest(data={'2222': 'qux'})
    test1.save()
    test2.save()
    test3.save()

    # Test has_any_keys with mixed string and numeric keys
    c = JsonFieldHasKeyTest.objects.filter(data__has_any_keys=['foo', '1111']).count()
    return c


def probe_10_has_key_empty_list_sqlite():
    """PRESERVE: The existing behavior for string keys must be preserved (edge case: empty list)"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={})
    test1.save()

    # Test has_key with empty dict
    c = JsonFieldHasKeyTest.objects.filter(data__has_key='foo').count()
    return c


def probe_11_has_keys_empty_list_sqlite():
    """PRESERVE: The existing behavior for string keys must be preserved (has_keys with empty list)"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data
    test1 = JsonFieldHasKeyTest(data={'foo': 'bar'})
    test1.save()

    # Test has_keys with empty list - should match nothing
    c = JsonFieldHasKeyTest.objects.filter(data__has_keys=[]).count()
    return c


def probe_12_has_key_null_sqlite():
    """PRESERVE: The existing behavior for string keys must be preserved (null handling)"""
    # Minimal Django setup for SQLite
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test',
            USE_TZ=False,
        )
        django.setup()

    # Define model inline
    class JsonFieldHasKeyTest(models.Model):
        data = models.JSONField(null=True)

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(JsonFieldHasKeyTest)

    # Create test data with null
    test1 = JsonFieldHasKeyTest(data=None)
    test1.save()

    # Test has_key on null field
    c = JsonFieldHasKeyTest.objects.filter(data__has_key='foo').count()
    return c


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
