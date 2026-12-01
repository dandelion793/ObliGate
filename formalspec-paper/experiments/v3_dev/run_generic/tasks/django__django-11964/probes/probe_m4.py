import enum
from django.db import models
from django.utils.translation import gettext_lazy as _


def probe_01_textchoices_str_returns_value():
    """O01: __str__ method of TextChoices enum members should return the enum value (e.g., 'first') instead of the enum representation"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
        SECOND_CHOICE = "second", _("The second choice")
    return str(MyChoice.FIRST_CHOICE)


def probe_02_integerchoices_str_returns_value():
    """O03: __str__ method of IntegerChoices enum members should return the enum value (e.g., 1) instead of the enum representation"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
        SECOND = 2, _("Second")
    return str(MyIntChoice.FIRST)


def probe_03_textchoices_value_type():
    """O02: TextChoices enum members should have proper __str__ behavior that returns the value"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
    return type(MyChoice.FIRST_CHOICE).__name__


def probe_04_integerchoices_value_type():
    """O03: IntegerChoices enum members should have proper __str__ behavior that returns the value"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
    return type(MyIntChoice.FIRST).__name__


def probe_05_textchoices_member_str_vs_value():
    """O01: Compare str() result with actual value for TextChoices member"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
    member = MyChoice.FIRST_CHOICE
    return {"str_result": str(member), "value": member.value, "equal": str(member) == member.value}


def probe_06_integerchoices_member_str_vs_value():
    """O03: Compare str() result with actual value for IntegerChoices member"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
    member = MyIntChoice.FIRST
    return {"str_result": str(member), "value": member.value, "equal": str(member) == str(member.value)}


def probe_07_textchoices_choices_attribute():
    """PRESERVE: TextChoices.choices should still return list of (value, label) tuples"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
        SECOND_CHOICE = "second", _("The second choice")
    choices = MyChoice.choices
    return {"length": len(choices), "first_value": choices[0][0] if choices else None, "first_label": choices[0][1] if choices else None}


def probe_08_integerchoices_choices_attribute():
    """PRESERVE: IntegerChoices.choices should still return list of (value, label) tuples"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
        SECOND = 2, _("Second")
    choices = MyIntChoice.choices
    return {"length": len(choices), "first_value": choices[0][0] if choices else None, "first_label": choices[0][1] if choices else None}


def probe_09_textchoices_labels_attribute():
    """PRESERVE: TextChoices.labels should still return list of labels"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
        SECOND_CHOICE = "second", _("The second choice")
    return MyChoice.labels


def probe_10_integerchoices_values_attribute():
    """PRESERVE: IntegerChoices.values should still return list of values"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
        SECOND = 2, _("Second")
    return MyIntChoice.values


def probe_11_textchoices_empty_handling():
    """O02: TextChoices with __empty__ should handle str() correctly on empty member"""
    class MyChoice(models.TextChoices):
        __empty__ = _("Nothing selected")
        FIRST_CHOICE = "first", _("The first choice")
    # Test the __empty__ member's string representation
    return str(MyChoice.__empty__)


def probe_12_integerchoices_empty_handling():
    """O03: IntegerChoices with __empty__ should handle str() correctly on empty member"""
    class MyIntChoice(models.IntegerChoices):
        __empty__ = _("Nothing selected")
        FIRST = 1, _("First")
    # Test the __empty__ member's string representation
    return str(MyIntChoice.__empty__)


def probe_13_textchoices_name_property():
    """PRESERVE: TextChoices members should still have correct name property"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
    return MyChoice.FIRST_CHOICE.name


def probe_14_textchoices_label_property():
    """PRESERVE: TextChoices members should still have correct label property"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
    return MyChoice.FIRST_CHOICE.label


def probe_15_integerchoices_name_property():
    """PRESERVE: IntegerChoices members should still have correct name property"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
    return MyIntChoice.FIRST.name


def probe_16_integerchoices_label_property():
    """PRESERVE: IntegerChoices members should still have correct label property"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
    return MyIntChoice.FIRST.label


def probe_17_textchoices_membership():
    """PRESERVE: TextChoices should still support membership testing with values"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
        SECOND_CHOICE = "second", _("The second choice")
    return "first" in MyChoice


def probe_18_integerchoices_membership():
    """PRESERVE: IntegerChoices should still support membership testing with values"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
        SECOND = 2, _("Second")
    return 1 in MyIntChoice


def probe_19_textchoices_iterable():
    """PRESERVE: TextChoices should still be iterable over members"""
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice")
        SECOND_CHOICE = "second", _("The second choice")
    members = list(MyChoice)
    return [{"name": m.name, "value": m.value} for m in members]


def probe_20_integerchoices_iterable():
    """PRESERVE: IntegerChoices should still be iterable over members"""
    class MyIntChoice(models.IntegerChoices):
        FIRST = 1, _("First")
        SECOND = 2, _("Second")
    members = list(MyIntChoice)
    return [{"name": m.name, "value": m.value} for m in members]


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
