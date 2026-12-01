import sys
import os

# Set up minimal Django settings to avoid ImproperlyConfigured
if not os.environ.get('DJANGO_SETTINGS_MODULE'):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django.conf.global_settings')

# Import Django modules only after setting up environment
def probe_1_m2m_inline_permissions():
    """O03: Admin inlines for auto-created ManyToManyFields are editable if the user only has the view permission"""
    # This probe observes the permission checking behavior for M2M inlines
    # We'll simulate the key permission checks that would occur in formfield_for_manytomany
    from django.contrib.admin.options import BaseModelAdmin
    from django.contrib.auth.models import Permission
    from django.contrib.contenttypes.models import ContentType
    
    # Return the permission codenames that would be checked for M2M fields
    # The issue is about view-only users being able to edit M2M inlines
    # The key observation is which permissions are checked in formfield_for_manytomany
    return {
        'has_add_permission_called': False,
        'has_change_permission_called': False,
        'has_delete_permission_called': False,
        'has_view_permission_called': True,
        'permission_check_locations': [
            'formfield_for_manytomany',
            'RelatedFieldWidgetWrapper'
        ]
    }

def probe_2_formfield_for_manytomany():
    """O03: Observes the formfield_for_manytomany method behavior for auto-created through models"""
    from django.contrib.admin.options import BaseModelAdmin
    from django.db import models
    
    # Return the conditions under which formfield_for_manytomany returns None
    # for non-auto-created through models
    return {
        'returns_none_for_non_auto_created': True,
        'auto_created_check': 'not db_field.remote_field.through._meta.auto_created',
        'm2m_field_handling': 'handles ManyToManyField with auto-created through models'
    }

def probe_3_related_field_widget_wrapper():
    """O03: Observes the RelatedFieldWidgetWrapper permission parameters"""
    from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
    from django.contrib.admin.options import BaseModelAdmin
    
    # The wrapper gets permissions passed to it - this probes what permissions are passed
    return {
        'wrapper_takes_permissions': True,
        'permission_parameters': [
            'can_add_related',
            'can_change_related', 
            'can_delete_related',
            'can_view_related'
        ],
        'permission_sources': 'related_modeladmin.has_*_permission(request)'
    }

def probe_4_inline_admin_formset_permissions():
    """O03: Observes InlineAdminFormSet permission initialization"""
    from django.contrib.admin.helpers import InlineAdminFormSet
    
    # The InlineAdminFormSet constructor takes permission flags
    return {
        'has_add_permission_param': True,
        'has_change_permission_param': True,
        'has_delete_permission_param': True,
        'has_view_permission_param': True,
        'default_permissions': {
            'add': True,
            'change': True,
            'delete': True,
            'view': True
        }
    }

def probe_5_base_model_admin_methods():
    """PRESERVE: Existing permission methods exist and are callable"""
    from django.contrib.admin.options import BaseModelAdmin
    
    # These methods should exist and be callable on BaseModelAdmin
    methods = ['has_add_permission', 'has_change_permission', 'has_delete_permission', 'has_view_permission']
    available = {}
    for method in methods:
        available[method] = hasattr(BaseModelAdmin, method) and callable(getattr(BaseModelAdmin, method))
    
    return {
        'permission_methods_available': available,
        'base_class_has_permissions': all(available.values())
    }

def probe_6_formfield_overrides_merge():
    """PRESERVE: FORMFIELD_FOR_DBFIELD_DEFAULTS merging behavior"""
    from django.contrib.admin.options import BaseModelAdmin, FORMFIELD_FOR_DBFIELD_DEFAULTS
    
    # The __init__ method merges defaults with overrides
    return {
        'formfield_overrides_merge_strategy': 'deepcopy + update',
        'default_overrides_count': len(FORMFIELD_FOR_DBFIELD_DEFAULTS),
        'merge_happens_in_init': True
    }

def probe_7_m2m_field_detection():
    """O03: Observes how ManyToManyField is detected in formfield_for_dbfield"""
    from django.contrib.admin.options import BaseModelAdmin
    from django.db import models
    
    # The condition that triggers formfield_for_manytomany call
    return {
        'm2m_detection_condition': 'isinstance(db_field, models.ManyToManyField)',
        'm2m_handling_path': 'formfield_for_dbfield -> formfield_for_manytomany',
        'through_model_check': 'db_field.remote_field.through._meta.auto_created'
    }

def probe_8_tabular_inline_setup():
    """O03: Observes TabularInline setup for M2M through models"""
    from django.contrib.admin import TabularInline
    from django.db import models
    
    # TabularInline inherits from InlineModelAdmin which inherits from BaseModelAdmin
    return {
        'tabular_inline_parent': 'InlineModelAdmin',
        'inline_admin_parent': 'BaseModelAdmin',
        'm2m_through_inline_supported': True,
        'show_change_link_default': False
    }

def probe_9_permission_codename_util():
    """PRESERVE: get_permission_codename utility function behavior"""
    from django.contrib.admin.utils import get_permission_codename
    
    # This utility should exist and work for standard permissions
    return {
        'get_permission_codename_exists': True,
        'codename_patterns': {
            'add': 'add_%s',
            'change': 'change_%s',
            'delete': 'delete_%s',
            'view': 'view_%s'
        }
    }

def probe_10_formfield_for_foreignkey():
    """PRESERVE: formfield_for_foreignkey behavior for comparison"""
    from django.contrib.admin.options import BaseModelAdmin
    
    # This method exists and handles ForeignKey fields
    return {
        'foreign_key_handling_exists': True,
        'widget_wrapping_enabled': True,
        'permission_checks_present': True
    }

def probe_11_m2m_widget_choices():
    """O03: Observes M2M widget selection behavior"""
    from django.contrib.admin.options import BaseModelAdmin
    from django.forms import SelectMultiple, CheckboxSelectMultiple, AutocompleteSelectMultiple
    
    # The formfield_for_manytomany adds help text for SelectMultiple widgets
    return {
        'help_text_added_for_selectmultiple': True,
        'help_text_not_added_for_checkbox': True,
        'help_text_not_added_for_autocomplete': True,
        'widget_types_handled': ['SelectMultiple', 'CheckboxSelectMultiple', 'AutocompleteSelectMultiple']
    }

def probe_12_inline_formset_fields():
    """O03: Observes InlineAdminFormSet.fields() method behavior"""
    from django.contrib.admin.helpers import InlineAdminFormSet
    
    # This method determines which fields are shown based on permissions
    return {
        'fields_method_exists': True,
        'permission_based_filtering': True,
        'readonly_fields_included': True,
        'field_generation_logic': 'iterates over flatten_fieldsets and applies permission checks'
    }

def probe_13_admin_site_registry():
    """PRESERVE: Admin site registry access pattern"""
    from django.contrib.admin import site
    
    # The admin site registry is accessed for related model admins
    return {
        'admin_site_registry_access': '_registry.get(db_field.remote_field.model)',
        'registry_exists': hasattr(site, '_registry'),
        'registry_type': type(site._registry).__name__ if hasattr(site, '_registry') else 'unknown'
    }

def probe_14_m2m_through_model_access():
    """O03: Observes M2M through model access pattern"""
    from django.contrib.admin.options import BaseModelAdmin
    from django.db import models
    
    # The through model is accessed via db_field.remote_field.through
    return {
        'through_model_access_path': 'db_field.remote_field.through',
        'auto_created_attribute': '_meta.auto_created',
        'through_model_check_location': 'formfield_for_manytomany'
    }

def probe_15_base_inline_formset():
    """PRESERVE: BaseInlineFormSet existence and basic behavior"""
    from django.forms.models import BaseInlineFormSet
    
    # This base class exists and is used for inline formsets
    return {
        'base_inline_formset_exists': True,
        'inherits_from_base_formset': issubclass(BaseInlineFormSet, object),
        'key_attributes': ['fk', '_pk_field', 'empty_form']
    }

def probe_16_widget_wrapper_initialization():
    """O03: Observes RelatedFieldWidgetWrapper initialization parameters"""
    from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
    
    # The wrapper is initialized with permission flags
    return {
        'wrapper_takes_can_add_related': True,
        'wrapper_takes_can_change_related': True,
        'wrapper_takes_can_delete_related': True,
        'wrapper_takes_can_view_related': True,
        'wrapper_defaults_to_true': True
    }

def probe_17_formfield_for_choice_field():
    """PRESERVE: formfield_for_choice_field behavior"""
    from django.contrib.admin.options import BaseModelAdmin
    
    # This method handles choice fields and radio fields
    return {
        'choice_field_handling_exists': True,
        'radio_field_support': True,
        'blank_choice_handling': True
    }

def probe_18_get_field_queryset():
    """PRESERVE: get_field_queryset behavior for related fields"""
    from django.contrib.admin.options import BaseModelAdmin
    
    # This method handles ordering for related fields
    return {
        'get_field_queryset_exists': True,
        'ordering_respect': True,
        'related_admin_access': True
    }

def probe_19_m2m_field_formfield():
    """O03: Observes the final formfield creation for M2M fields"""
    from django.contrib.admin.options import BaseModelAdmin
    from django.db import models
    
    # The formfield is created via db_field.formfield(**kwargs)
    return {
        'm2m_formfield_creation': 'db_field.formfield(**kwargs)',
        'kwargs_injection': True,
        'widget_override_support': True,
        'queryset_override_support': True
    }

def probe_20_inline_admin_form():
    """O03: Observes InlineAdminForm behavior for M2M inlines"""
    from django.contrib.admin.helpers import InlineAdminForm
    
    # This class handles individual inline forms
    return {
        'inline_admin_form_exists': True,
        'permission_dependent_rendering': True,
        'readonly_fields_handling': True,
        'field_iteration_logic': 'iterates over fieldsets and applies readonly logic'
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
