import inspect

def probe_01_class_with_single_mark():
    """O03: Single inheritance with one pytestmark should behave identically to unchanged code.
    O03 [A vs B vs C vs D]: All patches must preserve behavior for single inheritance where only one class defines pytestmark.
    """
    import pytest
    @pytest.mark.foo
    class Base:
        pass
    class Derived(Base):
        pass
    # Use public API: get_unpacked_marks is internal but we must observe through pytest's collection
    # Instead, we simulate by calling the function directly since it's the core interface
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(Derived))
    return [m.name for m in marks]

def probe_02_class_with_no_marks():
    """O02: Non-class objects (e.g., functions) should preserve existing behavior.
    PRESERVE: Functions without pytestmark should return empty list.
    """
    from _pytest.mark.structures import get_unpacked_marks
    def test_func():
        pass
    marks = list(get_unpacked_marks(test_func))
    return [m.name for m in marks]

def probe_03_module_with_marks():
    """O02: Modules should preserve existing behavior.
    PRESERVE: Module with pytestmark should be handled same as before.
    """
    from _pytest.mark.structures import get_unpacked_marks
    import types
    mod = types.ModuleType("testmod")
    mod.pytestmark = [pytest.mark.bar()]  # type: ignore
    marks = list(get_unpacked_marks(mod))
    return [m.name for m in marks]

def probe_04_multiple_inheritance_both_marked():
    """O01: Multiple inheritance with marks on both bases should collect from MRO.
    O01 [A vs B vs C vs D]: Different patches handle MRO traversal and deduplication differently.
    O04: Deduplication by MRO order (earlier wins) must be observed.
    """
    import pytest
    @pytest.mark.foo
    class Foo:
        pass
    @pytest.mark.bar
    class Bar:
        pass
    class TestClass(Foo, Bar):
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(TestClass))
    return [m.name for m in marks]

def probe_05_multiple_inheritance_same_marker_name():
    """O04: Same marker name in multiple classes should deduplicate by MRO order (earlier wins).
    O04 [A vs B vs C vs D]: Patches differ on whether they deduplicate and which one wins.
    """
    import pytest
    @pytest.mark.timeout(10)
    class BaseTimeout:
        pass
    @pytest.mark.timeout(5)
    class SubTimeout(BaseTimeout):
        pass
    class TestClass(SubTimeout, BaseTimeout):  # MRO: TestClass, SubTimeout, BaseTimeout, object
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(TestClass))
    timeout_marks = [m for m in marks if m.name == "timeout"]
    return [m.args for m in timeout_marks] if timeout_marks else []

def probe_06_class_with_property_pytestmark():
    """O02: Classes with property-based pytestmark (like metaclass example) should not break.
    PRESERVE: Property access should work as before (getattr handles it).
    """
    import pytest
    import itertools
    class BaseMeta(type):
        @property
        def pytestmark(self):
            return (
                getattr(self, "_pytestmark", []) +
                list(itertools.chain.from_iterable(getattr(x, "_pytestmark", []) for x in self.__mro__))
            )
        @pytestmark.setter
        def pytestmark(self, value):
            self._pytestmark = value
    class Base(metaclass=BaseMeta):
        pass
    @pytest.mark.foo
    class Foo(Base):
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(Foo))
    return [m.name for m in marks]

def probe_07_mro_order_verification():
    """O01: MRO order must be respected: direct class first, then parents left-to-right.
    O01 [A vs B vs C vs D]: Patches differ on MRO traversal order and whether they use __dict__ or getattr.
    """
    import pytest
    @pytest.mark.a
    class A:
        pass
    @pytest.mark.b
    class B:
        pass
    @pytest.mark.c
    class C(A, B):
        pass
    class D(C):
        pass
    # MRO of D: D, C, A, B, object
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(D))
    return [m.name for m in marks]

def probe_08_non_class_object_with_non_list_pytestmark():
    """O02: Non-class objects with non-list pytestmark should be normalized consistently.
    PRESERVE: Non-list pytestmark should be wrapped in list.
    """
    from _pytest.mark.structures import get_unpacked_marks
    class Obj:
        pass
    obj = Obj()
    obj.pytestmark = pytest.mark.foo()
    marks = list(get_unpacked_marks(obj))
    return [m.name for m in marks]

def probe_09_class_with_non_list_pytestmark_in_mro():
    """O01: Class with non-list pytestmark in MRO should be handled correctly.
    O01 [A vs B vs C vs D]: Patches differ on how they handle non-list values in MRO traversal.
    """
    import pytest
    class Base:
        pytestmark = pytest.mark.base()
    @pytest.mark.derived
    class Derived(Base):
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(Derived))
    return [m.name for m in marks]

def probe_10_empty_pytestmark_in_mro():
    """O01: Empty pytestmark lists in MRO should not cause issues.
    O01 [A vs B vs C vs D]: Patches differ on handling empty lists and None in MRO.
    """
    import pytest
    class Base:
        pytestmark = []
    @pytest.mark.test
    class Derived(Base):
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(Derived))
    return [m.name for m in marks]

def probe_11_class_with_none_pytestmark():
    """O01: None pytestmark in MRO should be handled gracefully.
    O01 [A vs B vs C vs D]: Patches differ on None handling during MRO traversal.
    """
    import pytest
    class Base:
        pytestmark = None
    @pytest.mark.test
    class Derived(Base):
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(Derived))
    return [m.name for m in marks]

def probe_12_store_mark_preservation():
    """O05: store_mark should continue to work with updated get_unpacked_marks.
    O05 [A vs C]: Patch A and C change store_mark to use consider_mro=False, others don't.
    """
    import pytest
    from _pytest.mark.structures import get_unpacked_marks, store_mark
    class TestClass:
        pass
    # First store a mark
    store_mark(TestClass, pytest.mark.initial())
    # Then get marks - should include initial
    marks = list(get_unpacked_marks(TestClass))
    # Then store another
    store_mark(TestClass, pytest.mark.second())
    # Now get again
    marks_after = list(get_unpacked_marks(TestClass))
    return [m.name for m in marks_after]

def probe_13_deduplication_by_mro_position():
    """O04: When same marker appears in multiple MRO classes, earlier one should win.
    O04 [B vs others]: Patch B explicitly implements deduplication logic; others may not.
    """
    import pytest
    @pytest.mark.skip(reason="base")
    class Base:
        pass
    @pytest.mark.skip(reason="derived")
    class Derived(Base):
        pass
    class TestClass(Derived, Base):  # MRO: TestClass, Derived, Base, object
        pass
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(TestClass))
    skip_marks = [m for m in marks if m.name == "skip"]
    return [m.kwargs.get("reason") for m in skip_marks] if skip_marks else []

def probe_14_builtin_function():
    """O02: Built-in functions should preserve behavior.
    PRESERVE: getattr on builtin should work as before.
    """
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(len))
    return len(marks)

def probe_15_class_with_inherited_pytestmark_via_getattr():
    """O01: Verify patches don't break normal inheritance (non-MRO collection) when not intended.
    O01 [D vs others]: Patch D uses __dict__.get which avoids inherited attributes, while others may use getattr.
    """
    import pytest
    class Base:
        pytestmark = [pytest.mark.base()]
    class Derived(Base):
        pass
    # Derived doesn't define pytestmark in __dict__, so __dict__.get returns [] but getattr finds it
    from _pytest.mark.structures import get_unpacked_marks
    marks = list(get_unpacked_marks(Derived))
    return [m.name for m in marks]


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
