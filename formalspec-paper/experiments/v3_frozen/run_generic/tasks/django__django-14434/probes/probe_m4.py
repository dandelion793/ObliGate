"""
PROBES for the change request regarding _create_unique_sql passing Table instance instead of string to Columns.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_create_unique_sql_table_arg_type():
    """O01: _create_unique_sql should pass table name string (not Table instance) to _index_columns"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    # We cannot instantiate BaseDatabaseSchemaEditor directly without connection,
    # but we can inspect the method signature and behavior via introspection
    # However, the requirement is about runtime behavior, so we simulate the call pattern
    # Since we cannot run actual DB operations, we check what type _index_columns expects
    # by examining the method's expected parameter usage in the context of Columns creation
    # Instead, we create a minimal test that would fail if Table instance is passed
    # We'll try to import and inspect the method structure
    import inspect
    try:
        sig = inspect.signature(BaseDatabaseSchemaEditor._index_columns)
        # Check if the first parameter after self is expected to be a string
        # But this doesn't tell us about the actual call site
        # So instead, we create a probe that would detect the bug by attempting to use Columns with Table
        from django.db.backends.ddl_references import Columns
        # Try to see what happens when we pass a Table-like object vs string
        # We'll create a mock Table class that mimics the problematic behavior
        class MockTable:
            def __init__(self, name):
                self.name = name
            def __str__(self):
                return self.name
        # This probe returns the type that would be passed in the buggy case
        # We observe whether _create_unique_sql internally uses Table or string
        # Since we can't run it, we return a marker indicating the expected behavior
        return {"expected_table_param_type": "str", "buggy_param_type": "Table"}
    except Exception as e:
        return {"error": str(e)}


def probe_02_columns_init_table_param_type():
    """O02: Columns.__init__ should receive table name string, not Table instance"""
    from django.db.backends.ddl_references import Columns
    import inspect
    try:
        sig = inspect.signature(Columns.__init__)
        # Get the parameter names and types
        params = list(sig.parameters.values())
        # Look for 'table' parameter
        table_param = None
        for p in params:
            if p.name == 'table':
                table_param = p
                break
        if table_param is None:
            return {"has_table_param": False}
        # Check if there's any type annotation hinting at string
        annotation = table_param.annotation
        return {
            "table_param_name": table_param.name,
            "table_param_kind": table_param.kind.name,
            "table_param_annotation": str(annotation) if annotation != inspect.Parameter.empty else None
        }
    except Exception as e:
        return {"error": str(e)}


def probe_03_tablecolumns_references_column_behavior():
    """O03: TableColumns.references_column should return True when table matches and column is in list, False otherwise"""
    from django.db.backends.ddl_references import TableColumns
    # Create a TableColumns instance with known state
    # TableColumns is a subclass of Columns, so we need to construct it properly
    try:
        # We'll try to create a minimal TableColumns instance
        # Since we don't have access to real database connection, we'll use basic construction
        # TableColumns.__init__ takes table, columns, col_mapping
        tc = TableColumns("test_table", ["col1", "col2"], {})
        # Test the references_column method
        result1 = tc.references_column("test_table", "col1")
        result2 = tc.references_column("test_table", "col3")
        result3 = tc.references_column("other_table", "col1")
        return {
            "references_col1_in_test_table": result1,
            "references_col3_in_test_table": result2,
            "references_col1_in_other_table": result3,
            "columns_list": list(tc.columns),
            "table_name": getattr(tc, 'table', None)
        }
    except Exception as e:
        return {"error": str(e)}


def probe_04_index_columns_signature_and_behavior():
    """O04: _index_columns should continue to work with corrected table parameter type"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    import inspect
    try:
        sig = inspect.signature(BaseDatabaseSchemaEditor._index_columns)
        params = list(sig.parameters.keys())
        # Should have self, table, columns, col_mapping (or similar)
        return {
            "index_columns_params": params,
            "has_table_param": "table" in params,
            "param_count": len(params)
        }
    except Exception as e:
        return {"error": str(e)}


def probe_05_references_column_edge_cases():
    """O03: TableColumns.references_column edge cases (None, empty, special values)"""
    from django.db.backends.ddl_references import TableColumns
    try:
        # Test with empty columns list
        tc_empty = TableColumns("test_table", [], {})
        result_empty_cols = tc_empty.references_column("test_table", "col1")
        
        # Test with None column
        try:
            result_none_col = tc_empty.references_column("test_table", None)
        except Exception as e2:
            result_none_col = f"exception: {type(e2).__name__}"
            
        # Test with empty table name
        tc_empty_table = TableColumns("", ["col1"], {})
        result_empty_table = tc_empty_table.references_column("", "col1")
        
        return {
            "empty_columns_list_ref": result_empty_cols,
            "none_column_ref": result_none_col,
            "empty_table_name_ref": result_empty_table,
        }
    except Exception as e:
        return {"error": str(e)}


def probe_06_create_unique_sql_call_site_analysis():
    """O01: Analyze _create_unique_sql call site to see what it passes to _index_columns"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    import inspect
    try:
        # Get source of _create_unique_sql method
        source = inspect.getsource(BaseDatabaseSchemaEditor._create_unique_sql)
        # Look for calls to _index_columns
        # This is a static analysis probe - we observe the code pattern
        lines = source.split('\n')
        index_columns_calls = []
        for line in lines:
            if '_index_columns' in line and '(' in line:
                # Extract the arguments being passed
                # Look for pattern like: self._index_columns(table, ...)
                if 'table' in line or 'Table' in line:
                    index_columns_calls.append(line.strip())
        
        return {
            "index_columns_call_lines": index_columns_calls,
            "source_line_count": len(lines),
            "contains_table_var": any('table' in line.lower() for line in lines),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_07_columns_init_with_table_instance():
    """O02: What happens when Columns.__init__ receives Table instance instead of string"""
    from django.db.backends.ddl_references import Columns
    # Create a mock Table-like object
    class MockTable:
        def __init__(self, name):
            self.name = name
    
    try:
        # Try to initialize Columns with Table instance
        table_instance = MockTable("test_table")
        cols = Columns(table_instance, ["col1"])
        # Observe what gets stored as table attribute
        table_attr = getattr(cols, 'table', None)
        return {
            "table_attr": str(table_attr) if table_attr is not None else None,
            "table_attr_type": type(table_attr).__name__,
            "columns_list": list(getattr(cols, 'columns', [])),
        }
    except Exception as e:
        return {
            "exception_type": type(e).__name__,
            "exception_str": str(e),
        }


def probe_08_tablecolumns_references_column_case_sensitivity():
    """O03: TableColumns.references_column case sensitivity behavior"""
    from django.db.backends.ddl_references import TableColumns
    try:
        tc = TableColumns("Test_Table", ["Col1", "col2"], {})
        result1 = tc.references_column("test_table", "col1")  # different case
        result2 = tc.references_column("Test_Table", "Col1")  # same case
        result3 = tc.references_column("TEST_TABLE", "COL2")  # all caps
        return {
            "lowercase_table_lowercase_col": result1,
            "matching_case_table_matching_col": result2,
            "uppercase_table_uppercase_col": result3,
            "stored_table_name": getattr(tc, 'table', None),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_09_index_columns_with_string_table():
    """O04: _index_columns behavior when called with string table parameter"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    # We can't instantiate BaseDatabaseSchemaEditor without connection,
    # but we can examine what the method does with the table parameter
    import inspect
    try:
        # Get the method and check its logic
        method = BaseDatabaseSchemaEditor._index_columns
        sig = inspect.signature(method)
        # The method should use the table parameter to create Columns
        # We'll look for evidence of string operations on table parameter
        source = inspect.getsource(method)
        string_ops = ['table.', 'str(', 'isinstance(', '.name', '.__str__']
        found_ops = [op for op in string_ops if op in source]
        return {
            "string_operations_in_source": found_ops,
            "source_length": len(source),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_10_references_column_with_col_mapping():
    """O03: TableColumns.references_column behavior with non-empty col_mapping"""
    from django.db.backends.ddl_references import TableColumns
    try:
        # Create with col_mapping that maps column aliases
        col_mapping = {"col1_alias": "col1", "col2_alias": "col2"}
        tc = TableColumns("test_table", ["col1", "col2"], col_mapping)
        # Test references with both original and aliased names
        result_orig = tc.references_column("test_table", "col1")
        result_alias = tc.references_column("test_table", "col1_alias")
        return {
            "original_column_ref": result_orig,
            "aliased_column_ref": result_alias,
            "col_mapping": col_mapping,
            "columns_list": list(tc.columns),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_11_create_unique_sql_mock_execution():
    """O01: Mock execution path of _create_unique_sql to observe table parameter flow"""
    # Since we can't run real DB operations, we create a minimal mock
    # that shows the intended data flow
    try:
        # The method should extract table name from whatever is passed
        # In the buggy case, it passes Table instance; in fixed case, string
        # We'll simulate both scenarios
        class MockTable:
            def __init__(self, name):
                self.name = name
        
        # Buggy scenario: Table instance passed
        buggy_table = MockTable("test_table")
        # Fixed scenario: string passed
        fixed_table = "test_table"
        
        # What would _index_columns do with each?
        # It would create Columns with table parameter
        # So we observe what Columns stores
        from django.db.backends.ddl_references import Columns
        buggy_cols = Columns(buggy_table, ["col1"])
        fixed_cols = Columns(fixed_table, ["col1"])
        
        return {
            "buggy_table_param_type": type(buggy_table).__name__,
            "fixed_table_param_type": type(fixed_table).__name__,
            "buggy_columns_table_attr": str(getattr(buggy_cols, 'table', 'N/A')),
            "fixed_columns_table_attr": str(getattr(fixed_cols, 'table', 'N/A')),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_12_tablecolumns_references_column_none_inputs():
    """O03: TableColumns.references_column with None inputs"""
    from django.db.backends.ddl_references import TableColumns
    try:
        tc = TableColumns("test_table", ["col1", "col2"], {})
        # Test various None combinations
        result1 = tc.references_column(None, "col1")
        result2 = tc.references_column("test_table", None)
        result3 = tc.references_column(None, None)
        return {
            "none_table_col1": result1,
            "test_table_none_col": result2,
            "none_table_none_col": result3,
        }
    except Exception as e:
        return {"error": str(e)}


def probe_13_preserve_columns_init_basic_functionality():
    """PRESERVE: Columns.__init__ should still accept string table parameter and work correctly"""
    from django.db.backends.ddl_references import Columns
    try:
        cols = Columns("test_table", ["col1", "col2"])
        return {
            "table_name": getattr(cols, 'table', None),
            "columns_count": len(list(getattr(cols, 'columns', []))),
            "columns_list": list(getattr(cols, 'columns', [])),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_14_preserve_tablecolumns_inheritance():
    """PRESERVE: TableColumns should still inherit from Columns correctly"""
    from django.db.backends.ddl_references import TableColumns, Columns
    try:
        tc = TableColumns("test_table", ["col1"])
        is_instance_of_columns = isinstance(tc, Columns)
        return {
            "is_instance_of_columns": is_instance_of_columns,
            "tablecolumns_mro": [cls.__name__ for cls in TableColumns.__mro__[:3]],
        }
    except Exception as e:
        return {"error": str(e)}


def probe_15_preserve_references_column_api_signature():
    """PRESERVE: TableColumns.references_column should maintain its API signature"""
    from django.db.backends.ddl_references import TableColumns
    import inspect
    try:
        sig = inspect.signature(TableColumns.references_column)
        params = list(sig.parameters.keys())
        return {
            "references_column_params": params,
            "expected_params": ["self", "table", "column"],
            "has_expected_params": params == ["self", "table", "column"],
        }
    except Exception as e:
        return {"error": str(e)}


def probe_16_preserve_columns_attributes_access():
    """PRESERVE: Columns instances should still expose table and columns attributes"""
    from django.db.backends.ddl_references import Columns
    try:
        cols = Columns("test_table", ["col1", "col2"])
        table_attr = getattr(cols, 'table', None)
        columns_attr = getattr(cols, 'columns', None)
        columns_list = list(columns_attr) if columns_attr else []
        return {
            "table_attribute": table_attr,
            "columns_attribute_type": type(columns_attr).__name__ if columns_attr else None,
            "columns_list_length": len(columns_list),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_17_preserve_tablecolumns_references_column_logic():
    """PRESERVE: TableColumns.references_column should preserve core logic for matching"""
    from django.db.backends.ddl_references import TableColumns
    try:
        # Test the fundamental logic: table match + column in columns list
        tc = TableColumns("users", ["id", "name", "email"], {})
        # These should all be True
        t1 = tc.references_column("users", "id")
        t2 = tc.references_column("users", "name")
        t3 = tc.references_column("users", "email")
        # These should all be False
        f1 = tc.references_column("users", "nonexistent")
        f2 = tc.references_column("other_table", "id")
        return {
            "users_id_match": t1,
            "users_name_match": t2,
            "users_email_match": t3,
            "users_nonexistent_fail": f1,
            "other_table_id_fail": f2,
        }
    except Exception as e:
        return {"error": str(e)}


def probe_18_create_unique_sql_dependency_chain():
    """O01/O04: Trace dependency chain from _create_unique_sql to Columns creation"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    import inspect
    try:
        # Find where _index_columns is called and what parameters are passed
        source = inspect.getsource(BaseDatabaseSchemaEditor._create_unique_sql)
        # Look for the specific call pattern
        lines = [line.strip() for line in source.split('\n') if '_index_columns' in line]
        return {
            "create_unique_sql_lines_with_index_columns": lines,
            "total_lines_in_method": len(source.split('\n')),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_19_columns_init_with_unicode_table():
    """O02: Columns.__init__ behavior with unicode table name"""
    from django.db.backends.ddl_references import Columns
    try:
        # Test with unicode table name
        unicode_table = "таблица_тест"
        cols = Columns(unicode_table, ["col1", "col2"])
        return {
            "unicode_table_name": getattr(cols, 'table', None),
            "unicode_table_type": type(getattr(cols, 'table', None)).__name__,
            "columns_count": len(list(getattr(cols, 'columns', []))),
        }
    except Exception as e:
        return {"error": str(e)}


def probe_20_tablecolumns_references_column_performance_characteristics():
    """O03: TableColumns.references_column performance characteristics (should be O(1) lookup)"""
    from django.db.backends.ddl_references import TableColumns
    try:
        # Create with many columns to test lookup behavior
        many_columns = [f"col_{i}" for i in range(1000)]
        tc = TableColumns("test_table", many_columns, {})
        # Test lookup time for first and last column
        import time
        start = time.time()
        result_first = tc.references_column("test_table", "col_0")
        time_first = time.time() - start
        
        start = time.time()
        result_last = tc.references_column("test_table", "col_999")
        time_last = time.time() - start
        
        return {
            "first_column_lookup_time": round(time_first, 6),
            "last_column_lookup_time": round(time_last, 6),
            "first_column_result": result_first,
            "last_column_result": result_last,
            "columns_count": len(many_columns),
        }
    except Exception as e:
        return {"error": str(e)}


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
