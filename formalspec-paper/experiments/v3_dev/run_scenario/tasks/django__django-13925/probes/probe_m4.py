import tempfile
import os
import sys
import django
from django.conf import settings
from django.core.management import call_command
from django.db import models
from io import StringIO


def probe_01_inherited_pk_no_warning():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Reproduces the core scenario: models inheriting from ancestor with explicit PK should not trigger W042.
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models as described in the change request
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class User(Entity):
        username = models.CharField(max_length=100)

    # Capture system check output
    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    # Return whether W042 appears for User (it shouldn't)
    return 'models.W042' in output and 'User:' in output


def probe_02_abstract_parent_with_pk():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests inheritance from abstract base class with explicit PK.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class BaseEntity(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class ConcreteModel(BaseEntity):
        name = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'ConcreteModel:' in output


def probe_03_manual_pk_no_inheritance():
    """
    O03: _check_default_pk should preserve existing behavior for models that do not inherit from other models (i.e., models with manually defined primary keys should still trigger W042 if they are auto-created).
    Tests standalone model with manual PK - should still trigger W042 in unchanged code.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class StandaloneModel(models.Model):
        id = models.AutoField(primary_key=True)  # Manual but auto-created

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'StandaloneModel:' in output


def probe_04_no_pk_defined():
    """
    O04: _check_default_pk should preserve existing behavior for models that have no explicitly defined primary key (i.e., should still trigger W042 for auto-created default primary keys).
    Tests model with no PK defined - should trigger W042.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class NoPkModel(models.Model):
        name = models.CharField(max_length=100)
        # No primary key defined

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'NoPkModel:' in output


def probe_05_multiple_inheritance_levels():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests deeper inheritance chain: A -> B -> C, where A defines PK.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Root(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class Middle(Root):
        pass

    class Leaf(Middle):
        name = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'Leaf:' in output


def probe_06_concrete_parent_with_pk():
    """
    O02: _check_default_pk should only raise models.W042 when the primary key is auto-created and not inherited from a parent class.
    Tests inheritance from concrete parent (not abstract) with explicit PK.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class ConcreteParent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class ChildModel(ConcreteParent):
        child_field = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'ChildModel:' in output


def probe_07_explicit_pk_in_child():
    """
    PRESERVE: _check_default_pk should preserve existing behavior for models that do not inherit from other models.
    Tests model with explicit PK definition in child class (no inheritance) - should still trigger W042.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class ExplicitPkModel(models.Model):
        id = models.BigAutoField(primary_key=True)  # Explicit but different type

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'ExplicitPkModel:' in output


def probe_08_mixed_inheritance():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests mixed scenario: some models inherit PK, some don't, in same run.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class BaseWithPk(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class InheritedModel(BaseWithPk):
        field = models.CharField(max_length=100)

    class NonInheritedModel(models.Model):
        name = models.CharField(max_length=100)
        # No PK defined - should trigger W042

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    # Check if W042 appears for NonInheritedModel (should) but not for InheritedModel (should not)
    has_warning_for_non_inherited = 'models.W042' in output and 'NonInheritedModel:' in output
    has_warning_for_inherited = 'models.W042' in output and 'InheritedModel:' in output

    return (has_warning_for_non_inherited, has_warning_for_inherited)


def probe_09_proxy_model_inheritance():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests proxy model inheriting from parent with explicit PK.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class BaseWithPk(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class ProxyModel(BaseWithPk):
        class Meta:
            proxy = True

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'ProxyModel:' in output


def probe_10_one_to_one_inheritance():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests OneToOneField inheritance pattern mentioned in the source code.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class Child(Parent):
        # This creates a OneToOneField ptr in Django's inheritance logic
        extra_field = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'Child:' in output


def probe_11_default_auto_field_setting():
    """
    PRESERVE: _check_default_pk should preserve existing behavior for models that have no explicitly defined primary key.
    Tests that DEFAULT_AUTO_FIELD setting doesn't affect inherited PK behavior.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DEFAULT_AUTO_FIELD='django.db.models.BigAutoField',
            USE_TZ=True,
        )
        django.setup()

    class BaseWithPk(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class InheritedModel(BaseWithPk):
        field = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    return 'models.W042' in output and 'InheritedModel:' in output


def probe_12_no_warning_on_inherited_pk():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Direct test: verify no W042 warning is generated for inherited PK case.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Ancestor(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class Descendant(Ancestor):
        title = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    # Count W042 warnings specifically for Descendant
    lines = output.split('\n')
    w042_descendant_lines = [line for line in lines if 'models.W042' in line and 'Descendant:' in line]
    return len(w042_descendant_lines)


def probe_13_warning_on_auto_created_pk():
    """
    O04: _check_default_pk should preserve existing behavior for models that have no explicitly defined primary key.
    Confirm W042 is raised for auto-created PK in non-inherited case.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class AutoCreatedModel(models.Model):
        name = models.CharField(max_length=100)
        # Django will auto-create 'id' field

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    # Count W042 warnings for this model
    lines = output.split('\n')
    w042_lines = [line for line in lines if 'models.W042' in line and 'AutoCreatedModel:' in line]
    return len(w042_lines)


def probe_14_inherited_vs_manual_comparison():
    """
    O02: _check_default_pk should only raise models.W042 when the primary key is auto-created and not inherited from a parent class.
    Compare two models: one with inherited PK (should not warn), one with manual PK definition (should warn).
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Parent(models.Model):
        id = models.AutoField(primary_key=True)

        class Meta:
            abstract = True

    class InheritedChild(Parent):
        data = models.CharField(max_length=100)

    class ManualChild(models.Model):
        id = models.AutoField(primary_key=True)
        data = models.CharField(max_length=100)

    out = StringIO()
    call_command('check', stdout=out, stderr=out)
    output = out.getvalue()

    # Check warnings for both models
    inherited_has_warning = any('models.W042' in line and 'InheritedChild:' in line for line in output.split('\n'))
    manual_has_warning = any('models.W042' in line and 'ManualChild:' in line for line in output.split('\n'))

    return (inherited_has_warning, manual_has_warning)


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
