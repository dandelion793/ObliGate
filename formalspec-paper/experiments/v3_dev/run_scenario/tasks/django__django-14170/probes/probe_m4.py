import tempfile
import os
import django
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.test.utils import get_runner
from django.test import TestCase


def probe_01_iso_year_filter_sql():
    """
    O04: Filtering with `field__iso_year=2020` should generate SQL with EXTRACT('isoyear' FROM field) rather than BETWEEN clauses.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Build query and inspect SQL
    qs = DTModel.objects.filter(start_date__iso_year=2020).only('id')
    return str(qs.query)


def probe_02_year_filter_sql():
    """
    O05: Filtering with `field__year=2020` should continue to use the optimized BETWEEN clause as before.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Build query and inspect SQL
    qs = DTModel.objects.filter(start_date__year=2020).only('id')
    return str(qs.query)


def probe_03_annotation_extract_iso_year_sql():
    """
    O03: The `ExtractIsoYear` class in `django/db/models/functions/datetime.py` should continue to work correctly with EXTRACT operations for ISO year filtering.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Import ExtractIsoYear inside function as required
    from django.db.models.functions import ExtractIsoYear

    # Build annotation query and inspect SQL
    qs = DTModel.objects.annotate(extracted=ExtractIsoYear('start_date')).only('id')
    return str(qs.query)


def probe_04_annotation_in_filter_iso_year_sql():
    """
    O04: Filtering with `field__iso_year=2020` should generate SQL with EXTRACT('isoyear' FROM field) rather than BETWEEN clauses.
    (Testing the problematic case described: explicit annotation used in filter)
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Import ExtractIsoYear inside function as required
    from django.db.models.functions import ExtractIsoYear

    # Build annotation query and then filter on it
    qs = DTModel.objects.annotate(extracted=ExtractIsoYear('start_date')).only('id')
    filtered_qs = qs.filter(extracted=2020)
    return str(filtered_qs.query)


def probe_05_year_lookup_as_sql_not_iso_year():
    """
    O01: `YearLookup.as_sql` in `django/db/models/lookups.py` should not apply the BETWEEN optimization when the lookup is for 'iso_year'
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Import YearLookup and related classes inside function
    from django.db.models.lookups import YearLookup, YearExact
    from django.db.models.functions import ExtractIsoYear

    # We need to construct a YearLookup instance for iso_year
    # Since we can't instantiate YearLookup directly (it's abstract), we use the registered lookup
    # The key is that ExtractIsoYear.register_lookup(YearExact) should NOT be applied for iso_year
    # So we test by checking what happens when we use __iso_year - it should not use BETWEEN

    qs = DTModel.objects.filter(start_date__iso_year=2020)
    return str(qs.query)


def probe_06_year_exact_not_applied_to_iso_year():
    """
    O02: `YearExact` in `django/db/models/lookups.py` should preserve its current behavior for regular 'year' lookups but should not be used for 'iso_year' lookups.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Test both year and iso_year lookups to compare behavior
    year_qs = DTModel.objects.filter(start_date__year=2020)
    iso_year_qs = DTModel.objects.filter(start_date__iso_year=2020)
    
    # Return both SQL strings for comparison
    return {
        'year_sql': str(year_qs.query),
        'iso_year_sql': str(iso_year_qs.query),
    }


def probe_07_extract_iso_year_register_lookup_removed():
    """
    O06: The `ExtractIsoYear.register_lookup(YearExact)` registration in `django/db/models/functions/datetime.py` line 167 should be removed or modified so that YearExact is not applied to iso_year lookups.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Import ExtractIsoYear inside function
    from django.db.models.functions import ExtractIsoYear

    # Check if YearExact is registered for ExtractIsoYear by attempting to use it
    # If the registration is removed, then __iso_year should not use YearExact optimization
    # We test by comparing the SQL generation behavior
    
    qs = DTModel.objects.filter(start_date__iso_year=2020)
    sql = str(qs.query)
    
    # The presence of BETWEEN indicates YearExact was applied (bad)
    # The presence of EXTRACT('isoyear' indicates it was not applied (good)
    return {
        'sql': sql,
        'uses_between': 'BETWEEN' in sql,
        'uses_extract_isoyear': "EXTRACT('isoyear'" in sql or 'EXTRACT("isoyear"' in sql or 'isoyear' in sql.lower(),
    }


def probe_08_preserve_annotation_works():
    """
    PRESERVE: annotation works - ExtractIsoYear when used by itself eg. in an annotation works perfectly fine.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Import ExtractIsoYear inside function
    from django.db.models.functions import ExtractIsoYear

    # Build annotation query (the case that already works)
    qs = DTModel.objects.annotate(extracted=ExtractIsoYear('start_date')).only('id')
    return str(qs.query)


def probe_09_preserve_year_filter_optimization():
    """
    PRESERVE: Filtering with `field__year=2020` should continue to use the optimized BETWEEN clause as before.
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Build year filter query (the case that should remain optimized)
    qs = DTModel.objects.filter(start_date__year=2020).only('id')
    return str(qs.query)


def probe_10_iso_year_filter_with_different_value():
    """
    O04: Filtering with `field__iso_year=2021` should generate SQL with EXTRACT('isoyear' FROM field) rather than BETWEEN clauses.
    (Testing another value as implied by the request's examples)
    """
    # Minimal Django setup
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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
        )
        django.setup()

    # Define a minimal model
    class DTModel(models.Model):
        start_date = models.DateTimeField()

        class Meta:
            app_label = '__main__'

    # Create table
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(DTModel)

    # Build iso_year filter query with different value
    qs = DTModel.objects.filter(start_date__iso_year=2021).only('id')
    return str(qs.query)


# Import connection at module level after django.setup() would be called
# But since probes run independently, we import inside each function where needed
# For the actual connection, we need to import it properly
from django.db import connection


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
