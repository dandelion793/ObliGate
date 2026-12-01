import os
import sys
import tempfile
import django
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.test.utils import get_runner


def setup_django():
    if not settings.configured:
        # Configure Django settings minimally
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()


def probe_01_exclude_filtered_relation():
    """
    O03: The exclude() method on QuerySet with annotated FilteredRelation should work without raising FieldError for the annotation name.
    Reproduces the exact scenario from the change request: using exclude on queryset with annotated FilteredRelation.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # This is the failing scenario from the change request
    # Using exclude with annotated FilteredRelation
    from django.db.models.expressions import FilteredRelation
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__iexact='poem by alice')),
    ).exclude(book_alice__isnull=False)
    
    return list(result)


def probe_02_filter_filtered_relation():
    """
    PRESERVE: Existing filter() operations with annotated FilteredRelation must continue to work as before.
    Reproduces the working scenario from the change request that should continue to work.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # This is the working scenario from the change request
    from django.db.models.expressions import FilteredRelation
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__iexact='poem by alice')),
    ).filter(book_alice__isnull=False)
    
    return list(result)


def probe_03_exclude_regular_field():
    """
    PRESERVE: The behavior of exclude() with regular field lookups (not FilteredRelation annotations) must be preserved.
    Tests exclude with a regular field lookup to ensure it still works.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # Exclude with regular field lookup
    result = Author.objects.exclude(name="Author 1")
    
    return list(result)


def probe_04_exclude_with_q_object():
    """
    O03: The exclude() method on QuerySet with annotated FilteredRelation should work without raising FieldError for the annotation name.
    Tests exclude with Q object containing the FilteredRelation annotation.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # Exclude with Q object containing FilteredRelation annotation
    from django.db.models.expressions import FilteredRelation
    from django.db.models import Q
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__iexact='poem by alice')),
    ).exclude(Q(book_alice__isnull=False))
    
    return list(result)


def probe_05_exclude_multiple_conditions():
    """
    O03: The exclude() method on QuerySet with annotated FilteredRelation should work without raising FieldError for the annotation name.
    Tests exclude with multiple conditions including FilteredRelation annotation.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # Exclude with multiple conditions including FilteredRelation annotation
    from django.db.models.expressions import FilteredRelation
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__iexact='poem by alice')),
    ).exclude(book_alice__isnull=False, name="Author 1")
    
    return list(result)


def probe_06_filter_with_different_condition():
    """
    PRESERVE: Existing filter() operations with annotated FilteredRelation must continue to work as before.
    Tests filter with a different condition to ensure general FilteredRelation functionality is preserved.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # Filter with different condition
    from django.db.models.expressions import FilteredRelation
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__icontains='poem')),
    ).filter(book_alice__isnull=False)
    
    return list(result)


def probe_07_exclude_with_isnull_true():
    """
    O03: The exclude() method on QuerySet with annotated FilteredRelation should work without raising FieldError for the annotation name.
    Tests exclude with isnull=True condition on FilteredRelation annotation.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # Exclude with isnull=True condition
    from django.db.models.expressions import FilteredRelation
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__iexact='poem by alice')),
    ).exclude(book_alice__isnull=True)
    
    return list(result)


def probe_08_exclude_with_complex_condition():
    """
    O03: The exclude() method on QuerySet with annotated FilteredRelation should work without raising FieldError for the annotation name.
    Tests exclude with a more complex condition involving FilteredRelation annotation.
    """
    setup_django()
    
    # Define minimal models needed for the test
    class Book(models.Model):
        title = models.CharField(max_length=100)
        author = models.ForeignKey('Author', on_delete=models.CASCADE, related_name='books')
        
        class Meta:
            app_label = 'test_app'
    
    class Author(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test_app'
    
    # Create tables
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Author)
        schema_editor.create_model(Book)
    
    # Create test data
    author1 = Author.objects.create(name="Author 1")
    author2 = Author.objects.create(name="Author 2")
    Book.objects.create(title="Poem by Alice", author=author1)
    Book.objects.create(title="Other book", author=author2)
    
    # Exclude with complex condition
    from django.db.models.expressions import FilteredRelation
    from django.db.models import Q
    result = Author.objects.annotate(
        book_alice=FilteredRelation('books', condition=Q(books__title__iexact='poem by alice')),
    ).exclude(Q(book_alice__isnull=False) | Q(name="Author 2"))
    
    return list(result)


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
