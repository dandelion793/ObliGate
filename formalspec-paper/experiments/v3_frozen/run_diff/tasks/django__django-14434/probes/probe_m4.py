"""
PROBES for the change request regarding _create_unique_sql passing Table instance instead of string to Columns.

Each probe observes behavior without asserting. Probes are designed to distinguish between patches A, B, C, D
and the unchanged code by exercising scenarios where they behave differently.
"""

def probe_01_create_unique_sql_table_param():
    """
    O01 [A vs B vs D vs unchanged]: _create_unique_sql should pass table name string (not Table instance) to _index_columns.
    This probe exercises the path through _create_unique_sql and observes what gets passed to _index_columns
    by checking the type of the table parameter received by Columns.__init__ via Statement.references_column.
    """
    # Import inside function to avoid dependency issues
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Columns, Statement
    from django.db import connection
    
    # Create minimal model-like structure
    class MockModel:
        class _meta:
            db_table = 'test_table'
    
    # Create editor
    editor = BaseDatabaseSchemaEditor(connection)
    
    # Simulate _create_unique_sql call with table=Table instance (unchanged behavior)
    table_instance = Table('test_table', editor.quote_name)
    columns = ['col1', 'col2']
    
    # We need to observe what _index_columns receives - we'll patch temporarily to capture
    # Since we can't modify the actual code, we'll use a technique that observes the Columns object created
    try:
        # This is the call that would happen in _create_unique_sql
        # In unchanged code: _index_columns(table_instance, ...)
        # In patched code: _index_columns('test_table', ...)
        columns_obj = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        # Observe the table attribute of the Columns object
        return {
            'columns_table_type': type(columns_obj.table).__name__,
            'columns_table_value': str(columns_obj.table) if hasattr(columns_obj.table, '__str__') else repr(columns_obj.table),
            'columns_table_is_string': isinstance(columns_obj.table, str),
            'columns_table_is_Table': hasattr(columns_obj.table, 'table') and not isinstance(columns_obj.table, str),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_02_references_column_behavior():
    """
    O03 [A vs C vs unchanged]: TableColumns.references_column should return True when table matches and column is in list.
    This probe tests the actual references_column behavior with various table/column combinations.
    Patch C changes _index_columns to use table.table, which may affect the comparison logic.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Columns, Statement
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['name', 'email']
    
    try:
        # Create columns reference - this is where patches differ
        columns_obj = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        # Test references_column calls
        result1 = columns_obj.references_column(table_name, 'name')
        result2 = columns_obj.references_column(table_name, 'email')
        result3 = columns_obj.references_column(table_name, 'nonexistent')
        result4 = columns_obj.references_column('other_table', 'name')
        
        return {
            'name_in_table': result1,
            'email_in_table': result2,
            'nonexistent_in_table': result3,
            'name_in_other_table': result4,
            'columns_table_repr': repr(columns_obj.table),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_03_index_columns_signature_preserve():
    """
    PRESERVE [all patches]: _index_columns should maintain current signature and behavior for existing use cases.
    This probe verifies that _index_columns accepts the same parameters and returns a Columns instance.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Columns
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['col1', 'col2']
    
    try:
        # Call with standard parameters
        result = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        # Check return type and basic attributes
        return {
            'is_columns_instance': isinstance(result, Columns),
            'has_table_attr': hasattr(result, 'table'),
            'has_columns_attr': hasattr(result, 'columns'),
            'table_type': type(getattr(result, 'table', None)).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_04_create_unique_sql_statement_creation():
    """
    O01 [A vs B vs D vs unchanged]: _create_unique_sql should pass table name string to _index_columns.
    This probe exercises the full _create_unique_sql path and observes the Statement's internal state.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Statement
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['col1', 'col2']
    
    try:
        # Simulate _create_unique_sql call (simplified version)
        # In unchanged code: passes table_instance to _index_columns
        # In patched code: passes table_name string to _index_columns
        columns_ref = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        # Create statement similar to what _create_unique_sql returns
        stmt = Statement(
            "CREATE UNIQUE INDEX %(name)s ON %(table)s (%(columns)s)",
            name='test_idx',
            table=table_instance,
            columns=columns_ref,
        )
        
        # Observe what references_column sees
        result = stmt.references_column(table_name, 'col1')
        
        return {
            'statement_references_col1': result,
            'columns_ref_table_type': type(columns_ref.table).__name__,
            'columns_ref_table_value': str(columns_ref.table) if hasattr(columns_ref.table, '__str__') else repr(columns_ref.table),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_05_columns_init_table_parameter():
    """
    O02 [C vs others]: Columns.__init__ should receive table name string, not Table instance.
    This probe directly tests Columns initialization with different table parameter types.
    """
    from django.db.backends.ddl_references import Columns, Table
    from django.db import connection
    
    # Get quote_name function from connection
    quote_name = connection.ops.quote_name
    
    table_name = 'test_table'
    table_instance = Table(table_name, quote_name)
    
    try:
        # Test with Table instance (unchanged behavior)
        cols_with_table = Columns(table_instance, ['col1'], quote_name)
        
        # Test with string (patched behavior)
        cols_with_string = Columns(table_name, ['col1'], quote_name)
        
        return {
            'table_instance_columns_table_type': type(cols_with_table.table).__name__,
            'string_columns_table_type': type(cols_with_string.table).__name__,
            'table_instance_columns_table_value': str(cols_with_table.table) if hasattr(cols_with_table.table, '__str__') else repr(cols_with_table.table),
            'string_columns_table_value': cols_with_string.table,
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_06_references_column_edge_cases():
    """
    O03 [all patches]: references_column should return True/False correctly for edge cases.
    Tests empty columns, None values, and type mismatches.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Columns
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    
    try:
        # Test with empty columns list
        empty_cols = editor._index_columns(table_instance, [], col_suffixes=(), opclasses=None)
        result_empty = empty_cols.references_column(table_name, 'any_col')
        
        # Test with None column (if possible)
        # We'll test with various column names
        cols = editor._index_columns(table_instance, ['col1', 'col2'], col_suffixes=(), opclasses=None)
        result_col1 = cols.references_column(table_name, 'col1')
        result_col3 = cols.references_column(table_name, 'col3')
        result_none_table = cols.references_column(None, 'col1')
        
        return {
            'empty_columns_references_any': result_empty,
            'col1_in_columns': result_col1,
            'col3_in_columns': result_col3,
            'none_table_col1': result_none_table,
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_07_create_unique_sql_with_model():
    """
    O04 [A vs B vs D vs unchanged]: _index_columns should work with corrected table parameter type.
    This probe uses a real model-like structure to test the integration path.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    
    # Mock model metadata
    class MockModel:
        class _meta:
            db_table = 'mock_table'
    
    table_name = MockModel._meta.db_table
    table_instance = Table(table_name, editor.quote_name)
    columns = ['field1', 'field2']
    
    try:
        # This is the critical call that differs between patches
        # In unchanged: _index_columns(table_instance, ...)
        # In patched: _index_columns(table_name, ...)
        result = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        return {
            'result_type': type(result).__name__,
            'result_table_type': type(result.table).__name__,
            'result_table_value': str(result.table) if hasattr(result.table, '__str__') else repr(result.table),
            'result_columns_count': len(result.columns),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_08_statement_references_column_consistency():
    """
    PRESERVE [all patches]: references_column functionality must continue to work for existing operations.
    This probe tests consistency across multiple calls with the same Statement.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Statement, Columns
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['a', 'b', 'c']
    
    try:
        columns_ref = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        stmt = Statement(
            "ALTER TABLE %(table)s ADD CONSTRAINT %(name)s UNIQUE (%(columns)s)",
            table=table_instance,
            name='test_constraint',
            columns=columns_ref,
        )
        
        # Multiple calls to references_column
        results = [
            stmt.references_column(table_name, 'a'),
            stmt.references_column(table_name, 'b'),
            stmt.references_column(table_name, 'c'),
            stmt.references_column(table_name, 'd'),
            stmt.references_column('other', 'a'),
        ]
        
        return {
            'results': results,
            'columns_ref_table_type': type(columns_ref.table).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_09_index_columns_with_opclasses():
    """
    O04 [C vs others]: _index_columns should work with opclasses parameter.
    Patch C changes the implementation to use table.table, which may break with opclasses.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['col1']
    
    try:
        # Call with opclasses parameter (non-None)
        result = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=['opclass1'])
        
        return {
            'with_opclasses_result_type': type(result).__name__,
            'with_opclasses_table_type': type(result.table).__name__,
            'with_opclasses_table_value': str(result.table) if hasattr(result.table, '__str__') else repr(result.table),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_10_columns_references_column_direct():
    """
    O03 [C vs unchanged]: Direct test of Columns.references_column behavior.
    Patch C changes how table is extracted, affecting the comparison logic.
    """
    from django.db.backends.ddl_references import Columns, Table
    from django.db import connection
    
    quote_name = connection.ops.quote_name
    table_name = 'test_table'
    table_instance = Table(table_name, quote_name)
    
    try:
        # Create Columns with Table instance
        cols = Columns(table_instance, ['col1', 'col2'], quote_name)
        
        # Test references_column directly
        result1 = cols.references_column(table_name, 'col1')
        result2 = cols.references_column(table_name, 'col2')
        result3 = cols.references_column(table_name, 'col3')
        result4 = cols.references_column('other_table', 'col1')
        
        return {
            'col1_match': result1,
            'col2_match': result2,
            'col3_match': result3,
            'other_table_col1': result4,
            'cols_table_attr': getattr(cols, 'table', 'MISSING'),
            'cols_table_type': type(getattr(cols, 'table', None)).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_11_create_unique_sql_fallback_path():
    """
    O01 [A vs B vs D vs unchanged]: _create_unique_sql should pass table name string in the columns branch.
    This probe tests the path where columns is truthy (the main case described in the requirement).
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['id']
    
    try:
        # This is the exact line that changes in patches A, B, D
        # In unchanged: self._index_columns(table, columns, ...)
        # In patched: self._index_columns(model._meta.db_table, columns, ...)
        # We'll simulate by calling _index_columns with different arguments
        result_with_table_instance = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        return {
            'table_instance_path_table_type': type(result_with_table_instance.table).__name__,
            'table_instance_path_table_value': str(result_with_table_instance.table) if hasattr(result_with_table_instance.table, '__str__') else repr(result_with_table_instance.table),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_12_preserve_foreign_key_operations():
    """
    PRESERVE [all patches]: Existing database operations relying on references_column must continue to work.
    This probe tests a scenario similar to foreign key constraint creation.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Columns, Statement
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['ref_id']
    
    try:
        columns_ref = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        # Simulate foreign key constraint statement
        stmt = Statement(
            "ALTER TABLE %(table)s ADD CONSTRAINT %(name)s FOREIGN KEY (%(columns)s) REFERENCES %(ref_table)s(%(ref_columns)s)",
            table=table_instance,
            name='fk_test_ref',
            columns=columns_ref,
            ref_table='other_table',
            ref_columns='id',
        )
        
        # Test references_column for foreign key scenario
        result = stmt.references_column(table_name, 'ref_id')
        
        return {
            'fk_references_ref_id': result,
            'columns_ref_table_type': type(columns_ref.table).__name__,
            'columns_ref_columns': list(columns_ref.columns),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_13_index_columns_col_suffixes():
    """
    O04 [C vs others]: _index_columns should work with col_suffixes parameter.
    Patch C's change to table.table might interact with col_suffixes handling.
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    columns = ['col1']
    
    try:
        # Call with non-empty col_suffixes
        result = editor._index_columns(table_instance, columns, col_suffixes=('suffix',), opclasses=None)
        
        return {
            'col_suffixes_result_type': type(result).__name__,
            'col_suffixes_table_type': type(result.table).__name__,
            'col_suffixes_table_value': str(result.table) if hasattr(result.table, '__str__') else repr(result.table),
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_14_columns_init_quote_name():
    """
    PRESERVE [all patches]: Columns.__init__ should work with quote_name function.
    This probe tests that quote_name parameter is handled correctly.
    """
    from django.db.backends.ddl_references import Columns, Table
    from django.db import connection
    
    quote_name = connection.ops.quote_name
    table_name = 'test_table'
    table_instance = Table(table_name, quote_name)
    
    try:
        # Test Columns initialization with quote_name
        cols = Columns(table_instance, ['col1'], quote_name)
        
        # Check if quote_name was used in any way (we can't see internals, but check basic functionality)
        result = cols.references_column(table_name, 'col1')
        
        return {
            'quote_name_used': True,
            'references_works': result,
            'table_type': type(cols.table).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_15_create_unique_sql_no_columns():
    """
    O01 [A vs B vs D vs unchanged]: _create_unique_sql should handle the else branch correctly.
    This probe tests the path where columns is falsy (the else branch).
    """
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db.backends.ddl_references import Table, Expressions
    from django.db import connection
    
    editor = BaseDatabaseSchemaEditor(connection)
    table_name = 'test_table'
    table_instance = Table(table_name, editor.quote_name)
    
    try:
        # In the else branch, it uses Expressions(model._meta.db_table, ...)
        # But we're testing the columns branch, so we want columns to be falsy
        # We'll test what happens when columns is None or empty
        # The requirement says "if columns:" so empty list is falsy
        columns = []
        result = editor._index_columns(table_instance, columns, col_suffixes=(), opclasses=None)
        
        return {
            'empty_columns_result_type': type(result).__name__,
            'empty_columns_table_type': type(result.table).__name__,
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
