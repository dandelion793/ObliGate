import sys
from unittest import mock

# Import inside functions to avoid early import errors
def probe_01_sliced_queryset_prefetch():
    """O01: Prefetch with sliced queryset should not raise TypeError when used with prefetch_related()"""
    from django.db.models import Prefetch
    from django.test import TestCase
    from tests.prefetch_related.models import Book, Author
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author = Author.objects.create(name="Test Author", first_book=book)
    book.authors.add(author)
    
    # Try to create Prefetch with sliced queryset - should not raise TypeError
    try:
        prefetch = Prefetch("authors", queryset=Author.objects.all()[:2])
        return {"created": True, "is_sliced": hasattr(prefetch.queryset, 'query') and prefetch.queryset.query.is_sliced}
    except TypeError as e:
        return {"created": False, "error": str(e)}
    except Exception as e:
        return {"created": False, "other_error": str(e)}

def probe_02_non_sliced_queryset_preserve():
    """PRESERVE: Non-sliced Prefetch querysets must continue to work exactly as before"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author = Author.objects.create(name="Test Author", first_book=book)
    book.authors.add(author)
    
    # Try non-sliced Prefetch - should work normally
    try:
        prefetch = Prefetch("authors", queryset=Author.objects.filter(id=author.id))
        return {"non_sliced_works": True, "queryset_type": type(prefetch.queryset).__name__}
    except Exception as e:
        return {"non_sliced_works": False, "error": str(e)}

def probe_03_sliced_queryset_filter_validation():
    """O03: Existing validation that prevents filtering sliced querysets in regular QuerySet operations must remain unchanged"""
    from tests.prefetch_related.models import Author
    
    # Test regular QuerySet slicing and filtering (should still raise TypeError)
    try:
        qs = Author.objects.all()[:5]
        filtered_qs = qs.filter(name="test")  # This should fail with TypeError
        return {"regular_filter_works": True}
    except TypeError as e:
        if "Cannot filter a query once a slice has been taken" in str(e):
            return {"regular_filter_fails_correctly": True}
        else:
            return {"regular_filter_fails_wrong_message": str(e)}
    except Exception as e:
        return {"regular_filter_other_error": str(e)}

def probe_04_prefetch_related_with_sliced_queryset():
    """O01 [A vs B vs C vs D]: prefetch_related() with sliced Prefetch should not raise AssertionError"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author1 = Author.objects.create(name="Author 1", first_book=book)
    author2 = Author.objects.create(name="Author 2", first_book=book)
    book.authors.add(author1, author2)
    
    try:
        # This is the problematic pattern from the change request
        books = Book.objects.prefetch_related(
            Prefetch("authors", queryset=Author.objects.all()[:1])
        )
        # Force evaluation
        list(books)
        return {"prefetch_related_works": True}
    except AssertionError as e:
        if "Cannot filter a query once a slice has been taken" in str(e):
            return {"prefetch_related_fails_with_assertion": True}
        else:
            return {"prefetch_related_fails_other_assertion": str(e)}
    except TypeError as e:
        if "Cannot filter a query once a slice has been taken" in str(e):
            return {"prefetch_related_fails_with_typeerror": True}
        else:
            return {"prefetch_related_fails_other_typeerror": str(e)}
    except Exception as e:
        return {"prefetch_related_other_error": str(e)}

def probe_05_prefetch_to_attr_with_slice():
    """O05: Prefetch.get_current_queryset should return original sliced queryset when called at appropriate level"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author = Author.objects.create(name="Test Author", first_book=book)
    book.authors.add(author)
    
    try:
        prefetch = Prefetch("authors", queryset=Author.objects.all()[:3], to_attr="example_authors")
        # Check if the prefetch object has the sliced queryset
        if hasattr(prefetch, 'queryset') and prefetch.queryset is not None:
            is_sliced = getattr(prefetch.queryset.query, 'is_sliced', False)
            low_mark = getattr(prefetch.queryset.query, 'low_mark', None)
            high_mark = getattr(prefetch.queryset.query, 'high_mark', None)
            return {
                "has_queryset": True,
                "is_sliced": is_sliced,
                "low_mark": low_mark,
                "high_mark": high_mark
            }
        else:
            return {"has_queryset": False}
    except Exception as e:
        return {"get_current_queryset_error": str(e)}

def probe_06_prefetch_queryset_validation():
    """O01 [B vs others]: Prefetch should validate queryset is QuerySet instance"""
    from django.db.models import Prefetch
    
    try:
        # Try with invalid queryset type
        prefetch = Prefetch("authors", queryset="invalid")
        return {"validation_skipped": True}
    except ValueError as e:
        if "Prefetch queryset must be a QuerySet instance" in str(e):
            return {"validation_works": True}
        else:
            return {"validation_wrong_message": str(e)}
    except Exception as e:
        return {"validation_other_error": str(e)}

def probe_07_prefetch_related_objects_with_slice():
    """O04: prefetch_related_objects function should handle sliced querysets appropriately"""
    from django.db.models import Prefetch
    from django.test import TestCase
    from tests.prefetch_related.models import Book, Author
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author1 = Author.objects.create(name="Author 1", first_book=book)
    author2 = Author.objects.create(name="Author 2", first_book=book)
    book.authors.add(author1, author2)
    
    try:
        # Get book instance and try prefetch_related_objects with sliced Prefetch
        book_instance = Book.objects.get(id=book.id)
        from django.db.models.query import prefetch_related_objects
        prefetch_related_objects([book_instance], Prefetch("authors", queryset=Author.objects.all()[:1]))
        return {"prefetch_related_objects_works": True}
    except Exception as e:
        return {"prefetch_related_objects_error": str(e)}

def probe_08_sliced_queryset_limits_preserved():
    """O04 [A vs B vs D]: sliced queryset limits should be preserved during prefetching"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    
    # Create multiple authors to test slicing behavior
    book = Book.objects.create(title="Test Book")
    for i in range(5):
        author = Author.objects.create(name=f"Author {i}", first_book=book)
        book.authors.add(author)
    
    try:
        # Use sliced queryset with specific limits
        prefetch = Prefetch("authors", queryset=Author.objects.all()[1:3])
        # Check the limits on the prefetch queryset
        if hasattr(prefetch.queryset, 'query'):
            low_mark = getattr(prefetch.queryset.query, 'low_mark', None)
            high_mark = getattr(prefetch.queryset.query, 'high_mark', None)
            return {
                "low_mark": low_mark,
                "high_mark": high_mark,
                "slice_range": f"{low_mark}:{high_mark}"
            }
        else:
            return {"no_query_attribute": True}
    except Exception as e:
        return {"limits_check_error": str(e)}

def probe_09_prefetch_equality_with_slice():
    """PRESERVE: Prefetch equality should work with sliced querysets"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        # Create two identical sliced Prefetch objects
        prefetch1 = Prefetch("authors", queryset=Author.objects.all()[:2])
        prefetch2 = Prefetch("authors", queryset=Author.objects.all()[:2])
        
        # Check equality
        equal = prefetch1 == prefetch2
        not_equal = prefetch1 != Prefetch("books", queryset=Author.objects.all()[:2])
        
        return {
            "equal": equal,
            "not_equal": not_equal,
            "same_type": type(prefetch1.queryset) == type(prefetch2.queryset)
        }
    except Exception as e:
        return {"equality_error": str(e)}

def probe_10_prefetch_with_empty_slice():
    """O01 [A vs B vs C vs D]: Prefetch with empty slice (e.g., [:0]) should be handled gracefully"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        # Empty slice
        prefetch = Prefetch("authors", queryset=Author.objects.all()[:0])
        is_sliced = getattr(prefetch.queryset.query, 'is_sliced', False)
        low_mark = getattr(prefetch.queryset.query, 'low_mark', None)
        high_mark = getattr(prefetch.queryset.query, 'high_mark', None)
        return {
            "empty_slice_created": True,
            "is_sliced": is_sliced,
            "low_mark": low_mark,
            "high_mark": high_mark
        }
    except Exception as e:
        return {"empty_slice_error": str(e)}

def probe_11_prefetch_with_negative_slice():
    """O01 [A vs B vs C vs D]: Prefetch with negative slice (e.g., [-3:]) should be handled"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        # Negative slice - this may behave differently across patches
        prefetch = Prefetch("authors", queryset=Author.objects.all()[-2:])
        is_sliced = getattr(prefetch.queryset.query, 'is_sliced', False)
        low_mark = getattr(prefetch.queryset.query, 'low_mark', None)
        high_mark = getattr(prefetch.queryset.query, 'high_mark', None)
        return {
            "negative_slice_created": True,
            "is_sliced": is_sliced,
            "low_mark": low_mark,
            "high_mark": high_mark
        }
    except Exception as e:
        return {"negative_slice_error": str(e)}

def probe_12_prefetch_queryset_chaining():
    """PRESERVE: Prefetch with chained queryset operations should work"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        # Chain multiple operations before slicing
        queryset = Author.objects.filter(name__startswith="A").order_by("name")[:2]
        prefetch = Prefetch("authors", queryset=queryset)
        return {
            "chained_queryset_works": True,
            "queryset_type": type(prefetch.queryset).__name__
        }
    except Exception as e:
        return {"chained_queryset_error": str(e)}

def probe_13_prefetch_with_to_attr_and_slice():
    """O05 [B vs others]: get_current_queryset should return original sliced queryset when to_attr is used"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author = Author.objects.create(name="Test Author", first_book=book)
    book.authors.add(author)
    
    try:
        prefetch = Prefetch("authors", queryset=Author.objects.all()[:2], to_attr="limited_authors")
        # Check if the sliced queryset is preserved
        if hasattr(prefetch, 'queryset') and prefetch.queryset is not None:
            is_sliced = getattr(prefetch.queryset.query, 'is_sliced', False)
            return {"to_attr_sliced_preserved": is_sliced}
        else:
            return {"to_attr_no_queryset": True}
    except Exception as e:
        return {"to_attr_error": str(e)}

def probe_14_prefetch_related_with_multiple_slices():
    """O04 [A vs B vs D]: Multiple sliced Prefetch objects should be handled correctly"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author, Reader
    
    # Create minimal test data
    book = Book.objects.create(title="Test Book")
    author = Author.objects.create(name="Test Author", first_book=book)
    reader = Reader.objects.create(name="Test Reader")
    book.authors.add(author)
    reader.books_read.add(book)
    
    try:
        # Multiple sliced Prefetch objects
        books = Book.objects.prefetch_related(
            Prefetch("authors", queryset=Author.objects.all()[:1]),
            Prefetch("read_by", queryset=Reader.objects.all()[:1])
        )
        list(books)  # Force evaluation
        return {"multiple_slices_work": True}
    except Exception as e:
        return {"multiple_slices_error": str(e)}

def probe_15_prefetch_with_sliced_queryset_and_filter():
    """O01 [C vs others]: Prefetch with sliced queryset that also has filters should work"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        # Sliced queryset with additional filter
        queryset = Author.objects.filter(name__icontains="test")[:2]
        prefetch = Prefetch("authors", queryset=queryset)
        return {
            "sliced_filtered_queryset_created": True,
            "queryset_has_filters": len(queryset.query.where.children) > 0 if hasattr(queryset.query, 'where') else False
        }
    except Exception as e:
        return {"sliced_filtered_error": str(e)}

def probe_16_prefetch_queryset_clear_limits_behavior():
    """O04 [A vs B vs D]: Behavior of clear_limits() and set_limits() calls"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        prefetch = Prefetch("authors", queryset=Author.objects.all()[:3])
        if hasattr(prefetch.queryset, 'query'):
            query = prefetch.queryset.query
            # Check if clear_limits would be called in patch A
            has_clear_limits = hasattr(query, 'clear_limits')
            has_set_limits = hasattr(query, 'set_limits')
            return {
                "has_clear_limits": has_clear_limits,
                "has_set_limits": has_set_limits,
                "original_low_mark": getattr(query, 'low_mark', None),
                "original_high_mark": getattr(query, 'high_mark', None)
            }
        else:
            return {"no_query_object": True}
    except Exception as e:
        return {"limits_behavior_error": str(e)}

def probe_17_prefetch_with_none_queryset():
    """PRESERVE: Prefetch without queryset parameter should work as before"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book
    
    try:
        prefetch = Prefetch("authors")
        return {
            "none_queryset_works": True,
            "queryset_is_none": prefetch.queryset is None
        }
    except Exception as e:
        return {"none_queryset_error": str(e)}

def probe_18_prefetch_invalid_queryset_types():
    """O01 [B vs others]: Prefetch should reject invalid queryset types"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    
    try:
        # Try with list instead of QuerySet
        prefetch = Prefetch("authors", queryset=list(Author.objects.all()))
        return {"list_queryset_accepted": True}
    except ValueError as e:
        if "Prefetch queryset must be a QuerySet instance" in str(e):
            return {"list_queryset_rejected": True}
        else:
            return {"list_queryset_wrong_message": str(e)}
    except Exception as e:
        return {"list_queryset_other_error": str(e)}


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
