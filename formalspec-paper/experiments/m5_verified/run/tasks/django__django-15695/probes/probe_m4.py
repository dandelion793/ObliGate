import sys
from unittest.mock import patch, MagicMock

def probe_01_rename_index_backward_forward_cycle():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes behavior when RenameIndex operation is applied, then reversed, then re-applied on PostgreSQL.
    """
    # Simulate the test scenario without actual DB connection
    # We observe the SQL statements that would be generated
    from django.db.migrations.operations import RenameIndex
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    # Create mock objects to simulate the scenario
    mock_connection = MagicMock()
    mock_connection.features.can_rollback_ddl = True
    mock_connection.ops.quote_name = lambda x: f'"{x}"'
    
    # Mock schema editor
    editor = DatabaseSchemaEditor(connection=mock_connection, collect_sql=True)
    
    # Simulate the rename operation that would be used in the failing test
    # The key observation is whether sql_rename_index is used and whether it attempts to create duplicate index
    # We'll capture what SQL would be executed during forwards/backwards
    
    # In the failing case, database_forwards would execute sql_rename_index
    # Then database_backwards would execute sql_rename_index again (reversing)
    # Then re-applying database_forwards would try to rename again, causing "relation already exists"
    
    # Since we can't run actual DB operations, we observe the SQL generation logic
    # The core issue is in how BaseDatabaseSchemaEditor.sql_rename_index is used
    
    return {
        'sql_rename_index_template': getattr(DatabaseSchemaEditor, 'sql_rename_index', None),
        'base_sql_rename_index': getattr(BaseDatabaseSchemaEditor, 'sql_rename_index', None) if 'BaseDatabaseSchemaEditor' in globals() else None,
    }

def probe_02_postgresql_rename_index_sql():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes the exact SQL template used for renaming indexes in PostgreSQL backend.
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    return DatabaseSchemaEditor.sql_rename_index

def probe_03_base_rename_index_sql():
    """
    PRESERVE: The base class sql_rename_index template remains unchanged.
    Observes that the base class defines the default rename index SQL template.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    return BaseDatabaseSchemaEditor.sql_rename_index

def probe_04_rename_index_operation_class():
    """
    PRESERVE: RenameIndex operation class structure remains intact.
    Observes the RenameIndex operation class existence and basic attributes.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        return {
            'class_exists': True,
            'has_deconstruct': hasattr(RenameIndex, 'deconstruct'),
            'has_database_forwards': hasattr(RenameIndex, 'database_forwards'),
            'has_database_backwards': hasattr(RenameIndex, 'database_backwards'),
        }
    except ImportError:
        return {'class_exists': False}

def probe_05_rename_index_deconstruct():
    """
    PRESERVE: RenameIndex.deconstruct() returns expected structure.
    Observes the deconstruction output format for a typical RenameIndex instance.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        op = RenameIndex(model_name='Pony', old_name='idx_pony_name', new_name='idx_pony_name_new')
        return op.deconstruct()
    except ImportError:
        return None

def probe_06_rename_index_unnamed_index_detection():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes how Django determines if an index is auto-generated/unnamed.
    """
    # The issue relates to unnamed indexes from unique_together
    # We observe the index naming logic in base schema editor
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    # Check if there's logic for creating names for unique_together indexes
    # This is typically in _create_index_name or similar methods
    methods = [m for m in dir(BaseDatabaseSchemaEditor) if '_create_index_name' in m or 'index_name' in m.lower()]
    return {
        'index_name_methods': methods,
        'has_create_index_name': hasattr(BaseDatabaseSchemaEditor, '_create_index_name'),
    }

def probe_07_postgresql_schema_editor_methods():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes PostgreSQL-specific schema editor methods that might affect index renaming.
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    methods = [m for m in dir(DatabaseSchemaEditor) if 'index' in m.lower() and not m.startswith('_') and 'sql' not in m.lower()]
    return {
        'index_related_methods': sorted(methods),
        'has_add_index': hasattr(DatabaseSchemaEditor, 'add_index'),
        'has_remove_index': hasattr(DatabaseSchemaEditor, 'remove_index'),
    }

def probe_08_base_schema_editor_index_sql_templates():
    """
    PRESERVE: Base schema editor index SQL templates remain available.
    Observes the SQL templates for index operations in base class.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    return {
        'sql_create_index': BaseDatabaseSchemaEditor.sql_create_index,
        'sql_delete_index': BaseDatabaseSchemaEditor.sql_delete_index,
        'sql_rename_index': BaseDatabaseSchemaEditor.sql_rename_index,
    }

def probe_09_rename_index_operation_state_changes():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes how RenameIndex affects migration state.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        from django.db.migrations.state import ProjectState
        
        # Create minimal state objects
        state = ProjectState()
        op = RenameIndex(model_name='Pony', old_name='old_idx', new_name='new_idx')
        
        # Observe state_forwards behavior
        before_apps = state.apps
        op.state_forwards('test_app', state)
        after_apps = state.apps
        
        return {
            'state_changed': before_apps != after_apps,
            'operation_type': type(op).__name__,
        }
    except ImportError:
        return {'error': 'ImportError'}

def probe_10_postgresql_drop_index_sql():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes PostgreSQL's DROP INDEX SQL template which is relevant to the crash context.
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    return {
        'sql_delete_index': DatabaseSchemaEditor.sql_delete_index,
        'sql_delete_index_concurrently': DatabaseSchemaEditor.sql_delete_index_concurrently,
    }

def probe_11_rename_index_database_forwards_signature():
    """
    PRESERVE: RenameIndex.database_forwards signature remains compatible.
    Observes the method signature and parameter names.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        import inspect
        sig = inspect.signature(RenameIndex.database_forwards)
        return {
            'parameters': list(sig.parameters.keys()),
            'return_annotation': str(sig.return_annotation),
        }
    except ImportError:
        return {'error': 'ImportError'}

def probe_12_rename_index_database_backwards_signature():
    """
    PRESERVE: RenameIndex.database_backwards signature remains compatible.
    Observes the method signature and parameter names.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        import inspect
        sig = inspect.signature(RenameIndex.database_backwards)
        return {
            'parameters': list(sig.parameters.keys()),
            'return_annotation': str(sig.return_annotation),
        }
    except ImportError:
        return {'error': 'ImportError'}

def probe_13_base_schema_editor_create_index_sql():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes the base _create_index_sql method which may be involved in index recreation.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    import inspect
    try:
        sig = inspect.signature(BaseDatabaseSchemaEditor._create_index_sql)
        return {
            'parameters': list(sig.parameters.keys()),
            'has_name_param': 'name' in sig.parameters,
            'has_suffix_param': 'suffix' in sig.parameters,
        }
    except (ValueError, AttributeError):
        return {'error': 'Could not inspect signature'}

def probe_14_postgresql_create_index_sql():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes PostgreSQL's _create_index_sql override behavior.
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    import inspect
    try:
        sig = inspect.signature(DatabaseSchemaEditor._create_index_sql)
        return {
            'parameters': list(sig.parameters.keys()),
            'is_overridden': DatabaseSchemaEditor._create_index_sql != BaseDatabaseSchemaEditor._create_index_sql,
        }
    except (ValueError, AttributeError, NameError):
        return {'error': 'Could not inspect signature'}

def probe_15_rename_index_operation_attributes():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes the attributes stored on a RenameIndex instance.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        op = RenameIndex(model_name='TestModel', old_name='old_name', new_name='new_name')
        return {
            'model_name': op.model_name,
            'old_name': op.old_name,
            'new_name': op.new_name,
            'model_name_lower': getattr(op, 'model_name_lower', None),
        }
    except ImportError:
        return {'error': 'ImportError'}

def probe_16_rename_index_operation_reduce():
    """
    PRESERVE: RenameIndex.reduce() behavior remains consistent.
    Observes the reduce method's existence and basic behavior.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        op = RenameIndex(model_name='TestModel', old_name='old_name', new_name='new_name')
        # Test with same operation type - should return self or list
        result = op.reduce(op, 'test_app')
        return {
            'reduce_returns': type(result).__name__,
            'reduce_self_contained': result == [op] or result == op,
        }
    except ImportError:
        return {'error': 'ImportError'}

def probe_17_postgresql_schema_editor_collect_sql():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes PostgreSQL schema editor's collect_sql behavior which is used in tests.
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    editor = DatabaseSchemaEditor(connection=MagicMock(), collect_sql=True)
    return {
        'collect_sql_enabled': editor.collect_sql,
        'has_collected_sql': hasattr(editor, 'collected_sql'),
    }

def probe_18_rename_index_operation_describe():
    """
    PRESERVE: RenameIndex.describe() returns expected string format.
    Observes the description text for a RenameIndex instance.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        op = RenameIndex(model_name='Pony', old_name='old_idx', new_name='new_idx')
        return op.describe()
    except ImportError:
        return None

def probe_19_base_schema_editor_execute_method():
    """
    O03: RenameIndex() should restore the old auto-generated name when an unnamed index for unique_together is moving backward.
    Observes the execute method signature which is called during index operations.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    import inspect
    try:
        sig = inspect.signature(BaseDatabaseSchemaEditor.execute)
        return {
            'parameters': list(sig.parameters.keys()),
            'has_sql_param': 'sql' in sig.parameters,
            'has_params_param': 'params' in sig.parameters,
        }
    except (ValueError, AttributeError):
        return {'error': 'Could not inspect signature'}

def probe_20_rename_index_operation_references_model():
    """
    PRESERVE: RenameIndex.references_model() behavior remains consistent.
    Observes the model reference checking logic.
    """
    try:
        from django.db.migrations.operations import RenameIndex
        op = RenameIndex(model_name='Pony', old_name='old_idx', new_name='new_idx')
        # Test with same model name
        result = op.references_model('Pony', 'test_app')
        return {
            'references_same_model': result,
            'references_different_model': op.references_model('OtherModel', 'test_app'),
        }
    except ImportError:
        return {'error': 'ImportError'}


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
