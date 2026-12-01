import sys
from io import StringIO
from unittest.mock import patch

def probe_01_through_model_resolution():
    """O03: Resolve 'app.Model' string through relation in ManyToManyField"""
    from django.db.models.fields.related import resolve_relation
    from django.db import models
    
    class MockModel:
        class _meta:
            app_label = "fonte"
    
    resolved = resolve_relation(MockModel, "variavel.VariavelModel")
    return str(resolved)

def probe_02_through_string_resolution():
    """O03: Resolve bare model name without app_label in ManyToManyField"""
    from django.db.models.fields.related import resolve_relation
    from django.db import models
    
    class MockModel:
        class _meta:
            app_label = "fonte"
    
    resolved = resolve_relation(MockModel, "VariavelModel")
    return str(resolved)

def probe_03_lazy_related_operation():
    """O03: lazy_related_operation with string through model reference"""
    from django.db.models.fields.related import lazy_related_operation
    from django.db import models
    
    def mock_func(**kwargs):
        return "called"
    
    class MockModel:
        class _meta:
            app_label = "fonte"
            # Simulate apps registry
            class apps:
                @staticmethod
                def lazy_model_operation(*args, **kwargs):
                    return "lazy_op_called"
    
    # This should not crash with AttributeError on string resolution
    try:
        result = lazy_related_operation(mock_func, MockModel, "fonte_variavel.FonteVariavelModel")
        return "success"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_m2m_field_creation():
    """O03: ManyToManyField creation with string through model"""
    from django.db import models
    
    try:
        field = models.ManyToManyField(
            "variavel.VariavelModel", 
            through="fonte_variavel.FonteVariavelModel"
        )
        # Check if through is stored as string
        return {"through": getattr(field, "through", None)}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_05_m2m_field_through_resolution():
    """O03: Accessing remote_field.through on M2M field before resolution"""
    from django.db import models
    
    field = models.ManyToManyField(
        "variavel.VariavelModel", 
        through="fonte_variavel.FonteVariavelModel"
    )
    
    # Before resolution, through should be a string
    try:
        remote = getattr(field, "remote_field", None)
        if remote is None:
            return {"has_remote_field": False}
        through_attr = getattr(remote, "through", None)
        return {
            "through_type": type(through_attr).__name__,
            "through_value": str(through_attr) if hasattr(through_attr, '__str__') else repr(through_attr)
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_06_create_model_operation():
    """O03: CreateModel operation with M2M field containing string through"""
    from django.db.migrations.operations.models import CreateModel
    from django.db import models
    
    fields = [
        ("id", models.BigAutoField(primary_key=True)),
        ("nome", models.TextField(unique=True)),
        ("variaveis", models.ManyToManyField(
            to="variavel.VariavelModel", 
            through="fonte_variavel.FonteVariavelModel"
        ))
    ]
    
    create_op = CreateModel("FonteModel", fields)
    return {
        "name": create_op.name,
        "field_count": len(create_op.fields),
        "m2m_through": str(create_op.fields[2][1].through) if hasattr(create_op.fields[2][1], 'through') else "no_through"
    }

def probe_07_schema_editor_create_model():
    """O03: schema_editor.create_model with M2M field having string through"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    # Simulate minimal model with M2M field
    class MockModel:
        class _meta:
            db_table = "test_table"
            app_label = "test"
            model_name = "TestModel"
            local_fields = []
            unique_together = []
            constraints = []
            # Simulate M2M field in _meta
            many_to_many = []
    
    # Create schema editor
    class MockConnection:
        features = type('Features', (), {'can_rollback_ddl': True, 'supports_foreign_keys': True})()
    
    editor = BaseDatabaseSchemaEditor(MockConnection())
    
    try:
        # This would normally call create_model, but we just test the path that leads to the error
        # The error occurs in if field.remote_field.through._meta.auto_created:
        # So we test what happens when we access through._meta on a string
        m2m_field = models.ManyToManyField(to="other.Model", through="app.ThroughModel")
        remote = getattr(m2m_field, "remote_field", None)
        if remote and hasattr(remote, "through"):
            through_val = remote.through
            # This is the key check - does it have _meta?
            has_meta = hasattr(through_val, '_meta')
            return {"through_has_meta": has_meta, "through_type": type(through_val).__name__}
        return {"no_remote_field": True}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_field_references_check():
    """O03: field_references utility with string through model"""
    from django.db.migrations.utils import field_references
    from django.db import models
    
    # Simulate field from migration
    m2m_field = models.ManyToManyField(to="variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel")
    
    try:
        # Check references to some model
        ref_tuple = ("fonte_variavel", "fontevariavelmodel")
        result = field_references(("fonte", "fontemodel"), m2m_field, ref_tuple)
        return {"references": result}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_09_resolve_relation_self():
    """PRESERVE: resolve_relation with RECURSIVE_RELATIONSHIP_CONSTANT"""
    from django.db.models.fields.related import resolve_relation, RECURSIVE_RELATIONSHIP_CONSTANT
    from django.db import models
    
    class MockModel:
        class _meta:
            app_label = "test"
    
    resolved = resolve_relation(MockModel, RECURSIVE_RELATIONSHIP_CONSTANT)
    return {"resolved": type(resolved).__name__}

def probe_10_resolve_relation_app_dot_model():
    """PRESERVE: resolve_relation with app.Model format"""
    from django.db.models.fields.related import resolve_relation
    from django.db import models
    
    class MockModel:
        class _meta:
            app_label = "test"
    
    resolved = resolve_relation(MockModel, "auth.User")
    return {"resolved": str(resolved)}

def probe_11_lazy_related_operation_no_error():
    """PRESERVE: lazy_related_operation with valid model class"""
    from django.db.models.fields.related import lazy_related_operation
    from django.db import models
    
    def mock_func(**kwargs):
        return "success"
    
    class MockModel:
        class _meta:
            app_label = "test"
            # Simulate apps registry
            class apps:
                @staticmethod
                def lazy_model_operation(*args, **kwargs):
                    return "lazy_op_called"
    
    try:
        result = lazy_related_operation(mock_func, MockModel, MockModel)
        return "success"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_create_model_no_through():
    """PRESERVE: CreateModel with simple fields (no through)"""
    from django.db.migrations.operations.models import CreateModel
    from django.db import models
    
    fields = [
        ("id", models.BigAutoField(primary_key=True)),
        ("name", models.CharField(max_length=100))
    ]
    
    create_op = CreateModel("SimpleModel", fields)
    return {
        "name": create_op.name,
        "field_count": len(create_op.fields)
    }

def probe_13_m2m_field_no_through():
    """PRESERVE: ManyToManyField without through argument"""
    from django.db import models
    
    try:
        field = models.ManyToManyField("variavel.VariavelModel")
        remote = getattr(field, "remote_field", None)
        if remote and hasattr(remote, "through"):
            through_val = remote.through
            return {
                "through_type": type(through_val).__name__,
                "through_auto_created": getattr(through_val, "_meta", {}).get("auto_created", "no_meta") if hasattr(through_val, '_meta') else "no_meta_attr"
            }
        return {"no_through_attr": True}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_schema_editor_table_sql():
    """PRESERVE: schema_editor.table_sql with simple model"""
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import models
    
    class MockConnection:
        features = type('Features', (), {'can_rollback_ddl': True, 'supports_foreign_keys': True})()
    
    editor = BaseDatabaseSchemaEditor(MockConnection())
    
    # Simple model mock
    class MockModel:
        class _meta:
            db_table = "test_table"
            app_label = "test"
            model_name = "TestModel"
            local_fields = []
            unique_together = []
            constraints = []
    
    try:
        sql, params = editor.table_sql(MockModel())
        return {"sql_length": len(sql) if isinstance(sql, str) else 0, "params_count": len(params) if params else 0}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_field_references_simple():
    """PRESERVE: field_references with simple ForeignKey"""
    from django.db.migrations.utils import field_references
    from django.db import models
    
    fk_field = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    
    try:
        ref_tuple = ("auth", "user")
        result = field_references(("test", "testmodel"), fk_field, ref_tuple)
        return {"references": result}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_16_resolve_relation_bare_name():
    """PRESERVE: resolve_relation with bare model name"""
    from django.db.models.fields.related import resolve_relation
    from django.db import models
    
    class MockModel:
        class _meta:
            app_label = "fonte"
    
    resolved = resolve_relation(MockModel, "VariavelModel")
    return {"resolved": str(resolved)}

def probe_17_m2m_field_through_attribute():
    """O03: Check if M2M field stores through as string before resolution"""
    from django.db import models
    
    field = models.ManyToManyField(
        to="variavel.VariavelModel",
        through="fonte_variavel.FonteVariavelModel"
    )
    
    # Check the internal state
    return {
        "through_attr": getattr(field, 'through', 'MISSING'),
        "through_is_string": isinstance(getattr(field, 'through', None), str),
        "has_remote_field": hasattr(field, 'remote_field')
    }

def probe_18_create_model_fields_inspection():
    """O03: Inspect CreateModel fields for through string preservation"""
    from django.db.migrations.operations.models import CreateModel
    from django.db import models
    
    m2m_field = models.ManyToManyField(
        to="variavel.VariavelModel",
        through="fonte_variavel.FonteVariavelModel"
    )
    
    fields = [("id", models.AutoField(primary_key=True)), ("m2m", m2m_field)]
    op = CreateModel("TestModel", fields)
    
    # Get the actual field object from the operation
    field_name, field_obj = op.fields[1]
    return {
        "field_name": field_name,
        "field_type": type(field_obj).__name__,
        "field_through": getattr(field_obj, 'through', 'NO_THROUGH'),
        "through_is_string": isinstance(getattr(field_obj, 'through', None), str)
    }

def probe_19_lazy_related_operation_args():
    """O03: lazy_related_operation with multiple string relations"""
    from django.db.models.fields.related import lazy_related_operation
    from django.db import models
    
    def mock_func(**kwargs):
        return "called"
    
    class MockModel:
        class _meta:
            app_label = "fonte"
            class apps:
                @staticmethod
                def lazy_model_operation(*args, **kwargs):
                    return "lazy_called"
    
    try:
        result = lazy_related_operation(
            mock_func, 
            MockModel, 
            "variavel.VariavelModel", 
            "fonte_variavel.FonteVariavelModel"
        )
        return "success"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_m2m_field_deconstruct():
    """O03: M2M field deconstruct method with string through"""
    from django.db import models
    
    field = models.ManyToManyField(
        to="variavel.VariavelModel",
        through="fonte_variavel.FonteVariavelModel"
    )
    
    try:
        name, path, args, kwargs = field.deconstruct()
        return {
            "name": name,
            "path": path,
            "args_count": len(args),
            "kwargs_keys": list(kwargs.keys()),
            "through_in_kwargs": "through" in kwargs
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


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
