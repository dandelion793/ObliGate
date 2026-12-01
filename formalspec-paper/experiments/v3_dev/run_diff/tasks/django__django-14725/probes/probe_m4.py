def probe_01_edit_only_init_parameter():
    """O01: BaseModelFormSet.__init__ should accept an edit_only boolean parameter"""
    from django.forms.models import BaseModelFormSet
    # Try to instantiate with edit_only=True - if it fails, the parameter isn't accepted
    try:
        # We need a minimal mock queryset since BaseModelFormSet requires it
        class MockQuerySet:
            def __len__(self):
                return 0
            def __iter__(self):
                return iter([])
        
        # Create a minimal form class for testing
        from django import forms
        class MockForm(forms.Form):
            pass
        
        # Try to initialize with edit_only=True
        formset_class = type('TestFormSet', (BaseModelFormSet,), {})
        # Set required attributes
        formset_class.form = MockForm
        formset_class.model = object()
        formset_class.queryset = MockQuerySet()
        
        # This should not raise TypeError about unexpected keyword argument
        instance = formset_class(edit_only=True)
        return {'has_edit_only_param': True, 'edit_only_value': getattr(instance, 'edit_only', None)}
    except TypeError as e:
        if 'edit_only' in str(e):
            return {'has_edit_only_param': False}
        raise
    except Exception:
        # Other exceptions mean parameter exists but initialization failed for other reasons
        return {'has_edit_only_param': True, 'initialization_failed': True}


def probe_02_save_new_objects_skips_when_edit_only():
    """O02: BaseModelFormSet.save_new_objects should skip saving new objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    # Create instance with edit_only=True
    try:
        instance = TestFormSet(edit_only=True)
        # Check if save_new_objects exists and what it returns
        if hasattr(instance, 'save_new_objects'):
            # Try to call it - should not crash and should return empty list or similar
            result = instance.save_new_objects(commit=False)
            return {'save_new_objects_returns': type(result).__name__, 'result_length': len(result) if hasattr(result, '__len__') else None}
        else:
            return {'save_new_objects_method_exists': False}
    except Exception as e:
        return {'exception': type(e).__name__, 'message': str(e)}


def probe_03_construct_form_skips_new_when_edit_only():
    """O03: BaseModelFormSet._construct_form should not construct forms for new objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Try to construct a form for index beyond initial_form_count
        # First get initial_form_count
        initial_count = instance.initial_form_count() if hasattr(instance, 'initial_form_count') else 0
        # Try to construct form at index = initial_count (should be for new object)
        try:
            form = instance._construct_form(initial_count)
            return {'constructed_form_at_initial_count': True, 'form_type': type(form).__name__}
        except Exception as e2:
            return {'constructed_form_at_initial_count_failed': str(e2)}
    except Exception as e:
        return {'instance_creation_failed': str(e)}


def probe_04_total_form_count_excludes_extra_when_edit_only():
    """O04: BaseModelFormSet.total_form_count should return only initial form count when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        # Create with edit_only=True
        instance = TestFormSet(edit_only=True)
        # Get total_form_count
        total = instance.total_form_count()
        # Get initial_form_count for comparison
        initial = instance.initial_form_count() if hasattr(instance, 'initial_form_count') else 0
        return {'total_form_count': total, 'initial_form_count': initial, 'equal': total == initial}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_05_preserve_existing_behavior_without_edit_only():
    """PRESERVE: BaseModelFormSet should preserve existing behavior when edit_only=False or not specified"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        # Create without edit_only parameter
        instance1 = TestFormSet()
        # Create with edit_only=False
        instance2 = TestFormSet(edit_only=False)
        
        # Check if both have same basic attributes
        attrs1 = {attr: getattr(instance1, attr, None) for attr in ['edit_only', 'can_add'] if hasattr(instance1, attr)}
        attrs2 = {attr: getattr(instance2, attr, None) for attr in ['edit_only', 'can_add'] if hasattr(instance2, attr)}
        
        return {
            'no_edit_only_instance_attrs': attrs1,
            'false_edit_only_instance_attrs': attrs2,
            'both_instances_created': True
        }
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_06_editing_existing_objects_still_allowed():
    """O06: BaseModelFormSet should still allow editing and deletion of existing objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Check if can_delete is available and what its value is
        can_delete = getattr(instance, 'can_delete', None)
        # Check if delete field name is present
        deletion_field = getattr(instance, 'deletion_field_name', None)
        return {
            'can_delete': can_delete,
            'deletion_field_name': deletion_field,
            'has_can_delete_attr': hasattr(instance, 'can_delete')
        }
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_07_uniqueness_validation_still_occurs():
    """O07: BaseModelFormSet should still validate uniqueness constraints when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Check if validate_unique method exists
        has_validate_unique = hasattr(instance, 'validate_unique')
        # Check if clean method exists (which calls validate_unique)
        has_clean = hasattr(instance, 'clean')
        return {
            'has_validate_unique': has_validate_unique,
            'has_clean': has_clean,
            'validate_unique_callable': callable(getattr(instance, 'validate_unique', None))
        }
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_08_modelformset_factory_accepts_edit_only():
    """O01 [A vs B vs C vs D]: modelformset_factory should accept edit_only parameter"""
    from django.forms.models import modelformset_factory
    from django import forms
    
    class MockModel:
        pass
    
    class MockForm(forms.Form):
        pass
    
    try:
        # Try to call modelformset_factory with edit_only=True
        FormSet = modelformset_factory(MockModel, form=MockForm, edit_only=True)
        # Check if the created formset has edit_only attribute
        instance = FormSet(edit_only=True)
        edit_only_attr = getattr(instance, 'edit_only', None)
        return {'edit_only_accepted': True, 'edit_only_value': edit_only_attr}
    except TypeError as e:
        if 'edit_only' in str(e):
            return {'edit_only_accepted': False}
        raise
    except Exception as e:
        return {'edit_only_accepted': True, 'other_exception': type(e).__name__}


def probe_09_inlineformset_factory_accepts_edit_only():
    """O01 [A vs B vs C vs D]: inlineformset_factory should accept edit_only parameter"""
    from django.forms.models import inlineformset_factory
    from django import forms
    
    class MockParentModel:
        pass
    
    class MockModel:
        pass
    
    class MockForm(forms.Form):
        pass
    
    try:
        # Try to call inlineformset_factory with edit_only=True
        FormSet = inlineformset_factory(MockParentModel, MockModel, form=MockForm, edit_only=True)
        # Check if the created formset has edit_only attribute
        instance = FormSet(edit_only=True)
        edit_only_attr = getattr(instance, 'edit_only', None)
        return {'edit_only_accepted': True, 'edit_only_value': edit_only_attr}
    except TypeError as e:
        if 'edit_only' in str(e):
            return {'edit_only_accepted': False}
        raise
    except Exception as e:
        return {'edit_only_accepted': True, 'other_exception': type(e).__name__}


def probe_10_total_form_count_behavior_difference():
    """O04 [A vs B vs C vs D]: Different patches implement total_form_count differently"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        # Create with edit_only=True
        instance = TestFormSet(edit_only=True)
        total = instance.total_form_count()
        initial = instance.initial_form_count() if hasattr(instance, 'initial_form_count') else 0
        
        # Also check what super().total_form_count() would return for comparison
        # But we can't call super directly, so just observe the behavior
        return {
            'total_form_count': total,
            'initial_form_count': initial,
            'difference': total - initial,
            'is_equal_to_initial': total == initial
        }
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_11_save_new_objects_implementation_difference():
    """O02 [A vs B vs C vs D]: Different patches implement save_new_objects differently"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        if hasattr(instance, 'save_new_objects'):
            # Try to get the method source or signature to see differences
            import inspect
            sig = str(inspect.signature(instance.save_new_objects))
            return {
                'save_new_objects_signature': sig,
                'has_edit_only_check': 'edit_only' in sig or 'can_add' in sig
            }
        else:
            return {'save_new_objects_method_missing': True}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_12_construct_form_implementation_difference():
    """O03 [A vs B vs C vs D]: Different patches implement _construct_form differently"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        if hasattr(instance, '_construct_form'):
            import inspect
            sig = str(inspect.signature(instance._construct_form))
            return {
                'construct_form_signature': sig,
                'has_edit_only_logic': 'edit_only' in sig or 'can_add' in sig
            }
        else:
            return {'construct_form_method_missing': True}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_13_edit_only_attribute_presence():
    """O01 [A vs B vs C vs D]: Check which patches actually set edit_only attribute on instances"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Check various possible attribute names
        attrs = {}
        for attr in ['edit_only', 'can_add']:
            attrs[attr] = getattr(instance, attr, None)
        return attrs
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_14_clean_method_validation_difference():
    """O02 [A vs B]: Patch A adds validation in clean() method, Patch B doesn't"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Check if clean method has edit_only validation logic
        import inspect
        clean_source = inspect.getsource(instance.clean) if hasattr(inspect, 'getsource') else ""
        has_edit_only_validation = 'edit_only' in clean_source or 'Adding new objects' in clean_source
        return {'clean_has_edit_only_validation': has_edit_only_validation, 'clean_source_length': len(clean_source)}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_15_initial_form_count_consistency():
    """PRESERVE: initial_form_count should work the same regardless of edit_only setting"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        # Create instances with different edit_only settings
        instance1 = TestFormSet()
        instance2 = TestFormSet(edit_only=True)
        instance3 = TestFormSet(edit_only=False)
        
        # Get initial_form_count for each
        init1 = instance1.initial_form_count() if hasattr(instance1, 'initial_form_count') else 0
        init2 = instance2.initial_form_count() if hasattr(instance2, 'initial_form_count') else 0
        init3 = instance3.initial_form_count() if hasattr(instance3, 'initial_form_count') else 0
        
        return {
            'initial_form_count_no_edit_only': init1,
            'initial_form_count_edit_only_true': init2,
            'initial_form_count_edit_only_false': init3,
            'all_equal': init1 == init2 == init3
        }
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_16_forms_property_behavior():
    """O03 [A vs B vs C vs D]: How forms property behaves with edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Check if forms property exists and what it contains
        if hasattr(instance, 'forms'):
            forms_list = instance.forms
            return {
                'forms_exists': True,
                'forms_length': len(forms_list) if hasattr(forms_list, '__len__') else None,
                'forms_type': type(forms_list).__name__
            }
        else:
            return {'forms_property_missing': True}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_17_extra_forms_property_behavior():
    """O03 [A vs B vs C vs D]: How extra_forms property behaves with edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        instance = TestFormSet(edit_only=True)
        # Check if extra_forms property exists
        if hasattr(instance, 'extra_forms'):
            extra_forms = instance.extra_forms
            return {
                'extra_forms_exists': True,
                'extra_forms_length': len(extra_forms) if hasattr(extra_forms, '__len__') else None,
                'extra_forms_type': type(extra_forms).__name__
            }
        else:
            return {'extra_forms_property_missing': True}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_18_modelformset_factory_edit_only_propagation():
    """O01 [A vs B vs C vs D]: Check if edit_only parameter propagates correctly through modelformset_factory"""
    from django.forms.models import modelformset_factory
    from django import forms
    
    class MockModel:
        pass
    
    class MockForm(forms.Form):
        pass
    
    try:
        # Create formset factory with edit_only=True
        FormSet = modelformset_factory(MockModel, form=MockForm, edit_only=True)
        # Create instance
        instance = FormSet(edit_only=True)
        # Check if edit_only is set
        edit_only_val = getattr(instance, 'edit_only', None)
        return {'edit_only_propagated': edit_only_val is True}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_19_inlineformset_factory_edit_only_propagation():
    """O01 [A vs B vs C vs D]: Check if edit_only parameter propagates correctly through inlineformset_factory"""
    from django.forms.models import inlineformset_factory
    from django import forms
    
    class MockParentModel:
        pass
    
    class MockModel:
        pass
    
    class MockForm(forms.Form):
        pass
    
    try:
        # Create formset factory with edit_only=True
        FormSet = inlineformset_factory(MockParentModel, MockModel, form=MockForm, edit_only=True)
        # Create instance
        instance = FormSet(edit_only=True)
        # Check if edit_only is set
        edit_only_val = getattr(instance, 'edit_only', None)
        return {'edit_only_propagated': edit_only_val is True}
    except Exception as e:
        return {'exception': type(e).__name__}


def probe_20_preserve_can_delete_behavior():
    """PRESERVE: can_delete functionality should be preserved regardless of edit_only setting"""
    from django.forms.models import BaseModelFormSet
    from django import forms
    
    class MockForm(forms.Form):
        pass
    
    class TestFormSet(BaseModelFormSet):
        pass
    
    # Set up minimal required attributes
    TestFormSet.form = MockForm
    TestFormSet.model = object()
    
    try:
        # Test with different edit_only settings
        instance1 = TestFormSet(edit_only=True)
        instance2 = TestFormSet(edit_only=False)
        instance3 = TestFormSet()
        
        results = {}
        for i, inst in enumerate([instance1, instance2, instance3], 1):
            results[f'instance_{i}'] = {
                'can_delete': getattr(inst, 'can_delete', None),
                'deletion_widget': getattr(inst, 'deletion_widget', None),
                'has_deletion_field': hasattr(inst, 'deletion_field_name')
            }
        
        return results
    except Exception as e:
        return {'exception': type(e).__name__}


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
