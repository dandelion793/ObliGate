import tempfile
import os
import sys
from unittest import mock

def probe_01_custom_manager_with_select_related():
    """
    O04: The serialization of m2m relations should work correctly when the related model has a custom manager that uses select_related in its get_queryset method.
    Reproduces the exact scenario from the change request with TestTagManager using select_related.
    """
    # Set up minimal Django settings
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models inline
    from django.db import models
    from django.db.models import Manager

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTagManager(Manager):
        def get_queryset(self):
            qs = super().get_queryset()
            qs = qs.select_related("master")
            return qs

    class TestTag(models.Model):
        objects = TestTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    # Create test data
    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    # Attempt serialization - this should succeed with the fix
    from django.core import serializers
    return serializers.serialize("json", [test])


def probe_02_default_manager_no_select_related():
    """
    PRESERVE: Existing serialization behavior for m2m relations without custom managers using select_related must be preserved.
    Uses default manager (no select_related) to verify normal case still works.
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTag(models.Model):
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    from django.core import serializers
    return serializers.serialize("json", [test])


def probe_03_only_pk_on_related_manager():
    """
    O01: handle_m2m_field should not call .only("pk") on a RelatedManager that already has select_related applied.
    This probe tests the specific problematic pattern that causes the FieldError.
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models
    from django.db.models import Manager

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTagManager(Manager):
        def get_queryset(self):
            qs = super().get_queryset()
            qs = qs.select_related("master")
            return qs

    class TestTag(models.Model):
        objects = TestTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    # This is the problematic call that should be avoided in handle_m2m_field
    # We trigger it by serializing, which internally calls .only("pk") on the RelatedManager
    from django.core import serializers
    return serializers.serialize("json", [test])


def probe_04_workaround_with_simple_default_manager():
    """
    PRESERVE: Workaround is to set simple default manager. Verify this still works as expected.
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTag(models.Model):
        # default = Manager()  # solution is to define custom default manager
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    from django.core import serializers
    return serializers.serialize("json", [test])


def probe_05_natural_foreign_keys_disabled():
    """
    O02: handle_m2m_field should preserve existing behavior for normal cases where no custom manager with select_related is used.
    Tests with natural foreign keys disabled (default behavior).
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTag(models.Model):
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    from django.core import serializers
    # Use default options (natural_foreign_keys=False)
    return serializers.serialize("json", [test])


def probe_06_natural_foreign_keys_enabled():
    """
    O05: Existing serialization behavior for m2m relations without custom managers using select_related must be preserved.
    Tests with natural foreign keys enabled to ensure compatibility.
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTag(models.Model):
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    # Add natural_key method to enable natural foreign keys
    def natural_key(self):
        return (self.name,)
    TestTag.natural_key = natural_key

    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    from django.core import serializers
    return serializers.serialize("json", [test], use_natural_foreign_keys=True)


def probe_07_custom_manager_with_select_related_and_natural_keys():
    """
    O03: handle_m2m_field should handle the case where the RelatedManager's queryset already has select_related applied by avoiding conflicting query optimizations.
    Tests custom manager with select_related AND natural foreign keys.
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models
    from django.db.models import Manager

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTagManager(Manager):
        def get_queryset(self):
            qs = super().get_queryset()
            qs = qs.select_related("master")
            return qs

    class TestTag(models.Model):
        objects = TestTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    def natural_key(self):
        return (self.name,)
    TestTag.natural_key = natural_key

    tag_master = TestTagMaster.objects.create(name="master")
    tag = TestTag.objects.create(name="tag", master=tag_master)
    test = Test.objects.create(name="test")
    test.tags.add(tag)

    from django.core import serializers
    return serializers.serialize("json", [test], use_natural_foreign_keys=True)


def probe_08_multiple_tags_with_custom_manager():
    """
    O04: The serialization of m2m relations should work correctly when the related model has a custom manager that uses select_related in its get_queryset method.
    Tests with multiple tags to ensure the fix handles multiple objects.
    """
    import django
    from django.conf import settings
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'test_app',
            ],
            USE_TZ=True,
        )
        django.setup()

    from django.db import models
    from django.db.models import Manager

    class TestTagMaster(models.Model):
        name = models.CharField(max_length=120)

    class TestTagManager(Manager):
        def get_queryset(self):
            qs = super().get_queryset()
            qs = qs.select_related("master")
            return qs

    class TestTag(models.Model):
        objects = TestTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)

    class Test(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(TestTag, blank=True)

    tag_master1 = TestTagMaster.objects.create(name="master1")
    tag_master2 = TestTagMaster.objects.create(name="master2")
    tag1 = TestTag.objects.create(name="tag1", master=tag_master1)
    tag2 = TestTag.objects.create(name="tag2", master=tag_master2)
    test = Test.objects.create(name="test")
    test.tags.add(tag1, tag2)

    from django.core import serializers
    return serializers.serialize("json", [test])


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
