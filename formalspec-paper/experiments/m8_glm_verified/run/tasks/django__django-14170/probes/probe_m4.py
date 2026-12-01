_setup_done = False


def _setup():
    global _setup_done
    if _setup_done:
        return
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth'],
            USE_TZ=False,
            DEFAULT_AUTO_FIELD='django.db.models.AutoField',
        )
    if not django.apps.apps.ready:
        django.setup()
    _setup_done = True


def _get_model():
    _setup()
    if not hasattr(_get_model, '_cache'):
        from django.db import models

        class ProbeDateModel(models.Model):
            start_date = models.DateField(null=True)
            start_datetime = models.DateTimeField(null=True)

            class Meta:
                app_label = 'probe_dates'

        _get_model._cache = ProbeDateModel
    return _get_model._cache


def _ensure_table():
    M = _get_model()
    from django.db import connection
    if M._meta.db_table not in connection.introspection.table_names():
        with connection.schema_editor() as schema_editor:
            schema_editor.create_model(M)


def probe_01_iso_year_exact_no_between():
    """O03: Filtering by __iso_year with direct value must NOT produce BETWEEN SQL"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_02_iso_year_exact_extraction_keyword():
    """O03: Filtering by __iso_year with direct value must produce extraction-based SQL"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year=2020)
    sql = str(qs.query).upper()
    return {
        'has_extract': 'EXTRACT' in sql,
        'has_strftime': 'STRFTIME' in sql,
        'has_isoyear': 'ISOYEAR' in sql,
    }


def probe_03_year_exact_uses_between():
    """O05: Filtering by __year with direct value must continue to produce BETWEEN SQL"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__year=2015)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_04_iso_year_gt_no_between():
    """O06: YearGt on ExtractIsoYear must use EXTRACT-based SQL, not BETWEEN"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year__gt=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_05_iso_year_gte_no_between():
    """O06: YearGte on ExtractIsoYear must use EXTRACT-based SQL, not BETWEEN"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year__gte=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_06_iso_year_lt_no_between():
    """O06: YearLt on ExtractIsoYear must use EXTRACT-based SQL, not BETWEEN"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year__lt=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_07_iso_year_lte_no_between():
    """O06: YearLte on ExtractIsoYear must use EXTRACT-based SQL, not BETWEEN"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year__lte=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_08_year_gt_uses_between():
    """PRESERVE: YearGt on ExtractYear must continue to use BETWEEN optimization"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__year__gt=2015)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_09_iso_year_annotation_filter_no_between():
    """O03: Filtering on annotated ExtractIsoYear must NOT produce BETWEEN SQL"""
    _setup()
    M = _get_model()
    from django.db.models.functions.datetime import ExtractIsoYear
    qs = M.objects.annotate(extracted=ExtractIsoYear('start_date')).filter(extracted=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_10_iso_year_datetime_no_between():
    """O03: Filtering by __iso_year on DateTimeField must NOT produce BETWEEN SQL"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_datetime__iso_year=2020)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_11_year_datetime_uses_between():
    """PRESERVE: Filtering by __year on DateTimeField must continue to use BETWEEN"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_datetime__year=2015)
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


def probe_12_extract_iso_year_registered_lookups():
    """O06: YearExact, YearGt, YearGte, YearLt, YearLte must be registered on ExtractIsoYear"""
    _setup()
    from django.db.models.functions.datetime import ExtractIsoYear
    from django.db.models.lookups import YearExact, YearGt, YearGte, YearLt, YearLte
    registered = ExtractIsoYear.get_lookups()
    return {
        'has_year_exact': 'exact' in registered and registered['exact'] is YearExact,
        'has_year_gt': 'gt' in registered and registered['gt'] is YearGt,
        'has_year_gte': 'gte' in registered and registered['gte'] is YearGte,
        'has_year_lt': 'lt' in registered and registered['lt'] is YearLt,
        'has_year_lte': 'lte' in registered and registered['lte'] is YearLte,
    }


def probe_13_extract_year_registered_lookups():
    """PRESERVE: YearExact, YearGt, YearGte, YearLt, YearLte must remain registered on ExtractYear"""
    _setup()
    from django.db.models.functions.datetime import ExtractYear
    from django.db.models.lookups import YearExact, YearGt, YearGte, YearLt, YearLte
    registered = ExtractYear.get_lookups()
    return {
        'has_year_exact': 'exact' in registered and registered['exact'] is YearExact,
        'has_year_gt': 'gt' in registered and registered['gt'] is YearGt,
        'has_year_gte': 'gte' in registered and registered['gte'] is YearGte,
        'has_year_lt': 'lt' in registered and registered['lt'] is YearLt,
        'has_year_lte': 'lte' in registered and registered['lte'] is YearLte,
    }


def probe_14_iso_year_boundary_results():
    """O04: Filtering by __iso_year must return correct results for boundary dates where ISO year differs from calendar year"""
    _setup()
    M = _get_model()
    _ensure_table()
    from datetime import date

    M.objects.all().delete()
    M.objects.create(start_date=date(2014, 12, 29))  # ISO year 2015
    M.objects.create(start_date=date(2015, 1, 1))    # ISO year 2015
    M.objects.create(start_date=date(2015, 6, 15))   # ISO year 2015
    M.objects.create(start_date=date(2015, 12, 31))  # ISO year 2015
    M.objects.create(start_date=date(2016, 1, 1))    # ISO year 2015
    M.objects.create(start_date=date(2016, 1, 4))    # ISO year 2016

    results = list(
        M.objects.filter(start_date__iso_year=2015)
        .values_list('start_date', flat=True)
        .order_by('start_date')
    )
    return {
        'result_count': len(results),
        'result_dates': [str(d) for d in results],
    }


def probe_15_year_boundary_results():
    """PRESERVE: Filtering by __year must return correct results for calendar year boundary dates"""
    _setup()
    M = _get_model()
    _ensure_table()
    from datetime import date

    M.objects.all().delete()
    M.objects.create(start_date=date(2014, 12, 29))  # Calendar year 2014
    M.objects.create(start_date=date(2015, 1, 1))    # Calendar year 2015
    M.objects.create(start_date=date(2015, 6, 15))   # Calendar year 2015
    M.objects.create(start_date=date(2015, 12, 31))  # Calendar year 2015
    M.objects.create(start_date=date(2016, 1, 1))    # Calendar year 2016

    results = list(
        M.objects.filter(start_date__year=2015)
        .values_list('start_date', flat=True)
        .order_by('start_date')
    )
    return {
        'result_count': len(results),
        'result_dates': [str(d) for d in results],
    }


def probe_16_yearlookup_as_sql_iso_year_lhs():
    """O01: YearLookup.as_sql must NOT apply BETWEEN optimization when lhs is ExtractIsoYear"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__iso_year=2020)
    where = qs.query.where
    lookup = where.children[0]
    from django.db.models.functions.datetime import ExtractIsoYear
    lhs_is_iso_year = isinstance(lookup.lhs, ExtractIsoYear)

    compiler = qs.query.get_compiler(using='default')
    from django.db import connection
    sql, params = lookup.as_sql(compiler, connection)

    return {
        'lhs_is_extract_iso_year': lhs_is_iso_year,
        'sql_uses_between': 'BETWEEN' in sql.upper(),
    }


def probe_17_yearlookup_as_sql_year_lhs():
    """O02: YearLookup.as_sql must apply BETWEEN optimization when lhs is ExtractYear"""
    _setup()
    M = _get_model()
    qs = M.objects.filter(start_date__year=2015)
    where = qs.query.where
    lookup = where.children[0]
    from django.db.models.functions.datetime import ExtractYear
    lhs_is_year = isinstance(lookup.lhs, ExtractYear)

    compiler = qs.query.get_compiler(using='default')
    from django.db import connection
    sql, params = lookup.as_sql(compiler, connection)

    return {
        'lhs_is_extract_year': lhs_is_year,
        'sql_uses_between': 'BETWEEN' in sql.upper(),
    }


def probe_18_yearlookup_class_hierarchy():
    """PRESERVE: YearExact, YearGt, etc. must inherit from YearLookup which has as_sql"""
    _setup()
    from django.db.models.lookups import YearExact, YearGt, YearGte, YearLt, YearLte
    from django.db.models.lookups import YearLookup

    return {
        'year_exact_is_subclass': issubclass(YearExact, YearLookup),
        'year_gt_is_subclass': issubclass(YearGt, YearLookup),
        'year_gte_is_subclass': issubclass(YearGte, YearLookup),
        'year_lt_is_subclass': issubclass(YearLt, YearLookup),
        'year_lte_is_subclass': issubclass(YearLte, YearLookup),
        'year_lookup_has_as_sql': hasattr(YearLookup, 'as_sql'),
    }


def probe_19_iso_year_datetime_boundary_results():
    """O10: Filtering by start_datetime__iso_year must return correct results for boundary dates"""
    _setup()
    M = _get_model()
    _ensure_table()
    from datetime import datetime

    M.objects.all().delete()
    M.objects.create(start_datetime=datetime(2014, 12, 29, 12, 0))  # ISO year 2015
    M.objects.create(start_datetime=datetime(2015, 1, 1, 12, 0))    # ISO year 2015
    M.objects.create(start_datetime=datetime(2015, 12, 31, 12, 0))  # ISO year 2015
    M.objects.create(start_datetime=datetime(2016, 1, 1, 12, 0))    # ISO year 2015
    M.objects.create(start_datetime=datetime(2016, 1, 4, 12, 0))    # ISO year 2016

    results = list(
        M.objects.filter(start_datetime__iso_year=2015)
        .values_list('start_datetime', flat=True)
        .order_by('start_datetime')
    )
    return {
        'result_count': len(results),
        'result_dates': [str(d.date()) for d in results],
    }


def probe_20_iso_year_expression_rhs_no_between():
    """PRESERVE: Filtering by __iso_year with expression rhs must not use BETWEEN (no optimization applies)"""
    _setup()
    M = _get_model()
    from django.db.models import Value
    qs = M.objects.filter(start_date__iso_year=Value(2020))
    sql = str(qs.query).upper()
    return {'uses_between': 'BETWEEN' in sql}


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
