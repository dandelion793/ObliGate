import tempfile
import os
import sys
import django
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


def probe_1_textchoices_str_behavior():
    """
    O01: __str__ method of TextChoices enum members in django/db/models/enums.py should return the enum value (e.g., 'first') instead of the enum representation (e.g., 'MyChoice.FIRST_CHOICE') when called on field values
    O02: The TextChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    # Setup minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    # Define the models as in the change request
    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice, it is")
        SECOND_CHOICE = "second", _("The second choice, it is")

    # Test the __str__ behavior of the enum member itself
    return str(MyChoice.FIRST_CHOICE)


def probe_2_integerchoices_str_behavior():
    """
    O03: The IntegerChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyIntChoice(models.IntegerChoices):
        FIRST_CHOICE = 1, _("The first choice, it is")
        SECOND_CHOICE = 2, _("The second choice, it is")

    # Test the __str__ behavior of the enum member itself
    return str(MyIntChoice.FIRST_CHOICE)


def probe_3_charfield_with_textchoices_created_instance():
    """
    O05: Field accessors (like DeferredAttribute) should return the enum value's string representation, not the enum member's default string representation
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice, it is")

    class MyObject(models.Model):
        my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)

        class Meta:
            app_label = 'testing'

    # Create an instance with the enum member
    obj = MyObject(my_str_value=MyChoice.FIRST_CHOICE)
    
    # Access the field value - this should return the string value, not the enum representation
    return str(obj.my_str_value)


def probe_4_charfield_with_textchoices_retrieved_instance():
    """
    O05: Field accessors (like DeferredAttribute) should return the enum value's string representation, not the enum member's default string representation
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice, it is")

    class MyObject(models.Model):
        my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)

        class Meta:
            app_label = 'testing'

    # Create and save an instance
    obj = MyObject(my_str_value=MyChoice.FIRST_CHOICE)
    obj.save()
    
    # Retrieve the instance from database
    retrieved_obj = MyObject.objects.get(pk=obj.pk)
    
    # Access the field value - this should return the string value, not the enum representation
    return str(retrieved_obj.my_str_value)


def probe_5_integerfield_with_integerchoices_created_instance():
    """
    O05: Field accessors (like DeferredAttribute) should return the enum value's string representation, not the enum member's default string representation
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyIntChoice(models.IntegerChoices):
        FIRST_CHOICE = 42, _("The first choice, it is")

    class MyIntObject(models.Model):
        my_int_value = models.IntegerField(choices=MyIntChoice.choices)

        class Meta:
            app_label = 'testing'

    # Create an instance with the enum member
    obj = MyIntObject(my_int_value=MyIntChoice.FIRST_CHOICE)
    
    # Access the field value - this should return the integer value as string
    return str(obj.my_int_value)


def probe_6_integerfield_with_integerchoices_retrieved_instance():
    """
    O05: Field accessors (like DeferredAttribute) should return the enum value's string representation, not the enum member's default string representation
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyIntChoice(models.IntegerChoices):
        FIRST_CHOICE = 42, _("The first choice, it is")

    class MyIntObject(models.Model):
        my_int_value = models.IntegerField(choices=MyIntChoice.choices)

        class Meta:
            app_label = 'testing'

    # Create and save an instance
    obj = MyIntObject(my_int_value=MyIntChoice.FIRST_CHOICE)
    obj.save()
    
    # Retrieve the instance from database
    retrieved_obj = MyIntObject.objects.get(pk=obj.pk)
    
    # Access the field value - this should return the integer value as string
    return str(retrieved_obj.my_int_value)


def probe_7_non_enum_choices_preserved():
    """
    PRESERVE: Existing behavior for non-enum choices must be preserved - regular tuples/lists of choices should continue to work as before
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    # Use regular tuple choices (not TextChoices/IntegerChoices)
    CHOICES_TUPLE = [
        ('first', 'The first choice, it is'),
        ('second', 'The second choice, it is'),
    ]

    class MyObject(models.Model):
        my_str_value = models.CharField(max_length=10, choices=CHOICES_TUPLE)

        class Meta:
            app_label = 'testing'

    # Create an instance with a string value
    obj = MyObject(my_str_value='first')
    
    # Access the field value - should be unchanged (just the string)
    return str(obj.my_str_value)


def probe_8_textchoices_value_attribute():
    """
    O02: The TextChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice, it is")

    # Check that the value attribute exists and matches what __str__ returns
    return MyChoice.FIRST_CHOICE.value


def probe_9_integerchoices_value_attribute():
    """
    O03: The IntegerChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyIntChoice(models.IntegerChoices):
        FIRST_CHOICE = 123, _("The first choice, it is")

    # Check that the value attribute exists and matches what __str__ returns
    return MyIntChoice.FIRST_CHOICE.value


def probe_10_textchoices_label_attribute():
    """
    O02: The TextChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice, it is")

    # Check that the label attribute works as expected
    return MyChoice.FIRST_CHOICE.label


def probe_11_textchoices_choices_property():
    """
    O02: The TextChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyChoice(models.TextChoices):
        FIRST_CHOICE = "first", _("The first choice, it is")
        SECOND_CHOICE = "second", _("The second choice, it is")

    # Check that the choices property returns the expected structure
    return MyChoice.choices


def probe_12_integerchoices_choices_property():
    """
    O03: The IntegerChoices class in django/db/models/enums.py should ensure its enum members have proper __str__ behavior that returns the value
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_I18N=True,
        )
        django.setup()

    class MyIntChoice(models.IntegerChoices):
        FIRST_CHOICE = 1, _("The first choice, it is")
        SECOND_CHOICE = 2, _("The second choice, it is")

    # Check that the choices property returns the expected structure
    return MyIntChoice.choices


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
