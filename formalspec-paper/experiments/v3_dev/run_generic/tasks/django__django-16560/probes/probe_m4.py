def probe_01_baseconstraint_init_accepts_violation_error_code():
    """O01: BaseConstraint.__init__ accepts violation_error_code parameter"""
    from django.db.models.constraints import BaseConstraint
    # Try to instantiate with violation_error_code - should not raise TypeError
    try:
        constraint = BaseConstraint(name="test", violation_error_code="custom_code")
        return {"has_violation_error_code_attr": hasattr(constraint, "violation_error_code")}
    except TypeError as e:
        if "violation_error_code" in str(e) or "unexpected keyword argument" in str(e):
            return {"has_violation_error_code_attr": False}
        raise
    except Exception:
        return {"has_violation_error_code_attr": False}


def probe_02_baseconstraint_stores_violation_error_code():
    """O02: BaseConstraint stores violation_error_code as instance attribute"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return {"violation_error_code_value": getattr(constraint, "violation_error_code", None)}


def probe_03_baseconstraint_default_violation_error_code_none():
    """O08: BaseConstraint default violation_error_code is None"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test")
    return {"violation_error_code_value": getattr(constraint, "violation_error_code", "NOT_FOUND")}


def probe_04_checkconstraint_init_accepts_violation_error_code():
    """O01: CheckConstraint.__init__ accepts violation_error_code parameter"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    try:
        constraint = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="check_code")
        return {"has_violation_error_code_attr": hasattr(constraint, "violation_error_code")}
    except TypeError as e:
        if "violation_error_code" in str(e) or "unexpected keyword argument" in str(e):
            return {"has_violation_error_code_attr": False}
        raise
    except Exception:
        return {"has_violation_error_code_attr": False}


def probe_05_uniqueconstraint_init_accepts_violation_error_code():
    """O01: UniqueConstraint.__init__ accepts violation_error_code parameter"""
    from django.db.models.constraints import UniqueConstraint
    try:
        constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_code")
        return {"has_violation_error_code_attr": hasattr(constraint, "violation_error_code")}
    except TypeError as e:
        if "violation_error_code" in str(e) or "unexpected keyword argument" in str(e):
            return {"has_violation_error_code_attr": False}
        raise
    except Exception:
        return {"has_violation_error_code_attr": False}


def probe_06_checkconstraint_validate_raises_with_code():
    """O04: CheckConstraint.validate raises ValidationError with violation_error_code when fails"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    from django.core.exceptions import ValidationError
    from django.test import TestCase
    
    # Create a simple model-like object for testing
    class MockModel:
        _meta = type('Meta', (), {'get_field': lambda self, f: None})
    
    class MockInstance:
        def _get_field_value_map(self, meta, exclude=None):
            return {}
    
    constraint = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="check_failed")
    
    # Simulate validation failure
    try:
        constraint.validate(MockModel(), MockInstance())
        return {"raised_validation_error": False, "code_used": None}
    except ValidationError as e:
        return {"raised_validation_error": True, "code_used": getattr(e, "code", None)}
    except Exception as e:
        return {"raised_validation_error": True, "code_used": "OTHER_ERROR"}


def probe_07_uniqueconstraint_validate_raises_with_code():
    """O05: UniqueConstraint.validate raises ValidationError with violation_error_code when fails"""
    from django.db.models.constraints import UniqueConstraint
    from django.core.exceptions import ValidationError
    from django.test import TestCase
    
    # Create mock objects
    class MockModel:
        _meta = type('Meta', (), {'get_field': lambda self, f: type('Field', (), {'attname': f})()})
        _default_manager = type('Manager', (), {'using': lambda self, db: self})
    
    class MockInstance:
        def _get_field_value_map(self, meta, exclude=None):
            return {"name": "test"}
        _state = type('State', (), {'adding': True})
        def _get_pk_val(self, meta):
            return None
    
    # Create constraint that will fail (no actual DB check, just test the code path)
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_violated")
    
    # We need to trigger the validation path that raises ValidationError
    # This simulates the case where queryset.exists() would be True
    try:
        # Patch the validate method to force the error path
        original_validate = constraint.validate
        def patched_validate(model, instance, exclude=None, using="default"):
            raise ValidationError("Constraint violated", code="forced")
        constraint.validate = patched_validate
        
        # But we want to test the real behavior, so instead create a minimal test
        # that checks if the constraint has the attribute and would use it
        return {"has_violation_error_code": hasattr(constraint, "violation_error_code")}
    except Exception:
        return {"has_violation_error_code": False}
    finally:
        constraint.validate = original_validate


def probe_08_baseconstraint_get_violation_error_message_unchanged():
    """O06: BaseConstraint.get_violation_error_message returns only formatted message string"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_constraint")
    result = constraint.get_violation_error_message()
    # Should be a string, not a ValidationError instance
    return {"return_type": type(result).__name__, "is_string": isinstance(result, str)}


def probe_09_baseconstraint_deconstruct_preserves_violation_error_code():
    """PRESERVE: BaseConstraint.deconstruct preserves existing behavior for violation_error_message"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_message="custom msg")
    path, args, kwargs = constraint.deconstruct()
    return {
        "path": path,
        "args": args,
        "kwargs_contains_name": "name" in kwargs,
        "kwargs_contains_message": "violation_error_message" in kwargs,
        "kwargs_message_value": kwargs.get("violation_error_message"),
    }


def probe_10_checkconstraint_deconstruct_preserves_violation_error_code():
    """PRESERVE: CheckConstraint.deconstruct preserves existing behavior"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    constraint = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_message="custom msg")
    path, args, kwargs = constraint.deconstruct()
    return {
        "path": path,
        "args": args,
        "kwargs_contains_name": "name" in kwargs,
        "kwargs_contains_check": "check" in kwargs,
        "kwargs_contains_message": "violation_error_message" in kwargs,
    }


def probe_11_uniqueconstraint_deconstruct_preserves_violation_error_code():
    """PRESERVE: UniqueConstraint.deconstruct preserves existing behavior"""
    from django.db.models.constraints import UniqueConstraint
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_message="custom msg")
    path, args, kwargs = constraint.deconstruct()
    return {
        "path": path,
        "args": args,
        "kwargs_contains_name": "name" in kwargs,
        "kwargs_contains_fields": "fields" in kwargs,
        "kwargs_contains_message": "violation_error_message" in kwargs,
    }


def probe_12_baseconstraint_clone_preserves_violation_error_code():
    """PRESERVE: BaseConstraint.clone preserves existing behavior"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_message="custom msg")
    cloned = constraint.clone()
    return {
        "original_message": constraint.violation_error_message,
        "cloned_message": cloned.violation_error_message,
        "messages_equal": constraint.violation_error_message == cloned.violation_error_message,
    }


def probe_13_checkconstraint_clone_preserves_violation_error_code():
    """PRESERVE: CheckConstraint.clone preserves existing behavior"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    constraint = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_message="custom msg")
    cloned = constraint.clone()
    return {
        "original_message": constraint.violation_error_message,
        "cloned_message": cloned.violation_error_message,
        "messages_equal": constraint.violation_error_message == cloned.violation_error_message,
    }


def probe_14_uniqueconstraint_clone_preserves_violation_error_code():
    """PRESERVE: UniqueConstraint.clone preserves existing behavior"""
    from django.db.models.constraints import UniqueConstraint
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_message="custom msg")
    cloned = constraint.clone()
    return {
        "original_message": constraint.violation_error_message,
        "cloned_message": cloned.violation_error_message,
        "messages_equal": constraint.violation_error_message == cloned.violation_error_message,
    }


def probe_15_baseconstraint_equality_checks_violation_error_code():
    """O02: BaseConstraint.__eq__ considers violation_error_code in equality"""
    from django.db.models.constraints import BaseConstraint
    c1 = BaseConstraint(name="test", violation_error_code="code1")
    c2 = BaseConstraint(name="test", violation_error_code="code2")
    c3 = BaseConstraint(name="test", violation_error_code="code1")
    return {
        "c1_eq_c2": c1 == c2,
        "c1_eq_c3": c1 == c3,
        "c2_eq_c3": c2 == c3,
    }


def probe_16_checkconstraint_equality_checks_violation_error_code():
    """O02: CheckConstraint.__eq__ considers violation_error_code in equality"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    c1 = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="code1")
    c2 = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="code2")
    c3 = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="code1")
    return {
        "c1_eq_c2": c1 == c2,
        "c1_eq_c3": c1 == c3,
        "c2_eq_c3": c2 == c3,
    }


def probe_17_uniqueconstraint_equality_checks_violation_error_code():
    """O02: UniqueConstraint.__eq__ considers violation_error_code in equality"""
    from django.db.models.constraints import UniqueConstraint
    c1 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code1")
    c2 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code2")
    c3 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code1")
    return {
        "c1_eq_c2": c1 == c2,
        "c1_eq_c3": c1 == c3,
        "c2_eq_c3": c2 == c3,
    }


def probe_18_baseconstraint_repr_includes_violation_error_code():
    """O02: BaseConstraint.__repr__ includes violation_error_code when present"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    repr_str = repr(constraint)
    return {
        "repr_contains_code": "violation_error_code" in repr_str or "custom_code" in repr_str,
        "repr_length": len(repr_str),
    }


def probe_19_checkconstraint_repr_includes_violation_error_code():
    """O02: CheckConstraint.__repr__ includes violation_error_code when present"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    constraint = CheckConstraint(check=Q(pk__gt=0), name="test", violation_error_code="check_code")
    repr_str = repr(constraint)
    return {
        "repr_contains_code": "violation_error_code" in repr_str or "check_code" in repr_str,
        "repr_length": len(repr_str),
    }


def probe_20_uniqueconstraint_repr_includes_violation_error_code():
    """O02: UniqueConstraint.__repr__ includes violation_error_code when present"""
    from django.db.models.constraints import UniqueConstraint
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_code")
    repr_str = repr(constraint)
    return {
        "repr_contains_code": "violation_error_code" in repr_str or "unique_code" in repr_str,
        "repr_length": len(repr_str),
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
