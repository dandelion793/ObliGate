import os
import sys
import tempfile
import shutil
from pathlib import Path

def probe_01_cross_app_through_string():
    """O01: ManyToManyRel.__init__ should resolve string through reference to model class"""
    # Simulate the scenario: FonteModel with through='fonte_variavel.FonteVariavelModel'
    # We need to trigger the creation of a ManyToManyField and inspect its through relation
    from django.db import models
    from django.apps import apps
    
    # Create minimal app structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        base_dir = Path(tmpdir)
        
        # Create minimal Django settings
        settings_content = f"""
import os
BASE_DIR = '{base_dir}'
SECRET_KEY = 'test-key'
DEBUG = True
ALLOWED_HOSTS = []
INSTALLED_APPS = [
    'fonte',
    'variavel',
    'fonte_variavel',
]
DATABASES = {{
    'default': {{
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }}
}}
USE_TZ = True
"""
        (base_dir / "settings.py").write_text(settings_content)
        
        # Create fonte app
        fonte_dir = base_dir / "fonte"
        fonte_dir.mkdir()
        (fonte_dir / "__init__.py").write_text("")
        (fonte_dir / "apps.py").write_text("from django.apps import AppConfig\nclass FonteConfig(AppConfig):\n    default_auto_field = 'django.db.models.BigAutoField'\n    name = 'fonte'")
        
        # Create variavel app
        variavel_dir = base_dir / "variavel"
        variavel_dir.mkdir()
        (variavel_dir / "__init__.py").write_text("")
        (variavel_dir / "apps.py").write_text("from django.apps import AppConfig\nclass VariavelConfig(AppConfig):\n    default_auto_field = 'django.db.models.BigAutoField'\n    name = 'variavel'")
        
        # Create fonte_variavel app
        fonte_variavel_dir = base_dir / "fonte_variavel"
        fonte_variavel_dir.mkdir()
        (fonte_variavel_dir / "__init__.py").write_text("")
        (fonte_variavel_dir / "apps.py").write_text("from django.apps import AppConfig\nclass FonteVariavelConfig(AppConfig):\n    default_auto_field = 'django.db.models.BigAutoField'\n    name = 'fonte_variavel'")
        
        # Create models.py files
        fonte_models = '''from django.db import models

class FonteModel(models.Model):
    nome = models.TextField(unique=True)
    descricao = models.TextField()
    data_inicial = models.DateField()
    data_final = models.DateField(blank=True, null=True)
    variaveis = models.ManyToManyField("variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel")
    
    class Meta:
        db_table = "fontes"
'''
        (fonte_dir / "models.py").write_text(fonte_models)
        
        variavel_models = '''from django.db import models

class VariavelModel(models.Model):
    nome = models.TextField(unique=True)
    descricao = models.TextField()
    
    class Meta:
        db_table = 'variaveis'
'''
        (variavel_dir / "models.py").write_text(variavel_models)
        
        fonte_variavel_models = '''from django.db import models

class FonteVariavelModel(models.Model):
    variavel = models.ForeignKey('variavel.VariavelModel', on_delete=models.CASCADE)
    fonte = models.ForeignKey('fonte.FonteModel', on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'fontes_variaveis'
'''
        (fonte_variavel_dir / "models.py").write_text(fonte_variavel_models)
        
        # Setup Django
        import django
        from django.conf import settings
        if not settings.configured:
            settings.configure(**{
                'BASE_DIR': base_dir,
                'SECRET_KEY': 'test-key',
                'DEBUG': True,
                'ALLOWED_HOSTS': [],
                'INSTALLED_APPS': [
                    'fonte',
                    'variavel',
                    'fonte_variavel',
                ],
                'DATABASES': {
                    'default': {
                        'ENGINE': 'django.db.backends.sqlite3',
                        'NAME': ':memory:',
                    }
                },
                'USE_TZ': True,
            })
        django.setup()
        
        # Get the FonteModel and inspect its ManyToManyField
        from fonte.models import FonteModel
        field = FonteModel._meta.get_field('variaveis')
        
        # Check that the through attribute is resolved to a model class, not string
        # This exercises O01 and O03
        return type(field.remote_field.through).__name__

def probe_02_create_model_with_cross_app_through():
    """O02: create_model should handle string through by resolving it before accessing _meta.auto_created"""
    from django.db import models
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    from django.db import connection
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create a test model with cross-app through reference
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    # Create a through model in a different "app" (simulated)
    class ThroughModel(models.Model):
        test = models.ForeignKey(TestModel, on_delete=models.CASCADE)
        other = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'through'
    
    # Create a ManyToManyField with string through reference
    m2m_field = models.ManyToManyField(
        'test.TestModel', 
        through='through.ThroughModel'
    )
    
    # Mock a schema editor and try to access through._meta.auto_created
    # This simulates what happens in create_model when it hits the AttributeError
    try:
        # This would fail in original code with AttributeError: 'str' object has no attribute '_meta'
        # But with fix, it should resolve the string to the model class first
        through_model = m2m_field.remote_field.through
        if isinstance(through_model, str):
            # Try to resolve it manually like the fix would do
            from django.apps import apps
            # In real fix, this resolution happens in ManyToManyRel.__init__
            # So we check if it's already resolved
            return "string_through"
        else:
            # Check if it has _meta attribute
            return hasattr(through_model, '_meta')
    except AttributeError as e:
        if "'str' object has no attribute '_meta'" in str(e):
            return "unresolved_string"
        raise

def probe_03_same_app_through_string():
    """PRESERVE: through string reference to same app should continue to work"""
    from django.db import models
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create model with through reference in same app
    class SameAppModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    class ThroughSameAppModel(models.Model):
        test = models.ForeignKey(SameAppModel, on_delete=models.CASCADE)
        other = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    # ManyToManyField with same-app through string
    m2m_field = models.ManyToManyField(
        'test.SameAppModel', 
        through='test.ThroughSameAppModel'
    )
    
    # Check that through is resolved properly
    through_model = m2m_field.remote_field.through
    return isinstance(through_model, type) and hasattr(through_model, '_meta')

def probe_04_through_model_class():
    """PRESERVE: through already being a model class should continue to work"""
    from django.db import models
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create model with through as model class (not string)
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    class ThroughClassModel(models.Model):
        test = models.ForeignKey(TestModel, on_delete=models.CASCADE)
        other = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    # ManyToManyField with through as model class
    m2m_field = models.ManyToManyField(
        'test.TestModel', 
        through=ThroughClassModel
    )
    
    # Check that through is the model class itself
    return m2m_field.remote_field.through is ThroughClassModel

def probe_05_migration_error_scenario():
    """O03: The through attribute must be a model class (with _meta) for cross-app references"""
    from django.db import models
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create the exact scenario from the bug report
    class FonteModel(models.Model):
        nome = models.TextField(unique=True)
        descricao = models.TextField()
        data_inicial = models.DateField()
        data_final = models.DateField(blank=True, null=True)
        variaveis = models.ManyToManyField("variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel")
        
        class Meta:
            app_label = 'fonte'
            db_table = "fontes"
    
    class VariavelModel(models.Model):
        nome = models.TextField(unique=True)
        descricao = models.TextField()
        
        class Meta:
            app_label = 'variavel'
            db_table = 'variaveis'
    
    class FonteVariavelModel(models.Model):
        variavel = models.ForeignKey('variavel.VariavelModel', on_delete=models.CASCADE)
        fonte = models.ForeignKey('fonte.FonteModel', on_delete=models.CASCADE)
        
        class Meta:
            app_label = 'fonte_variavel'
            db_table = 'fontes_variaveis'
    
    # Get the ManyToManyField and check its through attribute
    field = FonteModel._meta.get_field('variaveis')
    through = field.remote_field.through
    
    # Return the type information to distinguish between string and model class
    if isinstance(through, str):
        return "string"
    elif hasattr(through, '_meta'):
        return "model_with_meta"
    else:
        return "other"

def probe_06_schema_editor_through_resolution():
    """O02: create_model should resolve string through before accessing _meta.auto_created"""
    from django.db import models
    from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create test models
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    class ThroughModel(models.Model):
        test = models.ForeignKey(TestModel, on_delete=models.CASCADE)
        other = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'through'
    
    # Create ManyToManyField with cross-app through string
    m2m_field = models.ManyToManyField(
        'test.TestModel', 
        through='through.ThroughModel'
    )
    
    # Simulate what create_model does: access field.remote_field.through._meta.auto_created
    try:
        through_model = m2m_field.remote_field.through
        if isinstance(through_model, str):
            # In original buggy code, this would cause AttributeError
            # In fixed code, this should be resolved to model class
            return "unresolved"
        else:
            # Check if we can access _meta.auto_created
            return hasattr(through_model._meta, 'auto_created')
    except AttributeError as e:
        if "'str' object has no attribute '_meta'" in str(e):
            return "attribute_error"
        raise

def probe_07_m2m_rel_through_type():
    """O01: ManyToManyRel.__init__ should set self.through to resolved model class"""
    from django.db import models
    from django.db.models.fields.reverse_related import ManyToManyRel
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create test models
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    class ThroughModel(models.Model):
        test = models.ForeignKey(TestModel, on_delete=models.CASCADE)
        other = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'through'
    
    # Create ManyToManyField with cross-app through string
    m2m_field = models.ManyToManyField(
        'test.TestModel', 
        through='through.ThroughModel'
    )
    
    # Get the ManyToManyRel instance
    rel = m2m_field.remote_field
    
    # Check the type of rel.through
    return type(rel.through).__name__

def probe_08_cross_app_through_resolution():
    """O03: The through attribute must be a model class for cross-app references"""
    from django.db import models
    
    # Set up minimal Django environment
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            DEBUG=True,
            ALLOWED_HOSTS=[],
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
    django.setup()
    
    # Create the exact cross-app scenario
    class FonteModel(models.Model):
        nome = models.TextField(unique=True)
        
        class Meta:
            app_label = 'fonte'
    
    class VariavelModel(models.Model):
        nome = models.TextField(unique=True)
        
        class Meta:
            app_label = 'variavel'
    
    class FonteVariavelModel(models.Model):
        variavel = models.ForeignKey('variavel.VariavelModel', on_delete=models.CASCADE)
        fonte = models.ForeignKey('fonte.FonteModel', on_delete=models.CASCADE)
        
        class Meta:
            app_label = 'fonte_variavel'
    
    # Create ManyToManyField with cross-app through
    m2m_field = models.ManyToManyField(
        'variavel.VariavelModel', 
        through='fonte_variavel.FonteVariavelModel'
    )
    
    # Check the through attribute
    through = m2m_field.remote_field.through
    if isinstance(through, str):
        return "string_reference"
    elif hasattr(through, '_meta'):
        return "resolved_model"
    else:
        return "unknown"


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
