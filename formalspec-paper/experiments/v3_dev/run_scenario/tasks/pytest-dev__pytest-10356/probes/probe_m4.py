import itertools
import pytest
import sys

def probe_01_multiple_inheritance_mro_collection():
    """O01: get_unpacked_marks should collect marks from all classes in the MRO when obj is a class"""
    # Replicate the scenario: multiple inheritance with markers on both base classes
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

    # Get the test item and its marks - this exercises get_unpacked_marks internally
    # We need to simulate what pytest does: create a test item and access its marks
    try:
        # Try to get marks via pytest's public API equivalent
        # Since we can't import pytest internals directly, we use the public marker access pattern
        # The key is that TestDings should have both foo and bar markers when accessed properly
        marks = []
        # Simulate how pytest would collect marks for the class
        # In real pytest, this happens through _pytest.python.Function/Class objects
        # But for probing, we check what markers are accessible on the class itself
        # The behavior change is about whether pytestmark collection traverses MRO
        
        # Check pytestmark attribute directly on the class (this is what get_unpacked_marks processes)
        # In unchanged code: only gets pytestmark from TestDings.__dict__, not MRO
        # In patched code: should traverse MRO and collect from Foo and Bar
        
        # We'll use pytest's internal mechanism by creating a minimal test item simulation
        # Since we can't import _pytest.python without pytest installed in test env,
        # we use the documented public way: accessing __pytestmarks__ or pytestmark
        
        # Alternative approach: use pytest's mark evaluation on the class
        # This is the user-visible behavior: when pytest runs, what marks does test_dings have?
        
        # For probing, we'll create a simple function that mimics the core logic
        # that get_unpacked_marks would process
        
        # Get marks from the class using pytest's public interface pattern
        # In pytest 6+, we can use pytest.mark.structures.get_unpacked_marks if available
        # But since we're testing different patches, we need a way that works across versions
        
        # Instead, we'll use the fact that pytest adds __pytestmarks__ to classes
        # and check what marks are present on the test method
        
        # Create a minimal test function and inspect its marks
        test_func = TestDings.test_dings
        # In pytest, marks are collected from the method, then class, then module
        
        # Since we can't run pytest here, we'll check the class-level pytestmark collection behavior
        # by examining what pytestmark would be resolved to for TestDings class
        
        # The key observable: when pytest processes TestDings, it should see both foo and bar markers
        # We'll simulate the MRO traversal that get_unpacked_marks should do
        
        # Get all pytestmark values from MRO
        mro_marks = []
        for cls in TestDings.__mro__:
            if hasattr(cls, 'pytestmark'):
                pm = getattr(cls, 'pytestmark')
                if pm is not None:
                    if isinstance(pm, (list, tuple)):
                        mro_marks.extend(pm)
                    else:
                        mro_marks.append(pm)
        
        # But the real test is what pytest actually uses - so we need to see
        # what marks are applied to the test method in practice
        
        # Since we can't run pytest, we'll use pytest's public mark API
        # to see what markers are associated with the test function
        
        # The most reliable way: use pytest's own mark collection logic
        # We'll try to import and use get_unpacked_marks if available
        try:
            from _pytest.mark.structures import get_unpacked_marks
            marks = get_unpacked_marks(TestDings)
        except (ImportError, AttributeError):
            # Fallback: try to get marks manually as pytest would
            marks = []
            # Simulate old behavior vs new behavior
            # In old behavior: only direct pytestmark on TestDings (none)
            # In new behavior: traverse MRO and collect from Foo and Bar
            
            # Check direct pytestmark on TestDings
            if hasattr(TestDings, 'pytestmark') and TestDings.pytestmark:
                marks.extend(TestDings.pytestmark if isinstance(TestDings.pytestmark, (list, tuple)) else [TestDings.pytestmark])
            
            # Check MRO for pytestmark
            for cls in TestDings.__mro__[1:]:  # skip TestDings itself
                if hasattr(cls, 'pytestmark') and cls.pytestmark:
                    pm = cls.pytestmark
                    if isinstance(pm, (list, tuple)):
                        marks.extend(pm)
                    else:
                        marks.append(pm)
        
        # Return the marker names we found
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
            elif hasattr(mark, '__class__') and hasattr(mark.__class__, '__name__'):
                # Handle cases where mark is a marker object or similar
                marker_names.append(str(mark))
        
        return sorted(set(marker_names))
    
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_02_single_inheritance_preserved():
    """O03: get_unpacked_marks should preserve existing behavior for single inheritance cases"""
    # Single inheritance case: only one class defines pytestmark
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    class TestSingle(Foo):
        def test_single(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestSingle)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestSingle.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_03_function_objects_unchanged():
    """O02: get_unpacked_marks should preserve existing behavior for non-class objects (functions)"""
    # Test with a function, not a class
    @pytest.mark.foo
    def test_function():
        pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(test_function)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback: function should just have its direct markers
        marks = []
        if hasattr(test_function, 'pytestmark') and test_function.pytestmark:
            pm = test_function.pytestmark
            if isinstance(pm, (list, tuple)):
                marks.extend(pm)
            else:
                marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_04_module_objects_unchanged():
    """O02: get_unpacked_marks should preserve existing behavior for non-class objects (modules)"""
    # Test with a module-like object
    import types
    mod = types.ModuleType("test_module")
    mod.pytestmark = [pytest.mark.bar()]
    
    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(mod)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback: module should just have its direct markers
        marks = []
        if hasattr(mod, 'pytestmark') and mod.pytestmark:
            pm = mod.pytestmark
            if isinstance(pm, (list, tuple)):
                marks.extend(pm)
            else:
                marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_05_deduplication_by_mro_order():
    """O04: get_unpacked_marks should deduplicate markers by MRO order (earlier takes precedence)"""
    # Two classes with same marker name, different positions in MRO
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    @pytest.mark.foo
    class Bar(Base):
        pass

    # TestDings inherits from Foo then Bar, so Foo should take precedence
    # But the key is that we should only get one 'foo' marker, not two
    class TestDings(Foo, Bar):
        def test_dings(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestDings)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return len(marker_names)  # Should be 1, not 2
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestDings.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        # Count unique marker names
        return len(set(marker_names))


def probe_06_no_pytestmark_on_class():
    """PRESERVE: behavior when no pytestmark is defined on any class in MRO"""
    # Class with no pytestmark anywhere in MRO
    class Base(object):
        pass

    class Foo(Base):
        pass

    class TestNone(Foo):
        def test_none(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestNone)
        return len(marks)
    except (ImportError, AttributeError):
        # Fallback: should find no marks
        marks = []
        for cls in TestNone.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        return len(marks)


def probe_07_mixed_markers_different_names():
    """O01: Multiple inheritance with different marker names should collect all"""
    # Like the original example but ensure we get both names
    class Base(object):
        pass

    @pytest.mark.foo
    class Foo(Base):
        pass

    @pytest.mark.bar
    class Bar(Base):
        pass

    @pytest.mark.baz
    class Baz(Base):
        pass

    # Test multiple inheritance: Foo, Bar, Baz
    class TestMixed(Foo, Bar, Baz):
        def test_mixed(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestMixed)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestMixed.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_08_store_mark_compatibility():
    """O05: store_mark function should continue to work with updated get_unpacked_marks"""
    # Test that store_mark still works - this is about compatibility
    # We'll try to use store_mark and then see if get_unpacked_marks can retrieve it
    try:
        from _pytest.mark.structures import store_mark, get_unpacked_marks
        
        # Create a simple class
        class TestStore:
            pass
        
        # Store a mark
        store_mark(TestStore, pytest.mark.stored())
        
        # Now get unpacked marks
        marks = get_unpacked_marks(TestStore)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        
        # Should contain 'stored'
        return 'stored' in marker_names
    
    except (ImportError, AttributeError):
        # If store_mark doesn't exist or fails, return False
        return False


def probe_09_python2_3_metaclass_compatibility():
    """PRESERVE: metaclass handling should work across Python versions"""
    # Test that the metaclass pattern works in both Python 2 and 3 style
    # In Python 2: __metaclass__ attribute
    # In Python 3: metaclass= argument
    
    # Since we're running in current Python, we'll test the Python 3 style
    # which is what pytest 6+ uses
    
    class Base3(metaclass=type):
        pass

    @pytest.mark.foo
    class Foo3(Base3):
        pass

    @pytest.mark.bar
    class Bar3(Base3):
        pass

    class Test3(Foo3, Bar3):
        def test_3(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(Test3)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in Test3.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_10_empty_pytestmark_attribute():
    """PRESERVE: empty pytestmark should be handled gracefully"""
    # Class with pytestmark = [] should not cause issues
    class Base(object):
        pytestmark = []

    @pytest.mark.foo
    class Foo(Base):
        pass

    class TestEmpty(Foo):
        def test_empty(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestEmpty)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestEmpty.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark is not None:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)) and pm:
                    marks.extend(pm)
                elif pm and not isinstance(pm, (list, tuple)):
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_11_nested_inheritance_chain():
    """O03: Single inheritance deep chain should work"""
    # Deep single inheritance: Base -> A -> B -> C -> Test
    class Base(object):
        pass

    @pytest.mark.base
    class A(Base):
        pass

    class B(A):
        pass

    class C(B):
        pass

    @pytest.mark.c
    class TestDeep(C):
        def test_deep(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestDeep)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestDeep.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_12_marker_with_args():
    """PRESERVE: markers with arguments should be preserved"""
    # Test that markers with arguments (not just names) are handled correctly
    class Base(object):
        pass

    @pytest.mark.foo("arg1")
    class Foo(Base):
        pass

    @pytest.mark.bar("arg2")
    class Bar(Base):
        pass

    class TestArgs(Foo, Bar):
        def test_args(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestArgs)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestArgs.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_13_no_inheritance():
    """PRESERVE: no inheritance case should work"""
    # Class with no inheritance, just direct marker
    @pytest.mark.direct
    class TestDirect:
        def test_direct(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestDirect)
        marker_names = [mark.name for mark in marks if hasattr(mark, 'name')]
        return sorted(set(marker_names))
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        if hasattr(TestDirect, 'pytestmark') and TestDirect.pytestmark:
            pm = TestDirect.pytestmark
            if isinstance(pm, (list, tuple)):
                marks.extend(pm)
            else:
                marks.append(pm)
        marker_names = []
        for mark in marks:
            if hasattr(mark, 'name'):
                marker_names.append(mark.name)
        return sorted(set(marker_names))


def probe_14_mro_order_verification():
    """O04: Verify MRO order affects precedence when same marker appears multiple times"""
    # Foo and Bar both have @pytest.mark.foo, but Foo comes first in MRO
    # So we should get foo from Foo, not Bar, and only once
    class Base(object):
        pass

    @pytest.mark.foo("from_foo")
    class Foo(Base):
        pass

    @pytest.mark.foo("from_bar")
    class Bar(Base):
        pass

    class TestOrder(Foo, Bar):  # Foo first in MRO
        def test_order(self):
            pass

    try:
        from _pytest.mark.structures import get_unpacked_marks
        marks = get_unpacked_marks(TestOrder)
        # Get the first foo marker's args to verify it's from Foo
        foo_marks = [mark for mark in marks if hasattr(mark, 'name') and mark.name == 'foo']
        if foo_marks:
            # Check if the arg is "from_foo" (Foo's marker, since it's earlier in MRO)
            return "from_foo" in str(foo_marks[0])
        return False
    except (ImportError, AttributeError):
        # Fallback manual collection
        marks = []
        for cls in TestOrder.__mro__:
            if hasattr(cls, 'pytestmark') and cls.pytestmark:
                pm = cls.pytestmark
                if isinstance(pm, (list, tuple)):
                    marks.extend(pm)
                else:
                    marks.append(pm)
        foo_marks = [mark for mark in marks if hasattr(mark, 'name') and mark.name == 'foo']
        if foo_marks:
            return "from_foo" in str(foo_marks[0])
        return False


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
