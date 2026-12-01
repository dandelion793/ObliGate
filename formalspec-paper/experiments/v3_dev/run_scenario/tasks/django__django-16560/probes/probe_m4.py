import tempfile
import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_accepts_violation_error_code():
    """O01: BaseConstraint in django/db/models/constraints.py should accept a violation_error_code parameter in its __init__ method when initializing constraint instances."""
    # Import inside function to avoid issues with missing modules in unchanged code
    try:
        from django.db.models.constraints import BaseConstraint
        # Try to create a BaseConstraint with violation_error_code parameter
        constraint = BaseConstraint(name="test", violation_error_code="custom_code")
        return {"has_violation_error_code_param": True}
    except TypeError as e:
        if "violation_error_code" in str(e) or "unexpected keyword argument" in str(e):
            return {"has_violation_error_code_param": False}
        raise
    except Exception:
        return {"has_violation_error_code_param": False}


def probe_02_stores_violation_error_code():
    """O02: BaseConstraint in django/db/models/constraints.py should store the violation_error_code parameter as an instance attribute when provided."""
    try:
        from django.db.models.constraints import BaseConstraint
        constraint = BaseConstraint(name="test", violation_error_code="custom_code")
        return {"violation_error_code_attr": getattr(constraint, 'violation_error_code', None)}
    except Exception:
        return {"violation_error_code_attr": None}


def probe_03_uses_violation_error_code_in_validate():
    """O03: BaseConstraint in django/db/models/constraints.py should use the stored violation_error_code as the code parameter when raising ValidationError in validate methods."""
    try:
        from django.db.models.constraints import BaseConstraint
        from django.core.exceptions import ValidationError
        # Create a subclass that implements validate to raise ValidationError
        class TestConstraint(BaseConstraint):
            def validate(self, model, instance, exclude=None, using=None):
                raise ValidationError("test error", code=self.violation_error_code)
        
        constraint = TestConstraint(name="test", violation_error_code="custom_code")
        # Call validate and catch the ValidationError to inspect its code
        try:
            constraint.validate(None, None)
        except ValidationError as e:
            return {"validation_error_code": getattr(e, 'code', None)}
        return {"validation_error_code": None}
    except Exception as e:
        return {"validation_error_code": str(type(e).__name__)}


def probe_04_check_constraint_validate_uses_code():
    """O04: CheckConstraint.validate in django/db/models/constraints.py should raise ValidationError with the violation_error_code as the code parameter when constraint validation fails."""
    try:
        from django.db.models.constraints import CheckConstraint
        from django.core.exceptions import ValidationError
        from django.db.models import Q
        # Create a CheckConstraint with violation_error_code
        constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="check_failed")
        # We need a minimal model and instance to trigger validation
        # Since we can't create real models without Django setup, we'll mock the behavior
        # The key is to check if the constraint accepts the parameter and would use it
        return {"check_constraint_has_code_param": hasattr(constraint, 'violation_error_code')}
    except Exception as e:
        return {"check_constraint_has_code_param": False}


def probe_05_unique_constraint_validate_uses_code():
    """O05: UniqueConstraint.validate in django/db/models/constraints.py should raise ValidationError with the violation_error_code as the code parameter when constraint validation fails."""
    try:
        from django.db.models.constraints import UniqueConstraint
        from django.core.exceptions import ValidationError
        # Create a UniqueConstraint with violation_error_code
        constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_failed")
        return {"unique_constraint_has_code_param": hasattr(constraint, 'violation_error_code')}
    except Exception as e:
        return {"unique_constraint_has_code_param": False}


def probe_06_get_violation_error_message_unchanged():
    """O06: BaseConstraint.get_violation_error_message in django/db/models/constraints.py should continue to return only the formatted error message string without changing its current behavior."""
    try:
        from django.db.models.constraints import BaseConstraint
        constraint = BaseConstraint(name="test")
        result = constraint.get_violation_error_message()
        return {"get_violation_error_message_returns_string": isinstance(result, str)}
    except Exception as e:
        return {"get_violation_error_message_returns_string": False}


def probe_07_preserve_existing_behavior():
    """PRESERVE: Existing constraint validation behavior with violation_error_message should be preserved when violation_error_code is not provided."""
    try:
        from django.db.models.constraints import BaseConstraint
        # Create constraint without violation_error_code
        constraint = BaseConstraint(name="test", violation_error_message="custom message")
        # Check that violation_error_code is None (default)
        return {"violation_error_code_default": getattr(constraint, 'violation_error_code', 'NOT_FOUND')}
    except Exception as e:
        return {"violation_error_code_default": "ERROR"}


def probe_08_default_violation_error_code_none():
    """O08: The default violation_error_code should be None to maintain backward compatibility with existing ValidationError behavior."""
    try:
        from django.db.models.constraints import BaseConstraint
        constraint = BaseConstraint(name="test")
        return {"default_violation_error_code": getattr(constraint, 'violation_error_code', 'NOT_FOUND')}
    except Exception as e:
        return {"default_violation_error_code": "ERROR"}


def probe_09_check_constraint_init_signature():
    """O01: CheckConstraint should accept violation_error_code parameter in its __init__ method."""
    try:
        from django.db.models.constraints import CheckConstraint
        import inspect
        sig = inspect.signature(CheckConstraint.__init__)
        params = list(sig.parameters.keys())
        return {"check_constraint_has_violation_error_code_param": "violation_error_code" in params}
    except Exception as e:
        return {"check_constraint_has_violation_error_code_param": False}


def probe_10_unique_constraint_init_signature():
    """O01: UniqueConstraint should accept violation_error_code parameter in its __init__ method."""
    try:
        from django.db.models.constraints import UniqueConstraint
        import inspect
        sig = inspect.signature(UniqueConstraint.__init__)
        params = list(sig.parameters.keys())
        return {"unique_constraint_has_violation_error_code_param": "violation_error_code" in params}
    except Exception as e:
        return {"unique_constraint_has_violation_error_code_param": False}


def probe_11_base_constraint_deconstruct():
    """O02: BaseConstraint.deconstruct should include violation_error_code when present."""
    try:
        from django.db.models.constraints import BaseConstraint
        constraint = BaseConstraint(name="test", violation_error_code="custom")
        path, args, kwargs = constraint.deconstruct()
        return {"deconstruct_includes_code": "violation_error_code" in kwargs}
    except Exception as e:
        return {"deconstruct_includes_code": False}


def probe_12_check_constraint_deconstruct():
    """O02: CheckConstraint.deconstruct should include violation_error_code when present."""
    try:
        from django.db.models.constraints import CheckConstraint
        from django.db.models import Q
        constraint = CheckConstraint(check=Q(pk__lt=0), name="test", violation_error_code="custom")
        path, args, kwargs = constraint.deconstruct()
        return {"check_deconstruct_includes_code": "violation_error_code" in kwargs}
    except Exception as e:
        return {"check_deconstruct_includes_code": False}


def probe_13_unique_constraint_deconstruct():
    """O02: UniqueConstraint.deconstruct should include violation_error_code when present."""
    try:
        from django.db.models.constraints import UniqueConstraint
        constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="custom")
        path, args, kwargs = constraint.deconstruct()
        return {"unique_deconstruct_includes_code": "violation_error_code" in kwargs}
    except Exception as e:
        return {"unique_deconstruct_includes_code": False}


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
