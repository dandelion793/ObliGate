# Module-level Django setup
def _setup_django():
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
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
            DEFAULT_AUTO_FIELD='django.db.models.AutoField',
        )
        django.setup()

_setup_django()

from django.db import models, connection


class Item(models.Model):
    uid = models.AutoField(primary_key=True, editable=False)
    f = models.BooleanField(default=False)

    class Meta:
        app_label = 'myapp'


class Derived(Item):
    class Meta:
        app_label = 'myapp'


with connection.schema_editor() as schema_editor:
    schema_editor.create_model(Item)
    schema_editor.create_model(Derived)


def _clean_db():
    Derived.objects.all().delete()
    Item.objects.all().delete()


def probe_01_reset_uid_row_counts():
    """O01: Resetting uid to None on a Derived instance should insert new rows on save."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.uid = None
    derived.f = False
    derived.save()
    return {
        'original_pk': original_pk,
        'new_pk': derived.pk,
        'item_count': Item.objects.count(),
        'derived_count': Derived.objects.count(),
    }


def probe_02_reset_uid_original_preserved():
    """O01: After resetting uid and saving, the original row should remain unchanged."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.uid = None
    derived.f = False
    derived.save()
    original_item = Item.objects.filter(uid=original_pk).first()
    return {
        'original_pk': original_pk,
        'original_item_exists': original_item is not None,
        'original_item_f': original_item.f if original_item else None,
    }


def probe_03_reset_uid_pk_reflects_new():
    """O03: After resetting uid to None and saving, derived.pk should reflect the new PK."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.uid = None
    derived.save()
    return {
        'original_pk': original_pk,
        'new_pk': derived.pk,
        'pk_is_new': derived.pk != original_pk if derived.pk is not None else None,
    }


def probe_04_reset_uid_uid_reflects_new():
    """O03: After resetting uid to None and saving, derived.uid should reflect the new value."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_uid = derived.uid
    derived.uid = None
    derived.save()
    return {
        'original_uid': original_uid,
        'new_uid': derived.uid,
        'uid_is_new': derived.uid != original_uid if derived.uid is not None else None,
    }


def probe_05_reset_uid_item_ptr_reflects_new():
    """O03: After resetting uid to None and saving, derived.item_ptr_id should reflect the new value."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_ptr = derived.item_ptr_id
    derived.uid = None
    derived.save()
    return {
        'original_item_ptr_id': original_ptr,
        'new_item_ptr_id': derived.item_ptr_id,
        'ptr_is_new': derived.item_ptr_id != original_ptr if derived.item_ptr_id is not None else None,
    }


def probe_06_uid_none_ptr_not_none_before_save():
    """O02: After setting uid=None, uid is None but item_ptr_id still holds old value before save."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.uid = None
    return {
        'original_pk': original_pk,
        'uid_after_reset': derived.uid,
        'item_ptr_id_after_reset': derived.item_ptr_id,
        'pk_after_reset': derived.pk,
    }


def probe_07_uid_ptr_consistency_after_save():
    """O02: After resetting uid and saving, uid and item_ptr_id should be consistent."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    derived.uid = None
    derived.save()
    return {
        'uid': derived.uid,
        'item_ptr_id': derived.item_ptr_id,
        'pk': derived.pk,
        'uid_equals_ptr': derived.uid == derived.item_ptr_id,
        'pk_equals_ptr': derived.pk == derived.item_ptr_id,
    }


def probe_08_adding_flag_after_reset_save():
    """O06: After resetting uid to None and saving, _state.adding should be False (post-save)."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    derived.uid = None
    derived.save()
    return {
        'adding_after_save': derived._state.adding,
        'pk_after_save': derived.pk,
    }


def probe_09_pre_save_adding_signals():
    """O06: During save after uid reset, pre_save signal captures adding state for parent and child."""
    from django.db.models.signals import pre_save
    _clean_db()
    derived = Derived.objects.create(f=True)
    derived.uid = None
    derived.f = False

    captured = []
    def handler(sender, instance, **kwargs):
        if sender.__name__ in ('Item', 'Derived'):
            captured.append({
                'sender': sender.__name__,
                'adding': instance._state.adding,
                'pk': instance.pk,
            })

    pre_save.connect(handler)
    derived.save()
    pre_save.disconnect(handler)
    return captured


def probe_10_new_derived_creates_both_rows():
    """O04: Creating and saving a new Derived instance should create rows in both tables."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    return {
        'item_count': Item.objects.count(),
        'derived_count': Derived.objects.count(),
        'derived_pk': derived.pk,
        'derived_uid': derived.uid,
        'derived_item_ptr_id': derived.item_ptr_id,
    }


def probe_11_new_derived_pk_propagation():
    """O04: When saving a new Derived, the parent PK should propagate to the child link field."""
    _clean_db()
    derived = Derived(f=True)
    derived.save()
    return {
        'derived_pk': derived.pk,
        'derived_uid': derived.uid,
        'derived_item_ptr_id': derived.item_ptr_id,
        'pk_equals_uid': derived.pk == derived.uid,
        'pk_equals_ptr': derived.pk == derived.item_ptr_id,
    }


def probe_12_update_derived_updates_both():
    """O05: Updating an existing Derived instance should update both the Item and Derived tables."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.f = False
    derived.save()
    item = Item.objects.get(uid=original_pk)
    derived_again = Derived.objects.get(pk=original_pk)
    return {
        'original_pk': original_pk,
        'item_f': item.f,
        'derived_f': derived_again.f,
        'item_count': Item.objects.count(),
        'derived_count': Derived.objects.count(),
    }


def probe_13_update_derived_no_extra_rows():
    """O05: Updating an existing Derived instance should not create extra rows."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.f = False
    derived.save()
    return {
        'item_count': Item.objects.count(),
        'derived_count': Derived.objects.count(),
        'pk_unchanged': derived.pk == original_pk,
    }


def probe_14_preserve_new_item():
    """PRESERVE: Creating and saving a new Item instance (no inheritance) should work."""
    _clean_db()
    item = Item.objects.create(f=True)
    return {
        'item_count': Item.objects.count(),
        'item_uid': item.uid,
        'item_f': item.f,
    }


def probe_15_preserve_update_item():
    """PRESERVE: Updating an existing Item instance (no inheritance) should work as before."""
    _clean_db()
    item = Item.objects.create(f=True)
    original_uid = item.uid
    item.f = False
    item.save()
    item_again = Item.objects.get(uid=original_uid)
    return {
        'original_uid': original_uid,
        'item_f': item_again.f,
        'item_count': Item.objects.count(),
    }


def probe_16_preserve_reset_item_pk():
    """PRESERVE: Resetting PK on Item (no inheritance) should insert a new row."""
    _clean_db()
    item = Item.objects.create(f=True)
    original_uid = item.uid
    item.uid = None
    item.f = False
    item.save()
    return {
        'original_uid': original_uid,
        'new_uid': item.uid,
        'uid_changed': item.uid != original_uid if item.uid is not None else None,
        'item_count': Item.objects.count(),
    }


def probe_17_preserve_multiple_derived_independent():
    """PRESERVE: Resetting PK on one Derived should not affect another existing Derived."""
    _clean_db()
    d1 = Derived.objects.create(f=True)
    d2 = Derived.objects.create(f=True)
    d1_pk = d1.pk
    d2_pk = d2.pk
    d1.uid = None
    d1.f = False
    d1.save()
    d2_again = Derived.objects.get(pk=d2_pk)
    return {
        'd1_original_pk': d1_pk,
        'd2_pk': d2_pk,
        'd2_f_unchanged': d2_again.f,
        'd2_pk_unchanged': d2_again.pk == d2_pk,
    }


def probe_18_reset_pk_on_derived():
    """O01: Resetting pk (item_ptr_id) to None on Derived should also insert a new row."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.pk = None
    derived.f = False
    derived.save()
    return {
        'original_pk': original_pk,
        'new_pk': derived.pk,
        'item_count': Item.objects.count(),
        'derived_count': Derived.objects.count(),
    }


def probe_19_new_row_field_values():
    """O01: After resetting uid and saving, the new row should have the updated field values."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    original_pk = derived.pk
    derived.uid = None
    derived.f = False
    derived.save()
    new_pk = derived.pk
    if new_pk is not None and new_pk != original_pk:
        new_item = Item.objects.get(uid=new_pk)
        return {
            'new_item_f': new_item.f,
            'new_pk': new_pk,
            'new_row_created': True,
        }
    else:
        # Bug path: no new row, existing row was updated
        updated_item = Item.objects.get(uid=original_pk)
        return {
            'new_item_f': updated_item.f,
            'new_pk': new_pk,
            'new_row_created': False,
        }


def probe_20_adding_flag_before_and_after_reset():
    """O06: _state.adding before reset, after reset, and after save for a Derived instance."""
    _clean_db()
    derived = Derived.objects.create(f=True)
    adding_after_create = derived._state.adding
    derived.uid = None
    adding_after_reset = derived._state.adding
    derived.save()
    adding_after_save = derived._state.adding
    return {
        'adding_after_create': adding_after_create,
        'adding_after_reset': adding_after_reset,
        'adding_after_save': adding_after_save,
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
