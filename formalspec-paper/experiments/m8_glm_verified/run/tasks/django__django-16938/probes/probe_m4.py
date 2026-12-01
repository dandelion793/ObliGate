import os
import sys
import types
import json
import io

# ============================================================
# Django Configuration and Setup
# ============================================================

_testapp = types.ModuleType('testapp')
_testapp.__path__ = []
sys.modules['testapp'] = _testapp

os.environ['DJANGO_SETTINGS_MODULE'] = 'probe_settings'
_probe_settings = types.ModuleType('probe_settings')
_probe_settings.DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}
_probe_settings.INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'testapp',
]
_probe_settings.DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'
_probe_settings.USE_TZ = False
sys.modules['probe_settings'] = _probe_settings

import django
django.setup()

from django.db import models, connection
from django.core import serializers

# ============================================================
# Model Definitions
# ============================================================

class TestTagMaster(models.Model):
    name = models.CharField(max_length=120)
    class Meta:
        app_label = 'testapp'

class TestTagManager(models.Manager):
    def get_queryset(self):
        qs = super().get_queryset()
        qs = qs.select_related("master")
        return qs

class TestTag(models.Model):
    objects = TestTagManager()
    name = models.CharField(max_length=120)
    master = models.ForeignKey(TestTagMaster, on_delete=models.SET_NULL, null=True)
    class Meta:
        app_label = 'testapp'

class Test(models.Model):
    name = models.CharField(max_length=120)
    tags = models.ManyToManyField(TestTag, blank=True)
    class Meta:
        app_label = 'testapp'

class SimpleTag(models.Model):
    name = models.CharField(max_length=120)
    class Meta:
        app_label = 'testapp'

class SimpleTest(models.Model):
    name = models.CharField(max_length=120)
    tags = models.ManyToManyField(SimpleTag, blank=True)
    class Meta:
        app_label = 'testapp'

class NatTagMaster(models.Model):
    name = models.CharField(max_length=120, unique=True)
    class Meta:
        app_label = 'testapp'

class NatTagManager(models.Manager):
    def get_queryset(self):
        qs = super().get_queryset()
        qs = qs.select_related("master")
        return qs

class NatTag(models.Model):
    objects = NatTagManager()
    name = models.CharField(max_length=120, unique=True)
    master = models.ForeignKey(NatTagMaster, on_delete=models.SET_NULL, null=True)
    class Meta:
        app_label = 'testapp'
    def natural_key(self):
        return (self.name,)

class NatTest(models.Model):
    name = models.CharField(max_length=120)
    tags = models.ManyToManyField(NatTag, blank=True)
    class Meta:
        app_label = 'testapp'

# ============================================================
# Create Database Tables
# ============================================================

with connection.schema_editor() as schema_editor:
    for model_cls in [TestTagMaster, TestTag, Test, SimpleTag, SimpleTest,
                      NatTagMaster, NatTag, NatTest]:
        schema_editor.create_model(model_cls)
    for model_cls in [Test, SimpleTest, NatTest]:
        field = model_cls._meta.get_field('tags')
        through = field.remote_field.through
        schema_editor.create_model(through)

# ============================================================
# Insert Test Data
# ============================================================

tag_master = TestTagMaster.objects.create(name="master1")
tag1 = TestTag.objects.create(name="tag1", master=tag_master)
tag2 = TestTag.objects.create(name="tag2", master=None)
test1 = Test.objects.create(name="test1")
test1.tags.add(tag1, tag2)

simple_tag1 = SimpleTag.objects.create(name="simple1")
simple_test1 = SimpleTest.objects.create(name="simple_test1")
simple_test1.tags.add(simple_tag1)

nat_master = NatTagMaster.objects.create(name="nat_master1")
nat_tag1 = NatTag.objects.create(name="nat_tag1", master=nat_master)
nat_test1 = NatTest.objects.create(name="nat_test1")
nat_test1.tags.add(nat_tag1)

test_empty = Test.objects.create(name="test_empty")
test_null_fk = Test.objects.create(name="test_null_fk")
test_null_fk.tags.add(tag2)

# ============================================================
# Probe Functions
# ============================================================

def probe_01_json_m2m_select_related():
    """O01: Serialize to JSON with m2m field pointing to model whose default manager uses select_related"""
    result = serializers.serialize("json", [test1])
    data = json.loads(result)
    return data[0]["fields"]["tags"]

def probe_02_xml_m2m_select_related():
    """O02: Serialize to XML with m2m field pointing to model whose default manager uses select_related"""
    result = serializers.serialize("xml", [test1])
    return "xml_serialization_success"

def probe_03_python_m2m_select_related():
    """O03: Python serializer handle_m2m_field non-natural-key branch with select_related manager must clear select_related before only("pk")"""
    result = serializers.serialize("python", [test1])
    return result[0]["fields"]["tags"]

def probe_04_xml_serializer_m2m_select_related():
    """O04: XML serializer handle_m2m_field non-natural-key branch with select_related manager must clear select_related before only("pk")"""
    stream = io.BytesIO()
    from django.core.serializers.xml_serializer import Serializer as XMLSerializer
    s = XMLSerializer()
    s.serialize([test1], stream=stream)
    return "xml_direct_success"

def probe_05_python_natural_key():
    """O05: Python serializer natural-key branch for m2m should continue to work"""
    result = serializers.serialize("python", [nat_test1], use_natural_foreign_keys=True)
    return result[0]["fields"]["tags"]

def probe_06_xml_natural_key():
    """O06: XML serializer natural-key branch for m2m should continue to work"""
    result = serializers.serialize("xml", [nat_test1], use_natural_foreign_keys=True)
    return "xml_natural_key_success"

def probe_07_json_no_select_related():
    """PRESERVE: JSON serialization of m2m for model without select_related manager still works"""
    result = serializers.serialize("json", [simple_test1])
    data = json.loads(result)
    return data[0]["fields"]["tags"]

def probe_08_xml_no_select_related():
    """PRESERVE: XML serialization of m2m for model without select_related manager still works"""
    result = serializers.serialize("xml", [simple_test1])
    return "xml_no_sr_success"

def probe_09_json_output_pks_only():
    """O08: JSON output for m2m non-natural-key case contains only PKs as integers"""
    result = serializers.serialize("json", [simple_test1])
    data = json.loads(result)
    tags = data[0]["fields"]["tags"]
    return {"tags": tags, "all_int": all(isinstance(t, int) for t in tags)}

def probe_10_xml_output_pks():
    """O08: XML output for m2m non-natural-key case contains pk attributes on object elements"""
    result = serializers.serialize("xml", [simple_test1])
    import xml.etree.ElementTree as ET
    root = ET.fromstring(result)
    m2m_fields = [f for f in root.iter('field') if f.get('name') == 'tags']
    if m2m_fields:
        objects = list(m2m_fields[0].iter('object'))
        pks = [obj.get('pk') for obj in objects]
        return {"pks": pks, "count": len(pks)}
    return {"pks": [], "count": 0}

def probe_11_natural_key_with_select_related():
    """PRESERVE: Natural key serialization works even when related model's manager uses select_related"""
    result = serializers.serialize("python", [nat_test1], use_natural_foreign_keys=True)
    tags = result[0]["fields"]["tags"]
    return {"tags": tags, "is_list_of_lists": all(isinstance(t, list) for t in tags)}

def probe_12_empty_m2m_select_related():
    """Edge case: Empty m2m relation with select_related manager on related model"""
    result = serializers.serialize("json", [test_empty])
    data = json.loads(result)
    return data[0]["fields"]["tags"]

def probe_13_null_fk_select_related():
    """Edge case: M2M related object with null FK in the select_related field"""
    result = serializers.serialize("json", [test_null_fk])
    data = json.loads(result)
    return data[0]["fields"]["tags"]

def probe_14_jsonl_m2m_select_related():
    """Additional format: JSONL serialization with m2m pointing to model with select_related manager"""
    result = serializers.serialize("jsonl", [test1])
    data = json.loads(result.strip())
    return data["fields"]["tags"]

def probe_15_python_serializer_structure():
    """PRESERVE: Python serializer output structure remains correct with model/pk/fields keys"""
    result = serializers.serialize("python", [simple_test1])
    obj = result[0]
    return {"has_model": "model" in obj, "has_pk": "pk" in obj, "has_fields": "fields" in obj}

def probe_16_natural_key_xml_with_select_related():
    """PRESERVE: XML natural key serialization includes natural elements when related model has select_related manager"""
    result = serializers.serialize("xml", [nat_test1], use_natural_foreign_keys=True)
    return {"has_natural": "<natural>" in result}

def probe_17_multiple_m2m_objects():
    """Edge case: Multiple m2m related objects with select_related manager on related model"""
    result = serializers.serialize("json", [test1])
    data = json.loads(result)
    tags = data[0]["fields"]["tags"]
    return {"count": len(tags), "tags": tags}

def probe_18_m2m_field_name_in_output():
    """PRESERVE: M2M field name is correctly preserved in serialized output"""
    result = serializers.serialize("python", [simple_test1])
    return "tags" in result[0]["fields"]

def probe_19_prefetched_m2m_select_related():
    """Edge case: Prefetched m2m relation bypasses queryset_iterator even with select_related manager"""
    test_with_prefetch = Test.objects.prefetch_related('tags').get(name="test1")
    result = serializers.serialize("json", [test_with_prefetch])
    data = json.loads(result)
    return data[0]["fields"]["tags"]

def probe_20_python_m2m_pk_values():
    """O08: Python serializer m2m output contains only PK values matching related object primary keys"""
    result = serializers.serialize("python", [simple_test1])
    tags = result[0]["fields"]["tags"]
    return {"tags": tags, "match_expected": tags == [simple_tag1.pk]}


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
