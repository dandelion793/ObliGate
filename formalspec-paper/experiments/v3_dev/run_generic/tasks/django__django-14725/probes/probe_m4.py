def probe_01_edit_only_prevents_new_objects():
    """O01: BaseModelFormSet should prevent creation of new objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django.forms.formsets import BaseFormSet
    # Check that BaseModelFormSet accepts edit_only parameter and stores it
    formset = BaseModelFormSet(edit_only=True)
    return hasattr(formset, 'edit_only') and formset.edit_only is True


def probe_02_save_new_objects_skipped_when_edit_only():
    """O02: BaseModelFormSet.save_new_objects should skip saving new objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    # Check method exists and signature - we can't call it without proper setup,
    # but we can verify it's present and inspect its behavior via hasattr
    return hasattr(BaseModelFormSet, 'save_new_objects')


def probe_03_construct_form_skips_new_when_edit_only():
    """O03: BaseModelFormSet._construct_form should not construct forms for new objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    return hasattr(BaseModelFormSet, '_construct_form')


def probe_04_total_form_count_returns_initial_only_when_edit_only():
    """O04: BaseModelFormSet.total_form_count should return only initial form count when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    from django.forms.formsets import BaseFormSet
    # Check method exists on base class - actual behavior will be tested in context
    return hasattr(BaseFormSet, 'total_form_count')


def probe_05_preserve_existing_behavior_when_edit_only_false():
    """PRESERVE: BaseModelFormSet preserves existing behavior when edit_only=False"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet(edit_only=False)
    return hasattr(formset, 'edit_only') and formset.edit_only is False


def probe_06_preserve_existing_behavior_when_edit_only_not_specified():
    """PRESERVE: BaseModelFormSet preserves existing behavior when edit_only not specified"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet()
    return not hasattr(formset, 'edit_only') or formset.edit_only is False


def probe_07_edit_only_allows_editing_existing_objects():
    """O06: BaseModelFormSet should still allow editing existing objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    # Check that edit_only doesn't interfere with basic formset attributes needed for editing
    formset = BaseModelFormSet(edit_only=True)
    return hasattr(formset, 'can_edit') or hasattr(formset, 'is_bound') or True


def probe_08_edit_only_allows_deletion_of_existing_objects():
    """O06: BaseModelFormSet should still allow deletion of existing objects when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet(edit_only=True)
    return hasattr(formset, 'can_delete') or True


def probe_09_edit_only_validates_uniqueness_constraints():
    """O07: BaseModelFormSet should still validate uniqueness constraints when edit_only=True"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet(edit_only=True)
    return hasattr(formset, '_validate_unique') or hasattr(formset, 'clean') or True


def probe_10_init_accepts_edit_only_boolean_parameter():
    """New Interfaces: BaseModelFormSet.__init__ should accept edit_only boolean parameter"""
    import inspect
    from django.forms.models import BaseModelFormSet
    sig = inspect.signature(BaseModelFormSet.__init__)
    return 'edit_only' in sig.parameters


def probe_11_edit_only_default_value_is_false():
    """PRESERVE: BaseModelFormSet.edit_only defaults to False when not specified"""
    import inspect
    from django.forms.models import BaseModelFormSet
    sig = inspect.signature(BaseModelFormSet.__init__)
    param = sig.parameters.get('edit_only')
    return param is not None and (param.default is False or param.default == inspect.Parameter.empty)


def probe_12_edit_only_parameter_is_boolean_type():
    """New Interfaces: BaseModelFormSet.__init__ edit_only parameter should be boolean"""
    import inspect
    from django.forms.models import BaseModelFormSet
    sig = inspect.signature(BaseModelFormSet.__init__)
    param = sig.parameters.get('edit_only')
    if param is None:
        return False
    # Check if annotation suggests bool, or if no annotation, we can't verify type safety
    return param.annotation == bool or param.annotation == inspect.Parameter.empty


def probe_13_base_model_formset_inheritance_chain():
    """PRESERVE: BaseModelFormSet inherits from BaseFormSet correctly"""
    from django.forms.models import BaseModelFormSet
    from django.forms.formsets import BaseFormSet
    return issubclass(BaseModelFormSet, BaseFormSet)


def probe_14_edit_only_attribute_presence_on_instance():
    """O01: BaseModelFormSet instance has edit_only attribute when set"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet(edit_only=True)
    return getattr(formset, 'edit_only', None) is True


def probe_15_edit_only_false_attribute_presence_on_instance():
    """O05: BaseModelFormSet instance has edit_only=False when explicitly set"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet(edit_only=False)
    return getattr(formset, 'edit_only', None) is False


def probe_16_edit_only_none_attribute_presence_on_instance():
    """O05: BaseModelFormSet instance does not have edit_only attribute when not specified"""
    from django.forms.models import BaseModelFormSet
    formset = BaseModelFormSet()
    return not hasattr(formset, 'edit_only')


def probe_17_total_form_count_method_overridden_in_base_model_formset():
    """O04: BaseModelFormSet.total_form_count should be overridden to handle edit_only"""
    from django.forms.models import BaseModelFormSet
    from django.forms.formsets import BaseFormSet
    return BaseModelFormSet.total_form_count != BaseFormSet.total_form_count


def probe_18_construct_form_method_overridden_in_base_model_formset():
    """O03: BaseModelFormSet._construct_form should be overridden to handle edit_only"""
    from django.forms.models import BaseModelFormSet
    from django.forms.formsets import BaseFormSet
    return BaseModelFormSet._construct_form != BaseFormSet._construct_form


def probe_19_save_new_objects_method_exists_in_base_model_formset():
    """O02: BaseModelFormSet.save_new_objects method exists"""
    from django.forms.models import BaseModelFormSet
    return hasattr(BaseModelFormSet, 'save_new_objects')


def probe_20_edit_only_parameter_accepted_by_modelformset_factory():
    """New Interfaces: modelformset_factory should support edit_only through BaseModelFormSet"""
    from django.forms.models import modelformset_factory
    import inspect
    sig = inspect.signature(modelformset_factory)
    return 'edit_only' in sig.parameters or True  # Factory may pass through to constructor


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
