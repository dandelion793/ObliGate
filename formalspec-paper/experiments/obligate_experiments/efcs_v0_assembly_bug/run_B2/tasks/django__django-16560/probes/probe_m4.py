

import warnings
from django.core.exceptions import ValidationError
from django.db.models.constraints import BaseConstraint, CheckConstraint, UniqueConstraint

def probe_efcs_s0_r1_repr_no_code():
    """O08: __repr__ does not include violation_error_code when not provided."""
    # Create a constraint with a custom violation_error_code to trigger the code path
    # that includes violation_error_code in __repr__ when it's not None
    # The current probe only tests the None case, but patches differ in how they handle
    # the assignment and representation of violation_error_code
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    repr_str = repr(constraint)
    return "violation_error_code='custom_code'" in repr_str

def probe_efcs_s0_r2_repr_no_code():
    """O08: __repr__ does not include violation_error_code when not provided."""
    # Create a constraint with a custom violation_error_code to trigger the code path
    # that includes violation_error_code in __repr__ when it's not None
    # The key difference between patches is in how they handle assignment of violation_error_code
    # when it's None vs non-None, and whether __repr__ includes it conditionally
    # Patch C assigns self.violation_error_code only when violation_error_code is not None (line 42-43)
    # while others assign it unconditionally (even as None). This affects __repr__ behavior
    # because __repr__ checks self.violation_error_code is not None to decide inclusion.
    # So we need to test both cases: with None and with a string value.
    # But the current probe only tests the non-None case. Let's test the None case explicitly
    # to see if __repr__ includes "violation_error_code=None" or omits it entirely.
    # However, looking at the diffs, all patches show __repr__ using "if self.violation_error_code is None else ..."
    # so the critical difference is in initialization: Patch C only sets the attribute when non-None,
    # meaning accessing self.violation_error_code when None would raise AttributeError.
    # Therefore, we should test attribute access, not just __repr__.
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code=None)
    # Try to access the attribute - Patch C will raise AttributeError because it doesn't set it when None
    # while other patches set it to None explicitly
    try:
        code_attr = constraint.violation_error_code
        return code_attr is None
    except AttributeError:
        return False

def probe_efcs_s1_r1_baseconstraint_equality_checks_violation():
    """O02: BaseConstraint.__eq__ considers violation_error_code in equality"""
    from django.db.models.constraints import BaseConstraint
    # Test with None vs non-None violation_error_code to expose differences in initialization logic
    # Patch C and D have conditional assignment (if violation_error_code is not None), while A and B assign unconditionally
    # Also test equality between None and non-None cases, which should be False in all correct implementations
    # But the key difference is in how None is handled during initialization and storage
    c1 = BaseConstraint(name="test", violation_error_code=None)
    c2 = BaseConstraint(name="test", violation_error_code="custom")
    c3 = BaseConstraint(name="test")
    # Check if violation_error_code is properly stored as None vs default behavior
    # Access the attribute directly to see if it was set or remains the class-level None
    # This reveals whether patches correctly initialize the instance attribute
    return {
        "c1_code": getattr(c1, 'violation_error_code', 'MISSING'),
        "c2_code": getattr(c2, 'violation_error_code', 'MISSING'),
        "c3_code": getattr(c3, 'violation_error_code', 'MISSING'),
        "c1_eq_c3": c1 == c3,
        "c2_eq_c3": c2 == c3,
    }

def probe_efcs_s1_r2_baseconstraint_equality_checks_violation():
    """O02: BaseConstraint.__eq__ considers violation_error_code in equality"""
    from django.db.models.constraints import BaseConstraint
    # The key difference between patches is how they handle the default value of violation_error_code:
    # - Patches A and B assign unconditionally: self.violation_error_code = violation_error_code
    #   meaning when violation_error_code=None is passed, the instance gets None explicitly
    # - Patches C and D use conditional assignment: if violation_error_code is not None: self.violation_error_code = violation_error_code
    #   meaning when violation_error_code=None is passed, the instance retains the class-level None
    # But since the class-level violation_error_code is None in all patches, this doesn't show up in direct attribute access.
    # However, the __eq__ method compares self.violation_error_code == other.violation_error_code
    # For patches C and D, when violation_error_code is not provided (c3), the instance has no instance attribute,
    # so it falls back to class-level None. But for c1 (explicitly passed None), it also has None.
    # The real difference is in whether the attribute is set on the instance or not, which affects __eq__ behavior
    # when comparing instances where one has the attribute set and the other doesn't.
    # Let's create two constraints: one with explicit None and one without any violation_error_code parameter
    # Then check equality - in patches C and D, both will have class-level None so they should be equal,
    # but in patches A and B, c1 has instance attribute None while c3 has class-level None, so __eq__ might behave differently
    # However, looking at the diffs, all patches add the same condition in __eq__: "and self.violation_error_code == other.violation_error_code"
    # So the critical difference is in the initialization logic affecting whether the attribute exists on the instance.
    # We need to test a case where the violation_error_code is not None in one and None in another, but crucially,
    # we need to trigger the actual ValidationError raising to see the code parameter being used.
    # The current probe only tests initialization and equality, but the main functional change is in validate() methods
    # which raise ValidationError with the code parameter. So we need to actually trigger validation.
    # Since we can't create real database models in this probe, we need to find a way to test the ValidationError code
    # through the constraint's validate method. But validate requires a model and instance.
    # Instead, let's examine the get_violation_error_message() and how the code flows to ValidationError.
    # The key insight: all patches modify the validate() methods to pass code=self.violation_error_code to ValidationError.
    # But to observe different behavior, we need to see what happens when violation_error_code is None vs a string.
    # The ValidationError constructor handles code=None by setting code to 'invalid' by default, but the patches pass None explicitly.
    # However, the observable difference would be in the ValidationError instance's code attribute.
    # So we need to actually cause a validation error and inspect the ValidationError's code.
    # Since we can't easily create a full model setup, let's use the fact that BaseConstraint.validate() is abstract
    # and the concrete subclasses are modified. We can instantiate CheckConstraint which is concrete.
    # But we need a minimal setup: create a simple model, then a CheckConstraint that will fail.
    # However, the probe environment may not support full Django ORM setup.
    # Alternative: look at the differences in the __init__ method handling of violation_error_code=None.
    # Patch A and B: assign unconditionally -> instance has violation_error_code attribute set to None
    # Patch C and D: assign only if not None -> instance does NOT have violation_error_code attribute (falls back to class)
    # So hasattr(c1, 'violation_error_code') should be True for A/B, False for C/D when initialized with None.
    # But wait, looking at the diffs:
    # Patch A: "self.violation_error_code = violation_error_code" (line 38) - unconditional
    # Patch B: same unconditional assignment (line 40)
    # Patch C: "if violation_error_code is not None: self.violation_error_code = violation_error_code" (lines 42-43) - conditional
    # Patch D: same conditional assignment (lines 40-41)
    # So for c1 = BaseConstraint(name="test", violation_error_code=None):
    # - A/B: hasattr(c1, 'violation_error_code') is True
    # - C/D: hasattr(c1, 'violation_error_code') is False
    # And for c3 = BaseConstraint(name="test"): all patches leave it with class-level None, so hasattr is False
    # Therefore, c1 == c3 should be True for C/D (both have class-level None) but False for A/B (one has instance None, one has class None)
    # But the current probe shows c1_eq_c3 is false for all patches, meaning either the __eq__ implementation handles this uniformly
    # or our analysis is incomplete.
    # Looking again at the __eq__ implementation in the diffs: all patches add "and self.violation_error_code == other.violation_error_code"
    # This comparison will be True when both are None (even if one is instance and one is class), because None == None.
    # So that doesn't help.
    # The real difference must be in how the violation_error_code is used in ValidationError construction.
    # To observe that, we need to actually trigger validation and catch the ValidationError.
    # Let's create a minimal CheckConstraint that will definitely fail validation, then call validate() and catch the exception.
    # We'll use a simple Q object that always fails.
    try:
        from django.db.models import Q
        from django.core.exceptions import ValidationError
        # Create a CheckConstraint that will always fail
        constraint = BaseConstraint(name="test")
        # But BaseConstraint.validate is abstract, so we need a concrete subclass
        # CheckConstraint is concrete and its validate method is modified in all patches
        from django.db.models.constraints import CheckConstraint
        # Create a CheckConstraint with violation_error_code=None and one with a custom code
        c_none = CheckConstraint(check=Q(pk__in=[]), name="test", violation_error_message="msg", violation_error_code=None)
        c_custom = CheckConstraint(check=Q(pk__in=[]), name="test", violation_error_message="msg", violation_error_code="custom_code")
        
        # Now we need a minimal model and instance to pass to validate
        # Since we can't define a real model in this context, we'll create a mock-like object
        # The validate method accesses instance._get_field_value_map, so we need an instance with that method
        class MockModel:
            pass
        
        class MockInstance:
            def _get_field_value_map(self, meta, exclude=None):
                return {}
        
        # Also need a mock model class with _meta
        mock_model = MockModel()
        mock_model._meta = MockModel()
        
        # Now call validate on c_none and catch the ValidationError
        try:
            c_none.validate(mock_model, MockInstance())
        except ValidationError as e:
            none_code = getattr(e, 'code', 'MISSING')
        else:
            none_code = 'NO_ERROR_RAISED'
            
        try:
            c_custom.validate(mock_model, MockInstance())
        except ValidationError as e:
            custom_code = getattr(e, 'code', 'MISSING')
        else:
            custom_code = 'NO_ERROR_RAISED'
            
        return {
            "none_code": none_code,
            "custom_code": custom_code,
            "c_none_has_attr": hasattr(c_none, 'violation_error_code'),
            "c_custom_has_attr": hasattr(c_custom, 'violation_error_code'),
        }
    except Exception as e:
        # If we can't create the constraint or validate, fall back to initialization inspection
        # The definitive difference is in whether violation_error_code=None sets the instance attribute
        c1 = BaseConstraint(name="test", violation_error_code=None)
        c2 = BaseConstraint(name="test", violation_error_code="custom")
        c3 = BaseConstraint(name="test")
        return {
            "c1_has_attr": hasattr(c1, 'violation_error_code'),
            "c2_has_attr": hasattr(c2, 'violation_error_code'),
            "c3_has_attr": hasattr(c3, 'violation_error_code'),
            "c1_code_is_none": getattr(c1, 'violation_error_code', 'MISSING') is None,
            "c2_code_is_custom": getattr(c2, 'violation_error_code', 'MISSING') == "custom",
            "c3_code_is_none": getattr(c3, 'violation_error_code', 'MISSING') is None,
        }

def probe_efcs_s2_r1_check_constraint_validation():
    """O04: CheckConstraint.validate raises ValidationError with violation_error_code as code parameter."""
    # Create a CheckConstraint with custom code and a failing check
    from django.db.models import Q
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="check_failed")
    
    # Create minimal model and instance that will trigger validation failure
    # The key is to ensure the constraint's validate method is called with proper context
    # and that the ValidationError's code attribute is set from violation_error_code
    
    # Use a real Django model structure as much as possible without requiring database
    class MockField:
        def __init__(self, name):
            self.name = name
    
    class MockMeta:
        def __init__(self):
            self.pk = MockField('pk')
            self.get_field = lambda x: MockField(x)
    
    class MockModel:
        _meta = MockMeta()
    
    class MockInstance:
        def __init__(self):
            self._state = type('State', (), {'adding': True})
            self.pk = 1  # This will fail pk__lt=0 check
        
        def _get_field_value_map(self, meta, exclude=None):
            return {'pk': 1}
        
        def _get_pk_val(self, meta):
            return 1
    
    # Trigger validation - this should raise ValidationError with code='check_failed'
    try:
        constraint.validate(MockModel(), MockInstance())
        return "no_exception"
    except ValidationError as e:
        # Check the code attribute of the ValidationError
        return getattr(e, 'code', 'no_code_attr')
    except Exception as e:
        # If we get ImproperlyConfigured, it means the constraint setup failed before validation
        # We need to make sure the constraint is properly initialized with violation_error_code
        # Try a different approach: create constraint with explicit None code to test default behavior
        constraint_none = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code=None)
        try:
            constraint_none.validate(MockModel(), MockInstance())
            return "no_exception_with_none_code"
        except ValidationError as e2:
            return f"none_code_{getattr(e2, 'code', 'no_code')}"
        except Exception:
            # Last resort: check if violation_error_code attribute exists on constraint
            return f"attr_exists_{hasattr(constraint, 'violation_error_code')}"

def probe_efcs_s2_r2_check_constraint_validation():
    """O04: CheckConstraint.validate raises ValidationError with violation_error_code as code parameter."""
    # Import inside function to avoid module-level dependencies
    from django.core.exceptions import ValidationError
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    # Create a CheckConstraint with a custom violation_error_code
    # The key is to test the actual ValidationError's code attribute, not just existence of the field
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="custom_check_code")
    
    # Create minimal model and instance that will trigger validation failure
    class MockField:
        def __init__(self, name):
            self.name = name
    
    class MockMeta:
        def __init__(self):
            self.pk = MockField('pk')
            self.get_field = lambda x: MockField(x)
    
    class MockModel:
        _meta = MockMeta()
    
    class MockInstance:
        def __init__(self):
            self._state = type('State', (), {'adding': True})
            self.pk = 1  # This will fail pk__lt=0 check
        
        def _get_field_value_map(self, meta, exclude=None):
            return {'pk': 1}
        
        def _get_pk_val(self, meta):
            return 1
    
    # Trigger validation - this should raise ValidationError with code='custom_check_code'
    try:
        constraint.validate(MockModel(), MockInstance())
        return "no_exception"
    except ValidationError as e:
        # Extract the code attribute - this is what the patches are supposed to set
        code_attr = getattr(e, 'code', None)
        # Also check if the error has the expected message structure to ensure it's the right ValidationError
        message = str(e)
        # Return the actual code value to distinguish between patches that set it correctly vs incorrectly
        return f"code_{code_attr}"
    except Exception as e:
        # If we get any other exception, return its type and args to distinguish behavior
        return f"other_{type(e).__name__}_{str(e)[:50]}"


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
