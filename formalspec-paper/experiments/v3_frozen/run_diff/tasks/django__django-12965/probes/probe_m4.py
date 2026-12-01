import django
from django.conf import settings
from django.db import models, connection
from django.db.models import Q
from django.test import TestCase


def probe_01_simple_delete_sql():
    """O01: Check SQL generated for Model.objects.all().delete() on MySQL backend"""
    # Configure minimal Django settings for MySQL-like behavior
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    # Create a simple model
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Get the delete query compiler and generate SQL
    qs = TestModel.objects.all()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    # Force MySQL features to trigger the relevant code path
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    
    # Mock the connection features for testing
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_02_filtered_delete_sql():
    """O02: Check SQL generated for Model.objects.filter(...).delete()"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField()
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.filter(age__gt=18)
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_03_single_alias_detection():
    """O03: Check single_alias property behavior for simple delete queries"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.all()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        return compiler.single_alias
    finally:
        connection.features = original_features


def probe_04_complex_delete_with_join():
    """O02: Check SQL for delete with joins (should still use subquery)"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey(Author, on_delete=models.CASCADE)
        
        class Meta:
            app_label = 'test_app'
    
    # This creates a join in the query
    qs = Book.objects.filter(author__name__startswith='A')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_05_empty_queryset_delete():
    """PRESERVE: Check behavior for empty queryset delete"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Empty queryset
    qs = TestModel.objects.none()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    compiler = query.get_compiler(using='default')
    sql, params = compiler.as_sql()
    return sql


def probe_06_delete_with_where_clause():
    """O02: Check SQL for delete with WHERE clause but no joins"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        active = models.BooleanField(default=True)
        
        class Meta:
            app_label = 'test_app'
    
    # Simple WHERE clause
    qs = TestModel.objects.filter(active=True)
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_07_delete_with_order_by():
    """PRESERVE: Check behavior for delete with order_by (should not affect SQL generation)"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.order_by('name')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    compiler = query.get_compiler(using='default')
    sql, params = compiler.as_sql()
    return sql


def probe_08_delete_with_distinct():
    """PRESERVE: Check behavior for delete with distinct()"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.distinct()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    compiler = query.get_compiler(using='default')
    sql, params = compiler.as_sql()
    return sql


def probe_09_mysql_update_can_self_select_false():
    """O01 [A vs B vs C vs D]: Check behavior when update_can_self_select is False"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.all()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    # Mock MySQL features to force update_can_self_select = False
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    
    # Override the property to simulate older MySQL/MariaDB
    original_update_can_self_select = features.update_can_self_select
    features.update_can_self_select = False
    
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        features.update_can_self_select = original_update_can_self_select
        connection.features = original_features


def probe_10_mysql_update_can_self_select_true():
    """O01 [A vs B vs C vs D]: Check behavior when update_can_self_select is True"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.all()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    
    # Override the property to simulate newer MySQL/MariaDB
    original_update_can_self_select = features.update_can_self_select
    features.update_can_self_select = True
    
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        features.update_can_self_select = original_update_can_self_select
        connection.features = original_features


def probe_11_delete_with_multiple_tables():
    """O02 [A vs B vs C vs D]: Check behavior for delete involving multiple tables"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey(Author, on_delete=models.CASCADE)
        
        class Meta:
            app_label = 'test_app'
    
    # This should create multiple aliases
    qs = Book.objects.select_related('author').filter(author__name__icontains='test')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_12_delete_with_no_where_and_no_joins():
    """O01 [A vs B vs C vs D]: Check the core case - simple all() delete"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.all()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        # Return whether it's simple DELETE FROM or has WHERE IN subquery
        return 'WHERE' in sql and 'IN (' in sql
    finally:
        connection.features = original_features


def probe_13_delete_with_extra_where():
    """O02 [A vs B vs C vs D]: Check delete with extra() where clause"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Add extra WHERE condition
    qs = TestModel.objects.extra(where=["name LIKE %s"], params=['%test%'])
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_14_delete_with_q_object():
    """O02 [A vs B vs C vs D]: Check delete with complex Q object"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        active = models.BooleanField(default=True)
        
        class Meta:
            app_label = 'test_app'
    
    # Complex Q object
    qs = TestModel.objects.filter(Q(active=True) | Q(name__isnull=False))
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_15_delete_with_values_list():
    """PRESERVE: Check behavior for delete after values_list()"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # This should raise an error - values_list() returns a ValuesListQuerySet
    try:
        qs = TestModel.objects.values_list('id', flat=True)
        query = qs.query.clone()
        query.__class__ = models.sql.DeleteQuery
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    except Exception as e:
        return type(e).__name__


def probe_16_delete_with_only():
    """PRESERVE: Check behavior for delete after only()"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        description = models.TextField()
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.only('name')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    compiler = query.get_compiler(using='default')
    sql, params = compiler.as_sql()
    return sql


def probe_17_delete_with_defer():
    """PRESERVE: Check behavior for delete after defer()"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        description = models.TextField()
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.defer('description')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    compiler = query.get_compiler(using='default')
    sql, params = compiler.as_sql()
    return sql


def probe_18_delete_with_select_related():
    """O02 [A vs B vs C vs D]: Check delete with select_related on foreign key"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey(Author, on_delete=models.CASCADE)
        
        class Meta:
            app_label = 'test_app'
    
    # This should create a join
    qs = Book.objects.select_related('author')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        return sql
    finally:
        connection.features = original_features


def probe_19_delete_with_prefetch_related():
    """PRESERVE: Check behavior for delete with prefetch_related()"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey(Author, on_delete=models.CASCADE)
        
        class Meta:
            app_label = 'test_app'
    
    # prefetch_related doesn't affect the DELETE query itself
    qs = Book.objects.prefetch_related('author')
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    compiler = query.get_compiler(using='default')
    sql, params = compiler.as_sql()
    return sql


def probe_20_delete_with_raw_sql_subquery():
    """O05: Check performance characteristic restoration - this tests the SQL pattern"""
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.mysql',
                    'NAME': 'test',
                    'USER': 'test',
                    'PASSWORD': 'test',
                    'HOST': 'localhost',
                    'PORT': '3306',
                }
            },
            INSTALLED_APPS=['django.contrib.contenttypes'],
            SECRET_KEY='test',
        )
        django.setup()
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    qs = TestModel.objects.all()
    query = qs.query.clone()
    query.__class__ = models.sql.DeleteQuery
    
    from django.db.backends.mysql.features import DatabaseFeatures
    features = DatabaseFeatures(connection)
    original_features = connection.features
    connection.features = features
    
    try:
        compiler = query.get_compiler(using='default')
        sql, params = compiler.as_sql()
        # Check if it's the efficient form (no subquery) or inefficient form (with subquery)
        if 'DELETE FROM' in sql and 'WHERE' not in sql:
            return 'efficient'
        elif 'DELETE FROM' in sql and 'WHERE' in sql and 'IN (' in sql:
            return 'inefficient'
        else:
            return 'other'
    finally:
        connection.features = original_features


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
