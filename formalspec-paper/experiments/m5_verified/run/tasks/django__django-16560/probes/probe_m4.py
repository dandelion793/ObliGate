import sys
from unittest.mock import patch, MagicMock

def probe_01_baseconstraint_init_signature():
    """PRESERVE: BaseConstraint.__init__ accepts positional args for backward compatibility"""
    from django.db.models.constraints import BaseConstraint
    # Test that positional args are accepted (deprecated but preserved)
    try:
        constraint = BaseConstraint("test_name", "custom_message")
        return {"name": constraint.name, "violation_error_message": constraint.violation_error_message}
    except Exception as e:
        return type(e).__name__

def probe_02_baseconstraint_init_keyword_only():
    """PRESERVE: BaseConstraint.__init__ requires name as keyword-only arg when no positional args"""
    from django.db.models.constraints import BaseConstraint
    try:
        constraint = BaseConstraint(name="test_name")
        return {"name": constraint.name, "violation_error_message": constraint.violation_error_message}
    except Exception as e:
        return type(e).__name__

def probe_03_baseconstraint_init_no_name():
    """O03: BaseConstraint.__init__ raises TypeError when name is missing and no positional args"""
    from django.db.models.constraints import BaseConstraint
    try:
        BaseConstraint()
        return "no_exception"
    except TypeError as e:
        return "TypeError"
    except Exception as e:
        return type(e).__name__

def probe_04_baseconstraint_violation_error_message_default():
    """PRESERVE: BaseConstraint uses default_violation_error_message when not overridden"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_name")
    return constraint.violation_error_message == constraint.default_violation_error_message

def probe_05_baseconstraint_violation_error_message_custom():
    """O03: BaseConstraint accepts violation_error_message parameter to customize message"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_name", violation_error_message="custom %(name)s")
    return constraint.violation_error_message

def probe_06_checkconstraint_init_signature():
    """PRESERVE: CheckConstraint.__init__ signature includes violation_error_message"""
    from django.db.models.constraints import CheckConstraint
    try:
        constraint = CheckConstraint(check=MagicMock(), name="test_name", violation_error_message="custom")
        return {"name": constraint.name, "violation_error_message": constraint.violation_error_message}
    except Exception as e:
        return type(e).__name__

def probe_07_uniqueconstraint_init_signature():
    """PRESERVE: UniqueConstraint.__init__ signature includes violation_error_message"""
    from django.db.models.constraints import UniqueConstraint
    try:
        constraint = UniqueConstraint(fields=["field"], name="test_name", violation_error_message="custom")
        return {"name": constraint.name, "violation_error_message": constraint.violation_error_message}
    except Exception as e:
        return type(e).__name__

def probe_08_baseconstraint_get_violation_error_message():
    """PRESERVE: BaseConstraint.get_violation_error_message formats name properly"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_constraint")
    return constraint.get_violation_error_message()

def probe_09_checkconstraint_validate_raises_validationerror():
    """PRESERVE: CheckConstraint.validate raises ValidationError with current code behavior"""
    from django.db.models.constraints import CheckConstraint
    from django.core.exceptions import ValidationError
    from django.db.models import Q
    
    # Mock a constraint that will always fail validation
    constraint = CheckConstraint(check=Q(pk__lt=0), name="test_constraint")
    
    # We need a minimal mock instance and model to avoid deep dependencies
    class MockModel:
        pass
    
    class MockInstance:
        _state = MagicMock()
        _state.adding = True
        
        def _get_field_value_map(self, meta, exclude=None):
            return {}
    
    try:
        constraint.validate(MockModel, MockInstance())
        return "no_exception"
    except ValidationError as e:
        return {"message": str(e), "code": getattr(e, 'code', None)}
    except Exception as e:
        return type(e).__name__

def probe_10_baseconstraint_deconstruct_includes_violation_message():
    """PRESERVE: BaseConstraint.deconstruct includes violation_error_message in kwargs when custom"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_name", violation_error_message="custom")
    path, args, kwargs = constraint.deconstruct()
    return {"has_violation_message": "violation_error_message" in kwargs}

def probe_11_baseconstraint_deconstruct_excludes_default_message():
    """PRESERVE: BaseConstraint.deconstruct excludes violation_error_message when using default"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_name")
    path, args, kwargs = constraint.deconstruct()
    return {"has_violation_message": "violation_error_message" in kwargs}

def probe_12_checkconstraint_validate_with_custom_message():
    """O03: CheckConstraint.validate raises ValidationError with customizable code attribute"""
    from django.db.models.constraints import CheckConstraint
    from django.core.exceptions import ValidationError
    from django.db.models import Q
    
    # Create constraint with custom violation_error_message
    constraint = CheckConstraint(
        check=Q(pk__lt=0), 
        name="test_constraint", 
        violation_error_message="Custom violation"
    )
    
    class MockModel:
        pass
    
    class MockInstance:
        _state = MagicMock()
        _state.adding = True
        
        def _get_field_value_map(self, meta, exclude=None):
            return {}
    
    try:
        constraint.validate(MockModel, MockInstance())
        return "no_exception"
    except ValidationError as e:
        # The key observation is whether the ValidationError has a code attribute
        # In current code, it doesn't - it's hardcoded to None in the raise statement
        # After change, it should be customizable
        return {"code": getattr(e, 'code', None), "message": str(e)}
    except Exception as e:
        return type(e).__name__

def probe_13_uniqueconstraint_validate_with_custom_message():
    """O03: UniqueConstraint.validate raises ValidationError with customizable code attribute"""
    from django.db.models.constraints import UniqueConstraint
    from django.core.exceptions import ValidationError
    
    # Create constraint with custom violation_error_message
    constraint = UniqueConstraint(
        fields=["field"], 
        name="test_constraint", 
        violation_error_message="Custom violation"
    )
    
    class MockModel:
        _default_manager = MagicMock()
        _default_manager.using.return_value.filter.return_value.exists.return_value = True
        
        class _meta:
            @staticmethod
            def get_field(field_name):
                return MagicMock()
    
    class MockInstance:
        _state = MagicMock()
        _state.adding = False
        _get_pk_val = MagicMock(return_value=1)
        
        def _get_field_value_map(self, meta, exclude=None):
            return {"field": "value"}
    
    try:
        constraint.validate(MockModel, MockInstance())
        return "no_exception"
    except ValidationError as e:
        return {"code": getattr(e, 'code', None), "message": str(e)}
    except Exception as e:
        return type(e).__name__

def probe_14_baseconstraint_clone_preserves_violation_message():
    """PRESERVE: BaseConstraint.clone preserves violation_error_message"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_name", violation_error_message="custom")
    cloned = constraint.clone()
    return {"original": constraint.violation_error_message, "cloned": cloned.violation_error_message}

def probe_15_checkconstraint_eq_compares_violation_message():
    """PRESERVE: CheckConstraint.__eq__ compares violation_error_message"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    c1 = CheckConstraint(check=Q(pk=1), name="test", violation_error_message="msg1")
    c2 = CheckConstraint(check=Q(pk=1), name="test", violation_error_message="msg2")
    c3 = CheckConstraint(check=Q(pk=1), name="test", violation_error_message="msg1")
    return {"c1_eq_c2": c1 == c2, "c1_eq_c3": c1 == c3}

def probe_16_uniqueconstraint_eq_compares_violation_message():
    """PRESERVE: UniqueConstraint.__eq__ compares violation_error_message"""
    from django.db.models.constraints import UniqueConstraint
    c1 = UniqueConstraint(fields=["f"], name="test", violation_error_message="msg1")
    c2 = UniqueConstraint(fields=["f"], name="test", violation_error_message="msg2")
    c3 = UniqueConstraint(fields=["f"], name="test", violation_error_message="msg1")
    return {"c1_eq_c2": c1 == c2, "c1_eq_c3": c1 == c3}

def probe_17_baseconstraint_repr_shows_violation_message():
    """PRESERVE: BaseConstraint.__repr__ shows violation_error_message when custom"""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test_name", violation_error_message="custom")
    repr_str = repr(constraint)
    return "violation_error_message" in repr_str and "custom" in repr_str

def probe_18_checkconstraint_repr_shows_violation_message():
    """PRESERVE: CheckConstraint.__repr__ shows violation_error_message when custom"""
    from django.db.models.constraints import CheckConstraint
    from django.db.models import Q
    constraint = CheckConstraint(check=Q(pk=1), name="test", violation_error_message="custom")
    repr_str = repr(constraint)
    return "violation_error_message" in repr_str and "custom" in repr_str

def probe_19_uniqueconstraint_repr_shows_violation_message():
    """PRESERVE: UniqueConstraint.__repr__ shows violation_error_message when custom"""
    from django.db.models.constraints import UniqueConstraint
    constraint = UniqueConstraint(fields=["f"], name="test", violation_error_message="custom")
    repr_str = repr(constraint)
    return "violation_error_message" in repr_str and "custom" in repr_str

def probe_20_baseconstraint_init_warning_on_positional():
    """PRESERVE: BaseConstraint.__init__ warns on positional args"""
    import warnings
    from django.db.models.constraints import BaseConstraint
    
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            BaseConstraint("test_name")
        except Exception:
            pass
        return len(w) > 0 and any("positional arguments" in str(warning.message) for warning in w)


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
