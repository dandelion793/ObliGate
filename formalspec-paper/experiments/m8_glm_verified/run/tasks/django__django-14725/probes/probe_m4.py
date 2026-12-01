"""Behaviour probes for the can_create feature on model formsets."""

_DJANGO_CONFIGURED = False
_DB_READY = False


def _ensure_django():
    global _DJANGO_CONFIGURED
    if not _DJANGO_CONFIGURED:
        _DJANGO_CONFIGURED = True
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
                    'django.contrib.admin',
                ],
                DEFAULT_AUTO_FIELD='django.db.models.AutoField',
            )
        django.setup()


def _ensure_db():
    global _DB_READY
    if not _DB_READY:
        _DB_READY = True
        _ensure_django()
        from django.core.management import call_command
        call_command('migrate', '--run-syncdb', verbosity=0, interactive=False)


def probe_01_can_create_default():
    """O01: BaseModelFormSet should have can_create class attribute defaulting to True"""
    from django.forms.models import BaseModelFormSet
    return getattr(BaseModelFormSet, 'can_create', '<MISSING>')


def probe_02_can_create_is_bool_true():
    """O01: can_create on BaseModelFormSet should be boolean True"""
    from django.forms.models import BaseModelFormSet
    val = getattr(BaseModelFormSet, 'can_create', None)
    if val is None:
        return None
    return (type(val).__name__, bool(val))


def probe_03_total_form_count_no_extra_can_create_false():
    """O03: total_form_count should not include extra forms when can_create=False (unbound)"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory, BaseModelFormSet

    class NoCreateFormSet(BaseModelFormSet):
        can_create = False

    FormSet = modelformset_factory(
        User, formset=NoCreateFormSet, fields=['username'], extra=3
    )
    fs = FormSet(queryset=User.objects.none())
    return {
        'total_form_count': fs.total_form_count(),
        'initial_form_count': fs.initial_form_count(),
    }


def probe_04_total_form_count_includes_extra_can_create_true():
    """PRESERVE: total_form_count includes extra forms when can_create=True (unbound)"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    FormSet = modelformset_factory(User, fields=['username'], extra=3)
    fs = FormSet(queryset=User.objects.none())
    return {
        'total_form_count': fs.total_form_count(),
        'initial_form_count': fs.initial_form_count(),
    }


def probe_05_modelformset_factory_can_create_false():
    """O05: modelformset_factory accepts can_create=False and sets it on the class"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    FormSet = modelformset_factory(User, fields=['username'], can_create=False)
    return getattr(FormSet, 'can_create', '<MISSING>')


def probe_06_modelformset_factory_can_create_true():
    """O05: modelformset_factory with can_create=True sets the attribute on the class"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    FormSet = modelformset_factory(User, fields=['username'], can_create=True)
    return getattr(FormSet, 'can_create', '<MISSING>')


def probe_07_inlineformset_factory_can_create_false():
    """O06: inlineformset_factory accepts can_create=False and passes it through"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.models import LogEntry
    from django.forms.models import inlineformset_factory

    FormSet = inlineformset_factory(
        User, LogEntry, fields=['object_repr'], fk_name='user', can_create=False
    )
    return getattr(FormSet, 'can_create', '<MISSING>')


def probe_08_save_no_new_objects_can_create_false():
    """O02: save should not create new objects when can_create=False"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory, BaseModelFormSet

    User.objects.filter(username__startswith='p08_').delete()
    existing = User.objects.create(username='p08_existing')

    class NoCreateFormSet(BaseModelFormSet):
        can_create = False

    FormSet = modelformset_factory(
        User, formset=NoCreateFormSet, fields=['username'], extra=1
    )

    data = {
        'form-TOTAL_FORMS': '2',
        'form-INITIAL_FORMS': '1',
        'form-MIN_NUM_FORMS': '0',
        'form-MAX_NUM_FORMS': '1000',
        'form-0-username': 'p08_existing_upd',
        'form-0-id': str(existing.pk),
        'form-1-username': 'p08_newuser',
        'form-1-id': '',
    }

    fs = FormSet(data=data, queryset=User.objects.filter(username__startswith='p08_'))

    if fs.is_valid():
        saved = fs.save(commit=False)
        new_count = sum(1 for obj in saved if obj.pk is None)
        existing_count = sum(1 for obj in saved if obj.pk is not None)
        return {'new_count': new_count, 'existing_count': existing_count}
    else:
        return {'valid': False, 'errors': [str(e) for e in fs.errors]}


def probe_09_save_creates_new_objects_can_create_true():
    """PRESERVE/O07: save should create new objects when can_create=True (default)"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    User.objects.filter(username__startswith='p09_').delete()

    FormSet = modelformset_factory(User, fields=['username'], extra=1)

    data = {
        'form-TOTAL_FORMS': '1',
        'form-INITIAL_FORMS': '0',
        'form-MIN_NUM_FORMS': '0',
        'form-MAX_NUM_FORMS': '1000',
        'form-0-username': 'p09_newuser',
        'form-0-id': '',
    }

    fs = FormSet(data=data, queryset=User.objects.filter(username__startswith='p09_'))

    if fs.is_valid():
        saved = fs.save(commit=False)
        new_count = sum(1 for obj in saved if obj.pk is None)
        return {'new_count': new_count}
    else:
        return {'valid': False, 'errors': [str(e) for e in fs.errors]}


def probe_10_bound_extra_forms_ignored_can_create_false():
    """O04: bound forms beyond initial count should be ignored when can_create=False"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory, BaseModelFormSet

    User.objects.filter(username__startswith='p10_').delete()
    existing = User.objects.create(username='p10_existing')

    class NoCreateFormSet(BaseModelFormSet):
        can_create = False

    FormSet = modelformset_factory(
        User, formset=NoCreateFormSet, fields=['username'], extra=1
    )

    data = {
        'form-TOTAL_FORMS': '2',
        'form-INITIAL_FORMS': '1',
        'form-MIN_NUM_FORMS': '0',
        'form-MAX_NUM_FORMS': '1000',
        'form-0-username': 'p10_existing_upd',
        'form-0-id': str(existing.pk),
        'form-1-username': 'p10_newuser',
        'form-1-id': '',
    }

    fs = FormSet(data=data, queryset=User.objects.filter(username__startswith='p10_'))

    is_valid = fs.is_valid()

    if is_valid:
        saved = fs.save(commit=False)
        new_count = sum(1 for obj in saved if obj.pk is None)
        db_count_before = User.objects.filter(username='p10_newuser').count()
        return {
            'is_valid': True,
            'new_objects_in_save_result': new_count,
            'new_user_in_db': db_count_before,
        }
    else:
        return {'is_valid': False}


def probe_11_zero_initial_can_create_false_unbound():
    """O03: total_form_count with can_create=False and zero initial forms should be 0"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory, BaseModelFormSet

    class NoCreateFormSet(BaseModelFormSet):
        can_create = False

    FormSet = modelformset_factory(
        User, formset=NoCreateFormSet, fields=['username'], extra=5
    )
    fs = FormSet(queryset=User.objects.none())
    return {
        'total_form_count': fs.total_form_count(),
        'initial_form_count': fs.initial_form_count(),
        'extra': fs.extra,
    }


def probe_12_extra_forms_rendered_can_create_true():
    """PRESERVE/O08: extra forms are rendered when can_create=True"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    FormSet = modelformset_factory(User, fields=['username'], extra=4)
    fs = FormSet(queryset=User.objects.none())
    return {
        'total_form_count': fs.total_form_count(),
        'extra_forms_count': len(fs.extra_forms),
    }


def probe_13_modelformset_factory_default_no_can_create():
    """PRESERVE: modelformset_factory without can_create works as before"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    FormSet = modelformset_factory(User, fields=['username'], extra=2)
    fs = FormSet(queryset=User.objects.none())
    return {
        'total_form_count': fs.total_form_count(),
        'can_create_attr': getattr(FormSet, 'can_create', '<MISSING>'),
    }


def probe_14_subclass_can_override_can_create():
    """O01: Subclass of BaseModelFormSet can override can_create"""
    from django.forms.models import BaseModelFormSet

    class NoCreate(BaseModelFormSet):
        can_create = False

    class YesCreate(BaseModelFormSet):
        can_create = True

    return {
        'NoCreate': getattr(NoCreate, 'can_create', '<MISSING>'),
        'YesCreate': getattr(YesCreate, 'can_create', '<MISSING>'),
        'Base': getattr(BaseModelFormSet, 'can_create', '<MISSING>'),
    }


def probe_15_initial_forms_can_create_false_unbound():
    """O03: total_form_count with can_create=False and initial forms equals initial count only"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory, BaseModelFormSet

    User.objects.filter(username__startswith='p15_').delete()
    User.objects.create(username='p15_a')
    User.objects.create(username='p15_b')

    class NoCreateFormSet(BaseModelFormSet):
        can_create = False

    FormSet = modelformset_factory(
        User, formset=NoCreateFormSet, fields=['username'], extra=3
    )
    fs = FormSet(queryset=User.objects.filter(username__startswith='p15_'))
    return {
        'total_form_count': fs.total_form_count(),
        'initial_form_count': fs.initial_form_count(),
    }


def probe_16_can_delete_preserved():
    """PRESERVE: can_delete attribute is preserved on BaseModelFormSet"""
    from django.forms.models import BaseModelFormSet
    return {
        'can_delete': getattr(BaseModelFormSet, 'can_delete', '<MISSING>'),
        'can_order': getattr(BaseModelFormSet, 'can_order', '<MISSING>'),
    }


def probe_17_inlineformset_factory_default_no_can_create():
    """PRESERVE/O06: inlineformset_factory without can_create works as before"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.contrib.admin.models import LogEntry
    from django.forms.models import inlineformset_factory

    FormSet = inlineformset_factory(
        User, LogEntry, fields=['object_repr'], fk_name='user'
    )
    return {
        'can_create_attr': getattr(FormSet, 'can_create', '<MISSING>'),
    }


def probe_18_modelformset_factory_can_create_false_total_form_count():
    """O05+O03: modelformset_factory with can_create=False affects total_form_count"""
    _ensure_django()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory

    FormSet = modelformset_factory(User, fields=['username'], extra=3, can_create=False)
    fs = FormSet(queryset=User.objects.none())
    return {
        'total_form_count': fs.total_form_count(),
        'initial_form_count': fs.initial_form_count(),
    }


def probe_19_can_create_false_bound_prevents_creation_via_post():
    """O04: can_create=False prevents creation even when POST data includes extra forms"""
    _ensure_db()
    from django.contrib.auth.models import User
    from django.forms.models import modelformset_factory, BaseModelFormSet

    User.objects.filter(username__startswith='p19_').delete()

    class NoCreateFormSet(BaseModelFormSet):
        can_create = False

    FormSet = modelformset_factory(
        User, formset=NoCreateFormSet, fields=['username'], extra=0
    )

    # Simulate an attacker submitting 3 extra forms beyond initial count
    data = {
        'form-TOTAL_FORMS': '3',
        'form-INITIAL_FORMS': '0',
        'form-MIN_NUM_FORMS': '0',
        'form-MAX_NUM_FORMS': '1000',
        'form-0-username': 'p19_sneaky1',
        'form-0-id': '',
        'form-1-username': 'p19_sneaky2',
        'form-1-id': '',
        'form-2-username': 'p19_sneaky3',
        'form-2-id': '',
    }

    before_count = User.objects.filter(username__startswith='p19_').count()

    fs = FormSet(data=data, queryset=User.objects.filter(username__startswith='p19_'))

    if fs.is_valid():
        fs.save()
    after_count = User.objects.filter(username__startswith='p19_').count()

    return {
        'before_count': before_count,
        'after_count': after_count,
        'objects_created': after_count - before_count,
    }


def probe_20_base_inline_formset_inherits_can_create():
    """O01: BaseInlineFormSet inherits can_create from BaseModelFormSet"""
    from django.forms.models import BaseInlineFormSet, BaseModelFormSet
    return {
        'BaseInlineFormSet_can_create': getattr(
            BaseInlineFormSet, 'can_create', '<MISSING>'
        ),
        'BaseModelFormSet_can_create': getattr(
            BaseModelFormSet, 'can_create', '<MISSING>'
        ),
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
