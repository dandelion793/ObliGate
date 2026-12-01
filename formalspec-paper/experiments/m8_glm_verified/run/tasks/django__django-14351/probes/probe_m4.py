"""Behaviour probes for the Q object __or__ subquery column selection bug."""

_DJANGO_CONFIGURED = False


def _ensure_django():
    global _DJANGO_CONFIGURED
    if not _DJANGO_CONFIGURED:
        from django.conf import settings
        if not settings.configured:
            settings.configure(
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
                DEFAULT_AUTO_FIELD='django.db.models.AutoField',
            )
        import django
        django.setup()
        _DJANGO_CONFIGURED = True


def _count_subquery_cols(sql, table_name):
    """Count columns selected in a subquery for the given table name."""
    import re
    pattern = r'SELECT (.*?) FROM "' + re.escape(table_name) + r'"'
    matches = re.findall(pattern, sql, re.IGNORECASE)
    if matches:
        cols_str = matches[-1]
        cols = [c.strip() for c in cols_str.split(',')]
        return len(cols)
    return -1


def probe_01_has_select_fields_fresh_query():
    """O07: Query.has_select_fields on a freshly constructed Query is False
    because select, annotation_select_mask, and extra_select_mask are all empty."""
    _ensure_django()
    from django.db.models.sql.query import Query
    from django.contrib.auth.models import Group
    q = Query(Group)
    return q.has_select_fields


def probe_02_getattr_queryset_has_select_fields():
    """O03: getattr(queryset, 'has_select_fields', True) on a plain QuerySet
    returns the default True because QuerySet lacks the attribute, which
    incorrectly causes the narrowing code in RelatedIn.as_sql to be skipped."""
    _ensure_django()
    from django.contrib.auth.models import Group
    qs = Group.objects.all()
    return getattr(qs, 'has_select_fields', True)


def probe_03_getattr_query_has_select_fields():
    """O07: getattr(query.query, 'has_select_fields', True) on the inner Query
    of a plain QuerySet returns False, which is the correct value that
    RelatedIn.as_sql should use to decide whether to narrow the subquery."""
    _ensure_django()
    from django.contrib.auth.models import Group
    qs = Group.objects.all()
    return getattr(qs.query, 'has_select_fields', True)


def probe_04_has_select_fields_after_values():
    """O07: Query.has_select_fields after .values('id') is True because
    the select tuple is populated by set_values."""
    _ensure_django()
    from django.contrib.auth.models import Group
    qs = Group.objects.values('id')
    return qs.query.has_select_fields


def probe_05_has_select_fields_after_add_fields():
    """O07: Query.has_select_fields after add_fields(['id'], True) is True
    because self.select is populated."""
    _ensure_django()
    from django.db.models.sql.query import Query
    from django.contrib.auth.models import Group
    q = Query(Group)
    q.add_fields(['id'], True)
    return q.has_select_fields


def probe_06_has_select_fields_annotation_mask_nonempty():
    """O07: Query.has_select_fields with a non-empty annotation_select_mask
    is True because the mask is truthy."""
    _ensure_django()
    from django.db.models.sql.query import Query
    from django.contrib.auth.models import Group
    q = Query(Group)
    q.annotation_select_mask = {'some_annotation'}
    return q.has_select_fields


def probe_07_has_select_fields_extra_select_mask_nonempty():
    """O07: Query.has_select_fields with a non-empty extra_select_mask
    is True because the mask is truthy."""
    _ensure_django()
    from django.db.models.sql.query import Query
    from django.contrib.auth.models import Group
    q = Query(Group)
    q.extra_select_mask = {'some_extra'}
    return q.has_select_fields


def probe_08_subquery_col_count_simple_in():
    """O01: Number of columns selected in the subquery for a simple
    User.objects.filter(groups__in=Group.objects.all()) without OR.
    Should be 1 (only the target fk column) if narrowing works."""
    _ensure_django()
    from django.contrib.auth.models import User, Group
    groups_qs = Group.objects.all()
    qs = User.objects.filter(groups__in=groups_qs)
    sql = str(qs.query)
    return _count_subquery_cols(sql, 'auth_group')


def probe_09_subquery_col_count_or_in():
    """O02: Number of columns selected in the subquery when
    Q(groups__in=qs) | Q(groups_count=0) is used. Should be 1 if
    narrowing works; the bug causes all default columns to appear."""
    _ensure_django()
    from django.contrib.auth.models import User, Group
    from django.db.models import Q, Count
    groups_qs = Group.objects.all()
    qs = User.objects.annotate(groups_count=Count('groups')).filter(
        Q(groups__in=groups_qs) | Q(groups_count=0)
    )
    sql = str(qs.query)
    return _count_subquery_cols(sql, 'auth_group')


def probe_10_subquery_col_count_id_in_or():
    """O04: Number of columns selected in the subquery for the working
    workaround Q(groups__id__in=qs.values_list('id', flat=True)) | Q(...).
    Should be 1 because values_list narrows the select."""
    _ensure_django()
    from django.contrib.auth.models import User, Group
    from django.db.models import Q, Count
    groups_qs = Group.objects.all()
    qs = User.objects.annotate(groups_count=Count('groups')).filter(
        Q(groups__id__in=groups_qs.values_list('id', flat=True)) | Q(groups_count=0)
    )
    sql = str(qs.query)
    return _count_subquery_cols(sql, 'auth_group')


def probe_11_direct_value_in_check():
    """O05: __in with a direct value list (non-queryset rhs) produces
    an IN clause with parameter placeholders, not a subquery."""
    _ensure_django()
    from django.contrib.auth.models import User
    qs = User.objects.filter(groups__in=[1, 2, 3])
    sql = str(qs.query)
    has_in = 'IN' in sql.upper()
    has_subquery = 'SELECT' in sql.upper() and 'FROM "auth_group"' in sql
    return {'has_in': has_in, 'has_group_subquery': has_subquery}


def probe_12_rhs_query_default_cols_before_compile():
    """O06: default_cols on the rhs queryset's query is True before
    SQL compilation, meaning all model columns would be selected unless
    narrowing code runs."""
    _ensure_django()
    from django.contrib.auth.models import User, Group
    groups_qs = Group.objects.all()
    qs = User.objects.filter(groups__in=groups_qs)
    where = qs.query.where
    for child in where.children:
        if hasattr(child, 'rhs') and hasattr(child.rhs, 'query'):
            return child.rhs.query.default_cols
    return None


def probe_13_preserve_isnull_sql():
    """PRESERVE: groups__isnull=True still produces IS NULL in the SQL."""
    _ensure_django()
    from django.contrib.auth.models import User
    qs = User.objects.filter(groups__isnull=True)
    sql = str(qs.query)
    return 'IS NULL' in sql.upper()


def probe_14_preserve_exact_sql():
    """PRESERVE: groups__pk=1 still produces an exact equality match in SQL."""
    _ensure_django()
    from django.contrib.auth.models import User
    qs = User.objects.filter(groups__pk=1)
    sql = str(qs.query)
    return '=' in sql


def probe_15_preserve_gte_sql():
    """PRESERVE: groups__pk__gte=1 still produces >= in SQL."""
    _ensure_django()
    from django.contrib.auth.models import User
    qs = User.objects.filter(groups__pk__gte=1)
    sql = str(qs.query)
    return '>=' in sql


def probe_16_rhs_is_direct_value_queryset():
    """PRESERVE: rhs_is_direct_value() returns False when rhs is a queryset,
    so the queryset subquery path is taken rather than the direct-value path."""
    _ensure_django()
    from django.contrib.auth.models import User, Group
    qs = User.objects.filter(groups__in=Group.objects.all())
    where = qs.query.where
    for child in where.children:
        if hasattr(child, 'rhs_is_direct_value'):
            return child.rhs_is_direct_value()
    return None


def probe_17_rhs_is_direct_value_list():
    """PRESERVE: rhs_is_direct_value() returns True when rhs is a plain list,
    so the direct-value IN path is taken."""
    _ensure_django()
    from django.contrib.auth.models import User
    qs = User.objects.filter(groups__in=[1, 2, 3])
    where = qs.query.where
    for child in where.children:
        if hasattr(child, 'rhs_is_direct_value'):
            return child.rhs_is_direct_value()
    return None


def probe_18_narrowing_condition_on_queryset():
    """O03: The condition `not getattr(self.rhs, 'has_select_fields', True)`
    evaluated with a QuerySet as self.rhs returns False (skips narrowing),
    which is the root cause of the bug."""
    _ensure_django()
    from django.contrib.auth.models import Group
    qs = Group.objects.all()
    condition_result = not getattr(qs, 'has_select_fields', True)
    return condition_result


def probe_19_narrowing_condition_on_query():
    """O07: The condition `not getattr(self.rhs.query, 'has_select_fields', True)`
    evaluated with the inner Query of a plain QuerySet returns True (narrowing
    would run), which is the correct behaviour that the fix should achieve."""
    _ensure_django()
    from django.contrib.auth.models import Group
    qs = Group.objects.all()
    condition_result = not getattr(qs.query, 'has_select_fields', True)
    return condition_result


def probe_20_clear_select_clause_effect():
    """O03: clear_select_clause() sets default_cols to False and empties
    the select tuple, preparing the query for add_fields to set a single
    target column."""
    _ensure_django()
    from django.db.models.sql.query import Query
    from django.contrib.auth.models import Group
    q = Query(Group)
    q.clear_select_clause()
    return {'select_len': len(q.select), 'default_cols': q.default_cols}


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
