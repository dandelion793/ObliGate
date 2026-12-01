import sys
from unittest.mock import patch, MagicMock

def probe_01_through_string_resolution():
    """O01: ManyToManyRel.__init__ should resolve string 'through' to model class"""
    # Import inside function to avoid early import errors
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db.models import Model
    from django.db import models
    
    # Mock a field with string through reference
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    # Simulate the scenario where through is a string reference to cross-app model
    rel = ManyToManyRel(
        field=field,
        to='fonte_variavel.FonteVariavelModel',
        related_name=None,
        limit_choices_to={},
        symmetrical=True,
        through='fonte_variavel.FonteVariavelModel',
        through_fields=None,
        db_constraint=True,
        db_table=None,
    )
    return type(rel.through).__name__

def probe_02_through_class_preservation():
    """O04: When through is already a model class, it should remain unchanged"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    # Create a mock model class
    class MockThroughModel(models.Model):
        pass
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    rel = ManyToManyRel(
        field=field,
        to='variavel.VariavelModel',
        related_name=None,
        limit_choices_to={},
        symmetrical=True,
        through=MockThroughModel,
        through_fields=None,
        db_constraint=True,
        db_table=None,
    )
    return isinstance(rel.through, type) and hasattr(rel.through, '_meta')

def probe_03_same_app_through_string():
    """O05: String through reference to same-app model should work"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    # Simulate same-app reference (no dot notation)
    rel = ManyToManyRel(
        field=field,
        to='variavel.VariavelModel',
        related_name=None,
        limit_choices_to={},
        symmetrical=True,
        through='VariavelModel',  # Same app, no app label
        through_fields=None,
        db_constraint=True,
        db_table=None,
    )
    return hasattr(rel.through, '_meta') if hasattr(rel.through, '__class__') else type(rel.through).__name__

def probe_04_create_model_through_access():
    """O02: create_model should handle string through by resolving before _meta access"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    # Mock schema editor and field
    class MockSchemaEditor(BaseDatabaseSchemaEditor):
        def __init__(self):
            # Minimal init - we only need the method
            pass
    
    class MockField:
        def __init__(self, through_value):
            self.remote_field = MagicMock()
            self.remote_field.through = through_value
    
    # Test with string through
    field_with_string_through = MockField('fonte_variavel.FonteVariavelModel')
    
    # Try to access through._meta.auto_created - this should not raise AttributeError
    try:
        # This simulates what create_model does: field.remote_field.through._meta.auto_created
        if hasattr(field_with_string_through.remote_field.through, '_meta'):
            return getattr(field_with_string_through.remote_field.through._meta, 'auto_created', None)
        else:
            return 'string_through'
    except AttributeError as e:
        if "'str' object has no attribute '_meta'" in str(e):
            return 'attribute_error_occurred'
        raise

def probe_05_through_attribute_type():
    """O03: through attribute must be model class (with _meta) for cross-app references"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    rel = ManyToManyRel(
        field=field,
        to='variavel.VariavelModel',
        related_name=None,
        limit_choices_to={},
        symmetrical=True,
        through='fonte_variavel.FonteVariavelModel',
        through_fields=None,
        db_constraint=True,
        db_table=None,
    )
    # Check if through has _meta attribute (indicating it's a model class)
    has_meta = hasattr(rel.through, '_meta')
    return {'has_meta': has_meta, 'type': type(rel.through).__name__}

def probe_06_through_resolution_failure():
    """O01: ManyToManyRel should handle invalid through string gracefully"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through='nonexistent.AppModel',  # Invalid app.model
            through_fields=None,
            db_constraint=True,
            db_table=None,
        )
        return {'resolved': hasattr(rel.through, '_meta'), 'type': type(rel.through).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_07_create_model_with_valid_through():
    """PRESERVE: create_model should work with valid model class through"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    class MockModel:
        pass
    
    class MockField:
        def __init__(self, through_value):
            self.remote_field = MagicMock()
            self.remote_field.through = through_value
    
    # Mock a valid model class with _meta
    mock_model = MockModel()
    mock_model._meta = MagicMock()
    mock_model._meta.auto_created = True
    
    field = MockField(mock_model)
    
    try:
        # Simulate create_model accessing through._meta.auto_created
        result = field.remote_field.through._meta.auto_created
        return {'auto_created': result, 'success': True}
    except Exception as e:
        return {'error': str(e), 'success': False}

def probe_08_create_model_with_none_through():
    """PRESERVE: create_model should handle None through gracefully"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    class MockField:
        def __init__(self, through_value):
            self.remote_field = MagicMock()
            self.remote_field.through = through_value
    
    field = MockField(None)
    
    try:
        # Simulate the access that causes the original error
        if field.remote_field.through is None:
            return {'through_is_none': True}
        elif hasattr(field.remote_field.through, '_meta'):
            return {'has_meta': True, 'auto_created': field.remote_field.through._meta.auto_created}
        else:
            return {'through_type': type(field.remote_field.through).__name__}
    except Exception as e:
        return {'error': str(e)}

def probe_09_m2m_field_through_resolution():
    """O01: ManyToManyField should trigger proper through resolution in ManyToManyRel"""
    from django.db import models
    from django.db.models.fields.reverse_related import ManyToManyRel
    
    # Mock the field setup process similar to how ManyToManyField works
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    
    # This mimics what ManyToManyField.__init__ does when setting up the relation
    rel = ManyToManyRel(
        field=field,
        to='variavel.VariavelModel',
        related_name=None,
        limit_choices_to={},
        symmetrical=True,
        through='fonte_variavel.FonteVariavelModel',
        through_fields=None,
        db_constraint=True,
        db_table=None,
    )
    
    # Check the through attribute state
    return {
        'through_type': type(rel.through).__name__,
        'has_meta': hasattr(rel.through, '_meta'),
        'is_string': isinstance(rel.through, str)
    }

def probe_10_through_resolution_same_app_dotted():
    """O05: String through reference with dotted name in same app should work"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    # Simulate same-app with dotted notation (app.Model but same app)
    rel = ManyToManyRel(
        field=field,
        to='variavel.VariavelModel',
        related_name=None,
        limit_choices_to={},
        symmetrical=True,
        through='variavel.VariavelModel',  # Same app, explicit
        through_fields=None,
        db_constraint=True,
        db_table=None,
    )
    return {'has_meta': hasattr(rel.through, '_meta'), 'type': type(rel.through).__name__}

def probe_11_create_model_through_string_handling():
    """O02: create_model method should resolve string through before accessing _meta"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    # Mock the exact line that fails: field.remote_field.through._meta.auto_created
    class MockField:
        def __init__(self, through_value):
            self.remote_field = MagicMock()
            self.remote_field.through = through_value
    
    # Test with string through
    field = MockField('fonte_variavel.FonteVariavelModel')
    
    # Simulate the resolution logic that should happen in create_model
    try:
        # In fixed code, this would resolve the string first
        if isinstance(field.remote_field.through, str):
            # Mock resolution - in real code this would use apps.get_model
            # For probe, we just check if resolution would prevent the error
            return 'string_detected_for_resolution'
        elif hasattr(field.remote_field.through, '_meta'):
            return field.remote_field.through._meta.auto_created
        else:
            return 'no_meta_attribute'
    except AttributeError as e:
        if "'str' object has no attribute '_meta'" in str(e):
            return 'original_error_would_occur'
        raise

def probe_12_through_resolution_recursive_constant():
    """O01: ManyToManyRel should handle RECURSIVE_RELATIONSHIP_CONSTANT ('self')"""
    from django.db.models.fields.reverse_related import ManyToManyRel, RECURSIVE_RELATIONSHIP_CONSTANT
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    
    # Test with 'self' constant
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through=RECURSIVE_RELATIONSHIP_CONSTANT,
            through_fields=None,
            db_constraint=True,
            db_table=None,
        )
        return {'through_type': type(rel.through).__name__, 'has_meta': hasattr(rel.through, '_meta')}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_13_preserve_existing_behavior_empty_through():
    """PRESERVE: Empty/None through should not break existing behavior"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through=None,
            through_fields=None,
            db_constraint=True,
            db_table=None,
        )
        return {'through_is_none': rel.through is None}
    except Exception as e:
        return {'error': str(e)}

def probe_14_preserve_through_fields_behavior():
    """PRESERVE: through_fields should not interfere with through resolution"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through='fonte_variavel.FonteVariavelModel',
            through_fields=('variavel', 'fonte'),
            db_constraint=True,
            db_table=None,
        )
        return {'through_resolved': hasattr(rel.through, '_meta'), 'through_fields': rel.through_fields}
    except Exception as e:
        return {'error': str(e)}

def probe_15_db_table_preservation():
    """PRESERVE: db_table option should be preserved in ManyToManyRel"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through='fonte_variavel.FonteVariavelModel',
            through_fields=None,
            db_constraint=True,
            db_table='custom_m2m_table',
        )
        return {'db_table': getattr(rel, 'db_table', None)}
    except Exception as e:
        return {'error': str(e)}

def probe_16_symmetrical_preservation():
    """PRESERVE: symmetrical flag should be preserved"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=False,  # Not default
            through='fonte_variavel.FonteVariavelModel',
            through_fields=None,
            db_constraint=True,
            db_table=None,
        )
        return {'symmetrical': rel.symmetrical}
    except Exception as e:
        return {'error': str(e)}

def probe_17_db_constraint_preservation():
    """PRESERVE: db_constraint flag should be preserved"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through='fonte_variavel.FonteVariavelModel',
            through_fields=None,
            db_constraint=False,  # Not default
            db_table=None,
        )
        return {'db_constraint': rel.db_constraint}
    except Exception as e:
        return {'error': str(e)}

def probe_18_limit_choices_to_preservation():
    """PRESERVE: limit_choices_to should be preserved"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={'active': True},
            symmetrical=True,
            through='fonte_variavel.FonteVariavelModel',
            through_fields=None,
            db_constraint=True,
            db_table=None,
        )
        return {'limit_choices_to': rel.limit_choices_to}
    except Exception as e:
        return {'error': str(e)}

def probe_19_related_name_preservation():
    """PRESERVE: related_name should be preserved"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name='custom_related_name',
            limit_choices_to={},
            symmetrical=True,
            through='fonte_variavel.FonteVariavelModel',
            through_fields=None,
            db_constraint=True,
            db_table=None,
        )
        return {'related_name': rel.related_name}
    except Exception as e:
        return {'error': str(e)}

def probe_20_through_fields_validation():
    """O01: through_fields should be validated after through resolution"""
    from django.db.models.fields.reverse_related import ManyToManyRel
    from django.db import models
    
    class MockField:
        def __init__(self):
            self.remote_field = self
    
    field = MockField()
    try:
        rel = ManyToManyRel(
            field=field,
            to='variavel.VariavelModel',
            related_name=None,
            limit_choices_to={},
            symmetrical=True,
            through='fonte_variavel.FonteVariavelModel',
            through_fields=('variavel', 'fonte'),
            db_constraint=True,
            db_table=None,
        )
        return {'through_fields': rel.through_fields, 'through_resolved': hasattr(rel.through, '_meta')}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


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
