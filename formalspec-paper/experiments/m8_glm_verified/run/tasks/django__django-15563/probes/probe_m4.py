"""
Behaviour probes for the queryset update multiple inheritance bug fix.
"""

import sys
import types

# Create a fake app module so Django can discover models with app_label='probe_app'
_probe_app = types.ModuleType("probe_app")
_probe_app.__path__ = []
_probe_app.__file__ = "probe_app/__init__.py"
sys.modules["probe_app"] = _probe_app

import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DATABASES={
            "default": {
                "ENGINE": "django.db.backends.sqlite3",
                "NAME": ":memory:",
            }
        },
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
            "probe_app",
        ],
        DEFAULT_AUTO_FIELD="django.db.models.AutoField",
    )
    django.setup()

from django.db import models, connection
from django.db.models.sql.subqueries import UpdateQuery


# ── Model definitions ──────────────────────────────────────────────────

class Base(models.Model):
    base_id = models.AutoField(primary_key=True)
    field_base = models.IntegerField()

    class Meta:
        app_label = "probe_app"


class OtherBase(models.Model):
    otherbase_id = models.AutoField(primary_key=True)
    field_otherbase = models.IntegerField()

    class Meta:
        app_label = "probe_app"


class Child(Base, OtherBase):
    field_own = models.IntegerField(default=0)

    class Meta:
        app_label = "probe_app"


class SingleParent(models.Model):
    singleparent_id = models.AutoField(primary_key=True)
    field_parent = models.IntegerField()

    class Meta:
        app_label = "probe_app"


class SingleChild(SingleParent):
    field_child = models.IntegerField(default=0)

    class Meta:
        app_label = "probe_app"


# ── Create tables ──────────────────────────────────────────────────────

with connection.schema_editor() as schema_editor:
    schema_editor.create_model(Base)
    schema_editor.create_model(OtherBase)
    schema_editor.create_model(Child)
    schema_editor.create_model(SingleParent)
    schema_editor.create_model(SingleChild)


def _clean():
    """Remove all rows from every test table (child tables first for FK safety)."""
    with connection.cursor() as cursor:
        for model in (Child, SingleChild, OtherBase, Base, SingleParent):
            cursor.execute(f"DELETE FROM {model._meta.db_table}")


# ── Probes ─────────────────────────────────────────────────────────────


def probe_01_secondary_parent_update_child_reflects():
    """O04: After Child.objects.update(field_otherbase=55), Child.values('field_otherbase') should reflect 55."""
    _clean()
    OtherBase.objects.create(field_otherbase=100)
    OtherBase.objects.create(field_otherbase=101)
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.create(field_base=1, field_otherbase=1)
    Child.objects.update(field_otherbase=55)
    return list(
        Child.objects.values_list("field_otherbase", flat=True).order_by("base_id")
    )


def probe_02_standalone_otherbase_unchanged():
    """O05: OtherBase instances that are not parents of any Child should keep their original field_otherbase."""
    _clean()
    ob1 = OtherBase.objects.create(field_otherbase=100)
    ob2 = OtherBase.objects.create(field_otherbase=101)
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.create(field_base=1, field_otherbase=1)
    Child.objects.update(field_otherbase=55)
    return list(
        OtherBase.objects.filter(
            otherbase_id__in=[ob1.otherbase_id, ob2.otherbase_id]
        )
        .values_list("field_otherbase", flat=True)
        .order_by("otherbase_id")
    )


def probe_03_primary_parent_field_update():
    """O03: Child.objects.update(field_base=99) should update only Base rows linked to Child instances."""
    _clean()
    Base.objects.create(field_base=50)
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.create(field_base=1, field_otherbase=1)
    Child.objects.update(field_base=99)
    return list(
        Child.objects.values_list("field_base", flat=True).order_by("base_id")
    )


def probe_04_single_inheritance_parent_update():
    """PRESERVE: SingleChild.objects.update(field_parent=77) should still correctly update single parent rows."""
    _clean()
    SingleParent.objects.create(field_parent=50)
    SingleChild.objects.create(field_parent=10, field_child=20)
    SingleChild.objects.create(field_parent=30, field_child=40)
    SingleChild.objects.update(field_parent=77)
    return list(
        SingleChild.objects.values_list("field_parent", flat=True).order_by("pk")
    )


def probe_05_single_inheritance_standalone_safe():
    """PRESERVE: Standalone SingleParent instances should remain unchanged after SingleChild update."""
    _clean()
    sp = SingleParent.objects.create(field_parent=50)
    SingleChild.objects.create(field_parent=10, field_child=20)
    SingleChild.objects.update(field_parent=77)
    return SingleParent.objects.get(pk=sp.pk).field_parent


def probe_06_concrete_field_update_multi_parent():
    """O07: Updating a non-inherited field on a multi-parent child model should work correctly."""
    _clean()
    Child.objects.create(field_base=0, field_otherbase=0, field_own=10)
    Child.objects.create(field_base=1, field_otherbase=1, field_own=20)
    Child.objects.update(field_own=99)
    return list(
        Child.objects.values_list("field_own", flat=True).order_by("base_id")
    )


def probe_07_empty_queryset_update():
    """O03: Updating an empty Child queryset should return 0 and not affect any OtherBase rows."""
    _clean()
    OtherBase.objects.create(field_otherbase=100)
    result = Child.objects.update(field_otherbase=55)
    ob_val = OtherBase.objects.first().field_otherbase
    return {"update_result": result, "standalone_otherbase": ob_val}


def probe_08_filtered_multi_parent_update():
    """O03: Filtered Child queryset update should only update matching Child instances' secondary parent rows."""
    _clean()
    OtherBase.objects.create(field_otherbase=100)
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.create(field_base=1, field_otherbase=1)
    Child.objects.filter(field_base=0).update(field_otherbase=55)
    return list(
        Child.objects.values_list("field_otherbase", flat=True).order_by("base_id")
    )


def probe_09_add_related_update_coalesce():
    """O08: add_related_update should accept (model, field, value) and coalesce updates per ancestor model."""
    query = UpdateQuery(Child)
    f_ob = OtherBase._meta.get_field("field_otherbase")
    f_b = Base._meta.get_field("field_base")
    query.add_related_update(OtherBase, f_ob, 55)
    query.add_related_update(OtherBase, f_ob, 66)
    query.add_related_update(Base, f_b, 77)
    result = {}
    for model, values in query.related_updates.items():
        result[model.__name__] = [
            {"field": f.name, "value": v} for f, _, v in values
        ]
    return result


def probe_10_update_batch_works():
    """PRESERVE: update_batch should continue to work correctly for its existing callers."""
    _clean()
    sc1 = SingleChild.objects.create(field_parent=10, field_child=20)
    sc2 = SingleChild.objects.create(field_parent=30, field_child=40)
    query = UpdateQuery(SingleChild)
    query.update_batch([sc1.pk], {"field_child": 99}, "default")
    return {
        "sc1_field_child": SingleChild.objects.get(pk=sc1.pk).field_child,
        "sc2_field_child": SingleChild.objects.get(pk=sc2.pk).field_child,
    }


def probe_11_get_related_updates_filter_sql():
    """O01: get_related_updates should filter using the correct parent link field instead of always pk__in."""
    query = UpdateQuery(Child)
    f_ob = OtherBase._meta.get_field("field_otherbase")
    query.add_related_update(OtherBase, f_ob, 55)
    query.related_ids = [1, 2]
    related_queries = query.get_related_updates()
    results = []
    for rq in related_queries:
        compiler = rq.get_compiler(using="default")
        sql, params = compiler.as_sql()
        results.append(
            {"model": rq.model.__name__, "sql": sql, "params": list(params)}
        )
    return results


def probe_12_pre_sql_setup_collects_ids():
    """O02: pre_sql_setup should collect PK values appropriate for each ancestor model when related_updates present."""
    _clean()
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.create(field_base=1, field_otherbase=1)
    qs = Child.objects.all()
    query = qs.query.chain(UpdateQuery)
    query.add_update_values({"field_otherbase": 55})
    compiler = query.get_compiler(using="default")
    compiler.pre_sql_setup()
    return {
        "related_ids": (
            list(query.related_ids) if query.related_ids is not None else None
        ),
        "related_updates_models": [
            m.__name__ for m in query.related_updates.keys()
        ],
    }


def probe_13_both_ancestors_update():
    """O03: Updating fields from both parent models in one call should update both correctly and leave standalone rows unchanged."""
    _clean()
    OtherBase.objects.create(field_otherbase=100)
    Base.objects.create(field_base=50)
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.update(field_base=99, field_otherbase=55)
    return {
        "child_field_base": list(
            Child.objects.values_list("field_base", flat=True).order_by("base_id")
        ),
        "child_field_otherbase": list(
            Child.objects.values_list("field_otherbase", flat=True).order_by(
                "base_id"
            )
        ),
        "standalone_otherbase": OtherBase.objects.first().field_otherbase,
        "standalone_base": Base.objects.first().field_base,
    }


def probe_14_update_return_count():
    """O03: Child.objects.update(field_otherbase=55) should return the count of Child rows matched."""
    _clean()
    Child.objects.create(field_base=0, field_otherbase=0)
    Child.objects.create(field_base=1, field_otherbase=1)
    return Child.objects.update(field_otherbase=55)


def probe_15_standalone_model_update():
    """PRESERVE: Updating a standalone model (no inheritance) should work correctly."""
    _clean()
    OtherBase.objects.create(field_otherbase=100)
    OtherBase.objects.create(field_otherbase=101)
    count = OtherBase.objects.update(field_otherbase=55)
    return {
        "count": count,
        "values": list(
            OtherBase.objects.values_list("field_otherbase", flat=True).order_by(
                "otherbase_id"
            )
        ),
    }


def probe_16_single_child_own_field():
    """PRESERVE: Updating a non-inherited field on a single-inheritance child should work correctly."""
    _clean()
    SingleChild.objects.create(field_parent=10, field_child=20)
    SingleChild.objects.create(field_parent=30, field_child=40)
    SingleChild.objects.update(field_child=88)
    return list(
        SingleChild.objects.values_list("field_child", flat=True).order_by("pk")
    )


def probe_17_filter_by_secondary_field_update():
    """O03: Filtering Child queryset by secondary parent field before update should work correctly."""
    _clean()
    Child.objects.create(field_base=0, field_otherbase=10)
    Child.objects.create(field_base=1, field_otherbase=20)
    Child.objects.filter(field_otherbase=10).update(field_otherbase=55)
    return list(
        Child.objects.values_list("field_otherbase", flat=True).order_by("base_id")
    )


def probe_18_get_related_updates_no_related_ids():
    """O01: get_related_updates with no related_ids should return queries without a pk__in filter."""
    query = UpdateQuery(Child)
    f_ob = OtherBase._meta.get_field("field_otherbase")
    query.add_related_update(OtherBase, f_ob, 55)
    related_queries = query.get_related_updates()
    results = []
    for rq in related_queries:
        compiler = rq.get_compiler(using="default")
        sql, params = compiler.as_sql()
        results.append(
            {"model": rq.model.__name__, "sql": sql, "params": list(params)}
        )
    return results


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
