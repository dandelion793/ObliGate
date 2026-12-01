import enum

# ---------------------------------------------------------------------------
# Django bootstrap – needed so that the ORM probes can create/save models.
# Non-ORM probes only need the field / enum class imports which work without
# full setup, but we do the setup once at module level so ORM probes can run.
# ---------------------------------------------------------------------------
import django
from django.conf import settings as _dj_settings

if not _dj_settings.configured:
    _dj_settings.configure(
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            }
        },
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
        ],
        DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
    )
if not django.apps.apps.ready:
    django.setup()

from django.db import connection, models
from django.db.models.enums import IntegerChoices, TextChoices

# ---- test enums ----------------------------------------------------------
class _PStrChoice(TextChoices):
    FIRST = "first", "First Choice"
    SECOND = "second", "Second Choice"
    EMPTY_VAL = "", "Empty"

class _PIntChoice(IntegerChoices):
    FIRST = 1, "First"
    SECOND = 2, "Second"
    ZERO = 0, "Zero"

# ---- test model ----------------------------------------------------------
class _PModel(models.Model):
    my_str_value = models.CharField(max_length=10, choices=_PStrChoice.choices)
    my_int_value = models.IntegerField(choices=_PIntChoice.choices)

    class Meta:
        app_label = "auth"

with connection.schema_editor() as _se:
    _se.create_model(_PModel)


# ========================== PROBES ========================================

def probe_01_charfield_to_python_textchoices():
    """O01: CharField.to_python returns plain str for a TextChoices member."""
    from django.db.models.fields import CharField

    field = CharField(max_length=10)
    result = field.to_python(_PStrChoice.FIRST)
    return {
        "type": type(result).__name__,
        "is_str": isinstance(result, str),
        "is_enum": isinstance(result, enum.Enum),
        "str_result": str(result),
        "eq_value": result == "first",
    }


def probe_02_charfield_to_python_plain_str():
    """O01: CharField.to_python with a plain str (non-enum) input."""
    from django.db.models.fields import CharField

    field = CharField(max_length=10)
    result = field.to_python("hello")
    return {
        "type": type(result).__name__,
        "is_str": isinstance(result, str),
        "is_enum": isinstance(result, enum.Enum),
        "value": result,
    }


def probe_03_charfield_to_python_none():
    """O01: CharField.to_python with None input (edge case)."""
    from django.db.models.fields import CharField

    field = CharField(max_length=10)
    result = field.to_python(None)
    return {
        "is_none": result is None,
    }


def probe_04_charfield_to_python_empty_enum():
    """O01: CharField.to_python with empty-string TextChoices member (edge case)."""
    from django.db.models.fields import CharField

    field = CharField(max_length=10)
    result = field.to_python(_PStrChoice.EMPTY_VAL)
    return {
        "type": type(result).__name__,
        "is_str": isinstance(result, str),
        "is_enum": isinstance(result, enum.Enum),
        "str_result": str(result),
        "eq_empty": result == "",
        "bool_val": bool(result),
    }


def probe_05_integerfield_to_python_integerchoices():
    """O02: IntegerField.to_python returns plain int for an IntegerChoices member."""
    from django.db.models.fields import IntegerField

    field = IntegerField()
    result = field.to_python(_PIntChoice.FIRST)
    return {
        "type": type(result).__name__,
        "is_int": isinstance(result, int),
        "is_enum": isinstance(result, enum.Enum),
        "str_result": str(result),
        "eq_value": result == 1,
    }


def probe_06_integerfield_to_python_plain_int():
    """O02: IntegerField.to_python with a plain int (non-enum) input."""
    from django.db.models.fields import IntegerField

    field = IntegerField()
    result = field.to_python(42)
    return {
        "type": type(result).__name__,
        "is_int": isinstance(result, int),
        "is_enum": isinstance(result, enum.Enum),
        "value": result,
    }


def probe_07_integerfield_to_python_none():
    """O02: IntegerField.to_python with None input (edge case)."""
    from django.db.models.fields import IntegerField

    field = IntegerField()
    result = field.to_python(None)
    return {
        "is_none": result is None,
    }


def probe_08_integerfield_to_python_zero_enum():
    """O02: IntegerField.to_python with zero-valued IntegerChoices member (edge case)."""
    from django.db.models.fields import IntegerField

    field = IntegerField()
    result = field.to_python(_PIntChoice.ZERO)
    return {
        "type": type(result).__name__,
        "is_int": isinstance(result, int),
        "is_enum": isinstance(result, enum.Enum),
        "str_result": str(result),
        "eq_zero": result == 0,
        "bool_val": bool(result),
    }


def probe_09_charfield_get_prep_value_enum():
    """O06: PRESERVE – CharField.get_prep_value prepares TextChoices member for DB."""
    from django.db.models.fields import CharField

    field = CharField(max_length=10)
    result = field.get_prep_value(_PStrChoice.FIRST)
    return {
        "type": type(result).__name__,
        "is_str": isinstance(result, str),
        "value": result,
        "eq_first": result == "first",
    }


def probe_10_integerfield_get_prep_value_enum():
    """O07: PRESERVE – IntegerField.get_prep_value prepares IntegerChoices member for DB."""
    from django.db.models.fields import IntegerField

    field = IntegerField()
    result = field.get_prep_value(_PIntChoice.FIRST)
    return {
        "type": type(result).__name__,
        "is_int": isinstance(result, int) and not isinstance(result, enum.Enum),
        "value": result,
        "eq_one": result == 1,
    }


def probe_11_textchoices_interface():
    """O08: PRESERVE – TextChoices public interface (choices, names, labels, values, label)."""
    return {
        "names": list(_PStrChoice.names),
        "choices": [
            (type(v).__name__, v, lbl) for v, lbl in _PStrChoice.choices
        ],
        "labels": list(_PStrChoice.labels),
        "values": [type(v).__name__ for v in _PStrChoice.values],
        "first_label": _PStrChoice.FIRST.label,
        "second_label": _PStrChoice.SECOND.label,
        "empty_label": _PStrChoice.EMPTY_VAL.label,
    }


def probe_12_integerchoices_interface():
    """O08: PRESERVE – IntegerChoices public interface (choices, names, labels, values, label)."""
    return {
        "names": list(_PIntChoice.names),
        "choices": [
            (type(v).__name__, v, lbl) for v, lbl in _PIntChoice.choices
        ],
        "labels": list(_PIntChoice.labels),
        "values": [type(v).__name__ for v in _PIntChoice.values],
        "first_label": _PIntChoice.FIRST.label,
        "second_label": _PIntChoice.SECOND.label,
        "zero_label": _PIntChoice.ZERO.label,
    }


def probe_13_choices_contains():
    """O08: PRESERVE – Choices.__contains__ behaviour unchanged."""
    return {
        "str_val_in": "first" in _PStrChoice,
        "str_val_not_in": "nope" in _PStrChoice,
        "member_in": _PStrChoice.FIRST in _PStrChoice,
        "int_val_in": 1 in _PIntChoice,
        "int_val_not_in": 99 in _PIntChoice,
        "int_member_in": _PIntChoice.FIRST in _PIntChoice,
    }


def probe_14_textchoices_str_behavior():
    """O09: PRESERVE – TextChoices members usable as plain str outside fields."""
    m = _PStrChoice.FIRST
    return {
        "concat_right": m + "_sfx",
        "concat_left": "pfx_" + m,
        "eq_plain": m == "first",
        "neq_plain": m != "second",
        "length": len(m),
        "upper": m.upper(),
        "contains_substr": "fir" in m,
        "format": f"{m}",
    }


def probe_15_integerchoices_int_behavior():
    """O10: PRESERVE – IntegerChoices members usable as plain int outside fields."""
    m = _PIntChoice.FIRST
    return {
        "add": m + 1,
        "mul": m * 3,
        "eq_plain": m == 1,
        "neq_plain": m != 2,
        "lt": m < 2,
        "gt": m > 0,
        "mod": m % 1,
    }


def probe_16_orm_create_str():
    """O03: After objects.create with TextChoices value, field is plain str."""
    _PModel.objects.all().delete()
    obj = _PModel.objects.create(
        my_str_value=_PStrChoice.FIRST, my_int_value=_PIntChoice.FIRST
    )
    val = obj.my_str_value
    return {
        "type": type(val).__name__,
        "is_str": isinstance(val, str),
        "is_enum": isinstance(val, enum.Enum),
        "str_result": str(val),
        "eq_first": val == "first",
    }


def probe_17_orm_create_int():
    """O04: After objects.create with IntegerChoices value, field is plain int."""
    _PModel.objects.all().delete()
    obj = _PModel.objects.create(
        my_str_value=_PStrChoice.FIRST, my_int_value=_PIntChoice.FIRST
    )
    val = obj.my_int_value
    return {
        "type": type(val).__name__,
        "is_int": isinstance(val, int),
        "is_enum": isinstance(val, enum.Enum),
        "str_result": str(val),
        "eq_one": val == 1,
    }


def probe_18_orm_retrieve_str():
    """O05: After DB retrieval, TextChoices field value is plain str."""
    _PModel.objects.all().delete()
    _PModel.objects.create(
        my_str_value=_PStrChoice.SECOND, my_int_value=_PIntChoice.SECOND
    )
    obj = _PModel.objects.last()
    val = obj.my_str_value
    return {
        "type": type(val).__name__,
        "is_str": isinstance(val, str),
        "is_enum": isinstance(val, enum.Enum),
        "str_result": str(val),
        "eq_second": val == "second",
    }


def probe_19_orm_retrieve_int():
    """O05: After DB retrieval, IntegerChoices field value is plain int."""
    _PModel.objects.all().delete()
    _PModel.objects.create(
        my_str_value=_PStrChoice.SECOND, my_int_value=_PIntChoice.SECOND
    )
    obj = _PModel.objects.last()
    val = obj.my_int_value
    return {
        "type": type(val).__name__,
        "is_int": isinstance(val, int),
        "is_enum": isinstance(val, enum.Enum),
        "str_result": str(val),
        "eq_two": val == 2,
    }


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
