"""
Behaviour probes for the ManyToMany auto-created inline permissions change request.
Each probe observes one concrete scenario and returns what it sees.
"""

_django_ready = False


def _ensure_django():
    global _django_ready
    if _django_ready:
        return
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            SECRET_KEY='probe-secret-key',
        )
    import django
    django.setup()
    _django_ready = True


class _MockUser:
    """Minimal user stand-in whose has_perm is driven by a permission set."""
    def __init__(self, perms, is_superuser=False):
        self.perms = set(perms)
        self.is_active = True
        self.is_staff = True
        self.is_superuser = is_superuser

    def has_perm(self, perm):
        if self.is_superuser:
            return True
        return perm in self.perms


def _make_request(perms, is_superuser=False):
    from django.test import RequestFactory
    factory = RequestFactory()
    request = factory.get('/')
    request.user = _MockUser(perms, is_superuser=is_superuser)
    return request


def _get_auto_inline():
    """Return an InlineModelAdmin for the auto-created User.groups through model."""
    from django.contrib.auth.models import User
    from django.contrib.admin.options import InlineModelAdmin
    from django.contrib.admin.sites import AdminSite

    through_model = User.groups.through

    class UserGroupInline(InlineModelAdmin):
        model = through_model
        fk_name = 'user'

    site = AdminSite()
    return UserGroupInline(User, site)


def _get_non_auto_inline():
    """Return an InlineModelAdmin for a non-auto-created model (LogEntry)."""
    from django.contrib.auth.models import User
    from django.contrib.admin.options import InlineModelAdmin
    from django.contrib.admin.sites import AdminSite
    from django.contrib.admin.models import LogEntry

    class LogEntryInline(InlineModelAdmin):
        model = LogEntry
        fk_name = 'user'

    site = AdminSite()
    return LogEntryInline(User, site)


# ---------------------------------------------------------------------------
# O01: has_add_permission for auto-created inlines
# ---------------------------------------------------------------------------

def probe_01_add_perm_auto_view_only():
    """O01: has_add_permission returns False for auto-created inline when user only has view permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    return inline.has_add_permission(request)


def probe_02_add_perm_auto_change_perm():
    """O01: has_add_permission returns True for auto-created inline when user has change permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.change_group'])
    return inline.has_add_permission(request)


# ---------------------------------------------------------------------------
# O02: has_change_permission for auto-created inlines
# ---------------------------------------------------------------------------

def probe_03_change_perm_auto_view_only():
    """O02: has_change_permission returns False for auto-created inline when user only has view permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    return inline.has_change_permission(request)


def probe_04_change_perm_auto_change_perm():
    """O02: has_change_permission returns True for auto-created inline when user has change permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.change_group'])
    return inline.has_change_permission(request)


# ---------------------------------------------------------------------------
# O03: has_delete_permission for auto-created inlines
# ---------------------------------------------------------------------------

def probe_05_delete_perm_auto_view_only():
    """O03: has_delete_permission returns False for auto-created inline when user only has view permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    return inline.has_delete_permission(request)


def probe_06_delete_perm_auto_change_perm():
    """O03: has_delete_permission returns True for auto-created inline when user has change permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.change_group'])
    return inline.has_delete_permission(request)


# ---------------------------------------------------------------------------
# O04: has_view_permission for auto-created inlines (preserved behaviour)
# ---------------------------------------------------------------------------

def probe_07_view_perm_auto_view_only():
    """O04: has_view_permission returns True for auto-created inline when user has view permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    return inline.has_view_permission(request)


def probe_08_view_perm_auto_change_perm():
    """O04: has_view_permission returns True for auto-created inline when user has change permission on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.change_group'])
    return inline.has_view_permission(request)


# ---------------------------------------------------------------------------
# O05: non-auto-created inlines delegate to super()
# ---------------------------------------------------------------------------

def probe_09_non_auto_add_perm():
    """O05: has_add_permission for non-auto-created inline delegates to super() — checks add permission on inline model itself."""
    _ensure_django()
    inline = _get_non_auto_inline()
    request = _make_request(['admin.add_logentry'])
    return inline.has_add_permission(request)


def probe_10_non_auto_change_perm():
    """O05: has_change_permission for non-auto-created inline delegates to super() — checks change permission on inline model itself."""
    _ensure_django()
    inline = _get_non_auto_inline()
    request = _make_request(['admin.change_logentry'])
    return inline.has_change_permission(request)


def probe_11_non_auto_delete_perm():
    """O05: has_delete_permission for non-auto-created inline delegates to super() — checks delete permission on inline model itself."""
    _ensure_django()
    inline = _get_non_auto_inline()
    request = _make_request(['admin.delete_logentry'])
    return inline.has_delete_permission(request)


def probe_12_non_auto_view_perm():
    """O05: has_view_permission for non-auto-created inline delegates to super() — checks view permission on inline model itself."""
    _ensure_django()
    inline = _get_non_auto_inline()
    request = _make_request(['admin.view_logentry'])
    return inline.has_view_permission(request)


# ---------------------------------------------------------------------------
# O06: can_delete in get_formset for auto-created inlines
# ---------------------------------------------------------------------------

def probe_13_can_delete_formset_auto_view_only():
    """O06: can_delete in get_formset is False for auto-created inline when user only has view permission."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    formset_class = inline.get_formset(request)
    return formset_class.can_delete


def probe_14_can_delete_formset_auto_change_perm():
    """O06: can_delete in get_formset is True for auto-created inline when user has change permission (and can_delete attribute is True)."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.change_group'])
    formset_class = inline.get_formset(request)
    return formset_class.can_delete


# ---------------------------------------------------------------------------
# O07: can_change / can_add in get_formset for auto-created inlines
# ---------------------------------------------------------------------------

def probe_15_can_change_formset_auto_view_only():
    """O07: can_change attribute on formset class is False for auto-created inline when user only has view permission."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    formset_class = inline.get_formset(request)
    return getattr(formset_class, 'can_change', None)


def probe_16_can_add_formset_auto_view_only():
    """O07: can_add attribute on formset class is False for auto-created inline when user only has view permission."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request(['auth.view_group'])
    formset_class = inline.get_formset(request)
    return getattr(formset_class, 'can_add', None)


# ---------------------------------------------------------------------------
# PRESERVE probes — existing behaviour that must not change
# ---------------------------------------------------------------------------

def probe_17_preserve_auto_no_perms_view():
    """PRESERVE: has_view_permission returns False for auto-created inline when user has no permissions at all on target model."""
    _ensure_django()
    inline = _get_auto_inline()
    request = _make_request([])
    return inline.has_view_permission(request)


def probe_18_preserve_auto_created_flag():
    """PRESERVE: The through model for a ManyToManyField has opts.auto_created == True."""
    _ensure_django()
    from django.contrib.auth.models import User
    return User.groups.through._meta.auto_created


def probe_19_preserve_non_auto_no_add_perm():
    """PRESERVE: has_add_permission returns False for non-auto-created inline when user has no permissions."""
    _ensure_django()
    inline = _get_non_auto_inline()
    request = _make_request([])
    return inline.has_add_permission(request)


def probe_20_preserve_non_auto_view_only_no_change():
    """PRESERVE: has_change_permission returns False for non-auto-created inline when user only has view permission (not change)."""
    _ensure_django()
    inline = _get_non_auto_inline()
    request = _make_request(['admin.view_logentry'])
    return inline.has_change_permission(request)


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
