"""
Behaviour probes for the Q.deconstruct() fix.
Each probe observes; it never asserts.
"""


def probe_01_nontuple_deconstruct():
    """O01: Q.deconstruct() should not crash for single non-subscriptable child"""
    from django.db.models import Q

    class BoolExpr:
        pass

    q = Q(BoolExpr())
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_02_exists_deconstruct():
    """O01: Q(Exists(...)).deconstruct() should not crash"""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=["django.contrib.contenttypes", "django.contrib.auth"],
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        )
        django.setup()
    from django.contrib.auth import get_user_model
    from django.db.models import Exists, Q

    User = get_user_model()
    exists_expr = Exists(User.objects.filter(username="jim"))
    q = Q(exists_expr)
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_03_single_kwarg_format():
    """O02: Q(x=1).deconstruct() should return kwargs form (args empty, child as kwarg)"""
    from django.db.models import Q

    q = Q(x=1)
    path, args, kwargs = q.deconstruct()
    return (path, args, kwargs)


def probe_04_single_f_expr_format():
    """O02: Q(price__gt=F('discounted_price')).deconstruct() should return kwargs form"""
    from django.db.models import F, Q

    q = Q(price__gt=F("discounted_price"))
    path, args, kwargs = q.deconstruct()
    return (path, len(args), sorted(kwargs.keys()), {k: type(v).__name__ for k, v in sorted(kwargs.items())})


def probe_05_string_child_deconstruct():
    """O03: Q with single string child (not a length-2 tuple) should return args form"""
    from django.db.models import Q

    q = Q("hello")
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_06_len2_string_child():
    """O03: Q with length-2 string child (subscriptable, len==2, but not tuple) should return args form"""
    from django.db.models import Q

    q = Q("ab")
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_07_tuple3_child():
    """O03: Q with length-3 tuple child (tuple but not length-2) should return args form"""
    from django.db.models import Q

    q = Q((1, 2, 3))
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_08_reconstruct_kwarg():
    """O04: Reconstructing Q(x=1) from deconstruct should produce equivalent Q"""
    from django.db.models import Q

    q1 = Q(x=1)
    path, args, kwargs = q1.deconstruct()
    q2 = Q(*args, **kwargs)
    return (q2.connector, q2.negated, len(q2.children), q2.children == q1.children)


def probe_09_reconstruct_nontuple():
    """O04: Reconstructing Q with non-tuple child from deconstruct should produce equivalent Q"""
    from django.db.models import Q

    class BoolExpr:
        pass

    obj = BoolExpr()
    q1 = Q(obj)
    path, args, kwargs = q1.deconstruct()
    q2 = Q(*args, **kwargs)
    return (q2.connector, q2.negated, len(q2.children), type(q2.children[0]).__name__)


def probe_10_reconstruct_exists():
    """O04: Reconstructing Q(Exists(...)) from deconstruct should produce equivalent Q"""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=["django.contrib.contenttypes", "django.contrib.auth"],
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        )
        django.setup()
    from django.contrib.auth import get_user_model
    from django.db.models import Exists, Q

    User = get_user_model()
    exists_expr = Exists(User.objects.filter(username="jim"))
    q1 = Q(exists_expr)
    path, args, kwargs = q1.deconstruct()
    q2 = Q(*args, **kwargs)
    return (q2.connector, q2.negated, len(q2.children), type(q2.children[0]).__name__)


def probe_11_combine_and_nontuple():
    """O05: Q(nontuple) & Q() should not crash; _combine uses deconstruct internally"""
    from django.db.models import Q

    class BoolExpr:
        pass

    q1 = Q(BoolExpr())
    q2 = Q()
    result = q1 & q2
    return (len(result.children), type(result.children[0]).__name__, result.connector, result.negated)


def probe_12_combine_or_nontuple():
    """O05: Q(nontuple) | Q() should not crash; _combine uses deconstruct internally"""
    from django.db.models import Q

    class BoolExpr:
        pass

    q1 = Q(BoolExpr())
    q2 = Q()
    result = q1 | q2
    return (len(result.children), type(result.children[0]).__name__, result.connector, result.negated)


def probe_13_combine_and_exists():
    """O05: Q(Exists(...)) & Q() should not crash"""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=["django.contrib.contenttypes", "django.contrib.auth"],
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        )
        django.setup()
    from django.contrib.auth import get_user_model
    from django.db.models import Exists, Q

    User = get_user_model()
    exists_expr = Exists(User.objects.filter(username="jim"))
    q1 = Q(exists_expr)
    q2 = Q()
    result = q1 & q2
    return (len(result.children), type(result.children[0]).__name__, result.connector, result.negated)


def probe_14_combine_empty_and_exists():
    """O05: Q() & Q(Exists(...)) should not crash (other branch of _combine)"""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=["django.contrib.contenttypes", "django.contrib.auth"],
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        )
        django.setup()
    from django.contrib.auth import get_user_model
    from django.db.models import Exists, Q

    User = get_user_model()
    exists_expr = Exists(User.objects.filter(username="jim"))
    q1 = Q()
    q2 = Q(exists_expr)
    result = q1 & q2
    return (len(result.children), type(result.children[0]).__name__, result.connector, result.negated)


def probe_15_negated_nontuple():
    """O01: Q with non-tuple child and _negated=True should not crash on deconstruct"""
    from django.db.models import Q

    class BoolExpr:
        pass

    q = Q(BoolExpr(), _negated=True)
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()), kwargs.get("_negated"))


def probe_16_multi_children():
    """PRESERVE: Q(x=1, y=2).deconstruct() should return args form with tuple children"""
    from django.db.models import Q

    q = Q(x=1, y=2)
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_17_negated_kwarg():
    """PRESERVE: ~Q(x=1).deconstruct() should include _negated=True in kwargs"""
    from django.db.models import Q

    q = ~Q(x=1)
    path, args, kwargs = q.deconstruct()
    return (path, len(args), sorted(kwargs.keys()), kwargs.get("_negated"), kwargs.get("x"))


def probe_18_or_connected():
    """PRESERVE: (Q(x=1) | Q(y=2)).deconstruct() should include _connector=OR"""
    from django.db.models import Q

    q = Q(x=1) | Q(y=2)
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()), kwargs.get("_connector"))


def probe_19_nested_q():
    """PRESERVE: Q(Q(x=1), Q(y=2)).deconstruct() should return args form with Q children"""
    from django.db.models import Q

    q = Q(Q(x=1), Q(y=2))
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


def probe_20_single_q_child():
    """PRESERVE: Q(Q(x=1)).deconstruct() should return args form (single Q child bypasses kwargs path)"""
    from django.db.models import Q

    q = Q(Q(x=1))
    path, args, kwargs = q.deconstruct()
    return (path, len(args), [type(a).__name__ for a in args], sorted(kwargs.keys()))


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
