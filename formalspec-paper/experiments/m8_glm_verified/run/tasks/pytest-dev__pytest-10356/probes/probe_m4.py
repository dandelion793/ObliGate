"""Behaviour probes for the MRO-aware mark collection change."""


def probe_01_multi_inherit_two_marks():
    """O01/O02: Multiple inheritance from two base classes with different markers."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class Foo:
        pass

    class Bar:
        pass

    store_mark(Foo, Mark("foo", (), {}, _ispytest=True))
    store_mark(Bar, Mark("bar", (), {}, _ispytest=True))

    class TestDings(Foo, Bar):
        pass

    marks = list(get_unpacked_marks(TestDings))
    return sorted(m.name for m in marks)


def probe_02_single_inherit_mark():
    """O04: Single inheritance - child inherits parent's mark."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class Base:
        pass

    store_mark(Base, Mark("base_mark", (), {}, _ispytest=True))

    class TestChild(Base):
        pass

    marks = list(get_unpacked_marks(TestChild))
    return [m.name for m in marks]


def probe_03_function_mark():
    """O03: Function marks use getattr, not MRO walking."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    def test_func():
        pass

    store_mark(test_func, Mark("slow", (), {}, _ispytest=True))

    marks = list(get_unpacked_marks(test_func))
    return [m.name for m in marks]


def probe_04_class_own_marks_no_inherit():
    """PRESERVE: Class with only its own marks, no inheritance involved."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class TestStandalone:
        pass

    store_mark(TestStandalone, Mark("slow", (), {}, _ispytest=True))
    store_mark(TestStandalone, Mark("serial", (), {}, _ispytest=True))

    marks = list(get_unpacked_marks(TestStandalone))
    return sorted(m.name for m in marks)


def probe_05_no_marks_class():
    """PRESERVE: Class with no marks at all returns empty list."""
    from _pytest.mark.structures import get_unpacked_marks

    class TestEmpty:
        pass

    marks = list(get_unpacked_marks(TestEmpty))
    return marks


def probe_06_child_own_plus_multi_inherit():
    """O01/O02/O05: Child class with own mark plus marks from two bases."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class Foo:
        pass

    class Bar:
        pass

    store_mark(Foo, Mark("foo", (), {}, _ispytest=True))
    store_mark(Bar, Mark("bar", (), {}, _ispytest=True))

    class TestDings(Foo, Bar):
        pass

    store_mark(TestDings, Mark("dings", (), {}, _ispytest=True))

    marks = list(get_unpacked_marks(TestDings))
    return sorted(m.name for m in marks)


def probe_07_three_bases():
    """O01/O02: Three base classes each with a different marker."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class A:
        pass

    class B:
        pass

    class C:
        pass

    store_mark(A, Mark("mark_a", (), {}, _ispytest=True))
    store_mark(B, Mark("mark_b", (), {}, _ispytest=True))
    store_mark(C, Mark("mark_c", (), {}, _ispytest=True))

    class TestMulti(A, B, C):
        pass

    marks = list(get_unpacked_marks(TestMulti))
    return sorted(m.name for m in marks)


def probe_08_diamond_inherit():
    """O01: Diamond inheritance - two children of same base, each marked."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class Base:
        pass

    class Left(Base):
        pass

    class Right(Base):
        pass

    store_mark(Left, Mark("left_mark", (), {}, _ispytest=True))
    store_mark(Right, Mark("right_mark", (), {}, _ispytest=True))

    class TestDiamond(Left, Right):
        pass

    marks = list(get_unpacked_marks(TestDiamond))
    return sorted(m.name for m in marks)


def probe_09_same_name_multi_bases():
    """O07: Same marker name on two base classes - observe which appears first."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class Foo:
        pass

    class Bar:
        pass

    store_mark(Foo, Mark("dup", ("from_foo",), {}, _ispytest=True))
    store_mark(Bar, Mark("dup", ("from_bar",), {}, _ispytest=True))

    class TestChild(Foo, Bar):
        pass

    marks = list(get_unpacked_marks(TestChild))
    # Return the args of the first mark named "dup" to see which base wins
    dup_marks = [m for m in marks if m.name == "dup"]
    return [m.args for m in dup_marks]


def probe_10_normalize_marks():
    """O06: normalize_mark_list with Mark objects passes them through."""
    from _pytest.mark.structures import normalize_mark_list, Mark

    m1 = Mark("alpha", (), {}, _ispytest=True)
    m2 = Mark("beta", (1, 2), {}, _ispytest=True)

    result = list(normalize_mark_list([m1, m2]))
    return [(r.name, r.args) for r in result]


def probe_11_normalize_decorators():
    """O06: normalize_mark_list with MarkDecorator objects extracts Mark."""
    from _pytest.mark.structures import normalize_mark_list, Mark, MarkDecorator

    m1 = Mark("alpha", (), {}, _ispytest=True)
    md1 = MarkDecorator(m1, _ispytest=True)

    result = list(normalize_mark_list([md1]))
    return [(r.name, type(r).__name__) for r in result]


def probe_12_normalize_invalid():
    """PRESERVE: normalize_mark_list raises TypeError for non-Mark input."""
    from _pytest.mark.structures import normalize_mark_list

    try:
        list(normalize_mark_list(["not_a_mark"]))
        return "no_error"
    except TypeError as e:
        return str(e)


def probe_13_store_mark_appends():
    """O05: store_mark appends a new mark to an object's existing marks."""
    from _pytest.mark.structures import store_mark, Mark

    class TestCls:
        pass

    m1 = Mark("first", (), {}, _ispytest=True)
    m2 = Mark("second", (), {}, _ispytest=True)

    store_mark(TestCls, m1)
    store_mark(TestCls, m2)

    mark_names = [m.name for m in TestCls.pytestmark]
    return mark_names


def probe_14_deep_chain():
    """O01/O04: Three-level inheritance chain - grandparent, parent, child."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class GrandParent:
        pass

    class Parent(GrandParent):
        pass

    class Child(Parent):
        pass

    store_mark(GrandParent, Mark("gp_mark", (), {}, _ispytest=True))
    store_mark(Parent, Mark("p_mark", (), {}, _ispytest=True))

    marks = list(get_unpacked_marks(Child))
    return sorted(m.name for m in marks)


def probe_15_non_class_object():
    """O03: Non-class object with pytestmark attribute uses getattr only."""
    from _pytest.mark.structures import get_unpacked_marks, Mark

    class FakeModule:
        pass

    m = Mark("mod_mark", (), {}, _ispytest=True)
    FakeModule.pytestmark = [m]

    marks = list(get_unpacked_marks(FakeModule))
    return [m.name for m in marks]


def probe_16_single_decorator_attr():
    """PRESERVE: pytestmark as a single MarkDecorator (not a list) is wrapped."""
    from _pytest.mark.structures import get_unpacked_marks, Mark, MarkDecorator

    class TestCls:
        pass

    m = Mark("single", (), {}, _ispytest=True)
    md = MarkDecorator(m, _ispytest=True)
    TestCls.pytestmark = md  # single decorator, not a list

    marks = list(get_unpacked_marks(TestCls))
    return [m.name for m in marks]


def probe_17_mro_order_marks():
    """O01/O07: Observe the order of marks returned from MRO walking."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class A:
        pass

    class B:
        pass

    store_mark(A, Mark("a_mark", (), {}, _ispytest=True))
    store_mark(B, Mark("b_mark", (), {}, _ispytest=True))

    class TestAB(A, B):
        pass

    marks = list(get_unpacked_marks(TestAB))
    return [m.name for m in marks]


def probe_18_reversed_mro():
    """O01: Reversed MRO order (Bar, Foo) changes which mark getattr finds first."""
    from _pytest.mark.structures import get_unpacked_marks, store_mark, Mark

    class Foo:
        pass

    class Bar:
        pass

    store_mark(Foo, Mark("foo", (), {}, _ispytest=True))
    store_mark(Bar, Mark("bar", (), {}, _ispytest=True))

    class TestBarFoo(Bar, Foo):
        pass

    marks = list(get_unpacked_marks(TestBarFoo))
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
