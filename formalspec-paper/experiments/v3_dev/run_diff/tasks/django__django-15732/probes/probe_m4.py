import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_unique_together_drop_with_pk():
    """O01 [A vs B vs C vs D]: When dropping unique_together on a field that also has primary_key=True, observe constraint deletion behavior."""
    # We need to simulate the scenario: model with PK and unique_together on same field
    # This probe exercises the _delete_composed_index path for unique constraints
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    # Mock model with id as PK and unique_together=('id',)
    class MockModel:
        class _meta:
            db_table = 'test_table'
            constraints = []
            indexes = []
            def get_field(self, field_name):
                if field_name == 'id':
                    return MockField()
    
    class MockField:
        column = 'id'
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    # Simulate _delete_composed_index call with unique=True constraint
    # This is what happens in alter_unique_together when removing unique_together
    try:
        # This would normally call _constraint_names with constraint_kwargs
        # We'll mock the internal method to observe what constraint_kwargs get passed
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            mock_constraint_names.return_value = ['test_pkey', 'test_id_uniq']
            # Simulate the call that happens in _alter_unique_together
            editor._delete_composed_index(
                MockModel(), 
                ['id'], 
                {"unique": True}, 
                "DROP CONSTRAINT"
            )
        # Return what constraint names were requested
        call_args = mock_constraint_names.call_args
        if call_args:
            kwargs = call_args[1]
            return {
                'constraint_kwargs': {k: v for k, v in kwargs.items() if k != 'exclude'},
                'constraint_names_count': len(mock_constraint_names.return_value),
                'has_primary_key_in_kwargs': kwargs.get('primary_key', None)
            }
        return {'error': 'no_call'}
    except Exception as e:
        return {'exception': type(e).__name__, 'args': str(e)}

def probe_02_unique_together_drop_with_unique_field():
    """O02 [A vs B vs C vs D]: When dropping unique_together on a field that also has unique=True, observe constraint identification."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            mock_constraint_names.return_value = ['test_id_key', 'test_id_uniq']
            editor._delete_composed_index(
                MagicMock(), 
                ['id'], 
                {"unique": True}, 
                "DROP CONSTRAINT"
            )
        call_args = mock_constraint_names.call_args
        if call_args:
            kwargs = call_args[1]
            return {
                'constraint_kwargs': {k: v for k, v in kwargs.items() if k != 'exclude'},
                'constraint_names': mock_constraint_names.return_value,
                'primary_key_excluded': kwargs.get('primary_key', None) is False
            }
        return {'error': 'no_call'}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_03_single_unique_constraint_preserve():
    """PRESERVE: When dropping unique_together on a field with only one unique constraint, behavior should be unchanged."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            mock_constraint_names.return_value = ['test_id_uniq']
            editor._delete_composed_index(
                MagicMock(), 
                ['id'], 
                {"unique": True}, 
                "DROP CONSTRAINT"
            )
        return {'constraint_names_count': len(mock_constraint_names.return_value)}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_04_empty_unique_together_removal():
    """O05: When AlterUniqueTogether operation targets empty unique_together, observe behavior with multiple constraints."""
    from django.db.migrations.operations.models import AlterUniqueTogether
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    # Simulate migration operation
    operation = AlterUniqueTogether(
        name='test_model',
        unique_together=set()
    )
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # This would be called during migration execution
        # We'll check what happens when we try to process empty unique_together
        return {'operation_unique_together': operation.unique_together}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_05_constraint_suffix_filtering():
    """O01 [A]: When multiple constraints exist, check if patch A filters by '_uniq' suffix."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            # Simulate case where both PK and unique_together exist
            mock_constraint_names.return_value = ['test_pkey', 'test_id_uniq']
            # Patch A adds logic to filter by '_uniq' suffix when unique=True
            # We'll simulate the constraint_kwargs that would be passed
            constraint_kwargs = {"unique": True}
            # The logic in patch A would filter to only '_uniq' suffixed names
            filtered = [name for name in mock_constraint_names.return_value if name.endswith("_uniq")]
            return {
                'original_constraints': mock_constraint_names.return_value,
                'filtered_constraints': filtered,
                'filter_applied': len(filtered) == 1
            }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_06_primary_key_exclusion_logic():
    """O02 [B]: When patch B excludes primary_key=True constraints, observe the constraint_kwargs modification."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            mock_constraint_names.return_value = ['test_pkey', 'test_id_uniq']
            # Patch B modifies constraint_kwargs to include "primary_key": False
            constraint_kwargs = {"unique": True}
            # Simulate B's logic
            if constraint_kwargs.get("unique"):
                modified_kwargs = {**constraint_kwargs, "primary_key": False}
            else:
                modified_kwargs = constraint_kwargs
            return {
                'original_kwargs': constraint_kwargs,
                'modified_kwargs': modified_kwargs,
                'primary_key_set_false': modified_kwargs.get('primary_key') is False
            }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_07_constraint_kwargs_in_deletion():
    """O01 [C vs D]: When patches C and D add 'primary_key': False to constraint_kwargs, observe the effect."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Patches C and D modify the _delete_composed_index calls to include primary_key=False
        # This affects what gets passed to _constraint_names
        constraint_kwargs_c = {"unique": True, "primary_key": False}
        constraint_kwargs_d = {"unique": True, "primary_key": False}
        
        return {
            'c_kwargs': constraint_kwargs_c,
            'd_kwargs': constraint_kwargs_d,
            'both_have_primary_key_false': (constraint_kwargs_c.get('primary_key') is False and 
                                          constraint_kwargs_d.get('primary_key') is False)
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_08_alter_unique_together_method_exists():
    """PRESERVE: Verify that alter_unique_together method exists and is callable on PostgreSQL schema editor."""
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    editor = DatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Check if method exists and can be called (even if it fails, existence is key)
        method = getattr(editor, 'alter_unique_together', None)
        return {
            'method_exists': method is not None,
            'method_callable': callable(method) if method else False
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_09_get_constraints_introspection():
    """PRESERVE: Verify that get_constraints introspection works correctly for unique constraints."""
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    introspection = DatabaseIntrospection(connection=MagicMock())
    
    try:
        # Simulate what get_constraints returns for a table with PK and unique constraint
        # This is what the schema editor would use to identify constraints
        return {
            'introspection_has_get_constraints': hasattr(introspection, 'get_constraints')
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_10_unique_together_with_multiple_fields():
    """O03: When unique_together involves multiple fields, observe behavior with single constraint."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            mock_constraint_names.return_value = ['test_field1_field2_uniq']
            editor._delete_composed_index(
                MagicMock(), 
                ['field1', 'field2'], 
                {"unique": True}, 
                "DROP CONSTRAINT"
            )
        return {
            'multiple_fields_constraint_count': len(mock_constraint_names.return_value),
            'single_constraint_expected': len(mock_constraint_names.return_value) == 1
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_11_constraint_name_generation():
    """PRESERVE: Verify constraint name generation pattern for unique_together."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Check if the editor has methods for generating constraint names
        return {
            'has_create_index_name': hasattr(editor, '_create_index_name'),
            'has_constraint_names_method': hasattr(editor, '_constraint_names')
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_12_alter_unique_together_signature():
    """O04: When calling alter_unique_together with empty unique_together, observe parameter handling."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Check what parameters alter_unique_together expects
        # This is about the method signature and behavior
        return {
            'editor_type': type(editor).__name__,
            'base_class_has_method': hasattr(BaseDatabaseSchemaEditor, 'alter_unique_together')
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_13_postgresql_schema_editor_inheritance():
    """PRESERVE: Verify PostgreSQL schema editor inherits from base and has expected methods."""
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    try:
        editor = DatabaseSchemaEditor(connection=MagicMock())
        return {
            'inherits_from_base': isinstance(editor, BaseDatabaseSchemaEditor),
            'has_alter_unique_together': hasattr(editor, 'alter_unique_together')
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_14_constraint_deletion_sql():
    """O04 [A vs B vs C vs D]: When dropping unique_together, observe what SQL would be generated."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # The sql_delete_unique attribute determines what SQL is used
        return {
            'sql_delete_unique_exists': hasattr(editor, 'sql_delete_unique'),
            'sql_delete_unique_value': getattr(editor, 'sql_delete_unique', None)
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_15_model_meta_constraints():
    """PRESERVE: Verify model._meta.constraints access pattern."""
    from django.db import models
    
    try:
        # Create a simple model to check meta structure
        class TestModel(models.Model):
            name = models.CharField(max_length=100)
            
            class Meta:
                pass
        
        return {
            'meta_has_constraints': hasattr(TestModel._meta, 'constraints'),
            'meta_constraints_type': type(TestModel._meta.constraints).__name__
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_16_index_together_handling():
    """O01 [A]: When patch A handles index_together, observe the '_idx' suffix filtering logic."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        with patch.object(editor, '_constraint_names') as mock_constraint_names:
            mock_constraint_names.return_value = ['test_idx', 'test_pkey']
            constraint_kwargs = {"index": True, "unique": False}
            # Patch A's logic for index_together
            if constraint_kwargs.get("index") and len(mock_constraint_names.return_value) > 1:
                filtered = [name for name in mock_constraint_names.return_value if name.endswith("_idx")]
                return {
                    'index_constraints': mock_constraint_names.return_value,
                    'filtered_for_idx': filtered,
                    'idx_filter_works': len(filtered) == 1
                }
        return {'no_filter_applied': True}
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_17_constraint_name_uniqueness():
    """O03 [A vs C vs D]: When multiple constraints exist, observe how patches handle constraint name uniqueness."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Simulate constraint names that would trigger the different patch logics
        constraint_names = ['test_pkey', 'test_id_uniq', 'test_other_uniq']
        
        # Patch A filters by suffix
        uniq_filtered = [n for n in constraint_names if n.endswith('_uniq')]
        
        # Patches C and D add primary_key=False which should exclude 'test_pkey'
        # But the constraint_names list comes from introspection, not from kwargs filtering
        
        return {
            'all_constraints': constraint_names,
            'uniq_filtered': uniq_filtered,
            'pkey_in_list': any('pkey' in n for n in constraint_names),
            'uniq_in_list': any('uniq' in n for n in constraint_names)
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_18_alter_field_interaction():
    """O05: When AlterUniqueTogether is used in context of alter_field, observe interaction."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Check if _alter_field method exists and what it does with unique constraints
        return {
            'has_alter_field': hasattr(editor, '_alter_field'),
            'alter_field_callable': callable(editor._alter_field) if hasattr(editor, '_alter_field') else False
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_19_constraint_exclusion_logic():
    """O02 [B]: When patch B excludes primary_key, observe if it affects non-unique constraints."""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    editor = BaseDatabaseSchemaEditor(connection=MagicMock())
    
    try:
        # Test B's logic with non-unique constraint
        constraint_kwargs_non_unique = {"index": True}
        if constraint_kwargs_non_unique.get("unique"):
            modified = {**constraint_kwargs_non_unique, "primary_key": False}
        else:
            modified = constraint_kwargs_non_unique
            
        return {
            'non_unique_kwargs': constraint_kwargs_non_unique,
            'non_unique_modified': modified,
            'primary_key_added_to_non_unique': 'primary_key' in modified
        }
    except Exception as e:
        return {'exception': type(e).__name__}

def probe_20_migration_operation_execution():
    """O05: When AlterUniqueTogether operation is executed, observe the flow."""
    from django.db.migrations.operations.models import AlterUniqueTogether
    
    try:
        operation = AlterUniqueTogether(
            name='test_model',
            unique_together=set()
        )
        return {
            'operation_name': operation.name,
            'operation_unique_together': operation.unique_together,
            'operation_type': type(operation).__name__
        }
    except Exception as e:
        return {'exception': type(e).__name__}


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
