import os
import sys
import tempfile

# ── Django bootstrap ────────────────────────────────────────────────────────
_tmpdir = tempfile.mkdtemp(prefix='probe_deletion_')
_app_dir = os.path.join(_tmpdir, 'testapp')
os.makedirs(_app_dir)

with open(os.path.join(_app_dir, '__init__.py'), 'w') as f:
    f.write('')

with open(os.path.join(_app_dir, 'apps.py'), 'w') as f:
    f.write('from django.apps import AppConfig\n\n'
            f'class TestAppConfig(AppConfig):\n'
            f'    name = "testapp"\n'
            f'    path = {_app_dir!r}\n')

with open(os.path.join(_app_dir, 'models.py'), 'w') as f:
    f.write('''
from django.db import models

class User(models.Model):
    name = models.CharField(max_length=100, default='')

class Entry(models.Model):
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_entries')
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='updated_entries')

class Person(models.Model):
    name = models.CharField(max_length=100, default='')
    friends = models.ManyToManyField('self')

class SimpleModel(models.Model):
    name = models.CharField(max_length=100, default='')

class NullableEntry(models.Model):
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='nullable_created')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='nullable_updated')

class ThirdModel(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='third_models')
    label = models.CharField(max_length=100, default='')
''')

sys.path.insert(0, _tmpdir)

with open(os.path.join(_tmpdir, 'test_settings.py'), 'w') as f:
    f.write('''
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}
INSTALLED_APPS = [
    'django.contrib.contenttypes',
    'django.contrib.auth',
    'testapp.apps.TestAppConfig',
]
SECRET_KEY = 'probe-test-key'
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'
USE_TZ = True
DEBUG = True
''')

os.environ['DJANGO_SETTINGS_MODULE'] = 'test_settings'

import django
django.setup()

from django.core.management import call_command
call_command('migrate', '--run-syncdb', verbosity=0)


def _count_delete_queries(queries, table_name):
    return sum(1 for q in queries
               if 'DELETE' in q['sql'].upper() and table_name in q['sql'])


# ── Probes ──────────────────────────────────────────────────────────────────

def probe_01_entry_delete_query_count():
    """O01: Fast-deletes for Entry model should be combined into one DELETE query."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from testapp.models import User, Entry

    user = User.objects.create(name='p01_user')
    Entry.objects.create(created_by=user, updated_by=user)

    with CaptureQueriesContext(connection) as ctx:
        user.delete()

    return _count_delete_queries(ctx.captured_queries, 'testapp_entry')


def probe_02_m2m_delete_query_count():
    """O01: Fast-deletes for M2M intermediary table should be combined."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from testapp.models import Person

    p1 = Person.objects.create(name='p02_p1')
    p2 = Person.objects.create(name='p02_p2')
    p1.friends.add(p2)

    with CaptureQueriesContext(connection) as ctx:
        p1.delete()

    return _count_delete_queries(ctx.captured_queries, 'testapp_person_friends')


def probe_03_deleted_counter_entry():
    """O03: Combined fast-delete must return correct total count for Entry."""
    from testapp.models import User, Entry

    user = User.objects.create(name='p03_user')
    other = User.objects.create(name='p03_other')
    Entry.objects.create(created_by=user, updated_by=other)
    Entry.objects.create(created_by=other, updated_by=user)
    Entry.objects.create(created_by=user, updated_by=user)

    count, counter = user.delete()
    return counter.get('testapp.Entry', 0)


def probe_04_deleted_counter_m2m():
    """O03: Combined fast-delete must return correct total count for M2M intermediary."""
    from testapp.models import Person

    p1 = Person.objects.create(name='p04_p1')
    p2 = Person.objects.create(name='p04_p2')
    p3 = Person.objects.create(name='p04_p3')
    p1.friends.add(p2)
    p1.friends.add(p3)
    p2.friends.add(p1)

    count, counter = p1.delete()
    m2m_key = next((k for k in counter if 'person_friends' in k.lower()), None)
    return {'m2m_key': m2m_key, 'm2m_count': counter.get(m2m_key, 0) if m2m_key else 0}


def probe_05_single_fast_delete_query_count():
    """O04: Fast-delete querysets with no other fast-deletes should still execute individually."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from testapp.models import SimpleModel

    obj = SimpleModel.objects.create(name='p05_obj')

    with CaptureQueriesContext(connection) as ctx:
        obj.delete()

    return _count_delete_queries(ctx.captured_queries, 'testapp_simplemodel')


def probe_06_single_fast_delete_count():
    """O04: Single fast-delete should return correct count."""
    from testapp.models import SimpleModel

    SimpleModel.objects.create(name='p06_a')
    SimpleModel.objects.create(name='p06_b')

    count, counter = SimpleModel.objects.filter(name__startswith='p06_').delete()
    return counter.get('testapp.SimpleModel', 0)


def probe_07_non_fast_delete_signals():
    """O05: Non-fast-delete steps (pre_delete signals) must still work."""
    from django.db.models import signals
    from testapp.models import User

    received = []

    def handler(sender, instance, **kwargs):
        received.append(('pre_delete', sender.__name__))

    signals.pre_delete.connect(handler, sender=User)
    try:
        user = User.objects.create(name='p07_user')
        user.delete()
        return ('pre_delete', 'User') in received
    finally:
        signals.pre_delete.disconnect(handler, sender=User)


def probe_08_non_fast_delete_field_updates():
    """O05: Non-fast-delete steps (field updates / SET_NULL) must still work."""
    from testapp.models import User, NullableEntry

    user = User.objects.create(name='p08_user')
    entry = NullableEntry.objects.create(created_by=user, updated_by=user)

    user.delete()
    entry.refresh_from_db()
    return {'created_by_is_none': entry.created_by is None,
            'updated_by_is_none': entry.updated_by is None}


def probe_09_can_fast_delete_simple():
    """O06: can_fast_delete should return True for simple models without signals."""
    from django.db.models.deletion import Collector
    from testapp.models import SimpleModel

    collector = Collector(using='default')
    return collector.can_fast_delete(SimpleModel.objects.all())


def probe_10_can_fast_delete_with_signals():
    """O06: can_fast_delete should return False when signal listeners are present."""
    from django.db.models.deletion import Collector
    from django.db.models import signals
    from testapp.models import SimpleModel

    collector = Collector(using='default')
    qs = SimpleModel.objects.all()

    def dummy(sender, **kwargs):
        pass

    signals.pre_delete.connect(dummy, sender=SimpleModel)
    try:
        return collector.can_fast_delete(qs)
    finally:
        signals.pre_delete.disconnect(dummy, sender=SimpleModel)


def probe_11_collect_appends_fast_deletes():
    """O07: collect must still append querysets to self.fast_deletes individually."""
    from django.db.models.deletion import Collector
    from testapp.models import User, Entry

    user = User.objects.create(name='p11_user')
    Entry.objects.create(created_by=user, updated_by=user)

    collector = Collector(using='default')
    collector.collect([user])

    entry_fast_deletes = [qs for qs in collector.fast_deletes if qs.model.__name__ == 'Entry']
    return {'fast_deletes_count': len(collector.fast_deletes),
            'entry_fast_deletes_count': len(entry_fast_deletes)}


def probe_12_preserve_post_delete_signals():
    """PRESERVE: post_delete signals must still be sent for non-fast-delete models."""
    from django.db.models import signals
    from testapp.models import User

    received = []

    def handler(sender, instance, **kwargs):
        received.append(('post_delete', sender.__name__))

    signals.post_delete.connect(handler, sender=User)
    try:
        user = User.objects.create(name='p12_user')
        user.delete()
        return ('post_delete', 'User') in received
    finally:
        signals.post_delete.disconnect(handler, sender=User)


def probe_13_preserve_pk_cleared():
    """PRESERVE: Instance PK must be set to None after deletion."""
    from testapp.models import SimpleModel

    obj = SimpleModel.objects.create(name='p13_obj')
    pk_before = obj.pk
    obj.delete()
    return {'pk_before_is_not_none': pk_before is not None,
            'pk_after_is_none': obj.pk is None}


def probe_14_combined_or_in_sql():
    """O02: Combined query should use OR conditions in the generated SQL."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from testapp.models import User, Entry

    user = User.objects.create(name='p14_user')
    Entry.objects.create(created_by=user, updated_by=user)

    with CaptureQueriesContext(connection) as ctx:
        user.delete()

    entry_sql = [q['sql'] for q in ctx.captured_queries
                 if 'DELETE' in q['sql'].upper() and 'testapp_entry' in q['sql']]
    has_or = any(' OR ' in s.upper() for s in entry_sql)
    return {'query_count': len(entry_sql), 'has_or': has_or}


def probe_15_different_models_not_combined():
    """O01: Fast-deletes for different models must not be combined with each other."""
    from django.db import connection
    from django.test.utils import CaptureQueriesContext
    from testapp.models import User, Entry, ThirdModel

    user = User.objects.create(name='p15_user')
    Entry.objects.create(created_by=user, updated_by=user)
    ThirdModel.objects.create(owner=user)

    with CaptureQueriesContext(connection) as ctx:
        user.delete()

    entry_deletes = _count_delete_queries(ctx.captured_queries, 'testapp_entry')
    third_deletes = _count_delete_queries(ctx.captured_queries, 'testapp_thirdmodel')
    return {'entry_delete_queries': entry_deletes,
            'thirdmodel_delete_queries': third_deletes}


def probe_16_no_related_objects():
    """O04: Deleting a User with no related Entry should still work correctly."""
    from testapp.models import User

    user = User.objects.create(name='p16_user')
    count, counter = user.delete()
    return {'total_deleted': count,
            'user_deleted': counter.get('testapp.User', 0)}


def probe_17_preserve_deletion_order():
    """PRESERVE: Collector.sort() must still order models by dependencies."""
    from django.db.models.deletion import Collector
    from testapp.models import User, Entry

    user = User.objects.create(name='p17_user')
    Entry.objects.create(created_by=user, updated_by=user)

    collector = Collector(using='default')
    collector.collect([user])
    collector.sort()

    return [m.__name__ for m in collector.data.keys()]


def probe_18_m2m_both_directions():
    """O03: M2M combined delete must count rows from both directions correctly."""
    from testapp.models import Person

    p1 = Person.objects.create(name='p18_p1')
    p2 = Person.objects.create(name='p18_p2')
    p1.friends.add(p2)
    p2.friends.add(p1)

    with _capture() as ctx:
        pass

    from django.db import connection
    from django.test.utils import CaptureQueriesContext

    with CaptureQueriesContext(connection) as ctx:
        p1.delete()

    m2m_deletes = _count_delete_queries(ctx.captured_queries, 'testapp_person_friends')
    return m2m_deletes


def probe_19_can_fast_delete_entry():
    """O06: can_fast_delete for Entry (no signals) should return True."""
    from django.db.models.deletion import Collector
    from testapp.models import Entry

    collector = Collector(using='default')
    return collector.can_fast_delete(Entry.objects.all())


def probe_20_entry_overlapping_conditions():
    """O03: Entry where same user is both creator and updater counted once, not twice."""
    from testapp.models import User, Entry

    user = User.objects.create(name='p20_user')
    Entry.objects.create(created_by=user, updated_by=user)

    count, counter = user.delete()
    return counter.get('testapp.Entry', 0)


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
