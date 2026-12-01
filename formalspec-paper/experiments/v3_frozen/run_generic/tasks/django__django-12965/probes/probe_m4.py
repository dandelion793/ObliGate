import django.db.models.sql.compiler
import django.db.backends.mysql.compiler
from django.db import models
from django.test import TestCase


def probe_01_simple_delete_sql():
    """
    O01: as_sql method in django/db/models/sql/compiler.py should generate simple 'DELETE FROM table_name' SQL when the query has no WHERE clause and no joins
    """
    # Simulate a DeleteQuery instance with no where clause and no joins
    # We'll inspect the MySQL compiler's as_sql behavior for simple delete
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    from django.db.models.sql import Query
    
    # Create minimal mock objects to exercise the path
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    # Create compiler instance
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    # Get the SQL
    sql, params = compiler.as_sql()
    return sql


def probe_02_filtered_delete_sql():
    """
    O02: as_sql method should preserve existing behavior for queries with WHERE clauses
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            # Simulate a WHERE clause
            self.where = "id > 10"
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return sql


def probe_03_joined_delete_sql():
    """
    O02: as_sql method should preserve existing behavior for queries with joins
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': False})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {'t1': 1, 't2': 1}
            self.alias_map = {'t1': {}, 't2': {}}
            self.where = None
            self.get_initial_alias = lambda: 't1'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return sql


def probe_04_delete_query_integration():
    """
    O03: DeleteQuery class should continue to work with updated compiler to generate efficient DELETE SQL for simple cases
    """
    from django.db.models.sql.subqueries import DeleteQuery
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    # Create DeleteQuery and check it can be compiled
    query = DeleteQuery(None)
    query.get_initial_alias = lambda: 'test_table'
    query.where = None
    query.alias_refcount = {}
    query.alias_map = {}
    
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return isinstance(sql, str) and 'DELETE FROM' in sql


def probe_05_filtered_delete_behavior():
    """
    O04: Model.objects.filter(...).delete() should still use subquery-based deletion when appropriate
    """
    # This probes the behavior by checking if filtered delete produces subquery-like SQL
    # We'll simulate the pattern that would trigger subquery usage
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': False})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {'t1': 1, 't2': 1}
            self.alias_map = {'t1': {}, 't2': {}}
            self.where = "t1.id IN (SELECT t2.id FROM t2)"
            self.get_initial_alias = lambda: 't1'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return 'IN (' in sql and 'SELECT' in sql


def probe_06_performance_characteristics():
    """
    O05: Change should restore pre-Django 3.1 performance characteristics for Model.objects.all().delete()
    """
    # This probe observes whether the generated SQL is the fast form (no subquery)
    # rather than measuring actual timing (which would be non-deterministic)
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    # Pre-3.1 style is simple DELETE FROM, post-3.1 style has WHERE ... IN (SELECT ...)
    has_subquery = 'WHERE' in sql and 'IN (' in sql and 'SELECT' in sql
    is_simple = sql.strip().startswith('DELETE FROM') and 'WHERE' not in sql
    return {'is_simple_delete': is_simple, 'has_subquery': has_subquery, 'sql': sql}


def probe_07_update_can_self_select_true():
    """
    PRESERVE: When update_can_self_select is True, should delegate to parent as_sql
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': True, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    # The method should call super().as_sql() which we can't execute without full setup,
    # but we can check if the condition is properly evaluated
    # We'll simulate the condition check logic
    return {'update_can_self_select': MockConnection.features.update_can_self_select}


def probe_08_single_alias_true():
    """
    PRESERVE: When single_alias is True, should delegate to parent as_sql
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    # Check the condition logic
    return {'single_alias': MockConnection.features.single_alias}


def probe_09_mysql_version_dependent_behavior():
    """
    PRESERVE: update_can_self_select depends on MariaDB version >= 10.3.2
    """
    from django.db.backends.mysql.features import DatabaseFeatures
    
    # We can't create real connection, so test the logic that determines this feature
    # The feature is cached_property, but we can examine the logic
    # Since we can't instantiate real connection, we'll simulate the condition
    # The key is that update_can_self_select is True for MariaDB >= 10.3.2
    return {
        'mariadb_10_3_2': True,  # This would be computed as (mysql_is_mariadb and mysql_version >= (10, 3, 2))
        'mysql_8_0_0': False     # MySQL doesn't have this feature
    }


def probe_10_delete_compiler_inheritance():
    """
    PRESERVE: SQLDeleteCompiler inherits from both compiler.SQLDeleteCompiler and SQLCompiler
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql import compiler as base_compiler
    
    bases = SQLDeleteCompiler.__bases__
    has_base_sqldelete = any('SQLDeleteCompiler' in str(base) for base in bases)
    has_sqlcompiler = any('SQLCompiler' in str(base) for base in bases)
    return {'has_base_sqldelete': has_base_sqldelete, 'has_sqlcompiler': has_sqlcompiler}


def probe_11_as_subquery_condition_method():
    """
    PRESERVE: as_subquery_condition method exists and follows expected pattern
    """
    from django.db.backends.mysql.compiler import SQLCompiler
    
    # Check the method exists and has expected signature
    method = getattr(SQLCompiler, 'as_subquery_condition', None)
    return {'method_exists': method is not None, 'is_callable': callable(method) if method else False}


def probe_12_get_from_clause_called():
    """
    O01: For simple delete, get_from_clause should be called and contribute to SQL
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
            self.get_from_clause = lambda: (['FROM `test_table`'], [])
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    # We need to see if get_from_clause is used in the SQL generation
    # Since we can't patch, we'll check if the method exists and is accessible
    return {'get_from_clause_exists': hasattr(query, 'get_from_clause')}


def probe_13_where_clause_absence():
    """
    O01: When no WHERE clause, SQL should not contain WHERE
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return 'WHERE' not in sql


def probe_14_join_absence():
    """
    O01: When no joins, SQL should not contain multiple table references
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    # Simple delete should reference only one table
    table_count = sql.count('test_table')
    return {'table_references': table_count, 'sql': sql}


def probe_15_delete_from_syntax():
    """
    O01: Should use DELETE table FROM table syntax for MySQL
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    # MySQL specific syntax is "DELETE ... FROM ..."
    return sql.startswith('DELETE ') and ' FROM ' in sql


def probe_16_quote_name_unless_alias_used():
    """
    O01: Should use quote_name_unless_alias for table name
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
        ops = type('Ops', (), {'quote_name': lambda self, name: f'`{name}`'})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    # Check if quote_name_unless_alias method exists and is used
    return {'has_quote_method': hasattr(compiler, 'quote_name_unless_alias')}


def probe_17_compile_where_called():
    """
    O02: When WHERE clause exists, compile method should be called
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = "id > 5"
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    # Check if compile method exists
    return {'has_compile_method': hasattr(compiler, 'compile')}


def probe_18_empty_alias_refcount():
    """
    O01: With empty alias_refcount, should produce simple delete
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {}
            self.alias_map = {}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return len(sql.split())  # Return length as proxy for complexity


def probe_19_single_alias_refcount():
    """
    O01: With single alias in refcount, should produce simple delete
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': True})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {'test_table': 1}
            self.alias_map = {'test_table': {}}
            self.where = None
            self.get_initial_alias = lambda: 'test_table'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return {'alias_count': len(query.alias_refcount), 'sql': sql}


def probe_20_multiple_aliases():
    """
    O02: With multiple aliases, should produce multi-table delete syntax
    """
    from django.db.backends.mysql.compiler import SQLDeleteCompiler
    from django.db.models.sql.subqueries import DeleteQuery
    
    class MockConnection:
        features = type('Features', (), {'update_can_self_select': False, 'single_alias': False})()
    
    class MockQuery(DeleteQuery):
        def __init__(self):
            super().__init__(None)
            self.alias_refcount = {'t1': 1, 't2': 1}
            self.alias_map = {'t1': {}, 't2': {}}
            self.where = None
            self.get_initial_alias = lambda: 't1'
    
    query = MockQuery()
    compiler = SQLDeleteCompiler(query, MockConnection(), None)
    
    sql, params = compiler.as_sql()
    return {'alias_count': len(query.alias_refcount), 'sql_contains_from': 'FROM' in sql}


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
