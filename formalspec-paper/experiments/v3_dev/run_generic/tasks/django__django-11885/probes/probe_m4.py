import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_fast_delete_combination():
    """
    O01: `delete` method in `django/db/models/deletion.py` should combine multiple fast delete querysets targeting the same model into a single query using OR conditions in the WHERE clause when processing `self.fast_deletes`
    """
    from django.db.models.deletion import Collector
    from django.db import models
    
    # Mock a simple model class that would be used in fast_deletes
    class MockModel:
        class _meta:
            label = "mock_model"
            concrete_model = MockModel
    
    # Create collector and add two fast delete querysets for same model
    collector = Collector(using="default")
    
    # Mock two querysets for same model with different filters
    qs1 = MagicMock()
    qs1.model = MockModel
    qs1._raw_delete = MagicMock(return_value=5)
    
    qs2 = MagicMock()
    qs2.model = MockModel
    qs2._raw_delete = MagicMock(return_value=3)
    
    collector.fast_deletes = [qs1, qs2]
    
    # Capture the delete behavior - we need to observe if combination happens
    # Since we can't easily observe the internal query construction without deep mocking,
    # we observe the number of _raw_delete calls made on the same model
    # In original code: 2 calls. In patched code: 1 call (combined)
    
    # Mock the _raw_delete method to track calls per model
    model_delete_calls = {}
    
    def mock_raw_delete(self, using=None):
        model_key = self.model._meta.label
        model_delete_calls[model_key] = model_delete_calls.get(model_key, 0) + 1
        return 5  # arbitrary count
    
    # Patch _raw_delete on the mock querysets
    with patch.object(qs1, '_raw_delete', side_effect=lambda using=None: mock_raw_delete(qs1, using)), \
         patch.object(qs2, '_raw_delete', side_effect=lambda using=None: mock_raw_delete(qs2, using)):
        
        # Call delete - this will trigger the fast_deletes processing
        try:
            collector.delete()
        except Exception:
            # Ignore exceptions - we just want to observe the call pattern
            pass
    
    return model_delete_calls

def probe_02_non_fast_delete_preserved():
    """
    PRESERVE: `delete` method in `django/db/models/deletion.py` should preserve existing behavior for non-fast delete operations (regular `self.data` processing) when combining fast delete queries
    """
    from django.db.models.deletion import Collector
    from django.db import models
    
    # Create collector with some data but no fast_deletes
    collector = Collector(using="default")
    
    # Mock a model and instances
    class MockModel:
        class _meta:
            label = "mock_model"
            concrete_model = MockModel
            pk = MagicMock()
            pk.attname = "id"
    
    # Add some instances to data
    instance1 = MagicMock()
    instance1.pk = 1
    instance2 = MagicMock()
    instance2.pk = 2
    
    collector.data = {MockModel: {instance1, instance2}}
    
    # Mock sql.DeleteQuery
    from django.db.models.sql.subqueries import DeleteQuery
    with patch('django.db.models.sql.subqueries.DeleteQuery') as MockDeleteQuery:
        mock_query = MagicMock()
        mock_query.delete_batch.return_value = 2
        MockDeleteQuery.return_value = mock_query
        
        try:
            collector.delete()
        except Exception:
            pass
    
    # Return whether delete_batch was called (should be called for non-fast deletes)
    return MockDeleteQuery.return_value.delete_batch.called

def probe_03_single_fast_delete_no_combination():
    """
    O03: `delete` method in `django/db/models/deletion.py` should preserve existing behavior for single fast delete querysets (no combination needed when only one queryset exists for a model)
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Mock a single queryset
    qs = MagicMock()
    qs.model = MagicMock()
    qs.model._meta.label = "test_model"
    qs._raw_delete = MagicMock(return_value=7)
    
    collector.fast_deletes = [qs]
    
    # Track calls to _raw_delete
    call_count = 0
    
    def track_call(using=None):
        nonlocal call_count
        call_count += 1
        return 7
    
    qs._raw_delete.side_effect = track_call
    
    try:
        collector.delete()
    except Exception:
        pass
    
    return call_count

def probe_04_raw_delete_call_pattern_preserved():
    """
    O04: `delete` method in `django/db/models/deletion.py` should preserve the existing `qs._raw_delete(using=self.using)` call pattern but apply it to combined querysets instead of individual ones
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="test_db")
    
    # Mock a queryset
    qs = MagicMock()
    qs.model = MagicMock()
    qs.model._meta.label = "test_model"
    qs._raw_delete = MagicMock(return_value=5)
    
    collector.fast_deletes = [qs]
    
    # Check that _raw_delete is called with using=test_db
    try:
        collector.delete()
    except Exception:
        pass
    
    # Check if _raw_delete was called with using argument
    if qs._raw_delete.called:
        call_args = qs._raw_delete.call_args
        if call_args and len(call_args[1]) > 0:
            return call_args[1].get('using') == "test_db"
        elif call_args and len(call_args[0]) > 0:
            # Check positional args - but _raw_delete signature is _raw_delete(using=...)
            return False
    return False

def probe_05_collect_method_unchanged():
    """
    O05: `collect` method in `django/db/models/deletion.py` should continue to append individual querysets to `self.fast_deletes` as it does currently, without changing the collection logic
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Mock querysets
    qs1 = MagicMock()
    qs1.model = MagicMock()
    qs1.model._meta.label = "model1"
    
    qs2 = MagicMock()
    qs2.model = MagicMock()
    qs2.model._meta.label = "model2"
    
    # Mock can_fast_delete to return True
    with patch.object(collector, 'can_fast_delete', return_value=True):
        # Call collect with two objects that would produce fast deletes
        collector.collect([qs1])
        collector.collect([qs2])
    
    # Check that fast_deletes contains exactly the individual querysets added
    return len(collector.fast_deletes) == 2 and collector.fast_deletes[0] == qs1 and collector.fast_deletes[1] == qs2

def probe_06_multiple_models_separate_processing():
    """
    O01: Multiple fast delete querysets targeting different models should be processed separately (not combined across models)
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Mock two different models
    class ModelA:
        class _meta:
            label = "model_a"
            concrete_model = ModelA
    
    class ModelB:
        class _meta:
            label = "model_b"
            concrete_model = ModelB
    
    # Mock querysets for different models
    qs_a1 = MagicMock()
    qs_a1.model = ModelA
    qs_a1._raw_delete = MagicMock(return_value=3)
    
    qs_a2 = MagicMock()
    qs_a2.model = ModelA
    qs_a2._raw_delete = MagicMock(return_value=2)
    
    qs_b1 = MagicMock()
    qs_b1.model = ModelB
    qs_b1._raw_delete = MagicMock(return_value=4)
    
    collector.fast_deletes = [qs_a1, qs_a2, qs_b1]
    
    # Track calls per model
    model_calls = {}
    
    def track_call(using=None):
        model_label = qs_a1.model._meta.label if hasattr(qs_a1, '_raw_delete') else 'unknown'
        # We'll use a different approach - patch each individually
        return 1
    
    # Instead, we'll check the expected behavior by counting how many times _raw_delete is called per model
    # In original: 3 calls (1+1+1). In patched: 2 calls (2 combined for A, 1 for B)
    call_counts = {'model_a': 0, 'model_b': 0}
    
    def make_call_tracker(model_label):
        def tracker(using=None):
            call_counts[model_label] += 1
            return 1
        return tracker
    
    with patch.object(qs_a1, '_raw_delete', side_effect=make_call_tracker('model_a')), \
         patch.object(qs_a2, '_raw_delete', side_effect=make_call_tracker('model_a')), \
         patch.object(qs_b1, '_raw_delete', side_effect=make_call_tracker('model_b')):
        try:
            collector.delete()
        except Exception:
            pass
    
    return call_counts

def probe_07_empty_fast_deletes():
    """
    PRESERVE: `delete` method should handle empty fast_deletes list without error
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    collector.fast_deletes = []
    
    # Should not raise exception
    try:
        result = collector.delete()
        return isinstance(result, tuple) and len(result) == 2
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_08_fast_delete_with_data_present():
    """
    PRESERVE: `delete` method should process both fast_deletes and regular data collections
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Add some fast deletes
    qs = MagicMock()
    qs.model = MagicMock()
    qs.model._meta.label = "fast_model"
    qs._raw_delete = MagicMock(return_value=5)
    collector.fast_deletes = [qs]
    
    # Add some regular data
    class MockModel:
        class _meta:
            label = "regular_model"
            concrete_model = MockModel
            pk = MagicMock()
            pk.attname = "id"
    
    instance = MagicMock()
    instance.pk = 1
    collector.data = {MockModel: {instance}}
    
    # Mock DeleteQuery
    from django.db.models.sql.subqueries import DeleteQuery
    with patch('django.db.models.sql.subqueries.DeleteQuery') as MockDeleteQuery:
        mock_query = MagicMock()
        mock_query.delete_batch.return_value = 1
        MockDeleteQuery.return_value = mock_query
        
        try:
            collector.delete()
            # If both paths are executed, we should see DeleteQuery used
            return MockDeleteQuery.called
        except Exception:
            return False

def probe_09_fast_delete_combination_logic():
    """
    O01: Verify that multiple fast delete querysets for same model are combined (not just counted)
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Mock model
    class MockModel:
        class _meta:
            label = "test_model"
            concrete_model = MockModel
    
    # Create two querysets for same model
    qs1 = MagicMock()
    qs1.model = MockModel
    qs1._raw_delete = MagicMock(return_value=3)
    
    qs2 = MagicMock()
    qs2.model = MockModel
    qs2._raw_delete = MagicMock(return_value=2)
    
    collector.fast_deletes = [qs1, qs2]
    
    # Count calls to _raw_delete
    call_count = 0
    
    def count_calls(using=None):
        nonlocal call_count
        call_count += 1
        return 5
    
    with patch.object(qs1, '_raw_delete', side_effect=count_calls), \
         patch.object(qs2, '_raw_delete', side_effect=count_calls):
        try:
            collector.delete()
        except Exception:
            pass
    
    return call_count

def probe_10_fast_delete_mixed_models():
    """
    O01: Fast delete querysets for different models should not be combined
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    class ModelA:
        class _meta:
            label = "model_a"
            concrete_model = ModelA
    
    class ModelB:
        class _meta:
            label = "model_b"
            concrete_model = ModelB
    
    qs_a1 = MagicMock()
    qs_a1.model = ModelA
    qs_a1._raw_delete = MagicMock(return_value=1)
    
    qs_b1 = MagicMock()
    qs_b1.model = ModelB
    qs_b1._raw_delete = MagicMock(return_value=1)
    
    collector.fast_deletes = [qs_a1, qs_b1]
    
    call_counts = {'model_a': 0, 'model_b': 0}
    
    def make_tracker(model_label):
        def tracker(using=None):
            call_counts[model_label] += 1
            return 1
        return tracker
    
    with patch.object(qs_a1, '_raw_delete', side_effect=make_tracker('model_a')), \
         patch.object(qs_b1, '_raw_delete', side_effect=make_tracker('model_b')):
        try:
            collector.delete()
        except Exception:
            pass
    
    # Should be 2 calls total (1 per model), not 1
    return sum(call_counts.values())

def probe_11_fast_delete_none():
    """
    PRESERVE: `delete` method should handle None values gracefully in fast_deletes
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    collector.fast_deletes = [None]
    
    try:
        collector.delete()
        return "no_exception"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_12_fast_delete_empty_list():
    """
    O03: Single fast delete queryset (empty list) should be handled without combination
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    qs = MagicMock()
    qs.model = MagicMock()
    qs.model._meta.label = "test_model"
    qs._raw_delete = MagicMock(return_value=0)
    
    collector.fast_deletes = [qs]
    
    call_count = 0
    
    def count_calls(using=None):
        nonlocal call_count
        call_count += 1
        return 0
    
    with patch.object(qs, '_raw_delete', side_effect=count_calls):
        try:
            collector.delete()
        except Exception:
            pass
    
    return call_count

def probe_13_fast_delete_with_signals():
    """
    PRESERVE: `delete` method should still send pre_delete/post_delete signals for regular data even when fast_deletes are present
    """
    from django.db.models.deletion import Collector
    from django.db import models
    import django.dispatch
    
    # Mock signal sending
    pre_delete_sent = []
    post_delete_sent = []
    
    def mock_pre_delete(sender, instance, using, **kwargs):
        pre_delete_sent.append((sender, instance, using))
    
    def mock_post_delete(sender, instance, using, **kwargs):
        post_delete_sent.append((sender, instance, using))
    
    # Temporarily replace signals
    original_pre_delete = models.signals.pre_delete.send
    original_post_delete = models.signals.post_delete.send
    
    models.signals.pre_delete.send = mock_pre_delete
    models.signals.post_delete.send = mock_post_delete
    
    try:
        collector = Collector(using="default")
        
        # Add some regular data
        class MockModel:
            class _meta:
                label = "regular_model"
                concrete_model = MockModel
                auto_created = False
            
            def __init__(self, pk):
                self.pk = pk
        
        instance = MockModel(1)
        collector.data = {MockModel: {instance}}
        
        # Empty fast_deletes to ensure regular path is taken
        collector.fast_deletes = []
        
        collector.delete()
        
        return len(pre_delete_sent) > 0 and len(post_delete_sent) > 0
    finally:
        # Restore signals
        models.signals.pre_delete.send = original_pre_delete
        models.signals.post_delete.send = original_post_delete

def probe_14_fast_delete_atomic_transaction():
    """
    PRESERVE: `delete` method should maintain atomic transaction for fast_deletes processing
    """
    from django.db.models.deletion import Collector
    from django.db import transaction
    
    collector = Collector(using="default")
    
    # Mock a queryset
    qs = MagicMock()
    qs.model = MagicMock()
    qs.model._meta.label = "test_model"
    qs._raw_delete = MagicMock(return_value=5)
    
    collector.fast_deletes = [qs]
    
    # Check if transaction.atomic is used
    with patch('django.db.transaction.atomic') as mock_atomic:
        mock_atomic.return_value.__enter__.return_value = None
        try:
            collector.delete()
        except Exception:
            pass
    
    return mock_atomic.called

def probe_15_fast_delete_sort_called():
    """
    PRESERVE: `delete` method should call sort() before processing deletions
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Mock sort method
    sort_called = False
    
    def mock_sort():
        nonlocal sort_called
        sort_called = True
    
    collector.sort = mock_sort
    
    # Add some data to trigger sort
    class MockModel:
        class _meta:
            label = "test_model"
            concrete_model = MockModel
    
    collector.data = {MockModel: set()}
    
    try:
        collector.delete()
    except Exception:
        pass
    
    return sort_called

def probe_16_fast_delete_field_updates():
    """
    PRESERVE: `delete` method should process field_updates even when fast_deletes are present
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    # Add field updates
    class MockModel:
        class _meta:
            label = "test_model"
            concrete_model = MockModel
    
    field = MagicMock()
    field.name = "test_field"
    
    instance = MagicMock()
    instance.pk = 1
    
    collector.field_updates = {
        MockModel: {(field, "new_value"): {instance}}
    }
    
    # Mock UpdateQuery
    from django.db.models.sql.subqueries import UpdateQuery
    with patch('django.db.models.sql.subqueries.UpdateQuery') as MockUpdateQuery:
        mock_query = MagicMock()
        mock_query.update_batch = MagicMock()
        MockUpdateQuery.return_value = mock_query
        
        try:
            collector.delete()
            return MockUpdateQuery.called
        except Exception:
            return False

def probe_17_fast_delete_reverse_instances():
    """
    PRESERVE: `delete` method should reverse instances before deletion
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    class MockModel:
        class _meta:
            label = "test_model"
            concrete_model = MockModel
    
    instance1 = MagicMock()
    instance1.pk = 1
    instance2 = MagicMock()
    instance2.pk = 2
    
    collector.data = {MockModel: {instance1, instance2}}
    
    # Mock the reverse operation
    reversed_called = False
    
    def mock_reverse():
        nonlocal reversed_called
        reversed_called = True
    
    # Patch the reverse call on the set
    with patch.object(set, 'reverse', side_effect=mock_reverse):
        try:
            collector.delete()
        except Exception:
            pass
    
    return reversed_called

def probe_18_fast_delete_update_cache():
    """
    PRESERVE: `delete` method should update instance cache after deletion
    """
    from django.db.models.deletion import Collector
    
    collector = Collector(using="default")
    
    class MockModel:
        class _meta:
            label = "test_model"
            concrete_model = MockModel
            pk = MagicMock()
            pk.attname = "id"
    
    instance = MagicMock()
    instance.pk = 1
    
    collector.data = {MockModel: {instance}}
    
    # Check if setattr is called to clear pk
    setattr_called = False
    
    def mock_setattr(obj, attr, value):
        nonlocal setattr_called
        if attr == "id" and value is None:
            setattr_called = True
    
    with patch('builtins.setattr', side_effect=mock_setattr):
        try:
            collector.delete()
        except Exception:
            pass
    
    return setattr_called

def probe_19_fast_delete_counter_result():
    """
    PRESERVE: `delete` method should return correct counter result format
    """
    from django.db.models.deletion import Collector
    from collections import Counter
    
    collector = Collector(using="default")
    
    # Minimal setup
    collector.fast_deletes = []
    collector.data = {}
    collector.field_updates = {}
    
    try:
        result = collector.delete()
        # Should return (total_count, dict_of_counts)
        if isinstance(result, tuple) and len(result) == 2:
            total, counts = result
            return isinstance(total, int) and isinstance(counts, dict)
        return False
    except Exception:
        return False

def probe_20_fast_delete_rollback_handling():
    """
    PRESERVE: `delete` method should handle rollback on error correctly
    """
    from django.db.models.deletion import Collector
    from django.db import transaction
    
    collector = Collector(using="default")
    
    # Mock transaction mark_for_rollback_on_error
    with patch('django.db.transaction.mark_for_rollback_on_error') as mock_rollback:
        mock_rollback.return_value.__enter__.return_value = None
        try:
            # This will fail because no data, but we just want to see if rollback context is used
            collector.delete()
            return mock_rollback.called
        except Exception:
            return mock_rollback.called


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
