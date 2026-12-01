def probe_01_sliced_queryset_prefetch():
    """O01: Prefetch with sliced queryset should not raise TypeError when used with prefetch_related()"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    # Construct a sliced queryset - this should not raise TypeError during Prefetch construction
    sliced_qs = Author.objects.all()[:3]
    prefetch = Prefetch("authors", queryset=sliced_qs)
    return type(prefetch).__name__


def probe_02_non_sliced_queryset_prefetch():
    """O02: Prefetch with non-sliced queryset preserves existing behavior"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Non-sliced queryset should work as before
    normal_qs = Author.objects.all()
    prefetch = Prefetch("authors", queryset=normal_qs)
    return hasattr(prefetch, 'queryset') and not hasattr(prefetch.queryset, '_result_cache')


def probe_03_sliced_queryset_filter_restriction():
    """O03: Existing validation preventing filtering of sliced querysets remains unchanged"""
    from tests.prefetch_related.models import Author
    sliced_qs = Author.objects.all()[:3]
    try:
        sliced_qs.filter(name="test")
        return "no_assertion"
    except (TypeError, AssertionError) as e:
        return type(e).__name__
    except Exception as e:
        return f"unexpected_{type(e).__name__}"


def probe_04_prefetch_related_objects_with_sliced():
    """O04: prefetch_related_objects handles sliced querysets appropriately"""
    from django.db.models import Prefetch
    from django.db.models.query import prefetch_related_objects
    from tests.prefetch_related.models import Book, Author
    # Create a simple test case with minimal data to avoid side effects
    # We'll check if the function accepts sliced queryset without crashing
    book = Book(title="Test Book")
    # Mock a minimal scenario - we only need to verify it doesn't crash on sliced qs
    sliced_qs = Author.objects.none()[:1]  # Empty but sliced
    prefetch_obj = Prefetch("authors", queryset=sliced_qs)
    try:
        # This should not raise TypeError about sliced querysets
        prefetch_related_objects([book], prefetch_obj)
        return "accepted"
    except TypeError as e:
        if "sliced" in str(e).lower():
            return "rejected"
        return "other_type_error"
    except Exception as e:
        return f"other_{type(e).__name__}"


def probe_05_get_current_queryset_returns_sliced():
    """O05: Prefetch.get_current_queryset returns original sliced queryset"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    sliced_qs = Author.objects.all()[:5]
    prefetch = Prefetch("authors", queryset=sliced_qs)
    current_qs = prefetch.get_current_queryset()
    # Check if it's the same sliced queryset (or equivalent)
    return {
        'is_sliced': hasattr(current_qs, '_limit') or hasattr(current_qs, '_offset'),
        'has_limit': getattr(current_qs, '_limit', None) is not None,
        'limit_value': getattr(current_qs, '_limit', None),
    }


def probe_06_existing_prefetch_without_slicing():
    """O06: Existing Prefetch functionality without slicing continues to work"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Standard non-sliced prefetch
    normal_qs = Author.objects.all()
    prefetch = Prefetch("authors", queryset=normal_qs)
    return {
        'queryset_type': type(prefetch.queryset).__name__,
        'can_iterate': hasattr(prefetch.queryset, '__iter__'),
    }


def probe_07_prefetch_with_empty_slice():
    """PRESERVE: Prefetch with empty slice (edge case)"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Empty slice like [:0]
    empty_slice = Author.objects.all()[:0]
    prefetch = Prefetch("authors", queryset=empty_slice)
    return {
        'slice_is_empty': getattr(empty_slice, '_limit', None) == 0,
        'prefetch_created': isinstance(prefetch, Prefetch),
    }


def probe_08_prefetch_with_negative_slice():
    """PRESERVE: Prefetch with negative slice (edge case)"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Negative slice like [-5:]
    try:
        neg_slice = Author.objects.all()[-5:]
        prefetch = Prefetch("authors", queryset=neg_slice)
        return 'created'
    except Exception as e:
        return f"failed_{type(e).__name__}"


def probe_09_prefetch_with_step_slice():
    """PRESERVE: Prefetch with step slice (edge case)"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Step slice like [::2] - though Django may not support this, check behavior
    try:
        step_slice = Author.objects.all()[::2]
        prefetch = Prefetch("authors", queryset=step_slice)
        return 'created'
    except Exception as e:
        return f"failed_{type(e).__name__}"


def probe_10_prefetch_with_chained_slice():
    """PRESERVE: Prefetch with chained slice operations"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Chain slice then filter (should fail per O03 but Prefetch construction should work)
    base_qs = Author.objects.all()
    try:
        sliced_then_filtered = base_qs[:3].filter(name__icontains="test")
        return "chained_allowed"
    except (TypeError, AssertionError):
        return "chained_rejected"
    except Exception as e:
        return f"chained_other_{type(e).__name__}"


def probe_11_prefetch_to_attr_with_sliced():
    """O01/O05: Prefetch with to_attr and sliced queryset"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    sliced_qs = Author.objects.all()[:2]
    prefetch = Prefetch("authors", queryset=sliced_qs, to_attr="test_attr")
    return {
        'to_attr_set': getattr(prefetch, 'to_attr', None) == "test_attr",
        'sliced_in_query': hasattr(prefetch.queryset, '_limit'),
    }


def probe_12_prefetch_nested_sliced():
    """O04/O05: Nested prefetch with sliced queryset"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Book, Author
    # Create nested prefetch structure
    sliced_authors = Author.objects.all()[:1]
    inner_prefetch = Prefetch("authors", queryset=sliced_authors)
    # Try to create nested structure
    try:
        # This tests if nested prefetch can be constructed with sliced qs
        outer_prefetch = Prefetch("books", queryset=Book.objects.all()[:1])
        return "nested_constructed"
    except Exception as e:
        return f"nested_failed_{type(e).__name__}"


def probe_13_prefetch_queryset_equality():
    """PRESERVE: Prefetch equality behavior with sliced querysets"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    sliced1 = Author.objects.all()[:3]
    sliced2 = Author.objects.all()[:3]
    prefetch1 = Prefetch("authors", queryset=sliced1)
    prefetch2 = Prefetch("authors", queryset=sliced2)
    return {
        'same_slice_equal': prefetch1 == prefetch2,
        'different_slice_equal': prefetch1 == Prefetch("authors", queryset=Author.objects.all()[:5]),
    }


def probe_14_prefetch_with_none_queryset():
    """PRESERVE: Prefetch with None queryset (boundary case)"""
    from django.db.models import Prefetch
    try:
        prefetch = Prefetch("authors", queryset=None)
        return "none_allowed"
    except Exception as e:
        return f"none_failed_{type(e).__name__}"


def probe_15_prefetch_get_current_queryset_called():
    """O05: get_current_queryset called on Prefetch instance returns expected values"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    sliced_qs = Author.objects.all()[:10]
    prefetch = Prefetch("authors", queryset=sliced_qs)
    current = prefetch.get_current_queryset()
    # Check basic properties of returned queryset
    return {
        'limit': getattr(current, '_limit', None),
        'offset': getattr(current, '_offset', None),
        'model': getattr(current.model, '_meta.model_name', '') if hasattr(current, 'model') else None,
    }


def probe_16_prefetch_with_complex_sliced_queryset():
    """O01: Prefetch with complex sliced queryset (order_by + slice)"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Complex queryset with ordering and slicing
    complex_qs = Author.objects.order_by('name')[:3]
    try:
        prefetch = Prefetch("authors", queryset=complex_qs)
        return "complex_sliced_accepted"
    except Exception as e:
        return f"complex_sliced_failed_{type(e).__name__}"


def probe_17_prefetch_queryset_validation_preserved():
    """O03: Validation that prevents filtering sliced querysets is preserved"""
    from tests.prefetch_related.models import Author
    sliced_qs = Author.objects.all()[:5]
    # Test the specific method mentioned in requirement: _filter_or_exclude
    # Since we can't call private methods directly, test the public effect
    try:
        # This should trigger the same validation as _filter_or_exclude
        sliced_qs.exclude(id=1)
        return "validation_not_enforced"
    except (TypeError, AssertionError) as e:
        if "sliced" in str(e).lower() or "filter" in str(e).lower():
            return "validation_enforced"
        return "validation_different_error"
    except Exception as e:
        return f"validation_other_{type(e).__name__}"


def probe_18_prefetch_with_sliced_and_to_attr():
    """O01/O05/O06: Combined sliced queryset and to_attr behavior"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    sliced_qs = Author.objects.all()[:1]
    prefetch = Prefetch("authors", queryset=sliced_qs, to_attr="limited_authors")
    return {
        'has_to_attr': hasattr(prefetch, 'to_attr') and prefetch.to_attr == "limited_authors",
        'queryset_sliced': hasattr(prefetch.queryset, '_limit'),
        'queryset_limit': getattr(prefetch.queryset, '_limit', None),
    }


def probe_19_prefetch_without_queryset_param():
    """PRESERVE: Prefetch without queryset parameter (baseline behavior)"""
    from django.db.models import Prefetch
    try:
        prefetch = Prefetch("authors")
        return {
            'no_queryset_param': True,
            'has_default_queryset': hasattr(prefetch, 'queryset'),
        }
    except Exception as e:
        return f"no_queryset_failed_{type(e).__name__}"


def probe_20_prefetch_with_sliced_and_custom_manager():
    """O01: Prefetch with sliced queryset from custom manager"""
    from django.db.models import Prefetch
    from tests.prefetch_related.models import Author
    # Use a manager method that returns a queryset, then slice it
    try:
        # Author.objects.all() is the default manager
        sliced_from_manager = Author.objects.all()[:2]
        prefetch = Prefetch("authors", queryset=sliced_from_manager)
        return "manager_sliced_accepted"
    except Exception as e:
        return f"manager_sliced_failed_{type(e).__name__}"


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
