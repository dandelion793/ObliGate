import sys
import django
from django.db import models
from django.db.models import Count, Q, F
from django.test import TestCase
from django.test.utils import override_settings
from django.db.models.sql.compiler import SQLCompiler
from django.db.models.sql.query import Query
from django.db import connection


def probe_01_meta_ordering_with_aggregation():
    """
    O01: get_group_by should not include Meta.ordering fields in GROUP BY when query has aggregation
    Test case: Model with Meta.ordering, then annotate() which triggers aggregation
    """
    # Create a minimal model-like structure to avoid full Django setup
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    # Simulate a query with aggregation (group_by set to True or list)
    query = Query(MockModelWithOrdering)
    query.group_by = True  # indicates aggregation is present

    # Mock compiler with minimal setup
    compiler = SQLCompiler(query, connection, 'default')
    
    # We need to simulate select and order_by that would be generated
    # For simplicity, use empty select and order_by - the key is group_by presence and meta ordering
    select = []
    order_by = []  # No explicit order_by, so meta ordering would be used
    
    # Call get_group_by and observe result
    try:
        result = compiler.get_group_by(select, order_by)
        # Return length and whether any 'name' appears in SQL strings
        name_in_group_by = any('name' in sql.lower() for sql, _ in result)
        return {'length': len(result), 'contains_name': name_in_group_by, 'result': result}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_02_explicit_order_by_included():
    """
    O02: get_group_by should continue to include explicit .order_by() fields in GROUP BY when not references to select
    Test case: Query with explicit order_by on field not in select clause
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['created']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = True
    query.order_by = ['name']  # explicit order_by, not from meta

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = [  # simulate what get_order_by would return
        (F('name'), ('"name"', (), False))
    ]

    try:
        result = compiler.get_group_by(select, order_by)
        name_in_group_by = any('name' in sql.lower() for sql, _ in result)
        return {'length': len(result), 'contains_name': name_in_group_by, 'result': result}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_03_no_meta_ordering_preserved():
    """
    PRESERVE: get_group_by should preserve existing behavior for queries without Meta.ordering
    Test case: Model without any ordering defined
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = []

    class MockModelNoOrdering:
        _meta = MockMeta()

    query = Query(MockModelNoOrdering)
    query.group_by = True

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        return {'length': len(result), 'result': result}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_04_no_aggregation_preserved():
    """
    PRESERVE: get_group_by should preserve existing behavior for queries without aggregation (no GROUP BY)
    Test case: query.group_by is None
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = None  # no aggregation

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        return {'length': len(result), 'result': result, 'is_empty': len(result) == 0}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_05_meta_ordering_with_values_aggregation():
    """
    O01: get_group_by should not include Meta.ordering fields when using values() + annotate()
    Test case: values('id').annotate(Count('name')) on model with Meta.ordering=['name']
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = ['id']  # from values('id')

    compiler = SQLCompiler(query, connection, 'default')
    # Simulate select from values('id')
    select = [(F('id'), ('"id"', (), None))]
    # order_by would be meta ordering but we're testing group_by behavior
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        name_in_group_by = any('name' in sql.lower() for sql, _ in result)
        id_in_group_by = any('id' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_name': name_in_group_by,
            'contains_id': id_in_group_by,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_06_explicit_order_by_with_select_ref():
    """
    O02: get_group_by should NOT include explicit .order_by() fields when they are references to select clause
    Test case: order_by on annotation that's in select
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = True
    query.annotation_select = {'count_name': Count('name')}

    compiler = SQLCompiler(query, connection, 'default')
    select = [(Count('name'), ('COUNT("name")', (), 'count_name'))]
    # order_by referencing the annotation (should be is_ref=True)
    order_by = [(F('count_name'), ('"count_name"', (), True))]

    try:
        result = compiler.get_group_by(select, order_by)
        count_name_in_group_by = any('count_name' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_count_name': count_name_in_group_by,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_07_meta_ordering_with_having_clause():
    """
    O01: get_group_by should not include Meta.ordering fields even when having clause exists
    Test case: Model with Meta.ordering and having clause with aggregation
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['status']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = True

    # Mock compiler with having clause
    compiler = SQLCompiler(query, connection, 'default')
    # Set up a mock having clause - in real code this would be set in pre_sql_setup
    # We'll simulate by patching the compiler's having attribute
    compiler.having = None  # default is None, but let's ensure it's not interfering

    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        status_in_group_by = any('status' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_status': status_in_group_by,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_08_empty_meta_ordering():
    """
    O03: PRESERVE behavior for queries with empty Meta.ordering
    Test case: Meta.ordering = [] (empty list)
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = []

    class MockModelEmptyOrdering:
        _meta = MockMeta()

    query = Query(MockModelEmptyOrdering)
    query.group_by = True

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        return {'length': len(result), 'result': result, 'is_empty': len(result) == 0}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_09_meta_ordering_with_multiple_fields():
    """
    O01: get_group_by should not include any Meta.ordering fields (multiple) in GROUP BY with aggregation
    Test case: Meta.ordering = ['name', 'created', '-updated']
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name', 'created', '-updated']

    class MockModelMultiOrdering:
        _meta = MockMeta()

    query = Query(MockModelMultiOrdering)
    query.group_by = True

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        fields_in_group_by = [
            any('name' in sql.lower() for sql, _ in result),
            any('created' in sql.lower() for sql, _ in result),
            any('updated' in sql.lower() for sql, _ in result)
        ]
        return {
            'length': len(result),
            'contains_name': fields_in_group_by[0],
            'contains_created': fields_in_group_by[1],
            'contains_updated': fields_in_group_by[2],
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_10_explicit_order_by_with_joins():
    """
    O02: get_group_by should include explicit .order_by() fields that involve joins (not select refs)
    Test case: order_by on related field like 'author__name'
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = True
    query.order_by = ['author__name']

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    # Simulate order_by with join field
    order_by = [(F('author__name'), ('"author"."name"', (), False))]

    try:
        result = compiler.get_group_by(select, order_by)
        author_name_in_group_by = any('author' in sql.lower() and 'name' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_author_name': author_name_in_group_by,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_11_meta_ordering_with_distinct():
    """
    PRESERVE: get_group_by behavior with distinct should be unchanged by this change
    Test case: Query with distinct=True and Meta.ordering
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['title']

    class MockModelWithTitleOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithTitleOrdering)
    query.group_by = True
    query.distinct = True

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        title_in_group_by = any('title' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_title': title_in_group_by,
            'distinct': query.distinct,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_12_meta_ordering_with_extra_select():
    """
    O01: get_group_by should not include Meta.ordering fields even when extra select is present
    Test case: extra() with additional columns and Meta.ordering
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['score']

    class MockModelWithScoreOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithScoreOrdering)
    query.group_by = True
    query.extra_select = {'upper_name': ('UPPER("name")', [])}

    compiler = SQLCompiler(query, connection, 'default')
    # Simulate select with extra
    select = [(RawSQL('UPPER("name")', []), ('UPPER("name")', [], 'upper_name'))]
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        score_in_group_by = any('score' in sql.lower() for sql, _ in result)
        upper_name_in_group_by = any('upper' in sql.lower() and 'name' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_score': score_in_group_by,
            'contains_upper_name': upper_name_in_group_by,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_13_no_ordering_at_all():
    """
    PRESERVE: get_group_by behavior when model has no ordering attribute at all
    Test case: Model._meta has no 'ordering' attribute
    """
    class MockModel:
        pass

    class MockMeta:
        pass  # no ordering attribute

    class MockModelNoOrderingAttr:
        _meta = MockMeta()

    query = Query(MockModelNoOrderingAttr)
    query.group_by = True

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    order_by = []

    try:
        result = compiler.get_group_by(select, order_by)
        return {'length': len(result), 'result': result}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_14_meta_ordering_with_annotation_in_select():
    """
    O02: get_group_by should include explicit order_by on annotations that are in select
    Test case: annotate(count=Count('id')).order_by('count') where count is in select
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = True
    query.annotation_select = {'count': Count('id')}

    compiler = SQLCompiler(query, connection, 'default')
    select = [(Count('id'), ('COUNT("id")', (), 'count'))]
    # order_by on annotation that's in select (should be is_ref=True)
    order_by = [(F('count'), ('"count"', (), True))]

    try:
        result = compiler.get_group_by(select, order_by)
        count_in_group_by = any('count' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_count': count_in_group_by,
            'result': result
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


def probe_15_meta_ordering_with_rawsql_order_by():
    """
    O02: get_group_by should include explicit RawSQL order_by fields (not select refs)
    Test case: order_by with RawSQL expression
    """
    class MockModel:
        pass

    class MockMeta:
        ordering = ['name']

    class MockModelWithOrdering:
        _meta = MockMeta()

    query = Query(MockModelWithOrdering)
    query.group_by = True

    compiler = SQLCompiler(query, connection, 'default')
    select = []
    # RawSQL order_by (not a reference to select)
    order_by = [(RawSQL('LENGTH("name")', []), ('LENGTH("name")', (), False))]

    try:
        result = compiler.get_group_by(select, order_by)
        length_in_group_by = any('length' in sql.lower() and 'name' in sql.lower() for sql, _ in result)
        return {
            'length': len(result),
            'contains_length_name': length_in_group_by,
            'result': result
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
