"""
Behaviour probes for the composed queries values()/values_list() change request.
"""

import os
import sys
import tempfile
import shutil


def _setup_django():
    """Set up Django with a proper app containing the ReservedName model."""
    if _setup_django._done:
        return
    _setup_django._done = True

    tmpdir = tempfile.mkdtemp(prefix='django_probe_')
    app_dir = os.path.join(tmpdir, 'test_app')
    os.makedirs(app_dir)

    with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
        f.write("default_app_config = 'test_app.apps.TestAppConfig'\n")

    with open(os.path.join(app_dir, 'apps.py'), 'w') as f:
        f.write(
            "from django.apps import AppConfig\n"
            "class TestAppConfig(AppConfig):\n"
            "    name = 'test_app'\n"
            "    path = %r\n" % app_dir
        )

    with open(os.path.join(app_dir, 'models.py'), 'w') as f:
        f.write(
            "from django.db import models\n"
            "class ReservedName(models.Model):\n"
            "    name = models.CharField(max_length=100)\n"
            "    order = models.IntegerField()\n"
            "    class Meta:\n"
            "        app_label = 'test_app'\n"
        )

    sys.path.insert(0, tmpdir)

    os.environ['DJANGO_SETTINGS_MODULE'] = 'probe_settings'
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': os.path.join(tmpdir, 'test.db'),
                }
            },
            INSTALLED_APPS=['test_app'],
            SECRET_KEY='probe-secret-key',
        )
    django.setup()

    from django.core.management import call_command
    call_command('migrate', '--run-syncdb', verbosity=0)

_setup_django._done = False


def _create_test_data():
    """Create a ReservedName object and return the queryset."""
    from test_app.models import ReservedName
    ReservedName.objects.all().delete()
    ReservedName.objects.create(name='a', order=2)
    return ReservedName.objects.all()


def probe_01_union_values_list_single_col():
    """O02: qs1.union(qs1).values_list('order').get() should return (2,) not ('a', 2)."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('order').get()
    return result


def probe_02_union_values_list_two_cols():
    """O03: qs1.union(qs1).values_list('name', 'order').get() should return ('a', 2)."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('name', 'order').get()
    return result


def probe_03_union_values_dict():
    """O06: qs1.union(qs1).values('name', 'order', 'id').get() should work correctly."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values('name', 'order', 'id').get()
    return {k: result[k] for k in sorted(result.keys())}


def probe_04_union_values_list_with_id():
    """O06: qs1.union(qs1).values_list('name', 'order', 'id').get() should work correctly."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('name', 'order', 'id').get()
    return result


def probe_05_intersection_values_dict():
    """O04: qs1.intersection(qs1).values('name', 'order', 'id').get() should work correctly."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.intersection(qs1).values('name', 'order', 'id').get()
    return {k: result[k] for k in sorted(result.keys())}


def probe_06_intersection_values_list():
    """O04: qs1.intersection(qs1).values_list('name', 'order', 'id').get() should work correctly."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.intersection(qs1).values_list('name', 'order', 'id').get()
    return result


def probe_07_difference_values_dict():
    """O05: qs1.difference(qs2).values('name', 'order', 'id').get() should work correctly."""
    _setup_django()
    from test_app.models import ReservedName
    ReservedName.objects.all().delete()
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=3)
    qs1 = ReservedName.objects.filter(name='a')
    qs2 = ReservedName.objects.filter(name='b')
    result = qs1.difference(qs2).values('name', 'order', 'id').get()
    return {k: result[k] for k in sorted(result.keys())}


def probe_08_difference_values_list():
    """O05: qs1.difference(qs2).values_list('name', 'order', 'id').get() should work correctly."""
    _setup_django()
    from test_app.models import ReservedName
    ReservedName.objects.all().delete()
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=3)
    qs1 = ReservedName.objects.filter(name='a')
    qs2 = ReservedName.objects.filter(name='b')
    result = qs1.difference(qs2).values_list('name', 'order', 'id').get()
    return result


def probe_09_union_values_list_order_only():
    """O02: Verify that union with values_list selecting only 'order' returns just the order value."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('order', flat=True).get()
    return result


def probe_10_union_values_name_only():
    """O02 edge: union with values_list selecting only 'name' should return just the name."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('name', flat=True).get()
    return result


def probe_11_union_annotated_values_list():
    """O07: qs1.union(qs2).values_list('num', 'count') with annotated queries should work correctly."""
    _setup_django()
    from test_app.models import ReservedName
    from django.db.models import Count, Value, IntegerField
    ReservedName.objects.all().delete()
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=3)
    qs1 = ReservedName.objects.annotate(num=Value(1, output_field=IntegerField())).values('name', 'num')
    qs2 = ReservedName.objects.annotate(num=Value(2, output_field=IntegerField())).values('name', 'num')
    result = list(qs1.union(qs2).values_list('name', 'num'))
    return sorted(result)


def probe_12_union_count_on_valued():
    """O08: qs1.union(qs2).count() on valued querysets should work correctly."""
    _setup_django()
    from test_app.models import ReservedName
    ReservedName.objects.all().delete()
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=3)
    qs1 = ReservedName.objects.all().values('name', 'order')
    result = qs1.union(qs1).count()
    return result


def probe_13_union_values_list_override():
    """O01/O02: Calling values_list with different columns on composed queryset should override previous selection."""
    _setup_django()
    qs1 = _create_test_data()
    # First call values_list with two columns, then with one
    result = qs1.union(qs1).values_list('order').get()
    return result


def probe_14_union_values_dict_order_only():
    """PRESERVE: union with values selecting only 'order' should return dict with order key."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values('order').get()
    return result


def probe_15_intersection_values_list_single():
    """PRESERVE: intersection with values_list selecting single column should work."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.intersection(qs1).values_list('order').get()
    return result


def probe_16_union_values_list_id_only():
    """PRESERVE: union with values_list selecting only 'id' should return just the id."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('id', flat=True).get()
    return result


def probe_17_union_extra_select():
    """O07: union with extra(select=...) should work correctly."""
    _setup_django()
    from test_app.models import ReservedName
    ReservedName.objects.all().delete()
    ReservedName.objects.create(name='a', order=2)
    qs1 = ReservedName.objects.all().extra(select={'num': '1'})
    result = list(qs1.union(qs1).values_list('name', 'num'))
    return sorted(result)


def probe_18_union_values_list_reorder():
    """PRESERVE: union with values_list reordering columns should work correctly."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1).values_list('order', 'name').get()
    return result


def probe_19_union_all_values_list():
    """PRESERVE: union(all=True) with values_list should work correctly."""
    _setup_django()
    qs1 = _create_test_data()
    result = qs1.union(qs1, all=True).values_list('order').get()
    return result


def probe_20_union_values_list_empty_result():
    """PRESERVE: union with values_list on empty queryset should raise DoesNotExist."""
    _setup_django()
    from test_app.models import ReservedName
    ReservedName.objects.all().delete()
    qs1 = ReservedName.objects.all()
    try:
        result = qs1.union(qs1).values_list('order').get()
        return result
    except ReservedName.DoesNotExist:
        return 'DoesNotExist'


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
