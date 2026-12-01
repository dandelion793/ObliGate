import pytest
import sys

def probe_01_test_dings_markers():
    """O01: TestDings.test_dings should have both 'foo' and 'bar' markers when inheriting from Foo and Bar"""
    # Build the test classes without metaclass (standard pytest behavior)
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    class TestDings(Foo, Bar):
        def test_dings(self):
            pass

    # Get the test item
    items = pytest.main(["--collect-only"], plugins=[])
    # Instead, use direct collection via pytest's internal API simulation
    # We'll create a minimal test collection equivalent
    try:
        # Try to get marks from the test method
        test_func = TestDings.test_dings
        # In pytest, marks are accessed via _pytestmark attribute or __dict__ inspection
        # But we need to simulate how pytest actually collects marks for classes
        # The key observation is what marks are present on the test function/class
        # We'll check the class-level pytestmark attribute as it would be resolved
        cls_marks = getattr(TestDings, "pytestmark", [])
        if hasattr(cls_marks, '__iter__') and not isinstance(cls_marks, (str, bytes)):
            mark_names = [getattr(m, 'name', str(m)) if hasattr(m, 'name') else str(m) for m in cls_marks]
        else:
            mark_names = []
        return sorted(mark_names)
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_02_foo_class_marker():
    """O02: Foo class should have 'foo' marker"""
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    marks = getattr(Foo, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        mark_names = [getattr(m, 'name', str(m)) for m in marks]
    else:
        mark_names = []
    return sorted(mark_names)

def probe_03_bar_class_marker():
    """O03: Bar class should have 'bar' marker"""
    class Base(object):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    marks = getattr(Bar, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        mark_names = [getattr(m, 'name', str(m)) for m in marks]
    else:
        mark_names = []
    return sorted(mark_names)

def probe_04_mro_order_foo_bar():
    """O04: When TestDings inherits from Foo, Bar, MRO should be TestDings -> Foo -> Bar -> Base -> object"""
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    class TestDings(Foo, Bar):
        pass

    mro_names = [cls.__name__ for cls in TestDings.__mro__]
    return mro_names

def probe_05_test_dings_direct_pytestmark():
    """O05: Direct pytestmark attribute on TestDings class (should be None/empty in standard case)"""
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    class TestDings(Foo, Bar):
        pass

    return getattr(TestDings, "pytestmark", None)

def probe_06_foo_pytestmark_content():
    """O06: Content of Foo.pytestmark (should contain foo marker)"""
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    marks = getattr(Foo, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        # Extract marker names
        names = []
        for m in marks:
            if hasattr(m, 'name'):
                names.append(m.name)
            else:
                names.append(str(m))
        return sorted(names)
    return []

def probe_07_bar_pytestmark_content():
    """O07: Content of Bar.pytestmark (should contain bar marker)"""
    class Base(object):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    marks = getattr(Bar, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        names = []
        for m in marks:
            if hasattr(m, 'name'):
                names.append(m.name)
            else:
                names.append(str(m))
        return sorted(names)
    return []

def probe_08_test_dings_mro_collected_marks():
    """O08: Marks collected by traversing MRO of TestDings (simulating proposed fix)"""
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    class TestDings(Foo, Bar):
        pass

    # Simulate MRO-based collection: get pytestmark from each class in MRO
    all_marks = []
    for cls in TestDings.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    # Extract names
    names = []
    for m in all_marks:
        if hasattr(m, 'name'):
            names.append(m.name)
        else:
            names.append(str(m))
    return sorted(set(names))

def probe_09_empty_base_class():
    """O09: Base class with no pytestmark should not contribute markers"""
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    marks = getattr(Base, "pytestmark", [])
    return marks is None or len(marks) == 0

def probe_10_multiple_inheritance_same_marker():
    """O10: When both base classes have same marker name, should deduplicate"""
    class Base(object):
        pass

    @pytest.mark.foobar
    class Foo(Base):
        pass

    @pytest.mark.foobar
    class Bar(Base):
        pass

    class TestDings(Foo, Bar):
        pass

    # Collect from MRO
    all_marks = []
    for cls in TestDings.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    names = []
    for m in all_marks:
        if hasattr(m, 'name'):
            names.append(m.name)
        else:
            names.append(str(m))
    return sorted(set(names))

def probe_11_nested_inheritance():
    """O11: Three-level inheritance chain with markers at different levels"""
    class Base(object):
        pass

    @pytest.mark.base
    class BaseMarked(Base):
        pass

    @pytest.mark.intermediate
    class Intermediate(BaseMarked):
        pass

    @pytest.mark.leaf
    class Leaf(Intermediate):
        pass

    # Check MRO collection
    all_marks = []
    for cls in Leaf.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    names = []
    for m in all_marks:
        if hasattr(m, 'name'):
            names.append(m.name)
        else:
            names.append(str(m))
    return sorted(set(names))

def probe_12_no_markers_anywhere():
    """O12: Class with no markers at any level in MRO"""
    class Base(object):
        pass

    class Foo(Base):
        pass

    class TestNone(Foo):
        pass

    all_marks = []
    for cls in TestNone.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    return len(all_marks) == 0

def probe_13_preserve_single_base_marker():
    """PRESERVE: Single base class with marker should preserve that marker"""
    class Base(object):
        pass

    @pytest.mark.single
    class Single(Base):
        pass

    marks = getattr(Single, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        names = [getattr(m, 'name', str(m)) for m in marks]
        return sorted(names)
    return []

def probe_14_preserve_direct_class_marker():
    """PRESERVE: Direct marker on test class should be preserved"""
    class Base(object):
        pass

    @pytest.mark.direct
    class TestDirect(Base):
        def test_method(self):
            pass

    marks = getattr(TestDirect, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        names = [getattr(m, 'name', str(m)) for m in marks]
        return sorted(names)
    return []

def probe_15_preserve_object_inheritance():
    """PRESERVE: Inheriting from object only should not break"""
    @pytest.mark.obj
    class TestObject(object):
        pass

    marks = getattr(TestObject, "pytestmark", [])
    if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
        names = [getattr(m, 'name', str(m)) for m in marks]
        return sorted(names)
    return []

def probe_16_preserve_no_pytestmark_attr():
    """PRESERVE: Classes without pytestmark attribute should not error"""
    class PlainClass(object):
        pass

    return not hasattr(PlainClass, "pytestmark")

def probe_17_python_version_compatibility():
    """PRESERVE: Should work on both Python 2 and 3 (check syntax compatibility)"""
    # This probe checks if the basic pattern works without version-specific failures
    # We'll try to define classes that work on both
    try:
        class Base(object):
            pass
        @pytest.mark.compat
        class TestCompat(Base):
            pass
        return True
    except Exception:
        return False

def probe_18_marker_with_args():
    """O18: Markers with arguments should be preserved in MRO collection"""
    class Base(object):
        pass

    @pytest.mark.with_arg("value1")
    class Foo(Base):
        pass

    @pytest.mark.with_arg("value2")
    class Bar(Base):
        pass

    class TestArgs(Foo, Bar):
        pass

    all_marks = []
    for cls in TestArgs.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    # Return marker names and args structure
    result = []
    for m in all_marks:
        if hasattr(m, 'name') and hasattr(m, 'args'):
            result.append((m.name, m.args))
        else:
            result.append(str(m))
    return result

def probe_19_marker_with_kwargs():
    """O19: Markers with keyword arguments should be preserved"""
    class Base(object):
        pass

    @pytest.mark.with_kw(key="value1")
    class Foo(Base):
        pass

    @pytest.mark.with_kw(key="value2")
    class Bar(Base):
        pass

    class TestKw(Foo, Bar):
        pass

    all_marks = []
    for cls in TestKw.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    result = []
    for m in all_marks:
        if hasattr(m, 'name') and hasattr(m, 'kwargs'):
            result.append((m.name, m.kwargs))
        else:
            result.append(str(m))
    return result

def probe_20_mixed_marker_types():
    """O20: Mix of simple markers and parameterized markers"""
    class Base(object):
        pass

    @pytest.mark.simple
    class Simple(Base):
        pass

    @pytest.mark.parametrize("x", [1, 2])
    class Parametrized(Base):
        pass

    class TestMixed(Simple, Parametrized):
        pass

    all_marks = []
    for cls in TestMixed.__mro__:
        marks = getattr(cls, "pytestmark", [])
        if hasattr(marks, '__iter__') and not isinstance(marks, (str, bytes)):
            all_marks.extend(marks)
    names = []
    for m in all_marks:
        if hasattr(m, 'name'):
            names.append(m.name)
        else:
            names.append(str(m))
    return sorted(set(names))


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
