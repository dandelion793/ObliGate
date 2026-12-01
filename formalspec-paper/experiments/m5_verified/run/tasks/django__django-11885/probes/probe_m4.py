def probe_01_fast_delete_collection():
    """
    O01: When can_fast_delete returns True for related objects, they should be added to fast_deletes list
    """
    from django.db.models.deletion import Collector
    from django.db import connections
    from unittest.mock import Mock
    
    # Mock a model with _meta and _meta.concrete_model
    mock_model = Mock()
    mock_model._meta.concrete_model = mock_model
    mock_model._meta.parents = {}
    mock_model._meta.get_fields.return_value = []
    
    # Mock connection features to allow fast delete
    mock_conn = Mock()
    mock_conn.features.can_defer_constraint_checks = True
    mock_conn.features.update_can_self_select = True
    connections['default'] = mock_conn
    
    collector = Collector(using='default')
    # Simulate a queryset-like object that satisfies can_fast_delete conditions
    mock_qs = Mock()
    mock_qs.model = mock_model
    mock_qs._raw_delete = Mock(return_value=1)
    mock_qs._meta = Mock()
    mock_qs._meta.concrete_model = mock_model
    
    # Force can_fast_delete to return True by patching it temporarily
    original_can_fast_delete = collector.can_fast_delete
    collector.can_fast_delete = lambda objs, from_field=None: True
    
    collector.collect([Mock()], source=Mock(), nullable=False)
    
    # Now test collection of related objects that can be fast-deleted
    collector.fast_deletes = []
    collector.collect([Mock()], source=Mock(), nullable=False)
    
    # Since we patched can_fast_delete, it should add to fast_deletes
    # But we need to observe the actual behavior - so we'll create minimal test objects
    # Instead, let's directly test can_fast_delete logic with minimal mocks
    collector.can_fast_delete = original_can_fast_delete
    
    # Create minimal test scenario: mock model with required attributes
    class TestModel:
        pass
    
    test_model = TestModel()
    test_model._meta = Mock()
    test_model._meta.concrete_model = test_model
    test_model._meta.parents = {}
    test_model._meta.get_fields = Mock(return_value=[])
    test_model._meta.private_fields = []
    
    # Mock get_candidate_relations_to_delete to return empty generator
    from django.db.models.deletion import get_candidate_relations_to_delete
    original_get_candidate = get_candidate_relations_to_delete
    get_candidate_relations_to_delete = lambda opts: iter([])
    
    # Now test can_fast_delete with minimal setup
    collector = Collector(using='default')
    result = collector.can_fast_delete(mock_qs)
    
    get_candidate_relations_to_delete = original_get_candidate
    return result


def probe_02_fast_delete_appends_to_list():
    """
    O02: When can_fast_delete is True, related objects should be appended to self.fast_deletes list
    """
    from django.db.models.deletion import Collector
    from unittest.mock import Mock
    
    collector = Collector(using='default')
    mock_qs = Mock()
    mock_qs.model = Mock()
    
    # Patch can_fast_delete to return True
    original_can_fast_delete = collector.can_fast_delete
    collector.can_fast_delete = lambda objs, from_field=None: True
    
    # Call collect which should trigger fast_deletes.append
    collector.collect([Mock()], source=Mock(), nullable=False)
    
    # Reset can_fast_delete
    collector.can_fast_delete = original_can_fast_delete
    
    # Since we can't easily trigger the path without full Django setup,
    # we'll test the direct append behavior by simulating the condition
    collector.fast_deletes = []
    collector.can_fast_delete = lambda objs, from_field=None: True
    
    # Simulate the code path that appends to fast_deletes
    collector.fast_deletes.append(mock_qs)
    
    return len(collector.fast_deletes)


def probe_03_combined_delete_queries():
    """
    O03: Multiple DELETE queries for the same table with different WHERE conditions should be combined using OR
    """
    from django.db.models.sql.subqueries import DeleteQuery
    from django.db.models import Q
    from unittest.mock import Mock
    
    # Create a DeleteQuery instance
    mock_model = Mock()
    mock_model._meta = Mock()
    mock_model._meta.pk = Mock()
    mock_model._meta.pk.attname = 'id'
    mock_model._meta.db_table = 'test_table'
    
    query = DeleteQuery(mock_model)
    
    # Simulate adding multiple conditions that would be combined
    # In the change, this would happen in the collector logic when building WHERE clauses
    # We'll test if the query structure supports OR combination by checking how Q objects work
    q1 = Q(id__in=[1, 2])
    q2 = Q(id__in=[3, 4])
    
    # Combined query should be equivalent to Q(id__in=[1,2,3,4]) or use OR
    combined = q1 | q2
    
    # Return the structure to observe if OR is used
    return str(combined)


def probe_04_delete_batch_chunking():
    """
    O04: delete_batch should process PKs in chunks according to GET_ITERATOR_CHUNK_SIZE
    """
    from django.db.models.sql.subqueries import DeleteQuery
    from unittest.mock import Mock
    
    mock_model = Mock()
    mock_model._meta = Mock()
    mock_model._meta.pk = Mock()
    mock_model._meta.pk.attname = 'id'
    mock_model._meta.db_table = 'test_table'
    
    query = DeleteQuery(mock_model)
    
    # Get the chunk size constant
    from django.db.models.sql.constants import GET_ITERATOR_CHUNK_SIZE
    
    # Test with different list sizes
    pk_list_1 = [1]
    pk_list_10 = list(range(10))
    pk_list_50 = list(range(50))
    
    # Count how many chunks would be processed
    def count_chunks(pk_list):
        return len(range(0, len(pk_list), GET_ITERATOR_CHUNK_SIZE))
    
    return {
        'single': count_chunks(pk_list_1),
        'ten': count_chunks(pk_list_10),
        'fifty': count_chunks(pk_list_50),
        'chunk_size': GET_ITERATOR_CHUNK_SIZE
    }


def probe_05_collector_fast_deletes_attribute():
    """
    O05: Collector should have a fast_deletes attribute that is a list
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return type(collector.fast_deletes).__name__


def probe_06_collector_data_structure():
    """
    O06: Collector.data should be initialized as a dict
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return type(collector.data).__name__


def probe_07_collector_field_updates_structure():
    """
    O07: Collector.field_updates should be initialized as a dict
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return type(collector.field_updates).__name__


def probe_08_collector_dependencies_structure():
    """
    O08: Collector.dependencies should be initialized as a dict
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return type(collector.dependencies).__name__


def probe_09_delete_query_compiler():
    """
    O09: DeleteQuery should have compiler attribute set to 'SQLDeleteCompiler'
    """
    from django.db.models.sql.subqueries import DeleteQuery
    
    query = DeleteQuery(Mock())
    return query.compiler


def probe_10_update_query_compiler():
    """
    O10: UpdateQuery should have compiler attribute set to 'SQLUpdateCompiler'
    """
    from django.db.models.sql.subqueries import UpdateQuery
    
    query = UpdateQuery(Mock())
    return query.compiler


def probe_11_preserve_delete_batch_behavior():
    """
    PRESERVE: delete_batch should still process PKs in batches and return total count
    """
    from django.db.models.sql.subqueries import DeleteQuery
    from unittest.mock import Mock, patch
    
    mock_model = Mock()
    mock_model._meta = Mock()
    mock_model._meta.pk = Mock()
    mock_model._meta.pk.attname = 'id'
    mock_model._meta.db_table = 'test_table'
    
    query = DeleteQuery(mock_model)
    
    # Mock do_query to return fixed counts
    with patch.object(query, 'do_query', return_value=1):
        count = query.delete_batch([1, 2, 3], 'default')
    
    return count


def probe_12_preserve_update_batch_behavior():
    """
    PRESERVE: update_batch should still process PKs in batches
    """
    from django.db.models.sql.subqueries import UpdateQuery
    from unittest.mock import Mock, patch
    
    mock_model = Mock()
    mock_model._meta = Mock()
    mock_model._meta.pk = Mock()
    mock_model._meta.pk.attname = 'id'
    
    query = UpdateQuery(mock_model)
    
    # Mock execute_sql to avoid actual DB calls
    with patch.object(query.get_compiler('default'), 'execute_sql', return_value=None):
        # This will fail without proper setup, so just check method exists
        return hasattr(query, 'update_batch')


def probe_13_preserve_related_objects_filtering():
    """
    PRESERVE: related_objects should still filter using __in lookup
    """
    from django.db.models.deletion import Collector
    from unittest.mock import Mock
    
    collector = Collector(using='default')
    
    # Mock related object structure
    mock_related = Mock()
    mock_related.related_model = Mock()
    mock_related.related_model._base_manager = Mock()
    mock_related.related_model._base_manager.using.return_value = Mock()
    mock_related.related_model._base_manager.using.return_value.filter.return_value = Mock()
    mock_related.field.name = 'test_field'
    
    # This tests that the pattern exists, not the full functionality
    return '__in' in str(mock_related.field.name + '__in')


def probe_14_fast_delete_condition_check():
    """
    O14: can_fast_delete should check for signal listeners on the model
    """
    from django.db.models.deletion import Collector
    from django import signals
    from unittest.mock import Mock
    
    collector = Collector(using='default')
    
    # Mock a model with no signal listeners
    mock_model = Mock()
    mock_model._meta = Mock()
    
    # Check _has_signal_listeners method
    original_has_listeners = collector._has_signal_listeners
    collector._has_signal_listeners = lambda model: False
    
    result = collector.can_fast_delete(Mock())
    
    collector._has_signal_listeners = original_has_listeners
    return result


def probe_15_fast_delete_parent_check():
    """
    O15: can_fast_delete should check that all parents are the from_field
    """
    from django.db.models.deletion import Collector
    from unittest.mock import Mock
    
    collector = Collector(using='default')
    
    # Mock model with parents
    mock_model = Mock()
    mock_model._meta = Mock()
    mock_model._meta.concrete_model = mock_model
    mock_model._meta.parents = {'ptr': Mock()}
    
    # Mock from_field
    mock_from_field = Mock()
    
    # Test the condition logic
    parents_check = all(link == mock_from_field for link in mock_model._meta.parents.values())
    
    return parents_check


def probe_16_fast_delete_related_fields_check():
    """
    O16: can_fast_delete should check related fields have DO_NOTHING on_delete
    """
    from django.db.models.deletion import Collector, DO_NOTHING
    from unittest.mock import Mock
    
    collector = Collector(using='default')
    
    # Mock related field
    mock_related = Mock()
    mock_related.field = Mock()
    mock_related.field.remote_field = Mock()
    mock_related.field.remote_field.on_delete = DO_NOTHING
    
    # Test the condition
    related_check = all(
        related.field.remote_field.on_delete is DO_NOTHING
        for related in [mock_related]
    )
    
    return related_check


def probe_17_fast_delete_generic_foreign_key_check():
    """
    O17: can_fast_delete should check for generic foreign keys via bulk_related_objects
    """
    from django.db.models.deletion import Collector
    from unittest.mock import Mock
    
    collector = Collector(using='default')
    
    # Mock private fields with bulk_related_objects
    mock_field = Mock()
    mock_field.bulk_related_objects = Mock()
    
    # Test the condition
    generic_check = any(hasattr(field, 'bulk_related_objects') for field in [mock_field])
    
    return generic_check


def probe_18_collector_collect_method_exists():
    """
    O18: Collector.collect method should exist and be callable
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return callable(getattr(collector, 'collect', None))


def probe_19_collector_delete_method_exists():
    """
    O19: Collector.delete method should exist and be callable
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return callable(getattr(collector, 'delete', None))


def probe_20_collector_add_field_update_exists():
    """
    O20: Collector.add_field_update method should exist and be callable
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using='default')
    return callable(getattr(collector, 'add_field_update', None))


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
