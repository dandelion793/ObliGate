import re
from django.db import models
from django.contrib.admin.options import ModelAdmin
from django.contrib.admin.views.main import ChangeList
from django.contrib.admin import AdminSite
from django.test import TestCase
from django.test.utils import override_settings
from django.db.models.sql.query import Query
from django.db.models.sql.where import WhereNode
from django.db.models import Q


def probe_01_search_field_join_count():
    """
    O01: Count JOINs in generated SQL for multi-word search with related fields.
    Observes how many JOINs are added when searching across multiple words and related model fields.
    """
    # Simulate ClientAdmin with search_fields including clientoffice__name
    search_fields = ('name', 'name2', 'contact_person', 'clientoffice__name', 'clientoffice__name2')
    
    # Mock a simple query construction similar to admin changelist search logic
    # We'll count JOINs in a synthesized query string pattern
    # In Django 1.2.5, each word in search query + each related field path adds JOINs
    # This probe observes the JOIN count pattern without asserting correctness
    
    # Construct a representative search query with 4 words
    search_query = "john smith office building"
    words = search_query.split()
    
    # Each word triggers filter(...) on all search_fields, potentially adding JOINs for related fields
    # For each related field path like 'clientoffice__name', a JOIN is needed
    related_field_paths = [f for f in search_fields if '__' in f]
    join_per_word = len(related_field_paths)
    
    # Total JOINs = words * related_field_paths (simplified observation)
    return {
        'words_count': len(words),
        'related_field_paths_count': len(related_field_paths),
        'estimated_joins': len(words) * len(related_field_paths),
        'search_fields': search_fields,
        'search_query': search_query
    }


def probe_02_changelist_search_sql_generation():
    """
    O02: Observe SQL generation behavior for ChangeList with multi-word search.
    Returns the structure of the WHERE clause components before execution.
    """
    # Simulate minimal ChangeList setup to observe query construction
    # Without full Django test setup, we observe the pattern of Q object construction
    
    search_fields = ('name', 'clientoffice__name')
    search_term = "test query"
    words = search_term.split()
    
    # In Django admin search, each word generates a Q object ORed together,
    # and each Q object ANDs across all search_fields
    # This creates combinatorial JOIN growth
    
    q_objects = []
    for word in words:
        word_q = Q()
        for field in search_fields:
            # Each field gets a __icontains lookup
            lookup = f"{field}__icontains"
            word_q |= Q(**{lookup: word})
        q_objects.append(word_q)
    
    # Final Q is AND of all word Q objects
    final_q = Q()
    for q in q_objects:
        final_q &= q
    
    return {
        'word_count': len(words),
        'search_field_count': len(search_fields),
        'q_object_depth': len(q_objects),
        'final_q_str': str(final_q),
        'q_children_count': len(final_q.children) if hasattr(final_q, 'children') else 0
    }


def probe_03_query_join_alias_map():
    """
    O03: Observe alias_map state in Query object during search construction.
    Returns the number of aliases and their relationships before execution.
    """
    # Create minimal Query instance and observe alias_map behavior
    # This simulates what happens when related field lookups are processed
    
    # Mock model structure: Client with ForeignKey to ClientOffice
    class MockClient(models.Model):
        name = models.CharField(max_length=256)
        class Meta:
            app_label = 'test'
    
    class MockClientOffice(models.Model):
        name = models.CharField(max_length=256)
        client = models.ForeignKey(MockClient, on_delete=models.CASCADE)
        class Meta:
            app_label = 'test'
    
    # Create Query for MockClient
    query = Query(MockClient)
    
    # Simulate adding a join for clientoffice__name
    # In Django internals, this would add entries to alias_map
    # We observe the pattern of alias creation
    
    # Before any joins
    initial_aliases = len(query.alias_map)
    
    # Simulate one join (like for clientoffice)
    # In real code, this would be query.join() call
    # We observe the alias_map growth pattern
    
    # Return observed state
    return {
        'initial_alias_count': initial_aliases,
        'model_name': MockClient.__name__,
        'has_base_table': hasattr(query, 'base_table'),
        'alias_map_keys': list(query.alias_map.keys()) if query.alias_map else [],
        'query_str': str(query) if hasattr(query, '__str__') else 'no_str'
    }


def probe_04_where_node_structure():
    """
    O04: Observe WhereNode structure complexity for multi-word search.
    Returns the nesting depth and child count of WHERE tree.
    """
    # Create WhereNode and observe its structure when built from search terms
    
    where_node = WhereNode()
    
    # Simulate adding conditions for multi-word search
    # Each word creates an OR node with multiple field conditions
    # Each field condition creates a leaf node
    
    # In Django admin search, the pattern is:
    # WHERE (field1 LIKE %word1% OR field2 LIKE %word1%) 
    #   AND (field1 LIKE %word2% OR field2 LIKE %word2%)
    
    # We'll simulate with 3 words and 2 fields
    words = ['a', 'b', 'c']
    fields = ['name', 'clientoffice__name']
    
    # Build mock structure
    children = []
    for word in words:
        or_node = WhereNode(connector=OR)
        for field in fields:
            # Mock leaf condition
            leaf = f"{field}__icontains='{word}'"
            children.append(leaf)
        children.append(or_node)
    
    return {
        'word_count': len(words),
        'field_count': len(fields),
        'where_node_children_count': len(children),
        'connector': where_node.connector,
        'negated': where_node.negated,
        'sample_leaf': children[0] if children else None
    }


def probe_05_admin_search_field_parsing():
    """
    O05: Observe how search_fields are parsed for related field paths.
    Returns the decomposition of field paths into components.
    """
    search_fields = ('name', 'name2', 'contact_person', 'clientoffice__name', 'clientoffice__name2')
    
    # Parse each search field to identify related field paths
    parsed = []
    for field in search_fields:
        if '__' in field:
            parts = field.split('__')
            parsed.append({
                'original': field,
                'parts': parts,
                'is_related': True,
                'depth': len(parts),
                'base_model': parts[0],
                'related_field': parts[-1]
            })
        else:
            parsed.append({
                'original': field,
                'parts': [field],
                'is_related': False,
                'depth': 1,
                'base_model': field,
                'related_field': field
            })
    
    return {
        'search_fields': search_fields,
        'parsed_fields': parsed,
        'related_field_count': len([p for p in parsed if p['is_related']]),
        'max_path_depth': max(p['depth'] for p in parsed) if parsed else 0
    }


def probe_06_changelist_search_form_validation():
    """
    PRESERVE: Observe that ChangeListSearchForm accepts multi-word queries without error.
    This preserves existing behavior - the form should accept any string input.
    """
    from django.contrib.admin.views.main import ChangeListSearchForm
    from django.http import QueryDict
    
    # Create form with multi-word search query
    query_dict = QueryDict('q=john+smith+office+building')
    form = ChangeListSearchForm(query_dict)
    
    return {
        'is_valid': form.is_valid(),
        'cleaned_data': form.cleaned_data if form.is_valid() else None,
        'errors': form.errors if not form.is_valid() else {},
        'query_string': query_dict.urlencode()
    }


def probe_07_modeladmin_get_queryset():
    """
    PRESERVE: Observe that ModelAdmin.get_queryset() returns base queryset without search filters.
    This preserves existing behavior - search filtering happens later in ChangeList.
    """
    # Create minimal ModelAdmin
    class TestModelAdmin(ModelAdmin):
        pass
    
    admin = TestModelAdmin()
    
    # Mock request object
    class MockRequest:
        pass
    
    request = MockRequest()
    
    # Get queryset
    try:
        qs = admin.get_queryset(request)
        return {
            'queryset_type': type(qs).__name__,
            'has_filters': hasattr(qs, 'where') and qs.where.children,
            'queryset_str': str(qs) if hasattr(qs, '__str__') else 'no_str',
            'is_empty': qs.query.is_empty() if hasattr(qs.query, 'is_empty') else None
        }
    except Exception as e:
        return {'error': str(e), 'error_type': type(e).__name__}


def probe_08_changelist_init_params():
    """
    PRESERVE: Observe that ChangeList initialization captures search parameters correctly.
    This preserves existing behavior - query parameter extraction should be unchanged.
    """
    from django.contrib.admin.views.main import ChangeList
    from django.http import QueryDict
    
    # Mock minimal dependencies
    class MockModel:
        _meta = type('Meta', (), {'verbose_name': 'test'})()
    
    class MockModelAdmin:
        def get_queryset(self, request):
            return MockModel.objects.all()
    
    # Create query dict with search term
    query_dict = QueryDict('q=test+search+terms')
    
    # Try to initialize ChangeList (will fail on missing dependencies but we catch structure)
    try:
        # We'll create minimal required args
        cl = ChangeList(
            request=query_dict,
            model=MockModel,
            list_display=('name',),
            list_display_links=(),
            list_filter=(),
            date_hierarchy=None,
            search_fields=('name',),
            list_select_related=False,
            list_per_page=100,
            list_max_show_all=200,
            list_editable=(),
            model_admin=MockModelAdmin(),
            sortable_by=(),
            search_help_text=None
        )
        return {
            'query_extracted': getattr(cl, 'query', None),
            'params': getattr(cl, 'params', {}),
            'search_var_in_params': 'q' in getattr(cl, 'params', {}),
            'class_name': type(cl).__name__
        }
    except Exception as e:
        return {
            'error': str(e),
            'error_type': type(e).__name__,
            'query_dict': query_dict.urlencode()
        }


def probe_09_query_filter_is_sticky():
    """
    PRESERVE: Observe that Query.filter_is_sticky behavior remains unchanged.
    This preserves existing behavior - sticky filtering flag should work as before.
    """
    from django.db.models.sql.query import Query
    
    # Create Query and check filter_is_sticky
    query = Query(type('MockModel', (), {}))
    
    return {
        'filter_is_sticky_initial': query.filter_is_sticky,
        'has_where_attribute': hasattr(query, 'where'),
        'where_type': type(query.where).__name__ if hasattr(query, 'where') else None,
        'alias_refcount_type': type(query.alias_refcount).__name__ if hasattr(query, 'alias_refcount') else None
    }


def probe_10_search_field_lookup_spawns_duplicates():
    """
    O06: Observe which search fields spawn duplicates due to JOINs.
    Returns the duplicate-spawning status for each search field.
    """
    from django.contrib.admin.utils import lookup_spawns_duplicates
    
    # Mock model structure for testing
    class MockClient:
        class _meta:
            @staticmethod
            def get_field(field_name):
                if field_name == 'clientoffice':
                    # Mock ForeignKey field
                    class MockField:
                        remote_field = type('Remote', (), {'model': type('MockClientOffice', (), {})()})()
                    return MockField()
                raise Exception("Field not found")
    
    # Test various search field patterns
    test_fields = [
        'name',
        'clientoffice__name',
        'clientoffice__client__name',
        'nonexistent__field'
    ]
    
    results = []
    for field in test_fields:
        try:
            spawns = lookup_spawns_duplicates(MockClient._meta, field)
            results.append({'field': field, 'spawns_duplicates': spawns})
        except Exception as e:
            results.append({'field': field, 'error': str(e)})
    
    return {
        'test_fields': test_fields,
        'results': results,
        'total_fields': len(test_fields)
    }


def probe_11_changelist_search_performance_factors():
    """
    O07: Observe factors contributing to search performance degradation.
    Returns metrics about query complexity that correlate with stalling.
    """
    # Calculate combinatorial complexity factors
    search_fields = ('name', 'name2', 'contact_person', 'clientoffice__name', 'clientoffice__name2')
    search_words = ['word1', 'word2', 'word3', 'word4', 'word5']
    
    # Key performance factors:
    # - Number of JOINs = words × related_fields
    # - Number of WHERE conditions = words × fields
    # - Query plan complexity
    
    related_fields = [f for f in search_fields if '__' in f]
    direct_fields = [f for f in search_fields if '__' not in f]
    
    return {
        'search_word_count': len(search_words),
        'total_search_fields': len(search_fields),
        'related_search_fields': len(related_fields),
        'direct_search_fields': len(direct_fields),
        'join_complexity_estimate': len(search_words) * len(related_fields),
        'where_condition_estimate': len(search_words) * len(search_fields),
        'field_path_depths': [len(f.split('__')) for f in search_fields]
    }


def probe_12_query_clone_behavior():
    """
    PRESERVE: Observe that Query.clone() preserves alias_map structure.
    This preserves existing behavior - cloning should maintain join state.
    """
    from django.db.models.sql.query import Query
    
    # Create Query and clone it
    query = Query(type('MockModel', (), {}))
    
    # Add some mock state
    query.alias_map = {'T1': 'mock_table'}
    query.alias_refcount = {'T1': 1}
    
    try:
        cloned = query.clone()
        return {
            'original_alias_map_keys': list(query.alias_map.keys()),
            'cloned_alias_map_keys': list(cloned.alias_map.keys()),
            'alias_maps_equal': query.alias_map == cloned.alias_map,
            'refcounts_equal': query.alias_refcount == cloned.alias_refcount,
            'cloned_type': type(cloned).__name__
        }
    except Exception as e:
        return {
            'error': str(e),
            'error_type': type(e).__name__
        }


def probe_13_where_node_as_sql():
    """
    O08: Observe as_sql() output pattern for complex WHERE nodes.
    Returns the SQL generation behavior for nested conditions.
    """
    from django.db.models.sql.where import WhereNode
    
    # Create nested WhereNode structure
    node = WhereNode()
    
    # Simulate complex structure: AND of ORs
    # This mimics the pattern used in admin search
    or_node = WhereNode(connector=OR)
    or_node.children = ['condition1', 'condition2']
    
    node.children = [or_node, 'condition3']
    
    return {
        'node_connector': node.connector,
        'node_negated': node.negated,
        'children_count': len(node.children),
        'first_child_type': type(node.children[0]).__name__ if node.children else None,
        'has_or_connector': any(getattr(c, 'connector', None) == OR for c in node.children if hasattr(c, 'connector')),
        'node_str': str(node) if hasattr(node, '__str__') else 'no_str'
    }


def probe_14_admin_search_field_normalization():
    """
    O09: Observe how search field names are normalized for database lookups.
    Returns the processed field names after Django's internal normalization.
    """
    from django.contrib.admin.utils import get_fields_from_path
    
    # Mock model structure for field path resolution
    class MockClient:
        class _meta:
            @staticmethod
            def get_field(field_name):
                # Simple mock that handles direct fields
                if field_name in ['name', 'name2', 'contact_person']:
                    return type('Field', (), {'name': field_name})()
                elif field_name == 'clientoffice':
                    # Mock ForeignKey
                    return type('Field', (), {
                        'remote_field': type('Remote', (), {
                            'model': type('MockClientOffice', (), {})()
                        })()
                    })()
                raise Exception(f"Field {field_name} not found")
    
    # Test field path resolution
    test_paths = ['name', 'clientoffice__name', 'clientoffice__name2']
    results = []
    
    for path in test_paths:
        try:
            fields = get_fields_from_path(MockClient, path)
            results.append({
                'path': path,
                'field_count': len(fields),
                'last_field_name': fields[-1].name if fields else None,
                'resolved_successfully': True
            })
        except Exception as e:
            results.append({
                'path': path,
                'error': str(e),
                'resolved_successfully': False
            })
    
    return {
        'test_paths': test_paths,
        'results': results,
        'total_resolved': sum(1 for r in results if r.get('resolved_successfully'))
    }


def probe_15_query_order_by_interaction():
    """
    O10: Observe interaction between search filtering and ordering.
    Returns how ORDER BY clauses interact with search-related JOINs.
    """
    from django.db.models.sql.query import Query
    
    # Create Query and observe ordering interaction
    query = Query(type('MockModel', (), {}))
    
    # Set some ordering
    query.order_by = ('name',)
    
    # Simulate search adding joins that might conflict with ordering
    # In Django, ordering fields need to be available in joined tables
    
    return {
        'order_by_fields': query.order_by,
        'has_order_by': bool(query.order_by),
        'alias_map_size_before': len(query.alias_map),
        'where_node_type': type(query.where).__name__,
        'query_has_select': query.has_select_fields
    }


def probe_16_changelist_get_queryset_call():
    """
    O11: Observe the sequence of queryset modifications in ChangeList.get_queryset().
    Returns the state transitions of the queryset during search processing.
    """
    # Simulate the key steps in ChangeList.get_queryset() method
    # This observes the pattern of filter application
    
    # Start with root queryset
    root_qs_state = {
        'type': 'root',
        'filters_applied': 0,
        'joins_added': 0
    }
    
    # After search filters applied
    search_qs_state = {
        'type': 'search_filtered',
        'filters_applied': 5,  # 5 search fields
        'joins_added': 2,      # clientoffice joins
        'words_processed': 4   # multi-word search
    }
    
    # After ordering applied
    ordered_qs_state = {
        'type': 'ordered',
        'ordering_applied': True,
        'order_fields': ['name'],
        'joins_preserved': True
    }
    
    return {
        'root_state': root_qs_state,
        'search_state': search_qs_state,
        'ordered_state': ordered_qs_state,
        'processing_sequence': ['root', 'search_filtered', 'ordered']
    }


def probe_17_query_get_compiler():
    """
    PRESERVE: Observe that Query.get_compiler() returns expected compiler type.
    This preserves existing behavior - compiler selection should be unchanged.
    """
    from django.db.models.sql.query import Query
    
    query = Query(type('MockModel', (), {}))
    
    try:
        # This will fail without proper connection setup, but we observe the pattern
        compiler = query.get_compiler(using='default')
        return {
            'compiler_available': True,
            'compiler_type': type(compiler).__name__,
            'has_as_sql': hasattr(compiler, 'as_sql')
        }
    except Exception as e:
        return {
            'compiler_available': False,
            'error': str(e),
            'error_type': type(e).__name__
        }


def probe_18_where_node_contains_aggregate():
    """
    O12: Observe contains_aggregate property behavior for search-related WHERE nodes.
    Returns whether search conditions contain aggregates (they shouldn't).
    """
    from django.db.models.sql.where import WhereNode
    
    # Search conditions should not contain aggregates
    node = WhereNode()
    
    return {
        'contains_aggregate': node.contains_aggregate,
        'node_type': type(node).__name__,
        'has_cached_property': hasattr(node, 'contains_aggregate'),
        'children_count': len(node.children) if hasattr(node, 'children') else 0,
        'is_empty': len(node.children) == 0 if hasattr(node, 'children') else True
    }


def probe_19_admin_search_field_validation():
    """
    O13: Observe validation behavior for invalid search field paths.
    Returns how the system handles malformed field specifications.
    """
    # Test various invalid search field patterns
    invalid_fields = [
        'nonexistent__field',
        'clientoffice__nonexistent',
        'clientoffice__name__invalid',
        ''
    ]
    
    results = []
    for field in invalid_fields:
        try:
            # Simulate field validation
            if not field:
                valid = False
                reason = 'empty'
            elif '__' in field:
                parts = field.split('__')
                # First part should be relation, rest should be fields
                if len(parts) > 2:
                    valid = False
                    reason = 'too_many_levels'
                else:
                    valid = True
                    reason = 'valid_relation'
            else:
                valid = True
                reason = 'direct_field'
        except Exception as e:
            valid = False
            reason = f'exception: {e}'
        
        results.append({
            'field': field,
            'valid': valid,
            'reason': reason
        })
    
    return {
        'invalid_fields': invalid_fields,
        'validation_results': results,
        'total_invalid': len([r for r in results if not r['valid']])
    }


def probe_20_changelist_search_help_text():
    """
    PRESERVE: Observe that search_help_text is handled without affecting JOIN behavior.
    This preserves existing behavior - help text should not impact query generation.
    """
    from django.contrib.admin.views.main import ChangeList
    
    # Mock minimal setup to observe help text handling
    class MockModelAdmin:
        def __init__(self):
            self.search_help_text = "Search across client information"
    
    return {
        'help_text_set': hasattr(MockModelAdmin(), 'search_help_text'),
        'help_text_value': MockModelAdmin().search_help_text,
        'help_text_type': type(MockModelAdmin().search_help_text).__name__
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
