"""
Behaviour probes for the admin changelist unnecessary-joins change.
Each probe observes; it never asserts.
"""

def _ensure_django():
    """Configure Django once so that ORM and admin modules can be imported."""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
            ],
            SECRET_KEY='probe-secret-key',
            USE_TZ=True,
            DEFAULT_AUTO_FIELD='django.db.models.AutoField',
        )
        django.setup()


def _count_joins(queryset):
    """Count the number of JOIN clauses in a queryset's SQL."""
    sql = str(queryset.query).upper()
    return sql.count('JOIN')


def _make_request():
    """Create a minimal WSGI request for get_search_results."""
    from django.test import RequestFactory
    factory = RequestFactory()
    return factory.get('/')


# ---------------------------------------------------------------------------
# construct_search probes  (O05)
# ---------------------------------------------------------------------------

def probe_01_construct_search_plain():
    """O05: construct_search with a plain field name returns icontains lookup."""
    _ensure_django()
    from django.contrib.admin.options import construct_search
    return construct_search('name')


def probe_02_construct_search_caret():
    """O05: construct_search with ^ prefix returns istartswith lookup."""
    _ensure_django()
    from django.contrib.admin.options import construct_search
    return construct_search('^name')


def probe_03_construct_search_equals():
    """O05: construct_search with = prefix returns iexact lookup."""
    _ensure_django()
    from django.contrib.admin.options import construct_search
    return construct_search('=name')


def probe_04_construct_search_at():
    """O05: construct_search with @ prefix returns search lookup."""
    _ensure_django()
    from django.contrib.admin.options import construct_search
    return construct_search('@name')


def probe_05_construct_search_dotted():
    """O05: construct_search with dotted relation path preserves the path."""
    _ensure_django()
    from django.contrib.admin.options import construct_search
    return construct_search('related__field')


# ---------------------------------------------------------------------------
# lookup_spawns_duplicates probes  (O03)
# ---------------------------------------------------------------------------

def probe_06_lookup_spawns_duplicates_local():
    """O03: lookup_spawns_duplicates returns False for a plain local field."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.utils import lookup_spawns_duplicates
    return lookup_spawns_duplicates(User._meta, 'username')


def probe_07_lookup_spawns_duplicates_fk():
    """O03: lookup_spawns_duplicates returns False for a FK path (no M2M)."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.utils import lookup_spawns_duplicates
    return lookup_spawns_duplicates(Permission._meta, 'content_type__name')


def probe_08_lookup_spawns_duplicates_m2m():
    """O03: lookup_spawns_duplicates returns True for an M2M path."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.utils import lookup_spawns_duplicates
    return lookup_spawns_duplicates(User._meta, 'groups__name')


def probe_09_lookup_spawns_duplicates_nested_m2m():
    """O03: lookup_spawns_duplicates returns True when M2M appears deeper in path."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.utils import lookup_spawns_duplicates
    return lookup_spawns_duplicates(User._meta, 'groups__permissions__name')


def probe_10_lookup_spawns_duplicates_pk():
    """O03: lookup_spawns_duplicates handles 'pk' alias correctly (no M2M)."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.utils import lookup_spawns_duplicates
    return lookup_spawns_duplicates(User._meta, 'pk')


# ---------------------------------------------------------------------------
# get_search_results – JOIN counting probes  (O01)
# ---------------------------------------------------------------------------

def probe_11_single_word_fk_search_joins():
    """O01: Single-word search spanning a FK produces one JOIN (baseline)."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class FKAdmin(ModelAdmin):
        search_fields = ['name', 'content_type__name']

    site = AdminSite(name='p11')
    admin = FKAdmin(Permission, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_12_two_word_fk_search_joins():
    """O01: Two-word search spanning a FK – old code adds extra JOIN per word."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class FKAdmin(ModelAdmin):
        search_fields = ['name', 'content_type__name']

    site = AdminSite(name='p12')
    admin = FKAdmin(Permission, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha beta')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_13_three_word_fk_search_joins():
    """O01: Three-word search spanning a FK – each extra word should NOT add a JOIN."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class FKAdmin(ModelAdmin):
        search_fields = ['name', 'content_type__name']

    site = AdminSite(name='p13')
    admin = FKAdmin(Permission, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha beta gamma')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_14_single_word_m2m_search_joins():
    """O01: Single-word search spanning M2M produces one JOIN (baseline)."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class M2MAdmin(ModelAdmin):
        search_fields = ['username', 'groups__name']

    site = AdminSite(name='p14')
    admin = M2MAdmin(User, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_15_two_word_m2m_search_joins():
    """O01: Two-word search spanning M2M – old code adds extra JOIN per word."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class M2MAdmin(ModelAdmin):
        search_fields = ['username', 'groups__name']

    site = AdminSite(name='p15')
    admin = M2MAdmin(User, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha beta')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


# ---------------------------------------------------------------------------
# may_have_duplicates probes  (O03)
# ---------------------------------------------------------------------------

def probe_16_may_have_duplicates_local_only():
    """O03: may_have_duplicates is False when search_fields are all local."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class LocalAdmin(ModelAdmin):
        search_fields = ['username', 'email']

    site = AdminSite(name='p16')
    admin = LocalAdmin(User, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha')
    return may_dupes


def probe_17_may_have_duplicates_m2m_multi_word():
    """O03: may_have_duplicates is True for M2M search regardless of word count."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class M2MAdmin(ModelAdmin):
        search_fields = ['username', 'groups__name']

    site = AdminSite(name='p17')
    admin = M2MAdmin(User, site)
    request = _make_request()
    _, single = admin.get_search_results(request, 'alpha')
    _, multi = admin.get_search_results(request, 'alpha beta')
    return {'single_word': single, 'multi_word': multi}


# ---------------------------------------------------------------------------
# Semantic / edge-case probes  (O02, O04, PRESERVE)
# ---------------------------------------------------------------------------

def probe_18_empty_search_term():
    """PRESERVE: Empty search term returns the queryset unfiltered and may_have_duplicates=False."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class LocalAdmin(ModelAdmin):
        search_fields = ['username', 'groups__name']

    site = AdminSite(name='p18')
    admin = LocalAdmin(User, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, '')
    base_sql = str(User.objects.all().query)
    result_sql = str(qs.query)
    return {
        'may_have_duplicates': may_dupes,
        'sql_same_as_base': base_sql == result_sql,
    }


def probe_19_quoted_phrase_search():
    """O04: A quoted phrase is treated as a single search word (no extra JOINs)."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class FKAdmin(ModelAdmin):
        search_fields = ['name', 'content_type__name']

    site = AdminSite(name='p19')
    admin = FKAdmin(Permission, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, '"hello world"')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_20_mixed_quoted_and_bare_words():
    """O04: Mix of quoted phrase and bare words – quoted counts as one word, bare as another."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class FKAdmin(ModelAdmin):
        search_fields = ['name', 'content_type__name']

    site = AdminSite(name='p20')
    admin = FKAdmin(Permission, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, '"hello world" extra')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_21_local_only_multi_word_no_joins():
    """PRESERVE: Multi-word search on local-only fields never adds JOINs."""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class LocalAdmin(ModelAdmin):
        search_fields = ['username', 'email', 'first_name']

    site = AdminSite(name='p21')
    admin = LocalAdmin(User, site)
    request = _make_request()
    qs, may_dupes = admin.get_search_results(request, 'alpha beta gamma')
    return {'join_count': _count_joins(qs), 'may_have_duplicates': may_dupes}


def probe_22_prefixed_search_field_fk_joins():
    """PRESERVE: Prefixed search field (^) on FK relation still produces correct JOINs."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class PrefixedFKAdmin(ModelAdmin):
        search_fields = ['^name', '^content_type__name']

    site = AdminSite(name='p22')
    admin = PrefixedFKAdmin(Permission, site)
    request = _make_request()
    qs_single, _ = admin.get_search_results(request, 'alpha')
    qs_multi, may_dupes = admin.get_search_results(request, 'alpha beta')
    return {
        'single_word_joins': _count_joins(qs_single),
        'multi_word_joins': _count_joins(qs_multi),
        'may_have_duplicates': may_dupes,
    }


def probe_23_two_fk_relations_multi_word():
    """O01: Two different FK relations in search_fields – multi-word should not duplicate either JOIN."""
    _ensure_django()
    from django.contrib.auth.models import Permission
    from django.contrib.admin.options import ModelAdmin
    from django.contrib.admin import AdminSite

    class DualFKAdmin(ModelAdmin):
        search_fields = ['name', 'content_type__name', 'content_type__app_label']

    site = AdminSite(name='p23')
    admin = DualFKAdmin(Permission, site)
    request = _make_request()
    qs_single, _ = admin.get_search_results(request, 'alpha')
    qs_multi, may_dupes = admin.get_search_results(request, 'alpha beta')
    return {
        'single_word_joins': _count_joins(qs_single),
        'multi_word_joins': _count_joins(qs_multi),
        'may_have_duplicates': may_dupes,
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
