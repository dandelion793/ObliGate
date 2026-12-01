import tempfile
import os
import sys
import django
from django.conf import settings
from django.db import models
from django.contrib import admin
from django.contrib.auth.models import User, Permission
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase

def setup_django():
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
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
                'django.contrib.sessions',
                'django.contrib.messages',
                'django.contrib.staticfiles',
            ],
            MIDDLEWARE=[
                'django.middleware.security.SecurityMiddleware',
                'django.contrib.sessions.middleware.SessionMiddleware',
                'django.middleware.common.CommonMiddleware',
                'django.middleware.csrf.CsrfViewMiddleware',
                'django.contrib.auth.middleware.AuthenticationMiddleware',
                'django.contrib.messages.middleware.MessageMiddleware',
            ],
            ROOT_URLCONF='django.contrib.admin.urls',
            TEMPLATES=[{
                'BACKEND': 'django.template.backends.django.DjangoTemplates',
                'DIRS': [],
                'APP_DIRS': True,
                'OPTIONS': {
                    'context_processors': [
                        'django.template.context_processors.debug',
                        'django.template.context_processors.request',
                        'django.contrib.auth.context_processors.auth',
                        'django.contrib.messages.context_processors.messages',
                    ],
                },
            }],
            USE_TZ=True,
        )
        django.setup()

def create_test_models():
    # Define the models from the change request
    class Photo(models.Model):
        pass

    class Report(models.Model):
        photos = models.ManyToManyField(Photo)

    return Photo, Report

def create_admin_classes(Photo, Report):
    # Create the inline admin class as described in the change request
    class ReportPhotoInlineModelAdmin(admin.TabularInline):
        model = Report.photos.through
        show_change_link = True

    class ReportAdmin(admin.ModelAdmin):
        inlines = [ReportPhotoInlineModelAdmin]

    return ReportPhotoInlineModelAdmin, ReportAdmin

def create_user_with_permissions(user_model, model_class, permission_codenames):
    """Create a user with specific permissions for the given model"""
    user = user_model.objects.create_user('testuser', 'test@example.com', 'password')
    
    # Get content type for the model
    content_type = ContentType.objects.get_for_model(model_class)
    
    # Get permissions
    permissions = []
    for codename in permission_codenames:
        try:
            perm = Permission.objects.get(
                content_type=content_type,
                codename=codename
            )
            permissions.append(perm)
        except Permission.DoesNotExist:
            # For auto-created through models, permissions might be based on related model
            pass
    
    # Also check for permissions on the through model itself
    through_model = Report.photos.through
    through_content_type = ContentType.objects.get_for_model(through_model)
    for codename in permission_codenames:
        try:
            perm = Permission.objects.get(
                content_type=through_content_type,
                codename=codename
            )
            permissions.append(perm)
        except Permission.DoesNotExist:
            pass
    
    # Assign permissions to user
    user.user_permissions.set(permissions)
    user.save()
    
    return user

def get_admin_instance(admin_class, model_class):
    """Get an admin instance for the given model and admin class"""
    # Create admin instance
    admin_obj = admin_class(model_class, admin.site)
    return admin_obj

def probe_01_has_add_permission_view_only():
    """
    O01: has_add_permission in django/contrib/admin/options.py should return False when self.opts.auto_created is True 
    and the user has only view permission (not change permission) for the related model
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Create user with only view permission
    user = create_user_with_permissions(User, Report, ['view_report'])
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check has_add_permission - should be False for view-only user on auto-created model
    result = inline_admin.has_add_permission(None)  # request is None for testing
    
    # Since we can't easily mock the request object, we'll check the behavior by examining
    # the model's auto_created status and the permission logic
    # The key is that Report.photos.through._meta.auto_created should be True
    auto_created = Report.photos.through._meta.auto_created
    
    # Return the observed behavior - we need to see if has_add_permission returns False
    # for auto-created models when user has only view permission
    return {
        'auto_created': auto_created,
        'has_add_permission': result,
        'model_name': Report.photos.through._meta.model_name,
        'app_label': Report.photos.through._meta.app_label
    }

def probe_02_has_change_permission_view_only():
    """
    O02: has_change_permission in django/contrib/admin/options.py should return False when self.opts.auto_created is True 
    and the user has only view permission (not change permission) for the related model
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Create user with only view permission
    user = create_user_with_permissions(User, Report, ['view_report'])
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check has_change_permission
    result = inline_admin.has_change_permission(None)
    
    auto_created = Report.photos.through._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_change_permission': result,
        'model_name': Report.photos.through._meta.model_name,
        'app_label': Report.photos.through._meta.app_label
    }

def probe_03_has_delete_permission_view_only():
    """
    O03: has_delete_permission in django/contrib/admin/options.py should return False when self.opts.auto_created is True 
    and the user has only view permission (not change permission) for the related model
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Create user with only view permission
    user = create_user_with_permissions(User, Report, ['view_report'])
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check has_delete_permission
    result = inline_admin.has_delete_permission(None)
    
    auto_created = Report.photos.through._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_delete_permission': result,
        'model_name': Report.photos.through._meta.model_name,
        'app_label': Report.photos.through._meta.app_label
    }

def probe_04_has_view_permission_view_only():
    """
    O04: has_view_permission in django/contrib/admin/options.py should continue to return True when self.opts.auto_created is True 
    and the user has view or change permission for the related model, preserving existing behavior for users with change permission
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Create user with only view permission
    user = create_user_with_permissions(User, Report, ['view_report'])
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check has_view_permission
    result = inline_admin.has_view_permission(None)
    
    auto_created = Report.photos.through._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_view_permission': result,
        'model_name': Report.photos.through._meta.model_name,
        'app_label': Report.photos.through._meta.app_label
    }

def probe_05_inline_readonly_view_only():
    """
    O05: The inline admin for auto-created ManyToManyField models should be read-only (no add/change/delete functionality) 
    when the user has only view permission for the related model
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Create user with only view permission
    user = create_user_with_permissions(User, Report, ['view_report'])
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check the permissions that control inline behavior
    has_add = inline_admin.has_add_permission(None)
    has_change = inline_admin.has_change_permission(None)
    has_delete = inline_admin.has_delete_permission(None)
    has_view = inline_admin.has_view_permission(None)
    
    auto_created = Report.photos.through._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_add_permission': has_add,
        'has_change_permission': has_change,
        'has_delete_permission': has_delete,
        'has_view_permission': has_view,
        'is_readonly': not (has_add or has_change or has_delete),
        'model_name': Report.photos.through._meta.model_name
    }

def probe_06_inline_editable_change_permission():
    """
    O06: The inline admin for auto-created ManyToManyField models should remain fully editable when the user has change permission 
    for the related model
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Create user with change permission (and view permission)
    user = create_user_with_permissions(User, Report, ['change_report', 'view_report'])
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check the permissions that control inline behavior
    has_add = inline_admin.has_add_permission(None)
    has_change = inline_admin.has_change_permission(None)
    has_delete = inline_admin.has_delete_permission(None)
    has_view = inline_admin.has_view_permission(None)
    
    auto_created = Report.photos.through._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_add_permission': has_add,
        'has_change_permission': has_change,
        'has_delete_permission': has_delete,
        'has_view_permission': has_view,
        'is_editable': has_add and has_change and has_delete,
        'model_name': Report.photos.through._meta.model_name
    }

def probe_07_non_auto_created_preserved():
    """
    O07: Existing behavior for non-auto-created inlines must be preserved
    """
    setup_django()
    
    # Create test models including a non-auto-created model
    class Photo(models.Model):
        pass

    class Report(models.Model):
        photos = models.ManyToManyField(Photo)
    
    # Create a non-auto-created model for comparison
    class NonAutoCreatedModel(models.Model):
        name = models.CharField(max_length=100)
    
    # Create admin classes
    class NonAutoCreatedAdmin(admin.ModelAdmin):
        pass
    
    # Register the non-auto-created model
    admin.site.register(NonAutoCreatedModel, NonAutoCreatedAdmin)
    
    # Get the admin instance
    admin_obj = NonAutoCreatedAdmin(NonAutoCreatedModel, admin.site)
    
    # Check permissions - should work normally
    has_add = admin_obj.has_add_permission(None)
    has_change = admin_obj.has_change_permission(None)
    has_delete = admin_obj.has_delete_permission(None)
    has_view = admin_obj.has_view_permission(None)
    
    auto_created = NonAutoCreatedModel._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_add_permission': has_add,
        'has_change_permission': has_change,
        'has_delete_permission': has_delete,
        'has_view_permission': has_view,
        'model_name': NonAutoCreatedModel._meta.model_name
    }

def probe_08_through_model_permissions():
    """
    PRESERVE: Verify that the through model permissions are correctly identified as auto-created
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # The through model for ManyToManyField should be auto-created
    through_model = Report.photos.through
    
    return {
        'through_model_name': through_model._meta.model_name,
        'through_model_app_label': through_model._meta.app_label,
        'is_auto_created': through_model._meta.auto_created,
        'related_model': 'Report',
        'many_to_many_field': 'photos'
    }

def probe_09_admin_site_registration():
    """
    PRESERVE: Verify that admin registration works for the scenario
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Try to register - this should not raise an exception
    try:
        admin.site.register(Photo)
        admin.site.register(Report, ReportAdmin)
        registered = True
        error = None
    except Exception as e:
        registered = False
        error = str(e)
    
    return {
        'registered': registered,
        'error': error,
        'photo_registered': Photo in admin.site._registry,
        'report_registered': Report in admin.site._registry
    }

def probe_10_permission_check_logic():
    """
    O01-O03: Verify the permission checking logic for auto-created models
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Get the through model
    through_model = Report.photos.through
    
    # Check if it's auto-created
    auto_created = through_model._meta.auto_created
    
    # Get content type for permission checking
    content_type = ContentType.objects.get_for_model(through_model)
    
    # Get all permissions for this content type
    permissions = Permission.objects.filter(content_type=content_type)
    
    # Also check permissions for the related model (Report)
    report_content_type = ContentType.objects.get_for_model(Report)
    report_permissions = Permission.objects.filter(content_type=report_content_type)
    
    return {
        'through_model_auto_created': auto_created,
        'through_model_permissions_count': permissions.count(),
        'report_permissions_count': report_permissions.count(),
        'through_model_name': through_model._meta.model_name,
        'report_model_name': Report._meta.model_name
    }

def probe_11_inline_formset_permissions():
    """
    O05-O06: Check inline formset permissions behavior
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create admin classes
    ReportPhotoInlineModelAdmin, ReportAdmin = create_admin_classes(Photo, Report)
    
    # Get the inline admin instance
    inline_admin = ReportPhotoInlineModelAdmin(Report.photos.through, admin.site)
    
    # Check the key permission methods
    add_perm = inline_admin.has_add_permission(None)
    change_perm = inline_admin.has_change_permission(None)
    delete_perm = inline_admin.has_delete_permission(None)
    view_perm = inline_admin.has_view_permission(None)
    
    # Also check the model's auto_created status
    auto_created = Report.photos.through._meta.auto_created
    
    return {
        'auto_created': auto_created,
        'has_add_permission': add_perm,
        'has_change_permission': change_perm,
        'has_delete_permission': delete_perm,
        'has_view_permission': view_perm,
        'model': 'Report_photos_through',
        'permissions_summary': {
            'add': add_perm,
            'change': change_perm,
            'delete': delete_perm,
            'view': view_perm
        }
    }

def probe_12_user_permission_assignment():
    """
    PRESERVE: Verify user permission assignment works correctly
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Create user
    user = User.objects.create_user('testuser', 'test@example.com', 'password')
    
    # Get content types
    report_content_type = ContentType.objects.get_for_model(Report)
    photo_content_type = ContentType.objects.get_for_model(Photo)
    
    # Get permissions
    try:
        view_report_perm = Permission.objects.get(
            content_type=report_content_type,
            codename='view_report'
        )
        change_report_perm = Permission.objects.get(
            content_type=report_content_type,
            codename='change_report'
        )
        view_photo_perm = Permission.objects.get(
            content_type=photo_content_type,
            codename='view_photo'
        )
        permissions_assigned = True
        error = None
    except Permission.DoesNotExist as e:
        permissions_assigned = False
        error = str(e)
    
    return {
        'permissions_assigned': permissions_assigned,
        'error': error,
        'user_created': user is not None,
        'report_content_type': report_content_type.model,
        'photo_content_type': photo_content_type.model
    }

def probe_13_m2m_field_behavior():
    """
    PRESERVE: Verify ManyToManyField behavior with through model
    """
    setup_django()
    
    # Create test models
    Photo, Report = create_test_models()
    
    # Check the ManyToManyField configuration
    m2m_field = Report._meta.get_field('photos')
    
    return {
        'm2m_field_name': 'photos',
        'through_model': m2m_field.remote_field.through._meta.model_name,
        'through_auto_created': m2m_field.remote_field.through._meta.auto_created,
        'is_m2m': isinstance(m2m_field, models.ManyToManyField),
        'related_model': Photo.__name__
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
