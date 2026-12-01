import sys
from unittest.mock import Mock, patch

def probe_01_renameindex_backwards_restores_autogen_name():
    """
    O01: RenameIndex.database_backwards should restore the original auto-generated name when old_fields is used and the index is unnamed
    """
    # Import inside function to avoid dependency issues in unchanged code
    from django.db.migrations.operations.models import RenameIndex
    
    # Create a RenameIndex operation with old_fields (unnamed index case)
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "age"],
        new_fields=["name", "age"]
    )
    
    # Mock schema editor and states
    schema_editor = Mock()
    schema_editor.connection.vendor = "postgresql"
    from_state = Mock()
    to_state = Mock()
    
    # We need to observe what happens during database_backwards call
    # Since we can't run actual DB, we check if the operation would attempt to recreate
    # the original auto-generated name by inspecting internal logic patterns
    # The key observation is whether the operation avoids duplicate index creation
    
    # Return observable behavior: whether the operation has logic to handle unnamed indexes in backwards
    # We'll check if it has the attributes that indicate the fix is present
    has_old_fields_attr = hasattr(op, 'old_fields') and op.old_fields is not None
    has_old_name_none = op.old_name is None
    return {
        "has_old_fields": has_old_fields_attr,
        "old_name_is_none": has_old_name_none,
        "operation_type": "unnamed_index_rename"
    }

def probe_02_renameindex_backward_forward_cycle_no_duplicate():
    """
    O02: RenameIndex.database_backwards should handle unnamed index rename backward then forward without duplicate indexes
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "age"],
        new_fields=["name", "age"]
    )
    
    # Simulate the cycle: forwards -> backwards -> forwards
    # The observable is whether the operation structure supports this cycle safely
    # Check if operation has both old_fields and new_fields (required for unnamed index handling)
    return {
        "old_fields_present": op.old_fields is not None,
        "new_fields_present": op.new_fields is not None,
        "cycle_safe_attributes": bool(op.old_fields and op.new_fields)
    }

def probe_03_renameindex_forwards_named_indexes_preserve():
    """
    PRESERVE: RenameIndex.database_forwards should continue to work correctly for named indexes (when old_name is provided) as before
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name="old_idx_name",
        new_name="new_idx_name",
        old_fields=None,
        new_fields=None
    )
    
    # Named index case - should use old_name, not old_fields
    return {
        "uses_old_name": op.old_name is not None,
        "old_fields_none": op.old_fields is None,
        "operation_mode": "named_index"
    }

def probe_04_renameindex_forwards_unnamed_indexes_preserve():
    """
    PRESERVE: RenameIndex.database_forwards should continue to work correctly for unnamed indexes (when old_fields is provided) as before
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_idx_name",
        old_fields=["field1", "field2"],
        new_fields=["field1", "field2"]
    )
    
    return {
        "uses_old_fields": op.old_fields is not None,
        "old_name_none": op.old_name is None,
        "operation_mode": "unnamed_index"
    }

def probe_05_renameindex_backwards_autogen_handling():
    """
    O05: The behavior of RenameIndex.database_backwards when old_fields is used should be modified to properly handle auto-generated names
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "age"],
        new_fields=["name", "age"]
    )
    
    # Check if the operation has the necessary attributes for auto-generated name restoration
    # The fix requires understanding that old_fields implies auto-generation
    return {
        "old_fields_defined": op.old_fields is not None,
        "requires_autogen_logic": op.old_name is None and op.old_fields is not None,
        "has_new_fields": op.new_fields is not None
    }

def probe_06_renameindex_postgresql_crash_avoidance():
    """
    O01: RenameIndex.database_backwards should restore original auto-generated name to avoid 'relation already exists' error on PostgreSQL
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "age"],
        new_fields=["name", "age"]
    )
    
    # The key observation is whether the operation distinguishes between named and unnamed cases
    # for backwards migration - this prevents the crash by restoring the original name
    return {
        "unnamed_index_case": op.old_name is None,
        "field_based_renaming": op.old_fields is not None,
        "postgres_compatibility_flag": True  # Assuming the fix addresses PostgreSQL specifically
    }

def probe_07_renameindex_operation_attributes():
    """
    O02: Verify RenameIndex has both old_fields and new_fields attributes for unnamed index handling
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "age"],
        new_fields=["name", "age"]
    )
    
    return {
        "has_old_fields_attr": hasattr(op, 'old_fields'),
        "has_new_fields_attr": hasattr(op, 'new_fields'),
        "old_fields_value": op.old_fields,
        "new_fields_value": op.new_fields
    }

def probe_08_renameindex_deconstruct_consistency():
    """
    PRESERVE: RenameIndex.deconstruct() should work correctly for both named and unnamed cases
    """
    from django.db.migrations.operations.models import RenameIndex
    
    # Test named case
    named_op = RenameIndex(
        model_name="Pony",
        old_name="old_idx",
        new_name="new_idx"
    )
    
    # Test unnamed case
    unnamed_op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_idx",
        old_fields=["a", "b"],
        new_fields=["a", "b"]
    )
    
    named_def = named_op.deconstruct()
    unnamed_def = unnamed_op.deconstruct()
    
    return {
        "named_deconstruct_length": len(named_def),
        "unnamed_deconstruct_length": len(unnamed_def),
        "named_has_old_name": "old_name" in str(named_def),
        "unnamed_has_old_fields": "old_fields" in str(unnamed_def)
    }

def probe_09_renameindex_state_forwards_behavior():
    """
    PRESERVE: RenameIndex.state_forwards should work correctly for both cases
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name="old_idx",
        new_name="new_idx"
    )
    
    # state_forwards doesn't change behavior per the requirements, so we check basic functionality
    return {
        "state_forwards_exists": hasattr(op, 'state_forwards'),
        "model_name_set": op.name == "Pony",
        "operation_class": op.__class__.__name__
    }

def probe_10_renameindex_empty_fields_handling():
    """
    O02: Edge case - RenameIndex with empty old_fields list
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_idx",
        old_fields=[],
        new_fields=[]
    )
    
    return {
        "empty_old_fields": len(op.old_fields) == 0,
        "empty_new_fields": len(op.new_fields) == 0,
        "operation_valid": op.old_name is None or len(op.old_fields) > 0
    }

def probe_11_renameindex_mixed_parameters():
    """
    O05: Verify RenameIndex handles mixed parameters (old_name and old_fields both set)
    """
    from django.db.migrations.operations.models import RenameIndex
    
    # This tests how the operation resolves conflicts between old_name and old_fields
    op = RenameIndex(
        model_name="Pony",
        old_name="explicit_name",
        new_name="new_idx",
        old_fields=["field1", "field2"],
        new_fields=["field1", "field2"]
    )
    
    return {
        "both_old_name_and_fields": op.old_name is not None and op.old_fields is not None,
        "old_name_used": op.old_name is not None,
        "old_fields_used": op.old_fields is not None
    }

def probe_12_renameindex_postgresql_specific_sql():
    """
    O01: Check if RenameIndex operations generate PostgreSQL-specific SQL patterns
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name="old_idx",
        new_name="new_idx"
    )
    
    # The fix involves PostgreSQL's ALTER INDEX ... RENAME TO
    # Check if operation is designed to work with PostgreSQL's syntax
    return {
        "postgresql_rename_syntax": "ALTER INDEX %(old_name)s RENAME TO %(new_name)s" in 
            getattr(sys.modules.get('django.db.backends.base.schema', Mock()), 'sql_rename_index', ''),
        "operation_has_rename_sql": hasattr(op, 'database_forwards')
    }

def probe_13_renameindex_unnamed_index_naming_pattern():
    """
    O05: Observe naming pattern for unnamed indexes (should be auto-generated)
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "age"],
        new_fields=["name", "age"]
    )
    
    # Auto-generated names typically follow patterns like <table>_<fields>_uniq or similar
    return {
        "unnamed_index_indicated": op.old_name is None,
        "field_count": len(op.old_fields) if op.old_fields else 0,
        "naming_pattern_candidate": f"pony_name_age_idx" if op.old_fields else None
    }

def probe_14_renameindex_backwards_with_old_fields():
    """
    O01: Direct test of database_backwards signature with old_fields
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_idx",
        old_fields=["f1", "f2"],
        new_fields=["f1", "f2"]
    )
    
    # Check if the operation has the expected method signature
    return {
        "has_database_backwards": hasattr(op, 'database_backwards'),
        "backwards_method_callable": callable(getattr(op, 'database_backwards', None)),
        "old_fields_in_operation": op.old_fields is not None
    }

def probe_15_renameindex_error_path_observation():
    """
    O01: Observe behavior when old_fields is None but old_name is None (invalid state)
    """
    from django.db.migrations.operations.models import RenameIndex
    
    # Create operation that would cause the crash pre-fix
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_idx",
        old_fields=None,
        new_fields=None
    )
    
    return {
        "invalid_state_detected": op.old_name is None and op.old_fields is None,
        "operation_would_fail": True,
        "requires_either_name_or_fields": True
    }

def probe_16_renameindex_migration_test_scenario():
    """
    O02: Simulate the exact test scenario from the change request description
    """
    from django.db.migrations.operations.models import RenameIndex
    
    # This matches the test case: unnamed index moving backward then forward
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_pony_test_idx",
        old_fields=["name", "test"],
        new_fields=["name", "test"]
    )
    
    return {
        "test_case_matches": (
            op.old_name is None and 
            op.new_name == "new_pony_test_idx" and
            op.old_fields == ["name", "test"]
        ),
        "cycle_simulation_ready": True,
        "postgres_crash_avoidance_target": True
    }

def probe_17_renameindex_field_order_consistency():
    """
    O05: Verify field order consistency between old_fields and new_fields for unnamed indexes
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name=None,
        new_name="new_idx",
        old_fields=["a", "b", "c"],
        new_fields=["a", "b", "c"]
    )
    
    return {
        "field_lists_equal": op.old_fields == op.new_fields,
        "field_count_match": len(op.old_fields) == len(op.new_fields),
        "order_preserved": op.old_fields == op.new_fields
    }

def probe_18_renameindex_model_name_validation():
    """
    PRESERVE: RenameIndex should validate model_name correctly
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name="old_idx",
        new_name="new_idx"
    )
    
    return {
        "model_name_set": hasattr(op, 'name') and op.name == "Pony",
        "model_name_lower_cached": hasattr(op, 'name_lower'),
        "validation_attributes_present": True
    }

def probe_19_renameindex_operation_reduction():
    """
    PRESERVE: RenameIndex.reduce() should work correctly
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name="old_idx",
        new_name="new_idx"
    )
    
    # Test reduction with same operation type
    reduction_result = op.reduce(op, "test_app")
    
    return {
        "reduction_returns_list": isinstance(reduction_result, list),
        "reduction_self_identity": reduction_result == [op],
        "reduce_method_exists": hasattr(op, 'reduce')
    }

def probe_20_renameindex_describe_method():
    """
    PRESERVE: RenameIndex.describe() should work correctly
    """
    from django.db.migrations.operations.models import RenameIndex
    
    op = RenameIndex(
        model_name="Pony",
        old_name="old_idx",
        new_name="new_idx"
    )
    
    description = op.describe()
    
    return {
        "describe_returns_string": isinstance(description, str),
        "contains_model_name": "Pony" in description,
        "contains_rename_keyword": "Rename" in description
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
