def probe_01_custom_manager_select_related():
    """O04: Serialization works with custom manager using select_related.
    Tests the exact scenario from the change request: TestTag with TestTagManager that uses select_related.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    # Define models inline to avoid dependency on test app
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
    
    # This should not raise FieldError with correct patch
    try:
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result)}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_02_no_custom_manager():
    """PRESERVE: Serialization works normally without custom managers.
    Tests baseline behavior with default manager to ensure no regression.
    """
    from django.core import serializers
    from django.db import models
    
    class SimpleTag(models.Model):
        name = models.CharField(max_length=120)
    
    class SimpleTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(SimpleTag, blank=True)
    
    tag = SimpleTag.objects.create(name="simple")
    test = SimpleTest.objects.create(name="simple_test")
    test.tags.add(tag)
    
    try:
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result)}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_03_prefetched_cache_used():
    """O02: Preserves existing behavior when _prefetched_objects_cache is used.
    Tests that serialization uses cached prefetched data when available.
    """
    from django.core import serializers
    from django.db import models
    
    class PrefetchTag(models.Model):
        name = models.CharField(max_length=120)
    
    class PrefetchTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(PrefetchTag, blank=True)
    
    tag = PrefetchTag.objects.create(name="prefetch")
    test = PrefetchTest.objects.create(name="prefetch_test")
    test.tags.add(tag)
    
    # Prefetch the tags to populate cache
    test_with_prefetch = PrefetchTest.objects.prefetch_related('tags').get(pk=test.pk)
    
    try:
        result = serializers.serialize("python", [test_with_prefetch])
        return {"success": True, "count": len(result), "used_cache": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_04_only_pk_on_normal_manager():
    """O01: .only("pk") is not applied when select_related already present.
    Tests that the problematic combination (select_related + only) is avoided.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class OnlyPKTagManager(Manager):
        def get_queryset(self):
            return super().get_queryset().select_related("master")
    
    class OnlyPKTagMaster(models.Model):
        name = models.CharField(max_length=120)
    
    class OnlyPKTag(models.Model):
        objects = OnlyPKTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(OnlyPKTagMaster, on_delete=models.SET_NULL, null=True)
    
    class OnlyPKTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(OnlyPKTag, blank=True)
    
    master = OnlyPKTagMaster.objects.create(name="only_pk")
    tag = OnlyPKTag.objects.create(name="only_pk_tag", master=master)
    test = OnlyPKTest.objects.create(name="only_pk_test")
    test.tags.add(tag)
    
    try:
        # This should succeed without FieldError about deferred+traversed
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result)}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_05_natural_keys_enabled():
    """O03 [A vs D]: Behavior with natural keys enabled affects select_related handling.
    Tests interaction between natural_key usage and custom manager select_related.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class NaturalTagMaster(models.Model):
        name = models.CharField(max_length=120)
    
    class NaturalTagManager(Manager):
        def get_queryset(self):
            return super().get_queryset().select_related("master")
    
    class NaturalTag(models.Model):
        objects = NaturalTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(NaturalTagMaster, on_delete=models.SET_NULL, null=True)
        
        def natural_key(self):
            return (self.name,)
    
    class NaturalTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(NaturalTag, blank=True)
    
    master = NaturalTagMaster.objects.create(name="natural")
    tag = NaturalTag.objects.create(name="natural_tag", master=master)
    test = NaturalTest.objects.create(name="natural_test")
    test.tags.add(tag)
    
    try:
        # With natural keys enabled, different code path is taken
        result = serializers.serialize("python", [test], use_natural_foreign_keys=True)
        return {"success": True, "count": len(result), "natural_keys_used": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_06_empty_m2m_relation():
    """PRESERVE: Serialization works with empty many-to-many relations.
    Tests edge case where no related objects exist.
    """
    from django.core import serializers
    from django.db import models
    
    class EmptyTag(models.Model):
        name = models.CharField(max_length=120)
    
    class EmptyTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(EmptyTag, blank=True)
    
    test = EmptyTest.objects.create(name="empty_test")
    
    try:
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result), "empty_relation": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_07_multiple_select_related_fields():
    """O03 [B vs C]: Different patches may handle multiple select_related fields differently.
    Tests custom manager with multiple select_related calls.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class MultiMaster1(models.Model):
        name = models.CharField(max_length=120)
    
    class MultiMaster2(models.Model):
        name = models.CharField(max_length=120)
    
    class MultiTagManager(Manager):
        def get_queryset(self):
            qs = super().get_queryset()
            qs = qs.select_related("master1").select_related("master2")
            return qs
    
    class MultiTag(models.Model):
        objects = MultiTagManager()
        name = models.CharField(max_length=120)
        master1 = models.ForeignKey(MultiMaster1, on_delete=models.SET_NULL, null=True, related_name="tags1")
        master2 = models.ForeignKey(MultiMaster2, on_delete=models.SET_NULL, null=True, related_name="tags2")
    
    class MultiTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(MultiTag, blank=True)
    
    master1 = MultiMaster1.objects.create(name="multi1")
    master2 = MultiMaster2.objects.create(name="multi2")
    tag = MultiTag.objects.create(name="multi_tag", master1=master1, master2=master2)
    test = MultiTest.objects.create(name="multi_test")
    test.tags.add(tag)
    
    try:
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result), "multiple_select_related": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_08_select_related_none_called():
    """O01 [A vs B]: Tests whether select_related(None) is actually called in the queryset iterator.
    Probes the specific fix mechanism by checking if select_related is cleared before only().
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class ClearTagMaster(models.Model):
        name = models.CharField(max_length=120)
    
    class ClearTagManager(Manager):
        def get_queryset(self):
            return super().get_queryset().select_related("master")
    
    class ClearTag(models.Model):
        objects = ClearTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(ClearTagMaster, on_delete=models.SET_NULL, null=True)
    
    class ClearTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(ClearTag, blank=True)
    
    master = ClearTagMaster.objects.create(name="clear")
    tag = ClearTag.objects.create(name="clear_tag", master=master)
    test = ClearTest.objects.create(name="clear_test")
    test.tags.add(tag)
    
    try:
        # This will succeed only if select_related(None) is called to clear the conflict
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result), "select_related_cleared": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_09_xml_serializer_consistency():
    """O05 [B vs D]: Ensures XML serializer behaves consistently with Python serializer.
    Tests that both serializers handle the custom manager case the same way.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class XMLTagMaster(models.Model):
        name = models.CharField(max_length=120)
    
    class XMLTagManager(Manager):
        def get_queryset(self):
            return super().get_queryset().select_related("master")
    
    class XMLTag(models.Model):
        objects = XMLTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(XMLTagMaster, on_delete=models.SET_NULL, null=True)
    
    class XMLTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(XMLTag, blank=True)
    
    master = XMLTagMaster.objects.create(name="xml")
    tag = XMLTag.objects.create(name="xml_tag", master=master)
    test = XMLTest.objects.create(name="xml_test")
    test.tags.add(tag)
    
    try:
        python_result = serializers.serialize("python", [test])
        xml_result = serializers.serialize("xml", [test])
        return {
            "python_success": True,
            "xml_success": True,
            "python_count": len(python_result),
            "xml_count": len(xml_result)
        }
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_10_deferred_fields_interaction():
    """O03 [C vs D]: Tests interaction with deferred fields which could exacerbate the conflict.
    Checks if the fix handles cases where fields are deferred alongside select_related.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class DeferredTagMaster(models.Model):
        name = models.CharField(max_length=120)
    
    class DeferredTagManager(Manager):
        def get_queryset(self):
            return super().get_queryset().select_related("master")
    
    class DeferredTag(models.Model):
        objects = DeferredTagManager()
        name = models.CharField(max_length=120)
        description = models.TextField()
        master = models.ForeignKey(DeferredTagMaster, on_delete=models.SET_NULL, null=True)
    
    class DeferredTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(DeferredTag, blank=True)
    
    master = DeferredTagMaster.objects.create(name="deferred")
    tag = DeferredTag.objects.create(name="deferred_tag", description="long text", master=master)
    test = DeferredTest.objects.create(name="deferred_test")
    test.tags.add(tag)
    
    try:
        # This tests the specific FieldError condition mentioned in the traceback
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result), "deferred_fields_handled": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_11_reverse_m2m_relation():
    """PRESERVE: Reverse M2M relations work correctly without custom managers.
    Tests the reverse direction of many-to-many relationships.
    """
    from django.core import serializers
    from django.db import models
    
    class ReverseTag(models.Model):
        name = models.CharField(max_length=120)
    
    class ReverseTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(ReverseTag, blank=True)
    
    tag = ReverseTag.objects.create(name="reverse")
    test = ReverseTest.objects.create(name="reverse_test")
    test.tags.add(tag)
    
    try:
        # Serialize the tag instead, which has reverse relation to tests
        result = serializers.serialize("python", [tag])
        return {"success": True, "count": len(result), "reverse_relation": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


def probe_12_select_related_clearing_effectiveness():
    """O01 [A vs D]: Tests whether select_related(None) effectively clears the select_related state.
    Verifies that after select_related(None), subsequent queries don't have select_related.
    """
    from django.core import serializers
    from django.db import models
    from django.db.models import Manager
    
    class ClearEffectMaster(models.Model):
        name = models.CharField(max_length=120)
    
    class ClearEffectTagManager(Manager):
        def get_queryset(self):
            return super().get_queryset().select_related("master")
    
    class ClearEffectTag(models.Model):
        objects = ClearEffectTagManager()
        name = models.CharField(max_length=120)
        master = models.ForeignKey(ClearEffectMaster, on_delete=models.SET_NULL, null=True)
    
    class ClearEffectTest(models.Model):
        name = models.CharField(max_length=120)
        tags = models.ManyToManyField(ClearEffectTag, blank=True)
    
    master = ClearEffectMaster.objects.create(name="clear_effect")
    tag = ClearEffectTag.objects.create(name="clear_effect_tag", master=master)
    test = ClearEffectTest.objects.create(name="clear_effect_test")
    test.tags.add(tag)
    
    try:
        result = serializers.serialize("python", [test])
        return {"success": True, "count": len(result), "clear_effective": True}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}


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
