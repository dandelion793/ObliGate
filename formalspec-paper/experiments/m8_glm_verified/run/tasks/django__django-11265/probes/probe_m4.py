"""
Behaviour probes for the FilteredRelation exclude fix.
"""

_DJANGO_CONFIGURED = False
_DB_INITIALIZED = False


def _ensure_django():
    global _DJANGO_CONFIGURED
    if _DJANGO_CONFIGURED:
        return
    _DJANGO_CONFIGURED = True
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
            INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth'],
            DEFAULT_AUTO_FIELD='django.db.models.AutoField',
        )
    django.setup()


def _ensure_db():
    global _DB_INITIALIZED
    if _DB_INITIALIZED:
        return
    _DB_INITIALIZED = True
    _ensure_django()
    from django.core.management import call_command
    call_command('migrate', run_syncdb=True, verbosity=0, interactive=False)
    from django.contrib.auth.models import User, Group
    if not Group.objects.exists():
        g1 = Group.objects.create(name='editors')
        g2 = Group.objects.create(name='managers')
        u1 = User.objects.create_user(username='alice', password='pw')
        u2 = User.objects.create_user(username='bob', password='pw')
        u3 = User.objects.create_user(username='charlie', password='pw')
        u1.groups.add(g1)
        u2.groups.add(g2)


def probe_01_exclude_fr_isnull():
    """O02: exclude on annotated FilteredRelation with isnull should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(my_groups__isnull=False)
    return str(qs.query)


def probe_02_filter_negated_q_fr():
    """O02: filter(~Q(fr_alias__isnull=False)) on FilteredRelation should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).filter(~Q(my_groups__isnull=False))
    return str(qs.query)


def probe_03_filter_fr_isnull():
    """O03: filter on annotated FilteredRelation with isnull should continue to work"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).filter(my_groups__isnull=False)
    return str(qs.query)


def probe_04_exclude_fr_field_lookup():
    """O02: exclude on FilteredRelation with field lookup should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(my_groups__name='managers')
    return str(qs.query)


def probe_05_multiple_fr_one_excluded():
    """O02: multiple FilteredRelations, one used in exclude should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors')),
        other_groups=FilteredRelation('groups', condition=Q(groups__name='managers')),
    ).exclude(my_groups__isnull=False)
    return str(qs.query)


def probe_06_query_fr_keys_after_exclude():
    """O01: outer query should retain _filtered_relations keys after exclude"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(my_groups__isnull=False)
    return sorted(qs.query._filtered_relations.keys())


def probe_07_inner_query_fr_keys():
    """O01/O04: inner query created by split_exclude should have _filtered_relations"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(my_groups__isnull=False)
    def _find_subqueries(node):
        found = []
        if hasattr(node, 'query') and hasattr(node.query, '_filtered_relations'):
            found.append(node.query)
        for attr in ('children',):
            child_list = getattr(node, attr, None)
            if child_list:
                for child in child_list:
                    found.extend(_find_subqueries(child))
        for attr in ('lhs', 'rhs'):
            sub = getattr(node, attr, None)
            if sub is not None:
                found.extend(_find_subqueries(sub))
        return found
    subqueries = _find_subqueries(qs.query.where)
    if subqueries:
        return sorted(subqueries[0]._filtered_relations.keys())
    return []


def probe_08_exclude_fr_results():
    """O02: exclude on FilteredRelation should return correct results (no FieldError)"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(my_groups__isnull=False)
    return sorted(u.username for u in qs)


def probe_09_filter_fr_results():
    """O03: filter on FilteredRelation should return correct results (preserved)"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).filter(my_groups__isnull=False)
    return sorted(u.username for u in qs)


def probe_10_regular_exclude_no_fr():
    """PRESERVE: regular exclude without FilteredRelation should still work"""
    _ensure_db()
    from django.contrib.auth.models import User
    qs = User.objects.exclude(username='alice')
    return sorted(u.username for u in qs)


def probe_11_regular_filter_no_fr():
    """PRESERVE: regular filter without FilteredRelation should still work"""
    _ensure_db()
    from django.contrib.auth.models import User
    qs = User.objects.filter(username='alice')
    return sorted(u.username for u in qs)


def probe_12_fr_annotation_only():
    """PRESERVE: FilteredRelation annotation without filter/exclude should work"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    )
    return sorted(qs.query._filtered_relations.keys())


def probe_13_fr_filter_values():
    """PRESERVE: FilteredRelation with filter and values() should work"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).filter(my_groups__isnull=False).values_list('username', flat=True)
    return sorted(qs)


def probe_14_fr_filter_related_field():
    """PRESERVE: FilteredRelation with filter on related field should work"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).filter(my_groups__name='editors')
    return sorted(u.username for u in qs)


def probe_15_exclude_fr_combined_q():
    """O02: exclude with combined Q including FilteredRelation should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(Q(my_groups__isnull=False) & Q(username='alice'))
    return str(qs.query)


def probe_16_exclude_fr_isnull_true():
    """O02: exclude(book_alice__isnull=True) on FilteredRelation should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).exclude(my_groups__isnull=True)
    return str(qs.query)


def probe_17_filter_then_exclude_fr():
    """O02/O03: filter then exclude on same FilteredRelation should not raise FieldError"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    qs = User.objects.annotate(
        my_groups=FilteredRelation('groups', condition=Q(groups__name='editors'))
    ).filter(my_groups__isnull=False).exclude(my_groups__name='managers')
    return str(qs.query)


def probe_18_split_exclude_new_query_fr_state():
    """O04: Query(model) created in split_exclude should have _filtered_relations populated before add_filter"""
    _ensure_django()
    from django.db.models.sql.query import Query
    from django.contrib.auth.models import User
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    query = Query(User)
    fr = FilteredRelation('groups', condition=Q(groups__name='editors'))
    query._filtered_relations = {'my_groups': fr}
    query.add_q(~Q(my_groups__isnull=False))
    return sorted(query._filtered_relations.keys())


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
