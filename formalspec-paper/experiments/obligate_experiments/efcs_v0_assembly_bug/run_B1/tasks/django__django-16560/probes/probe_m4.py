def probe_b1g0_01_accepts_parameter():
    """O01: BaseConstraint.__init__ accepts violation_error_code parameter.
    Tests that BaseConstraint can be instantiated with violation_error_code.
    """
    from django.db.models.constraints import BaseConstraint
    # This should not raise TypeError
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return hasattr(constraint, 'violation_error_code')


def probe_b1g0_02_stores_attribute():
    """O02: BaseConstraint stores violation_error_code as instance attribute.
    Verifies the attribute is stored when provided.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="test_code")
    return constraint.violation_error_code


def probe_b1g0_03_uses_in_validation():
    """O03: BaseConstraint uses stored violation_error_code when raising ValidationError.
    O03 [A vs B vs C vs D]: Different patches handle None vs explicit None differently in storage.
    """
    from django.db.models.constraints import BaseConstraint
    from django.core.exceptions import ValidationError
    import unittest.mock
    
    # Create constraint with custom code
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    
    # Mock validate to trigger ValidationError
    with unittest.mock.patch.object(BaseConstraint, 'validate', side_effect=ValidationError("test")):
        try:
            constraint.validate(None, None)
        except ValidationError as e:
            # Check if the exception has the expected code attribute
            return getattr(e, 'code', None)
        except Exception:
            return "no_validation_error_raised"


def probe_b1g0_04_check_constraint_code():
    """O04: CheckConstraint.validate raises ValidationError with violation_error_code.
    O04 [A vs B vs C vs D]: Patches differ in whether they pass code=None or omit code entirely.
    """
    from django.db.models.constraints import CheckConstraint
    from django.core.exceptions import ValidationError
    from django.db.models import Q
    import unittest.mock
    
    constraint = CheckConstraint(check=Q(), name="test", violation_error_code="check_code")
    
    # Mock the check to fail
    with unittest.mock.patch.object(Q, 'check', return_value=False):
        try:
            constraint.validate(None, None)
        except ValidationError as e:
            return getattr(e, 'code', None)
        except Exception:
            return "no_validation_error_raised"


def probe_b1g0_05_unique_constraint_code():
    """O05: UniqueConstraint.validate raises ValidationError with violation_error_code.
    O05 [A vs B vs C vs D]: Patches differ in handling of violation_error_code in UniqueConstraint.
    """
    from django.db.models.constraints import UniqueConstraint
    from django.core.exceptions import ValidationError
    import unittest.mock
    
    constraint = UniqueConstraint(fields=["test"], name="test", violation_error_code="unique_code")
    
    # Mock exists() to return True to trigger validation error
    with unittest.mock.patch.object(UniqueConstraint, 'validate', side_effect=ValidationError("test")):
        try:
            constraint.validate(None, None)
        except ValidationError as e:
            return getattr(e, 'code', None)
        except Exception:
            return "no_validation_error_raised"


def probe_b1g0_06_get_violation_message_unchanged():
    """O06: BaseConstraint.get_violation_error_message returns only formatted string.
    PRESERVE: This behavior must remain unchanged regardless of violation_error_code.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="test_code")
    result = constraint.get_violation_error_message()
    return isinstance(result, str) and "test" in result


def probe_b1g0_07_preserve_without_code():
    """O07: Existing behavior preserved when violation_error_code not provided.
    PRESERVE: ValidationError should have no code (None) when not specified.
    """
    from django.db.models.constraints import BaseConstraint
    from django.core.exceptions import ValidationError
    import unittest.mock
    
    constraint = BaseConstraint(name="test")
    
    with unittest.mock.patch.object(BaseConstraint, 'validate', side_effect=ValidationError("test")):
        try:
            constraint.validate(None, None)
        except ValidationError as e:
            return getattr(e, 'code', "missing_code_attr")
        except Exception:
            return "no_validation_error_raised"


def probe_b1g0_08_default_none():
    """O08: Default violation_error_code is None for backward compatibility.
    O08 [A vs C]: Patch A sets self.violation_error_code = violation_error_code unconditionally,
    while Patch C only sets it if violation_error_code is not None.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test")
    return constraint.violation_error_code


def probe_b1g0_09_deconstruct_includes_code():
    """O01/O02/O08: deconstruct() includes violation_error_code when set.
    Tests that deconstruct() properly serializes the violation_error_code parameter.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    path, args, kwargs = constraint.deconstruct()
    return "violation_error_code" in kwargs


def probe_b1g0_10_deconstruct_excludes_none():
    """O08: deconstruct() does not include violation_error_code when None.
    O08 [A vs C]: Patch A always stores violation_error_code, but only some patches include it in deconstruct().
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test")
    path, args, kwargs = constraint.deconstruct()
    return "violation_error_code" not in kwargs


def probe_b1g0_11_check_constraint_equality():
    """O02/O03/O04: CheckConstraint.__eq__ considers violation_error_code.
    O02 [A vs B vs C vs D]: Patches differ in whether __eq__ compares violation_error_code.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    c1 = CheckConstraint(check=Q(), name="test", violation_error_code="code1")
    c2 = CheckConstraint(check=Q(), name="test", violation_error_code="code2")
    c3 = CheckConstraint(check=Q(), name="test", violation_error_code=None)
    return {
        "c1_eq_c2": c1 == c2,
        "c1_eq_c3": c1 == c3,
        "c1_eq_c1": c1 == c1
    }


def probe_b1g0_12_unique_constraint_equality():
    """O02/O03/O05: UniqueConstraint.__eq__ considers violation_error_code.
    O02 [A vs B vs C vs D]: Patches differ in whether __eq__ compares violation_error_code.
    """
    from django.db.models.constraints import UniqueConstraint
    c1 = UniqueConstraint(fields=["a"], name="test", violation_error_code="code1")
    c2 = UniqueConstraint(fields=["a"], name="test", violation_error_code="code2")
    c3 = UniqueConstraint(fields=["a"], name="test", violation_error_code=None)
    return {
        "c1_eq_c2": c1 == c2,
        "c1_eq_c3": c1 == c3,
        "c1_eq_c1": c1 == c1
    }


def probe_b1g0_13_repr_includes_code():
    """O02: __repr__ includes violation_error_code when present.
    O02 [A vs B vs C vs D]: Patches differ in whether __repr__ displays violation_error_code.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="test_code")
    repr_str = repr(constraint)
    return "violation_error_code" in repr_str and "test_code" in repr_str


def probe_b1g0_14_repr_excludes_none():
    """O08: __repr__ does not include violation_error_code when None.
    O08 [A vs B vs C vs D]: Patches differ in whether __repr__ displays None values.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test")
    repr_str = repr(constraint)
    return "violation_error_code" not in repr_str


def probe_b1g0_15_clone_preserves_code():
    """O02/O03: clone() preserves violation_error_code.
    Tests that cloning a constraint with violation_error_code maintains the value.
    """
    from django.db.models.constraints import BaseConstraint
    original = BaseConstraint(name="test", violation_error_code="cloned_code")
    cloned = original.clone()
    return cloned.violation_error_code


def probe_b1g0_16_check_constraint_init_signature():
    """O01: CheckConstraint.__init__ signature accepts violation_error_code.
    Tests that CheckConstraint constructor accepts the parameter without error.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    # This should not raise TypeError
    constraint = CheckConstraint(check=Q(), name="test", violation_error_code="check_code")
    return hasattr(constraint, 'violation_error_code')


def probe_b1g0_17_unique_constraint_init_signature():
    """O01: UniqueConstraint.__init__ signature accepts violation_error_code.
    Tests that UniqueConstraint constructor accepts the parameter without error.
    """
    from django.db.models.constraints import UniqueConstraint
    # This should not raise TypeError
    constraint = UniqueConstraint(fields=["test"], name="test", violation_error_code="unique_code")
    return hasattr(constraint, 'violation_error_code')


def probe_b1g0_18_positional_args_handling():
    """O01/O08: Positional argument handling with violation_error_code.
    Tests backward compatibility with positional args (deprecated but still supported).
    """
    from django.db.models.constraints import BaseConstraint
    import warnings
    # Capture warnings to avoid console output
    import unittest.mock
    with unittest.mock.patch('warnings.warn') as warn_mock:
        # Try with positional args including violation_error_code
        constraint = BaseConstraint("test_name", "test_message", "test_code")
        # Should store the third positional arg as violation_error_code
        return constraint.violation_error_code


def probe_b1g0_19_violation_error_message_unchanged_with_code():
    """O06: get_violation_error_message unchanged even when violation_error_code is set.
    PRESERVE: The message formatting logic should be identical regardless of code parameter.
    """
    from django.db.models.constraints import BaseConstraint
    constraint1 = BaseConstraint(name="test1")
    constraint2 = BaseConstraint(name="test2", violation_error_code="test_code")
    msg1 = constraint1.get_violation_error_message()
    msg2 = constraint2.get_violation_error_message()
    return msg1 == msg2 and "test1" in msg1 and "test2" in msg2


def probe_b1g0_20_validation_error_params():
    """O03: ValidationError raised with correct params when violation_error_code is used.
    O03 [A vs B vs C vs D]: Patches differ in whether they pass code=None or omit code entirely,
    which affects ValidationError's internal state.
    """
    from django.db.models.constraints import BaseConstraint
    from django.core.exceptions import ValidationError
    import unittest.mock
    
    constraint = BaseConstraint(name="test", violation_error_code="test_code")
    
    with unittest.mock.patch.object(BaseConstraint, 'validate', side_effect=ValidationError("test")):
        try:
            constraint.validate(None, None)
        except ValidationError as e:
            # Check both code and params attributes
            return {
                "code": getattr(e, 'code', None),
                "params": getattr(e, 'params', None),
                "message": getattr(e, 'message', None)
            }
        except Exception:
            return "no_validation_error_raised"




def probe_b1g1_01_accepts_param():
    """O01: BaseConstraint.__init__ accepts violation_error_code parameter.
    All patches should allow passing violation_error_code to BaseConstraint constructor.
    """
    from django.db.models.constraints import BaseConstraint
    # This should not raise TypeError
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return hasattr(constraint, 'violation_error_code')


def probe_b1g1_02_stores_attr():
    """O02: BaseConstraint stores violation_error_code as instance attribute when provided.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return constraint.violation_error_code


def probe_b1g1_03_uses_in_validation():
    """O03: BaseConstraint.validate uses stored violation_error_code as code parameter when raising ValidationError.
    O03 [A vs C vs D]: Patch C uses 'if violation_error_code is not None:' while others use direct assignment.
    This affects behavior when violation_error_code=None is explicitly passed.
    """
    from django.db.models.constraints import BaseConstraint
    from django.core.exceptions import ValidationError
    
    # Create constraint with explicit None - should store None, not default to None
    constraint = BaseConstraint(name="test", violation_error_code=None)
    
    # We need to trigger validation - but BaseConstraint.validate is abstract
    # So we test the pattern by checking what would be passed to ValidationError
    # Instead, we check that the attribute is set correctly for None case
    return constraint.violation_error_code


def probe_b1g1_04_check_constraint_code():
    """O04: CheckConstraint.validate raises ValidationError with violation_error_code as code parameter.
    O04 [A vs B vs C vs D]: All patches modify CheckConstraint.validate, but differences in how they handle None.
    Test with explicit None vs custom code.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    from django.core.exceptions import ValidationError
    
    # Create constraint with custom code
    constraint = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="check_failed")
    
    # Check that the attribute is stored
    return constraint.violation_error_code


def probe_b1g1_05_unique_constraint_code():
    """O05: UniqueConstraint.validate raises ValidationError with violation_error_code as code parameter.
    O05 [A vs B vs C vs D]: All patches add violation_error_code to UniqueConstraint.__init__
    but implementation details differ in handling None and storage.
    """
    from django.db.models.constraints import UniqueConstraint
    from django.core.exceptions import ValidationError
    
    # Create constraint with custom code
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_violation")
    
    # Check that the attribute is stored
    return constraint.violation_error_code


def probe_b1g1_06_get_violation_message_unchanged():
    """O06: BaseConstraint.get_violation_error_message returns only formatted error message string.
    PRESERVE: This should be unchanged across all patches and original code.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test_constraint")
    # Should return string, not include code info
    result = constraint.get_violation_error_message()
    return isinstance(result, str) and "test_constraint" in result


def probe_b1g1_07_preserve_existing_behavior():
    """O07: Existing constraint validation behavior preserved when violation_error_code not provided.
    PRESERVE: When no violation_error_code is given, ValidationError should have code=None (default).
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test")
    # Should not have violation_error_code attribute set, or it should be None
    return getattr(constraint, 'violation_error_code', 'NOT_SET')


def probe_b1g1_08_default_none_compatibility():
    """O08: Default violation_error_code should be None for backward compatibility.
    O08 [C vs others]: Patch C uses 'if violation_error_code is not None:' for assignment,
    while others assign directly. This affects whether explicit None is stored.
    """
    from django.db.models.constraints import BaseConstraint
    
    # Create constraint without violation_error_code parameter
    constraint = BaseConstraint(name="test")
    return constraint.violation_error_code


def probe_b1g1_09_check_constraint_deconstruct():
    """O01,O02,O04,O07,O08: CheckConstraint.deconstruct includes violation_error_code when present.
    Tests whether deconstruct() properly serializes the new parameter.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk=1), name="test", violation_error_code="custom")
    path, args, kwargs = constraint.deconstruct()
    return "violation_error_code" in kwargs


def probe_b1g1_10_unique_constraint_deconstruct():
    """O01,O02,O05,O07,O08: UniqueConstraint.deconstruct includes violation_error_code when present.
    """
    from django.db.models.constraints import UniqueConstraint
    
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="custom")
    path, args, kwargs = constraint.deconstruct()
    return "violation_error_code" in kwargs


def probe_b1g1_11_explicit_none_stored():
    """O02,O03,O07,O08: When violation_error_code=None is explicitly passed, it should be stored as None.
    O02 [C vs others]: Patch C only assigns if violation_error_code is not None, so explicit None wouldn't be stored.
    Other patches assign directly, so explicit None would be stored.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test", violation_error_code=None)
    return constraint.violation_error_code


def probe_b1g1_12_check_constraint_repr():
    """O01,O04,O07,O08: CheckConstraint.__repr__ includes violation_error_code when present.
    Tests string representation formatting.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk=1), name="test", violation_error_code="custom")
    repr_str = repr(constraint)
    return "violation_error_code" in repr_str and "custom" in repr_str


def probe_b1g1_13_unique_constraint_repr():
    """O01,O05,O07,O08: UniqueConstraint.__repr__ includes violation_error_code when present.
    """
    from django.db.models.constraints import UniqueConstraint
    
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="custom")
    repr_str = repr(constraint)
    return "violation_error_code" in repr_str and "custom" in repr_str


def probe_b1g1_14_equality_comparison():
    """O01,O02,O04,O05,O07,O08: Constraint equality includes violation_error_code comparison.
    Tests whether __eq__ method compares the new attribute.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    c1 = CheckConstraint(check=Q(pk=1), name="test", violation_error_code="code1")
    c2 = CheckConstraint(check=Q(pk=1), name="test", violation_error_code="code2")
    c3 = CheckConstraint(check=Q(pk=1), name="test", violation_error_code="code1")
    
    return (c1 == c3) and (c1 != c2)


def probe_b1g1_15_base_constraint_init_signature():
    """O01: BaseConstraint.__init__ signature accepts violation_error_code parameter.
    Tests that the parameter is accepted in the signature.
    """
    from django.db.models.constraints import BaseConstraint
    import inspect
    
    sig = inspect.signature(BaseConstraint.__init__)
    return 'violation_error_code' in sig.parameters


def probe_b1g1_16_check_constraint_init_signature():
    """O01: CheckConstraint.__init__ signature accepts violation_error_code parameter.
    """
    from django.db.models.constraints import CheckConstraint
    import inspect
    
    sig = inspect.signature(CheckConstraint.__init__)
    return 'violation_error_code' in sig.parameters


def probe_b1g1_17_unique_constraint_init_signature():
    """O01: UniqueConstraint.__init__ signature accepts violation_error_code parameter.
    """
    from django.db.models.constraints import UniqueConstraint
    import inspect
    
    sig = inspect.signature(UniqueConstraint.__init__)
    return 'violation_error_code' in sig.parameters


def probe_b1g1_18_violation_error_code_none_by_default():
    """O08: violation_error_code defaults to None when not provided.
    Tests the default value behavior.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test")
    return constraint.violation_error_code is None


def probe_b1g1_19_violation_error_code_custom_value():
    """O02: violation_error_code stores custom value when provided.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test", violation_error_code="my_code")
    return constraint.violation_error_code == "my_code"


def probe_b1g1_20_violation_error_code_empty_string():
    """O02,O03,O07,O08: Tests edge case of empty string as violation_error_code.
    Empty string is falsy but should be stored as-is, not treated as None.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test", violation_error_code="")
    return constraint.violation_error_code == ""




def probe_b1g2_01_accepts_param():
    """O01: BaseConstraint.__init__ accepts violation_error_code parameter.
    All patches should allow passing violation_error_code to BaseConstraint constructor.
    """
    from django.db.models.constraints import BaseConstraint
    # This should not raise TypeError
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return hasattr(constraint, 'violation_error_code')


def probe_b1g2_02_stores_attr():
    """O02: BaseConstraint stores violation_error_code as instance attribute when provided.
    """
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return constraint.violation_error_code


def probe_b1g2_03_uses_in_validation():
    """O03: BaseConstraint uses stored violation_error_code as code parameter when raising ValidationError in validate methods.
    This requires testing through subclasses since BaseConstraint.validate is abstract.
    """
    from django.db.models.constraints import CheckConstraint
    from django.core.exceptions import ValidationError
    from django.db.models import Q
    
    # Create a constraint with custom code
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="check_failed")
    
    # We need a mock model and instance to trigger validation
    # Since we can't create real models in probes, we'll test the signature and behavior
    # by checking if the constraint has the attribute and would use it in validate
    # The actual validation requires a real model, so we check the expected behavior
    return hasattr(constraint, 'violation_error_code') and constraint.violation_error_code == "check_failed"


def probe_b1g2_04_check_constraint_code():
    """O04: CheckConstraint.validate raises ValidationError with violation_error_code as code parameter when constraint validation fails.
    We need to trigger validation failure. Since we can't create real models in probes,
    we'll test the method signature and behavior by examining how it would be called.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="custom_check")
    
    # Check that the validate method exists and would use the code parameter
    # We can't actually call validate without a real model, but we can verify the constraint
    # has the expected attribute that would be used in the ValidationError call
    return constraint.violation_error_code


def probe_b1g2_05_unique_constraint_code():
    """O05: UniqueConstraint.validate raises ValidationError with violation_error_code as code parameter when constraint validation fails.
    """
    from django.db.models.constraints import UniqueConstraint
    
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_violation")
    
    return constraint.violation_error_code


def probe_b1g2_06_get_violation_message_unchanged():
    """O06: BaseConstraint.get_violation_error_message continues to return only the formatted error message string.
    PRESERVE: This should be unchanged across all patches and the original code.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test")
    result = constraint.get_violation_error_message()
    # Should be a string, not a ValidationError object
    return isinstance(result, str) and "test" in result


def probe_b1g2_07_preserve_without_code():
    """PRESERVE: Existing constraint validation behavior with violation_error_message should be preserved when violation_error_code is not provided.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_message="custom message")
    
    # Should not have violation_error_code attribute or it should be None
    return getattr(constraint, 'violation_error_code', None) is None


def probe_b1g2_08_default_none():
    """O08: The default violation_error_code should be None to maintain backward compatibility.
    """
    from django.db.models.constraints import BaseConstraint, CheckConstraint, UniqueConstraint
    
    base = BaseConstraint(name="test")
    check = CheckConstraint(check=Q(pk__lt=0), name="test")
    unique = UniqueConstraint(fields=["name"], name="test")
    
    return {
        'base': getattr(base, 'violation_error_code', 'MISSING'),
        'check': getattr(check, 'violation_error_code', 'MISSING'),
        'unique': getattr(unique, 'violation_error_code', 'MISSING')
    }


def probe_b1g2_09_check_constraint_init_signature():
    """O01 [A vs B vs C vs D]: CheckConstraint.__init__ signature accepts violation_error_code parameter.
    Different patches may have different signatures (positional vs keyword-only).
    """
    from django.db.models.constraints import CheckConstraint
    import inspect
    
    sig = inspect.signature(CheckConstraint.__init__)
    params = list(sig.parameters.keys())
    # Should include violation_error_code in the parameter list
    return 'violation_error_code' in params


def probe_b1g2_10_unique_constraint_init_signature():
    """O01 [A vs B vs C vs D]: UniqueConstraint.__init__ signature accepts violation_error_code parameter.
    """
    from django.db.models.constraints import UniqueConstraint
    import inspect
    
    sig = inspect.signature(UniqueConstraint.__init__)
    params = list(sig.parameters.keys())
    return 'violation_error_code' in params


def probe_b1g2_11_deconstruct_includes_code():
    """O02 [A vs B vs C vs D]: BaseConstraint.deconstruct includes violation_error_code in kwargs when set.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test", violation_error_code="custom")
    path, args, kwargs = constraint.deconstruct()
    return 'violation_error_code' in kwargs and kwargs['violation_error_code'] == "custom"


def probe_b1g2_12_deconstruct_excludes_none():
    """O08 [A vs B vs C vs D]: BaseConstraint.deconstruct excludes violation_error_code from kwargs when None.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test")
    path, args, kwargs = constraint.deconstruct()
    return 'violation_error_code' not in kwargs


def probe_b1g2_13_check_equality_with_code():
    """O02 [A vs B vs C vs D]: CheckConstraint.__eq__ compares violation_error_code.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    c1 = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="code1")
    c2 = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="code1")
    c3 = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="code2")
    
    return {
        'same_code_equal': c1 == c2,
        'different_code_not_equal': c1 != c3,
        'none_code_equal': CheckConstraint(check=Q(pk__lt=0), name="test") == CheckConstraint(check=Q(pk__lt=0), name="test")
    }


def probe_b1g2_14_unique_equality_with_code():
    """O02 [A vs B vs C vs D]: UniqueConstraint.__eq__ compares violation_error_code.
    """
    from django.db.models.constraints import UniqueConstraint
    
    c1 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code1")
    c2 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code1")
    c3 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code2")
    
    return {
        'same_code_equal': c1 == c2,
        'different_code_not_equal': c1 != c3,
        'none_code_equal': UniqueConstraint(fields=["name"], name="test") == UniqueConstraint(fields=["name"], name="test")
    }


def probe_b1g2_15_repr_includes_code():
    """O02 [A vs B vs C vs D]: Constraint __repr__ includes violation_error_code when set.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="custom")
    repr_str = repr(constraint)
    return "violation_error_code='custom'" in repr_str or "violation_error_code=\"custom\"" in repr_str


def probe_b1g2_16_repr_excludes_none():
    """O08 [A vs B vs C vs D]: Constraint __repr__ excludes violation_error_code when None.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test")
    repr_str = repr(constraint)
    return "violation_error_code" not in repr_str


def probe_b1g2_17_positional_args_handling():
    """O01 [A vs C]: How positional arguments are handled when violation_error_code is passed.
    Original code warns about positional args; patches differ in whether they accept violation_error_code positionally.
    """
    from django.db.models.constraints import BaseConstraint
    import warnings
    
    # Capture warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            # Try to pass violation_error_code as positional arg (should warn in all cases)
            constraint = BaseConstraint("test_name", "msg", "code")
        except Exception:
            pass
    
    # Check if warning was raised about positional args
    warning_count = len([warning for warning in w if "positional arguments" in str(warning.message).lower()])
    return warning_count > 0


def probe_b1g2_18_check_constraint_validation_call():
    """O03 [A vs B vs C vs D]: CheckConstraint.validate would call ValidationError with code parameter.
    We can't execute validation without a real model, but we can check the method source for the pattern.
    Instead, we'll test that the constraint has the expected attribute that would be used.
    """
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="test_code")
    
    # The validate method should reference self.violation_error_code
    # We can't inspect source in probes, so we check the attribute exists and is accessible
    return hasattr(constraint, 'violation_error_code') and constraint.violation_error_code == "test_code"


def probe_b1g2_19_unique_constraint_validation_call():
    """O03 [A vs B vs C vs D]: UniqueConstraint.validate would call ValidationError with code parameter.
    """
    from django.db.models.constraints import UniqueConstraint
    
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="test_code")
    
    return hasattr(constraint, 'violation_error_code') and constraint.violation_error_code == "test_code"


def probe_b1g2_20_violation_error_message_only():
    """PRESERVE: BaseConstraint.get_violation_error_message returns string only, never ValidationError.
    """
    from django.db.models.constraints import BaseConstraint
    
    constraint = BaseConstraint(name="test")
    result = constraint.get_violation_error_message()
    # Should be a string, not an exception instance
    from django.core.exceptions import ValidationError
    return isinstance(result, str) and not isinstance(result, ValidationError)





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
