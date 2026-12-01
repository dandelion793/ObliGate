import sys
from unittest.mock import patch, MagicMock

def probe_01_get_constraints_single_field_unique_together():
    """
    O01: get_constraints() returns multiple constraints for same column when both PK and unique_together exist
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    # Mock cursor to simulate the problematic scenario: table with PK and unique_together on same column
    mock_cursor = MagicMock()
    
    # Simulate pg_constraint query returning both primary key and unique constraint on 'id'
    mock_cursor.fetchall.return_value = [
        ('foo_bar_pkey', ['id'], 'p', None, None),  # primary key
        ('foo_bar_id_1c3b3088c74c3b17_uniq', ['id'], 'u', None, None),  # unique_together
    ]
    
    # Simulate pg_index query returning no additional indexes (to avoid interference)
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_pkey', ['id'], 'p', None, None), 
         ('foo_bar_id_1c3b3088c74c3b17_uniq', ['id'], 'u', None, None)],
        []  # empty for indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    # Return constraint names and their types for observation
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'primary_key': details.get('primary_key', False),
            'unique': details.get('unique', False),
            'kind': 'p' if details.get('primary_key') else 'u' if details.get('unique') else 'other'
        }
    return result


def probe_02_get_constraints_multiple_columns_unique_together():
    """
    O02: get_constraints() correctly handles unique_together with multiple columns
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate unique_together on two columns
    mock_cursor.fetchall.return_value = [
        ('foo_bar_name_slug_uniq', ['name', 'slug'], 'u', None, None),
    ]
    
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_name_slug_uniq', ['name', 'slug'], 'u', None, None)],
        []  # empty for indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'primary_key': details.get('primary_key', False),
            'unique': details.get('unique', False),
        }
    return result


def probe_03_get_constraints_no_unique_together():
    """
    PRESERVE: get_constraints() works correctly when no unique_together constraints exist
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate only primary key constraint
    mock_cursor.fetchall.return_value = [
        ('foo_bar_pkey', ['id'], 'p', None, None),
    ]
    
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_pkey', ['id'], 'p', None, None)],
        []  # empty for indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'primary_key': details.get('primary_key', False),
            'unique': details.get('unique', False),
        }
    return result


def probe_04_get_constraints_foreign_key():
    """
    PRESERVE: get_constraints() correctly identifies foreign key constraints
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate foreign key constraint
    mock_cursor.fetchall.return_value = [
        ('foo_bar_author_id_fkey', ['author_id'], 'f', 'auth_user.id', None),
    ]
    
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_author_id_fkey', ['author_id'], 'f', 'auth_user.id', None)],
        []  # empty for indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'foreign_key': details.get('foreign_key'),
            'kind': 'f' if details.get('foreign_key') else 'other'
        }
    return result


def probe_05_get_constraints_check_constraint():
    """
    PRESERVE: get_constraints() correctly identifies check constraints
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate check constraint
    mock_cursor.fetchall.return_value = [
        ('foo_bar_positive_rating_check', [], 'c', None, None),
    ]
    
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_positive_rating_check', [], 'c', None, None)],
        []  # empty for indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'check': details.get('check', False),
            'columns': details.get('columns', []),
        }
    return result


def probe_06_get_constraints_index_only():
    """
    O03: get_constraints() includes index-based constraints in results
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # First call: pg_constraint (empty)
    # Second call: pg_index with unique index
    mock_cursor.fetchall.side_effect = [
        [],  # no constraints
        [('foo_bar_name_idx', ['name'], True, False, [None], 'btree', None, None)],  # unique index
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'unique': details.get('unique', False),
            'index': details.get('index', False),
            'primary_key': details.get('primary_key', False),
        }
    return result


def probe_07_get_constraints_primary_key_and_index():
    """
    O04: get_constraints() distinguishes between primary key constraint and unique index on same column
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate both PK constraint and unique index on same column
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_pkey', ['id'], 'p', None, None)],  # PK constraint
        [('foo_bar_id_uniq_idx', ['id'], True, False, [None], 'btree', None, None)],  # unique index
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'primary_key': details.get('primary_key', False),
            'unique': details.get('unique', False),
            'index': details.get('index', False),
            'type': 'constraint' if not details.get('index') else 'index'
        }
    return result


def probe_08_get_constraints_empty_table():
    """
    O05: get_constraints() handles empty table gracefully
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate empty results from both queries
    mock_cursor.fetchall.side_effect = [
        [],  # no constraints
        [],  # no indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'empty_table')
    
    return {'count': len(constraints), 'constraints': list(constraints.keys())}


def probe_09_get_constraints_mixed_constraint_types():
    """
    O06: get_constraints() correctly handles mixed constraint types on same table
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate PK, unique_together, foreign key, and check constraint
    mock_cursor.fetchall.side_effect = [
        [
            ('foo_bar_pkey', ['id'], 'p', None, None),
            ('foo_bar_code_uniq', ['code'], 'u', None, None),
            ('foo_bar_category_id_fkey', ['category_id'], 'f', 'categories.id', None),
            ('foo_bar_positive_price_check', [], 'c', None, None),
        ],
        []  # no indexes for this test
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'primary_key': details.get('primary_key', False),
            'unique': details.get('unique', False),
            'foreign_key': details.get('foreign_key'),
            'check': details.get('check', False),
        }
    return result


def probe_10_get_constraints_case_sensitivity():
    """
    O07: get_constraints() preserves case sensitivity of constraint names
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate constraint names with mixed case
    mock_cursor.fetchall.side_effect = [
        [
            ('Foo_Bar_PKEY', ['id'], 'p', None, None),
            ('foo_bar_Code_UNIQ', ['code'], 'u', None, None),
        ],
        []  # no indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    return {'constraint_names': list(constraints.keys())}


def probe_11_get_constraints_null_columns():
    """
    O08: get_constraints() handles constraints with null columns gracefully
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate constraint with null column (shouldn't happen but test robustness)
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_null_uniq', [None], 'u', None, None)],
        []  # no indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
        }
    return result


def probe_12_get_constraints_large_column_list():
    """
    O09: get_constraints() handles constraints with many columns
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate unique_together with 5 columns
    columns = ['col1', 'col2', 'col3', 'col4', 'col5']
    mock_cursor.fetchall.side_effect = [
        [('foo_bar_multi_uniq', columns, 'u', None, None)],
        []  # no indexes
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    constraints = introspection.get_constraints(mock_cursor, 'foo_bar')
    
    result = {}
    for name, details in constraints.items():
        result[name] = {
            'columns': details.get('columns', []),
            'column_count': len(details.get('columns', [])),
        }
    return result


def probe_13_schema_editor_drop_unique_together():
    """
    O10: DatabaseSchemaEditor._alter_field behavior when dropping unique_together that conflicts with PK
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    # Mock the schema editor with necessary dependencies
    mock_connection = MagicMock()
    mock_connection.introspection = MagicMock()
    
    # Mock introspection.get_constraints to return the problematic case
    mock_connection.introspection.get_constraints.return_value = {
        'foo_bar_pkey': {'columns': ['id'], 'primary_key': True, 'unique': True},
        'foo_bar_id_1c3b3088c74c3b17_uniq': {'columns': ['id'], 'primary_key': False, 'unique': True},
    }
    
    schema_editor = DatabaseSchemaEditor(mock_connection)
    
    # Return the state of constraints before any operation
    return {
        'constraint_count': len(mock_connection.introspection.get_constraints.return_value),
        'constraints': list(mock_connection.introspection.get_constraints.return_value.keys()),
        'pk_columns': mock_connection.introspection.get_constraints.return_value['foo_bar_pkey']['columns'],
        'unique_together_columns': mock_connection.introspection.get_constraints.return_value['foo_bar_id_1c3b3088c74c3b17_uniq']['columns'],
    }


def probe_14_schema_editor_alter_field_unique_flag():
    """
    O11: DatabaseSchemaEditor._alter_field behavior when changing unique=True to False on field with PK
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    from django.db import models
    
    # Create mock model and fields
    class MockModel:
        class _meta:
            db_table = 'foo_bar'
    
    old_field = MagicMock()
    old_field.unique = True
    old_field.column = 'id'
    old_field.get_internal_type.return_value = 'AutoField'
    
    new_field = MagicMock()
    new_field.unique = False
    new_field.column = 'id'
    new_field.get_internal_type.return_value = 'AutoField'
    
    mock_connection = MagicMock()
    mock_connection.introspection = MagicMock()
    
    # Mock introspection to show the problematic constraint situation
    mock_connection.introspection.get_constraints.return_value = {
        'foo_bar_pkey': {'columns': ['id'], 'primary_key': True, 'unique': True},
        'foo_bar_id_1c3b3088c74c3b17_uniq': {'columns': ['id'], 'primary_key': False, 'unique': True},
    }
    
    schema_editor = DatabaseSchemaEditor(mock_connection)
    
    return {
        'old_field_unique': old_field.unique,
        'new_field_unique': new_field.unique,
        'constraint_count_before': len(mock_connection.introspection.get_constraints.return_value),
        'has_duplicate_constraint': (
            'foo_bar_pkey' in mock_connection.introspection.get_constraints.return_value and
            'foo_bar_id_1c3b3088c74c3b17_uniq' in mock_connection.introspection.get_constraints.return_value
        ),
    }


def probe_15_introspection_get_table_description():
    """
    PRESERVE: get_table_description() works correctly and doesn't interfere with constraint detection
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate normal table description response
    mock_cursor.fetchall.return_value = [
        ('id', True, None, None, False),
        ('name', True, None, None, False),
    ]
    
    # Mock the second query (SELECT * LIMIT 1) to return column info
    mock_cursor.description = [
        MagicMock(name='id', type_code=23),
        MagicMock(name='name', type_code=1043),
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    
    try:
        result = introspection.get_table_description(mock_cursor, 'foo_bar')
        return {
            'column_count': len(result),
            'column_names': [r.name for r in result],
            'types': [r.type_code for r in result],
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_16_introspection_get_sequences():
    """
    PRESERVE: get_sequences() works correctly and doesn't interfere with constraint detection
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    mock_cursor = MagicMock()
    
    # Simulate normal sequence response
    mock_cursor.fetchall.return_value = [
        ('foo_bar_id_seq', 'id'),
    ]
    
    introspection = DatabaseIntrospection(MagicMock())
    
    try:
        result = introspection.get_sequences(mock_cursor, 'foo_bar')
        return {
            'sequence_count': len(result),
            'sequences': [r['name'] for r in result],
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_17_operations_deferrable_sql():
    """
    PRESERVE: deferrable_sql() returns correct SQL and doesn't interfere with constraint handling
    """
    from django.db.backends.postgresql.operations import DatabaseOperations
    
    operations = DatabaseOperations(MagicMock())
    
    try:
        result = operations.deferrable_sql()
        return {'sql': result}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_18_schema_editor_quote_value():
    """
    PRESERVE: quote_value() handles various input types correctly
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    schema_editor = DatabaseSchemaEditor(MagicMock())
    
    try:
        # Test various inputs
        results = {}
        results['string'] = schema_editor.quote_value('test')
        results['int'] = schema_editor.quote_value(42)
        results['none'] = schema_editor.quote_value(None)
        results['bool'] = schema_editor.quote_value(True)
        return results
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_19_introspection_data_types_reverse():
    """
    PRESERVE: data_types_reverse mapping is complete and accessible
    """
    from django.db.backends.postgresql.introspection import DatabaseIntrospection
    
    introspection = DatabaseIntrospection(MagicMock())
    
    try:
        # Check some key mappings
        return {
            'boolean_type': introspection.data_types_reverse.get(16),
            'integer_type': introspection.data_types_reverse.get(23),
            'text_type': introspection.data_types_reverse.get(25),
            'total_mappings': len(introspection.data_types_reverse),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_20_schema_editor_create_index_sql():
    """
    O12: _create_index_sql() generates correct SQL for unique indexes
    """
    from django.db.backends.postgresql.schema import DatabaseSchemaEditor
    
    schema_editor = DatabaseSchemaEditor(MagicMock())
    
    try:
        # Mock model for testing
        class MockModel:
            class _meta:
                db_table = 'foo_bar'
        
        # Generate SQL for a unique index
        sql = schema_editor._create_index_sql(
            MockModel(),
            fields=['id'],
            name='foo_bar_id_uniq',
            suffix='',
            using='btree',
        )
        
        return {
            'sql_contains_table': 'foo_bar' in str(sql),
            'sql_contains_column': 'id' in str(sql),
            'sql_contains_unique': 'UNIQUE' in str(sql) or 'unique' in str(sql).lower(),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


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
