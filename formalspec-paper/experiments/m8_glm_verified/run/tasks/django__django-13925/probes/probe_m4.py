import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[
            'django.contrib.contenttypes',
            'django.contrib.auth',
        ],
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': ':memory:',
            }
        },
        DEFAULT_AUTO_FIELD='django.db.models.AutoField',
    )
    django.setup()


def _get_w042_ids(warnings):
    """Extract W042 warning ids from a list of check messages."""
    return [w.id for w in warnings if w.id == 'models.W042']


def _observe_model_pk(model_cls):
    """Observe pk field attributes and _check_default_pk result for a model class."""
    pk = model_cls._meta.pk
    is_auto_created = pk.auto_created
    is_parent_link = False
    parent_pk_auto_created = None
    parent_model_name = None
    if hasattr(pk, 'remote_field') and pk.remote_field is not None:
        is_parent_link = getattr(pk.remote_field, 'parent_link', False)
        if is_parent_link:
            parent_model = pk.remote_field.model
            parent_model_name = parent_model.__name__
            parent_pk_auto_created = parent_model._meta.pk.auto_created
    warnings = model_cls._check_default_pk()
    w042_ids = _get_w042_ids(warnings)
    return {
        'model': model_cls.__name__,
        'pk_auto_created': is_auto_created,
        'pk_parent_link': is_parent_link,
        'parent_model': parent_model_name,
        'parent_pk_auto_created': parent_pk_auto_created,
        'w042_count': len(w042_ids),
    }


def probe_01_child_inherits_explicit_big_pk():
    """O01: Child inheriting from parent with explicit BigAutoField pk should not emit W042."""
    from django.db import models

    class P1Entity(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            app_label = 'probe01'

    class P1User(P1Entity):
        name = models.CharField(max_length=100)
        class Meta:
            app_label = 'probe01'

    return _observe_model_pk(P1User)


def probe_02_child_inherits_explicit_auto_pk():
    """O01: Child inheriting from parent with explicit AutoField pk should not emit W042."""
    from django.db import models

    class P2Entity(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe02'

    class P2Child(P2Entity):
        class Meta:
            app_label = 'probe02'

    return _observe_model_pk(P2Child)


def probe_03_child_inherits_explicit_charfield_pk():
    """O01: Child inheriting from parent with explicit CharField pk should not emit W042."""
    from django.db import models

    class P3Entity(models.Model):
        code = models.CharField(max_length=10, primary_key=True)
        class Meta:
            app_label = 'probe03'

    class P3Child(P3Entity):
        class Meta:
            app_label = 'probe03'

    return _observe_model_pk(P3Child)


def probe_04_grandchild_inherits_explicit_pk():
    """O01: Grandchild inheriting through chain from model with explicit pk should not emit W042."""
    from django.db import models

    class P4Grandparent(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            app_label = 'probe04'

    class P4Parent(P4Grandparent):
        class Meta:
            app_label = 'probe04'

    class P4Child(P4Parent):
        class Meta:
            app_label = 'probe04'

    return _observe_model_pk(P4Child)


def probe_05_simple_model_auto_pk():
    """O02: Simple model with no explicit pk (auto-created) should emit W042."""
    from django.db import models

    class P5Simple(models.Model):
        name = models.CharField(max_length=50)
        class Meta:
            app_label = 'probe05'

    return _observe_model_pk(P5Simple)


def probe_06_bare_model_auto_pk():
    """O02: Bare model with no fields and no explicit pk should emit W042."""
    from django.db import models

    class P6Bare(models.Model):
        class Meta:
            app_label = 'probe06'

    return _observe_model_pk(P6Bare)


def probe_07_child_inherits_auto_created_pk():
    """O03: Child inheriting from parent with auto-created pk should still emit W042."""
    from django.db import models

    class P7Parent(models.Model):
        name = models.CharField(max_length=50)
        class Meta:
            app_label = 'probe07'

    class P7Child(P7Parent):
        class Meta:
            app_label = 'probe07'

    parent_obs = _observe_model_pk(P7Parent)
    child_obs = _observe_model_pk(P7Child)
    return {'parent': parent_obs, 'child': child_obs}


def probe_08_grandchild_inherits_auto_created_pk():
    """O03: Grandchild where root parent has auto-created pk should still emit W042."""
    from django.db import models

    class P8Grandparent(models.Model):
        class Meta:
            app_label = 'probe08'

    class P8Parent(P8Grandparent):
        class Meta:
            app_label = 'probe08'

    class P8Child(P8Parent):
        class Meta:
            app_label = 'probe08'

    return _observe_model_pk(P8Child)


def probe_09_explicit_autofield_pk():
    """O04: Model with explicitly defined AutoField pk should not emit W042."""
    from django.db import models

    class P9Explicit(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe09'

    return _observe_model_pk(P9Explicit)


def probe_10_explicit_bigautofield_pk():
    """O04: Model with explicitly defined BigAutoField pk should not emit W042."""
    from django.db import models

    class P10Explicit(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            app_label = 'probe10'

    return _observe_model_pk(P10Explicit)


def probe_11_explicit_smallautofield_pk():
    """O04: Model with explicitly defined SmallAutoField pk should not emit W042."""
    from django.db import models

    class P11Explicit(models.Model):
        id = models.SmallAutoField(primary_key=True)
        class Meta:
            app_label = 'probe11'

    return _observe_model_pk(P11Explicit)


def probe_12_proxy_model_auto_pk():
    """PRESERVE: Proxy model of parent with auto-created pk should not independently emit W042 for proxy."""
    from django.db import models

    class P12Base(models.Model):
        name = models.CharField(max_length=50)
        class Meta:
            app_label = 'probe12'

    class P12Proxy(P12Base):
        class Meta:
            proxy = True
            app_label = 'probe12'

    base_obs = _observe_model_pk(P12Base)
    proxy_obs = _observe_model_pk(P12Proxy)
    return {'base': base_obs, 'proxy': proxy_obs}


def probe_13_proxy_model_explicit_pk():
    """PRESERVE: Proxy model of parent with explicit pk should not emit W042."""
    from django.db import models

    class P13Base(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            app_label = 'probe13'

    class P13Proxy(P13Base):
        class Meta:
            proxy = True
            app_label = 'probe13'

    return _observe_model_pk(P13Proxy)


def probe_14_abstract_model_no_check():
    """PRESERVE: Abstract model should not trigger W042 (no concrete table, no auto-pk issue)."""
    from django.db import models

    class P14Abstract(models.Model):
        name = models.CharField(max_length=50)
        class Meta:
            abstract = True

    # Abstract models don't have _check_default_pk called in the same way,
    # but we can still observe their pk state
    pk = P14Abstract._meta.pk
    is_auto_created = pk.auto_created if pk else None
    warnings = P14Abstract._check_default_pk()
    w042_count = len(_get_w042_ids(warnings))
    return {
        'model': P14Abstract.__name__,
        'is_abstract': P14Abstract._meta.abstract,
        'pk_auto_created': is_auto_created,
        'w042_count': w042_count,
    }


def probe_15_child_of_abstract_with_explicit_pk():
    """PRESERVE: Concrete child of abstract parent that defines explicit pk should not emit W042."""
    from django.db import models

    class P15Abstract(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            abstract = True

    class P15Concrete(P15Abstract):
        class Meta:
            app_label = 'probe15'

    return _observe_model_pk(P15Concrete)


def probe_16_child_of_abstract_no_pk():
    """PRESERVE: Concrete child of abstract parent with no pk defined should emit W042."""
    from django.db import models

    class P16Abstract(models.Model):
        name = models.CharField(max_length=50)
        class Meta:
            abstract = True

    class P16Concrete(P16Abstract):
        class Meta:
            app_label = 'probe16'

    return _observe_model_pk(P16Concrete)


def probe_17_parent_link_field_direct_inspection():
    """O01: Directly inspect that auto-created parent link OneToOneField has parent_link=True."""
    from django.db import models

    class P17Entity(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            app_label = 'probe17'

    class P17Child(P17Entity):
        class Meta:
            app_label = 'probe17'

    pk = P17Child._meta.pk
    has_remote_field = hasattr(pk, 'remote_field') and pk.remote_field is not None
    parent_link_val = getattr(pk.remote_field, 'parent_link', None) if has_remote_field else None
    auto_created_val = pk.auto_created
    field_type = type(pk).__name__
    return {
        'pk_field_type': field_type,
        'pk_auto_created': auto_created_val,
        'pk_has_remote_field': has_remote_field,
        'pk_parent_link': parent_link_val,
    }


def probe_18_manual_parent_link_field():
    """PRESERVE: Manually specified OneToOneField parent_link should have auto_created=False."""
    from django.db import models

    class P18Parent(models.Model):
        id = models.BigAutoField(primary_key=True)
        class Meta:
            app_label = 'probe18'

    class P18Child(models.Model):
        parent_ptr = models.OneToOneField(
            P18Parent, on_delete=models.CASCADE, parent_link=True, primary_key=True
        )
        class Meta:
            app_label = 'probe18'

    pk = P18Child._meta.pk
    return {
        'pk_auto_created': pk.auto_created,
        'pk_parent_link': getattr(pk.remote_field, 'parent_link', None),
        'w042_count': len(_get_w042_ids(P18Child._check_default_pk())),
    }


def probe_19_check_default_pk_on_model_base():
    """O01: Verify _check_default_pk is a classmethod accessible on Model subclasses."""
    from django.db.models import Model

    has_method = hasattr(Model, '_check_default_pk')
    is_classmethod = isinstance(Model.__dict__.get('_check_default_pk'), classmethod)
    return {
        'has_check_default_pk': has_method,
        'is_classmethod': is_classmethod,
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
