import tempfile
import os
import django
from django.conf import settings
from django.db import models
from django.contrib import admin
from django.test import TestCase


def probe_01_multiple_word_search_joins():
    """
    O01: get_search_results should combine all search terms into a single filter operation instead of applying separate filter() calls for each word when search_term contains multiple words.
    O08: The fix should eliminate unnecessary JOINs in the generated SQL query when searching across related fields with multiple search terms.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models inline
    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        name2 = models.CharField('unofficial or obsolete name', max_length=256, blank=True, null=True)
        contact_person = models.CharField('contact person', max_length=256, blank=True, null=True)

        class Meta:
            app_label = '__main__'

    class ClientOffice(models.Model):
        name = models.CharField('name', max_length=256)
        name2 = models.CharField('unofficial or obsolete name', max_length=256, blank=True, null=True)
        client = models.ForeignKey(Client, verbose_name='client', on_delete=models.CASCADE)

        class Meta:
            app_label = '__main__'

    # Define admin with search_fields crossing relationship
    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('name', 'name2', 'contact_person', 'clientoffice__name', 'clientoffice__name2')

    # Create admin instance
    client_admin = ClientAdmin(Client, admin.site)

    # Simulate multi-word search that would cause multiple JOINs in old behavior
    # We'll inspect the queryset's SQL to detect JOIN count
    from django.db.models.sql.query import Query
    from django.db.models.sql.where import WhereNode

    # Get search results for multi-word term
    # This will trigger get_search_results which internally builds the queryset
    request = type('Request', (), {'GET': {}})()
    qs = Client.objects.all()
    
    # We need to simulate what get_search_results does - but without calling internal methods
    # Instead, we'll use the public admin API to get the changelist and extract the queryset
    # Since we can't easily get the exact SQL without executing, we'll check the number of joins
    # by examining the query's alias_map after search is applied
    
    # Create a mock request with search query
    mock_request = type('Request', (), {'GET': {'q': 'john smith'}})()
    
    # Use ChangeList to get the filtered queryset (this calls get_search_results internally)
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name', 'name2', 'contact_person', 'clientoffice__name', 'clientoffice__name2'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    # Get the final queryset
    final_qs = changelist.queryset
    
    # Count JOINs in the query - this is the key indicator
    # In old behavior, multi-word search would create separate filters leading to duplicate JOINs
    # In fixed behavior, all terms are combined in one filter, so JOINs are deduplicated
    query_obj = final_qs.query
    
    # Count aliases that represent JOINs (not base table)
    join_count = len(query_obj.alias_map) - 1  # subtract base table
    
    # Return join count as observable behavior
    return join_count


def probe_02_single_word_search_preserved():
    """
    O02: get_search_results should preserve existing behavior for single-word searches (no change in behavior).
    PRESERVE: Single-word search should work identically before and after the patch.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    class ClientOffice(models.Model):
        name = models.CharField('name', max_length=256)
        client = models.ForeignKey(Client, verbose_name='client', on_delete=models.CASCADE)
        class Meta:
            app_label = '__main__'

    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('name', 'clientoffice__name')

    client_admin = ClientAdmin(Client, admin.site)

    # Single word search
    mock_request = type('Request', (), {'GET': {'q': 'john'}})()
    
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name', 'clientoffice__name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    final_qs = changelist.queryset
    query_obj = final_qs.query
    
    # Count JOINs for single word
    join_count = len(query_obj.alias_map) - 1
    
    return join_count


def probe_03_empty_search_preserved():
    """
    O03: get_search_results should preserve existing behavior for empty search terms (no change in behavior).
    PRESERVE: Empty search should return all objects without filtering.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('name',)

    client_admin = ClientAdmin(Client, admin.site)

    # Empty search
    mock_request = type('Request', (), {'GET': {'q': ''}})()
    
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    final_qs = changelist.queryset
    # For empty search, no filters should be applied
    # Check if the query has any WHERE conditions
    where_node = final_qs.query.where
    # If where is empty node, it should have no children
    has_filters = len(where_node.children) > 0 if hasattr(where_node, 'children') else False
    
    return has_filters


def probe_04_lookup_prefixes_preserved():
    """
    O04: get_search_results should preserve existing behavior for search fields with lookups (e.g., '^', '=', '@' prefixes).
    PRESERVE: Prefix-based lookups should continue to work correctly.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    # Use search_fields with prefix - Django supports '^' for starts-with
    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('^name',)  # starts-with lookup

    client_admin = ClientAdmin(Client, admin.site)

    # Search with prefix field
    mock_request = type('Request', (), {'GET': {'q': 'john'}})()
    
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['^name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    final_qs = changelist.queryset
    # Check that the query uses the correct lookup (should be __startswith)
    # We can inspect the where clause children
    where_node = final_qs.query.where
    # Look for __startswith in the lookup
    lookup_used = False
    if hasattr(where_node, 'children'):
        for child in where_node.children:
            if hasattr(child, 'lookup') and child.lookup == 'startswith':
                lookup_used = True
                break
    
    return lookup_used


def probe_05_duplicates_calculation_preserved():
    """
    O05: get_search_results should preserve existing behavior for handling duplicates (the may_have_duplicates calculation must remain unchanged).
    PRESERVE: Duplicate handling logic should be identical.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    class ClientOffice(models.Model):
        name = models.CharField('name', max_length=256)
        client = models.ForeignKey(Client, verbose_name='client', on_delete=models.CASCADE)
        class Meta:
            app_label = '__main__'

    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('name', 'clientoffice__name')

    client_admin = ClientAdmin(Client, admin.site)

    # The may_have_duplicates flag is calculated in ChangeList.get_filters
    # We'll create a changelist and check if the duplicate flag is set appropriately
    mock_request = type('Request', (), {'GET': {'q': 'john'}})()
    
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name', 'clientoffice__name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    # Get filters info which includes may_have_duplicates
    filters_info = changelist.get_filters(mock_request)
    # filters_info is (filter_specs, has_filter_specs, lookup_params, may_have_duplicates, has_active_filters)
    may_have_duplicates = filters_info[3] if len(filters_info) > 3 else False
    
    return may_have_duplicates


def probe_06_relationship_traversal_preserved():
    """
    O06: get_search_results should preserve existing behavior for field lookup construction including relationship traversal (e.g., 'clientoffice__name').
    PRESERVE: Relationship traversal like 'clientoffice__name' should work correctly.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    class ClientOffice(models.Model):
        name = models.CharField('name', max_length=256)
        client = models.ForeignKey(Client, verbose_name='client', on_delete=models.CASCADE)
        class Meta:
            app_label = '__main__'

    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('clientoffice__name',)

    client_admin = ClientAdmin(Client, admin.site)

    # Search on related field
    mock_request = type('Request', (), {'GET': {'q': 'office1'}})()
    
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['clientoffice__name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    final_qs = changelist.queryset
    # Check that the query includes the related table
    query_obj = final_qs.query
    # Should have at least 2 aliases: base table + joined table
    alias_count = len(query_obj.alias_map)
    
    return alias_count


def probe_07_quoted_terms_preserved():
    """
    O07: get_search_results should preserve existing behavior for quoted search terms (handling of '"' and "'" characters).
    PRESERVE: Quoted search terms should be handled correctly.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('name',)

    client_admin = ClientAdmin(Client, admin.site)

    # Search with quoted term - Django handles quotes by treating them as literal strings
    # The search term '"john"' should be treated as exact match for 'john'
    mock_request = type('Request', (), {'GET': {'q': '"john"'}})()
    
    from django.contrib.admin.views.main import ChangeList
    changelist = ChangeList(
        mock_request,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    
    final_qs = changelist.queryset
    # Check if the query uses exact lookup for quoted terms
    where_node = final_qs.query.where
    exact_used = False
    if hasattr(where_node, 'children'):
        for child in where_node.children:
            if hasattr(child, 'lookup') and child.lookup == 'exact':
                exact_used = True
                break
    
    return exact_used


def probe_08_multi_word_vs_single_word_join_difference():
    """
    O01: get_search_results should combine all search terms into a single filter operation instead of applying separate filter() calls for each word when search_term contains multiple words.
    O08: The fix should eliminate unnecessary JOINs in the generated SQL query when searching across related fields with multiple search terms.
    This probe compares JOIN count between single-word and multi-word searches to verify the optimization.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Client(models.Model):
        name = models.CharField('name', max_length=256)
        class Meta:
            app_label = '__main__'

    class ClientOffice(models.Model):
        name = models.CharField('name', max_length=256)
        client = models.ForeignKey(Client, verbose_name='client', on_delete=models.CASCADE)
        class Meta:
            app_label = '__main__'

    class ClientAdmin(admin.ModelAdmin):
        search_fields = ('name', 'clientoffice__name')

    client_admin = ClientAdmin(Client, admin.site)

    # Get JOIN count for single word
    mock_request_single = type('Request', (), {'GET': {'q': 'john'}})()
    from django.contrib.admin.views.main import ChangeList
    changelist_single = ChangeList(
        mock_request_single,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name', 'clientoffice__name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    single_qs = changelist_single.queryset
    single_joins = len(single_qs.query.alias_map) - 1

    # Get JOIN count for multi-word
    mock_request_multi = type('Request', (), {'GET': {'q': 'john smith'}})()
    changelist_multi = ChangeList(
        mock_request_multi,
        Client,
        list_display=['name'],
        list_display_links=['name'],
        list_filter=[],
        date_hierarchy=None,
        search_fields=['name', 'clientoffice__name'],
        list_select_related=False,
        list_per_page=100,
        list_max_show_all=200,
        list_editable=[],
        model_admin=client_admin,
        sortable_by=[],
        search_help_text=None,
    )
    multi_qs = changelist_multi.queryset
    multi_joins = len(multi_qs.query.alias_map) - 1

    # In fixed behavior, both should have same JOIN count (no duplication)
    # In broken behavior, multi-word would have more JOINs due to separate filter() calls
    return {
        'single_word_joins': single_joins,
        'multi_word_joins': multi_joins,
        'join_count_equal': single_joins == multi_joins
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
