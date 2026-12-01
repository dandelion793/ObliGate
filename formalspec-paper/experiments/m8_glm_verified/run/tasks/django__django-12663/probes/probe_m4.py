import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3'}},
        INSTALLED_APPS=[],
    )
    django.setup()


def probe_01_field_simplelazyobject_int():
    """O01: Field.get_prep_value resolves SimpleLazyObject wrapping an int."""
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    field = Field()
    wrapped = SimpleLazyObject(lambda: 42)
    result = field.get_prep_value(wrapped)
    is_lazy = hasattr(result, '_wrapped')
    return ('is_lazy=%s' % is_lazy, result if not is_lazy else 'STILL_WRAPPED')


def probe_02_field_simplelazyobject_str():
    """O01: Field.get_prep_value resolves SimpleLazyObject wrapping a string."""
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    field = Field()
    wrapped = SimpleLazyObject(lambda: "hello")
    result = field.get_prep_value(wrapped)
    is_lazy = hasattr(result, '_wrapped')
    return ('is_lazy=%s' % is_lazy, result if not is_lazy else 'STILL_WRAPPED')


def probe_03_field_lazyobject_subclass():
    """O01: Field.get_prep_value resolves LazyObject subclass instance."""
    from django.db.models.fields import Field
    from django.utils.functional import LazyObject
    class MyLazy(LazyObject):
        def _setup(self):
            self._wrapped = 99
    field = Field()
    wrapped = MyLazy()
    result = field.get_prep_value(wrapped)
    is_lazy = hasattr(result, '_wrapped')
    return ('is_lazy=%s' % is_lazy, result if not is_lazy else 'STILL_WRAPPED')


def probe_04_field_simplelazyobject_none():
    """O01: Field.get_prep_value resolves SimpleLazyObject wrapping None."""
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    field = Field()
    wrapped = SimpleLazyObject(lambda: None)
    result = field.get_prep_value(wrapped)
    is_lazy = hasattr(result, '_wrapped')
    return ('is_lazy=%s' % is_lazy, result if not is_lazy else 'STILL_WRAPPED')


def probe_05_field_promise_lazystr():
    """O02: Field.get_prep_value resolves Promise (lazy string) via _proxy____cast."""
    from django.db.models.fields import Field
    from django.utils.functional import lazystr, Promise
    field = Field()
    lazy_val = lazystr("hello world")
    result = field.get_prep_value(lazy_val)
    is_promise = isinstance(result, Promise)
    return ('is_promise=%s' % is_promise, result)


def probe_06_field_promise_lazy_int():
    """O02: Field.get_prep_value resolves Promise wrapping int-returning callable."""
    from django.db.models.fields import Field
    from django.utils.functional import lazy, Promise
    field = Field()
    lazy_val = lazy(lambda: 42, int)()
    result = field.get_prep_value(lazy_val)
    is_promise = isinstance(result, Promise)
    return ('is_promise=%s' % is_promise, result)


def probe_07_intfield_simplelazyobject_int():
    """O03: IntegerField.get_prep_value converts SimpleLazyObject wrapping int."""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    field = IntegerField()
    wrapped = SimpleLazyObject(lambda: 42)
    result = field.get_prep_value(wrapped)
    return (type(result).__name__, result)


def probe_08_intfield_simplelazyobject_strnum():
    """O03: IntegerField.get_prep_value converts SimpleLazyObject wrapping string number."""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    field = IntegerField()
    wrapped = SimpleLazyObject(lambda: "123")
    result = field.get_prep_value(wrapped)
    return (type(result).__name__, result)


def probe_09_intfield_simplelazyobject_float():
    """O03: IntegerField.get_prep_value converts SimpleLazyObject wrapping float."""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    field = IntegerField()
    wrapped = SimpleLazyObject(lambda: 3.14)
    result = field.get_prep_value(wrapped)
    return (type(result).__name__, result)


def probe_10_intfield_simplelazyobject_intlike():
    """O03: IntegerField.get_prep_value converts SimpleLazyObject wrapping object with __int__."""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    class IntLike:
        def __int__(self):
            return 7
    field = IntegerField()
    wrapped = SimpleLazyObject(lambda: IntLike())
    result = field.get_prep_value(wrapped)
    return (type(result).__name__, result)


def probe_11_lookup_exact_intfield_simplelazyobject():
    """O04: Exact lookup with IntegerField output_field and SimpleLazyObject rhs resolves correctly."""
    from django.db.models.fields import IntegerField
    from django.db.models.lookups import Exact
    from django.db.models.expressions import Value
    from django.utils.functional import SimpleLazyObject
    lhs = Value(1, output_field=IntegerField())
    wrapped = SimpleLazyObject(lambda: 42)
    lookup = Exact(lhs, wrapped)
    return (type(lookup.rhs).__name__, lookup.rhs)


def probe_12_prep_value_parity():
    """O04: IntegerField.get_prep_value produces same result for SimpleLazyObject and unwrapped value."""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    field = IntegerField()
    direct = field.get_prep_value(42)
    wrapped = SimpleLazyObject(lambda: 42)
    lazy = field.get_prep_value(wrapped)
    return ('direct=%s, lazy=%s' % (direct, lazy), direct == lazy)


def probe_13_preserve_field_plain_int():
    """PRESERVE: Field.get_prep_value passes plain int unchanged."""
    from django.db.models.fields import Field
    field = Field()
    result = field.get_prep_value(42)
    return (type(result).__name__, result)


def probe_14_preserve_field_plain_str():
    """PRESERVE: Field.get_prep_value passes plain string unchanged."""
    from django.db.models.fields import Field
    field = Field()
    result = field.get_prep_value("hello")
    return (type(result).__name__, result)


def probe_15_preserve_field_none():
    """PRESERVE: Field.get_prep_value passes None unchanged."""
    from django.db.models.fields import Field
    field = Field()
    result = field.get_prep_value(None)
    return (type(result).__name__, result)


def probe_16_preserve_intfield_plain_int():
    """PRESERVE: IntegerField.get_prep_value converts plain int correctly."""
    from django.db.models.fields import IntegerField
    field = IntegerField()
    result = field.get_prep_value(42)
    return (type(result).__name__, result)


def probe_17_preserve_intfield_plain_strnum():
    """PRESERVE: IntegerField.get_prep_value converts plain string number correctly."""
    from django.db.models.fields import IntegerField
    field = IntegerField()
    result = field.get_prep_value("123")
    return (type(result).__name__, result)


def probe_18_preserve_charfield_simplelazyobject():
    """PRESERVE: CharField.get_prep_value with SimpleLazyObject wrapping string still works."""
    from django.db.models.fields import CharField
    from django.utils.functional import SimpleLazyObject
    field = CharField()
    wrapped = SimpleLazyObject(lambda: "hello")
    result = field.get_prep_value(wrapped)
    return (type(result).__name__, result)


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
