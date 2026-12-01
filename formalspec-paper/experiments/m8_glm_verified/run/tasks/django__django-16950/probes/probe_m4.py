"""
Behaviour probes for Django Admin Inline UUIDField default value bug.
Tests BaseInlineFormSet handling of parent UUIDField defaults with FK to_field.
"""

import os
import sys
import tempfile
import uuid as _uuid

_SETUP_DONE = False


def _ensure_setup():
    global _SETUP_DONE
    if _SETUP_DONE:
        return
    _SETUP_DONE = True

    tmpdir = tempfile.mkdtemp(prefix="djp_")
    app_dir = os.path.join(tmpdir, "probe_inline_app")
    os.makedirs(app_dir, exist_ok=True)

    with open(os.path.join(app_dir, "__init__.py"), "w") as f:
        f.write("")

    with open(os.path.join(app_dir, "apps.py"), "w") as f:
        f.write(
            "from django.apps import AppConfig\n"
            "class ProbeInlineAppConfig(AppConfig):\n"
            "    name = 'probe_inline_app'\n"
            "    label = 'probe_inline_app'\n"
            "    default_auto_field = 'django.db.models.BigAutoField'\n"
        )

    with open(os.path.join(app_dir, "models.py"), "w") as f:
        f.write(
            "import uuid\n"
            "from django.db import models\n"
            "\n"
            "class UUIDModel(models.Model):\n"
            "    pkid = models.BigAutoField(primary_key=True, editable=False)\n"
            "    id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)\n"
            "    class Meta:\n"
            "        abstract = True\n"
            "\n"
            "class Thing(UUIDModel):\n"
            "    name = models.CharField(max_length=191)\n"
            "\n"
            "class SubThing(models.Model):\n"
            "    name = models.CharField(max_length=191)\n"
            "    thing = models.ForeignKey(\n"
            "        'probe_inline_app.Thing',\n"
            "        to_field='id',\n"
            "        on_delete=models.CASCADE,\n"
            "        related_name='subthings',\n"
            "    )\n"
            "\n"
            "class RegularThing(models.Model):\n"
            "    name = models.CharField(max_length=191)\n"
            "\n"
            "class RegularSubThing(models.Model):\n"
            "    name = models.CharField(max_length=191)\n"
            "    thing = models.ForeignKey(\n"
            "        'probe_inline_app.RegularThing',\n"
            "        on_delete=models.CASCADE,\n"
            "        related_name='regsubthings',\n"
            "    )\n"
        )

    sys.path.insert(0, tmpdir)

    from django.conf import settings

    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "probe_inline_app",
            ],
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        )

    import django

    django.setup()

    from django.core.management import call_command

    call_command("migrate", "--run-syncdb", verbosity=0)


# ---------------------------------------------------------------------------
# O01: BaseInlineFormSet should correctly assign parent UUIDField default
#      to FK on inline child forms when parent is being created.
# ---------------------------------------------------------------------------


def probe_01_new_parent_uuid_is_none():
    """O01: New unsaved parent instance has None for UUIDField before any formset touch."""
    _ensure_setup()
    from probe_inline_app.models import Thing

    thing = Thing()
    return thing.id is None


def probe_02_formset_uuid_after_init():
    """O01: After creating inline formset with new parent, observe if UUIDField default was invoked on the parent instance."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing()
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    formset = SubThingFormSet(instance=thing)
    # After fix: thing.id should be a UUID; before fix: still None
    if thing.id is None:
        return None
    return str(thing.id)


def probe_03_child_fk_value_save_new():
    """O01,O05: When saving inline formset with new parent, observe FK value on child instance (commit=False)."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p03_thing")
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p03_sub",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False, "errors": [str(e) for e in formset.errors]}
    instances = formset.save(commit=False)
    if not instances:
        return {"valid": True, "fk_value": "no_instances"}
    fk_val = instances[0].thing_id
    return {"valid": True, "fk_value": str(fk_val), "fk_is_none": fk_val is None}


# ---------------------------------------------------------------------------
# O02: Save should succeed without IntegrityError / ValueError
# ---------------------------------------------------------------------------


def probe_04_save_new_parent_with_inline():
    """O02: Saving new parent with inline children should succeed without IntegrityError."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p04_thing")
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p04_sub",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"saved": False, "reason": "formset_invalid", "errors": [str(e) for e in formset.errors]}
    thing.save()
    instances = formset.save()
    return {"saved": True, "parent_id": str(thing.id), "child_count": len(instances)}


def probe_05_multiple_inline_children():
    """O02: Multiple inline children should all get correct FK values when parent is new."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p05_thing")
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "2",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p05_sub1",
        f"{prefix}-1-name": "p05_sub2",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False, "errors": [str(e) for e in formset.errors]}
    instances = formset.save(commit=False)
    fk_values = [str(inst.thing_id) if inst.thing_id else None for inst in instances]
    parent_uuid = str(thing.id) if thing.id else None
    all_match = (
        all(fv == parent_uuid for fv in fk_values)
        if parent_uuid and all(v is not None for v in fk_values)
        else False
    )
    return {
        "valid": True,
        "fk_values": fk_values,
        "parent_uuid": parent_uuid,
        "all_match": all_match,
    }


# ---------------------------------------------------------------------------
# O03: Existing AutoField PK behavior preserved
# ---------------------------------------------------------------------------


def probe_06_regular_fk_existing_parent():
    """O03: Existing behavior with ForeignKey to AutoField PK on existing parent must be preserved."""
    _ensure_setup()
    from probe_inline_app.models import RegularThing, RegularSubThing
    from django.forms.models import inlineformset_factory

    thing = RegularThing(name="p06_reg")
    thing.save()
    RegFormSet = inlineformset_factory(RegularThing, RegularSubThing, fields=["name"])
    prefix = RegFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p06_regsub",
    }
    formset = RegFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False, "errors": [str(e) for e in formset.errors]}
    instances = formset.save()
    return {
        "valid": True,
        "saved_count": len(instances),
        "fk_value": instances[0].thing_id if instances else None,
    }


def probe_07_regular_fk_new_parent():
    """O03: Regular FK to AutoField PK works for new (unsaved) parent with inline."""
    _ensure_setup()
    from probe_inline_app.models import RegularThing, RegularSubThing
    from django.forms.models import inlineformset_factory

    thing = RegularThing(name="p07_newreg")
    RegFormSet = inlineformset_factory(RegularThing, RegularSubThing, fields=["name"])
    prefix = RegFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p07_regsub",
    }
    formset = RegFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False, "errors": [str(e) for e in formset.errors]}
    instances = formset.save(commit=False)
    if not instances:
        return {"valid": True, "fk_value": "no_instances"}
    fk_val = instances[0].thing_id
    return {"valid": True, "fk_value": fk_val, "fk_is_none": fk_val is None}


# ---------------------------------------------------------------------------
# O04: Existing parent editing preserved
# ---------------------------------------------------------------------------


def probe_08_existing_parent_inline_edit():
    """O04: Editing existing parent with inlines must be preserved."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p08_exist")
    thing.save()
    subthing = SubThing(name="p08_exist_sub", thing=thing)
    subthing.save()
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "1",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p08_updated",
        f"{prefix}-0-id": str(subthing.pkid),
        f"{prefix}-0-thing": str(thing.id),
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False, "errors": [str(e) for e in formset.errors]}
    instances = formset.save()
    subthing.refresh_from_db()
    return {"valid": True, "saved_count": len(instances), "updated_name": subthing.name}


def probe_09_existing_parent_add_new_child():
    """O04: Adding a new child to an existing parent via inline formset must work."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p09_exist")
    thing.save()
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p09_newchild",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False, "errors": [str(e) for e in formset.errors]}
    instances = formset.save()
    return {
        "valid": True,
        "saved_count": len(instances),
        "child_fk": str(instances[0].thing_id) if instances else None,
        "parent_id": str(thing.id),
    }


# ---------------------------------------------------------------------------
# O05: UUIDField default callable invoked before FK assignment
# ---------------------------------------------------------------------------


def probe_10_uuid_default_type_on_child_fk():
    """O05: UUIDField default callable should produce a valid UUID on child FK before save."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p10_type")
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p10_sub",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False}
    instances = formset.save(commit=False)
    if not instances:
        return {"valid": True, "fk_type": "no_instances"}
    fk_val = instances[0].thing_id
    if fk_val is None:
        return {"valid": True, "fk_type": "NoneType", "fk_value": None}
    try:
        parsed = _uuid.UUID(str(fk_val))
        return {"valid": True, "fk_type": "UUID", "fk_version": parsed.version}
    except (ValueError, AttributeError):
        return {"valid": True, "fk_type": type(fk_val).__name__, "fk_value": str(fk_val)}


def probe_11_parent_uuid_matches_child_fk():
    """O01,O05: Parent's UUIDField value should match child's FK value after formset save(commit=False)."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p11_match")
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p11_sub",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False}
    instances = formset.save(commit=False)
    if not instances:
        return {"valid": True, "match": "no_instances"}
    parent_uuid = str(thing.id) if thing.id else None
    child_fk = str(instances[0].thing_id) if instances[0].thing_id else None
    return {"valid": True, "parent_uuid": parent_uuid, "child_fk": child_fk, "match": parent_uuid == child_fk}


def probe_12_uuidfield_default_callable():
    """O05: Verify the UUIDField on Thing has a default callable that returns UUID."""
    _ensure_setup()
    from probe_inline_app.models import Thing

    id_field = Thing._meta.get_field("id")
    default_val = id_field.default() if callable(id_field.default) else id_field.default
    return {
        "has_default": id_field.has_default(),
        "default_is_callable": callable(id_field.default),
        "default_returns_uuid": isinstance(default_val, _uuid.UUID),
        "editable": id_field.editable,
    }


# ---------------------------------------------------------------------------
# PRESERVE: existing behaviour that must not change
# ---------------------------------------------------------------------------


def probe_13_thing_pkid_none_before_save():
    """PRESERVE: New Thing instance has None pkid (primary key) before saving."""
    _ensure_setup()
    from probe_inline_app.models import Thing

    thing = Thing()
    return thing.pkid is None


def probe_14_empty_formset_valid():
    """PRESERVE: Empty inline formset with new parent is valid."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p14_empty")
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "0",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
    }
    formset = SubThingFormSet(data, instance=thing)
    return formset.is_valid()


def probe_15_formset_fk_metadata():
    """PRESERVE: BaseInlineFormSet correctly identifies FK name, attname, and to_field for the FK."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    thing = Thing()
    formset = SubThingFormSet(instance=thing)
    fk = formset.fk
    return {
        "fk_name": fk.name,
        "fk_attname": fk.attname,
        "fk_to_field": fk.remote_field.field_name,
    }


def probe_16_child_fk_field_metadata():
    """PRESERVE: The FK field on SubThing correctly references the UUID to_field."""
    _ensure_setup()
    from probe_inline_app.models import SubThing

    fk_field = SubThing._meta.get_field("thing")
    return {
        "fk_attname": fk_field.attname,
        "fk_to_field_name": fk_field.remote_field.field_name,
        "fk_column": fk_field.column,
    }


def probe_17_save_parent_first_workaround():
    """PRESERVE: Saving parent first, then inline, always works (baseline for comparison)."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing(name="p17_savefirst")
    thing.save()
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    prefix = SubThingFormSet.get_default_prefix()
    data = {
        f"{prefix}-TOTAL_FORMS": "1",
        f"{prefix}-INITIAL_FORMS": "0",
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
        f"{prefix}-0-name": "p17_sub",
    }
    formset = SubThingFormSet(data, instance=thing)
    if not formset.is_valid():
        return {"valid": False}
    instances = formset.save()
    return {
        "valid": True,
        "parent_id": str(thing.id),
        "child_fk": str(instances[0].thing_id) if instances else None,
    }


def probe_18_formset_instance_pk_none():
    """O01: When formset is created with a new parent, instance.pk is None (not yet saved)."""
    _ensure_setup()
    from probe_inline_app.models import Thing, SubThing
    from django.forms.models import inlineformset_factory

    thing = Thing()
    SubThingFormSet = inlineformset_factory(Thing, SubThing, fields=["name"])
    formset = SubThingFormSet(instance=thing)
    return {"instance_pk": thing.pk, "instance_pkid": thing.pkid}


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
