import os
import sys
import tempfile
import shutil
from importlib import import_module
from unittest.mock import patch

def probe_01_namespace_package_no_init_file():
    """
    O01: load_disk should not skip apps with migrations modules that have no __file__ attribute (namespace packages)
    Simulate a Django app with migrations directory as namespace package (no __init__.py)
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as namespace package (NO __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Create a migration file
        migration_file = os.path.join(migrations_dir, '0001_initial.py')
        with open(migration_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = []
''')
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            # Import django setup
            django.setup()
            
            # Import and use MigrationLoader
            from django.db.migrations.loader import MigrationLoader
            from django.db import connection
            
            # Create loader - this will call load_disk internally
            loader = MigrationLoader(connection, ignore_no_migrations=True)
            
            # Check if the app is considered migrated (should be True for namespace package)
            return 'testapp' in loader.migrated_apps
        finally:
            sys.path[:] = original_sys_path

def probe_02_regular_package_with_init_file():
    """
    O02: load_disk should continue to process apps with migrations modules that have a __file__ attribute (regular packages)
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as regular package (WITH __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Create __init__.py in migrations
        with open(os.path.join(migrations_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create a migration file
        migration_file = os.path.join(migrations_dir, '0001_initial.py')
        with open(migration_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = []
''')
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            django.setup()
            
            # Import and use MigrationLoader
            from django.db.migrations.loader import MigrationLoader
            from django.db import connection
            
            # Create loader - this will call load_disk internally
            loader = MigrationLoader(connection, ignore_no_migrations=True)
            
            # Check if the app is considered migrated (should be True for regular package)
            return 'testapp' in loader.migrated_apps
        finally:
            sys.path[:] = original_sys_path

def probe_03_pkgutil_iter_modules_used_for_namespace():
    """
    O03: load_disk should use pkgutil.iter_modules(module.__path__) to discover migrations in namespace packages
    We verify this by checking that migrations are loaded from namespace package
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as namespace package (NO __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Create two migration files
        migration1_file = os.path.join(migrations_dir, '0001_initial.py')
        with open(migration1_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = []
''')
        
        migration2_file = os.path.join(migrations_dir, '0002_add_field.py')
        with open(migration2_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [('testapp', '0001_initial')]
    operations = []
''')
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            django.setup()
            
            # Import and use MigrationLoader
            from django.db.migrations.loader import MigrationLoader
            from django.db import connection
            
            # Create loader - this will call load_disk internally
            loader = MigrationLoader(connection, ignore_no_migrations=True)
            
            # Check if both migrations are loaded (should be 2 for namespace package)
            testapp_migrations = [k for k in loader.disk_migrations.keys() if k[0] == 'testapp']
            return len(testapp_migrations)
        finally:
            sys.path[:] = original_sys_path

def probe_04_ask_initial_works_for_namespace():
    """
    O04: ask_initial method in django/db/migrations/questioner.py should continue to work correctly for both regular packages and namespace packages
    Test by importing and calling the questioner's ask_initial method with a namespace package module
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as namespace package (NO __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            django.setup()
            
            # Import the questioner and create a mock module that simulates namespace package
            from django.db.migrations.questioner import InteractiveMigrationQuestioner
            from importlib import import_module
            
            # Create a fake module that has __path__ but no __file__
            import types
            fake_module = types.ModuleType('testapp.migrations')
            fake_module.__path__ = [migrations_dir]
            # Don't set __file__ to simulate namespace package
            
            # Try to call the logic that would be used in ask_initial
            # The questioner uses module_has_submodule which checks __path__ when __file__ is missing
            from django.utils.module_loading import module_has_submodule
            has_submodule = module_has_submodule(fake_module, '0001_initial')
            
            return has_submodule
        finally:
            sys.path[:] = original_sys_path

def probe_05_regular_package_still_works():
    """
    PRESERVE: load_disk should continue to process apps with migrations modules that have a __file__ attribute (regular packages) as before
    """
    # Same as probe_02 but verifying it still works (same behavior)
    return probe_02_regular_package_with_init_file()

def probe_06_namespace_package_detection():
    """
    O01: Verify that namespace package detection works by checking module attributes
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as namespace package (NO __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Create a migration file
        migration_file = os.path.join(migrations_dir, '0001_initial.py')
        with open(migration_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = []
''')
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            django.setup()
            
            # Import the migrations module and check its attributes
            from django.apps import apps
            app_config = apps.get_app_config('testapp')
            migrations_module_name = app_config.name + '.migrations'
            
            # Import the module
            migrations_module = import_module(migrations_module_name)
            
            # Check if it's a namespace package (no __file__ but has __path__)
            has_file = hasattr(migrations_module, '__file__') and migrations_module.__file__ is not None
            has_path = hasattr(migrations_module, '__path__') and bool(migrations_module.__path__)
            
            return {'has_file': has_file, 'has_path': has_path}
        finally:
            sys.path[:] = original_sys_path

def probe_07_migrations_loaded_from_namespace():
    """
    O01: Verify migrations are actually loaded from namespace package (not skipped)
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as namespace package (NO __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Create a migration file
        migration_file = os.path.join(migrations_dir, '0001_initial.py')
        with open(migration_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = []
''')
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            django.setup()
            
            # Import and use MigrationLoader
            from django.db.migrations.loader import MigrationLoader
            from django.db import connection
            
            # Create loader
            loader = MigrationLoader(connection, ignore_no_migrations=True)
            
            # Check if migrations are loaded for testapp
            testapp_migrations = [k for k in loader.disk_migrations.keys() if k[0] == 'testapp']
            return len(testapp_migrations) > 0
        finally:
            sys.path[:] = original_sys_path

def probe_08_unmigrated_apps_excludes_namespace():
    """
    O01: Verify that namespace packages with migrations are NOT added to unmigrated_apps
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create basic Django settings
        settings_path = os.path.join(tmpdir, 'settings.py')
        with open(settings_path, 'w') as f:
            f.write('''
import os
SECRET_KEY = 'test-key'
DEBUG = True
INSTALLED_APPS = ['testapp']
ROOT_URLCONF = 'testapp.urls'
ALLOWED_HOSTS = ['localhost']
''')
        
        # Create test app directory
        app_dir = os.path.join(tmpdir, 'testapp')
        os.makedirs(app_dir)
        
        # Create app __init__.py
        with open(os.path.join(app_dir, '__init__.py'), 'w') as f:
            f.write('')
        
        # Create migrations directory as namespace package (NO __init__.py)
        migrations_dir = os.path.join(app_dir, 'migrations')
        os.makedirs(migrations_dir)
        
        # Create a migration file
        migration_file = os.path.join(migrations_dir, '0001_initial.py')
        with open(migration_file, 'w') as f:
            f.write('''
from django.db import migrations

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = []
''')
        
        # Add tmpdir to Python path and configure Django
        original_sys_path = sys.path.copy()
        sys.path.insert(0, tmpdir)
        try:
            import django
            from django.conf import settings
            if not settings.configured:
                settings.configure(
                    SECRET_KEY='test-key',
                    DEBUG=True,
                    INSTALLED_APPS=['testapp'],
                    ROOT_URLCONF='testapp.urls',
                    ALLOWED_HOSTS=['localhost'],
                    DATABASES={
                        'default': {
                            'ENGINE': 'django.db.backends.sqlite3',
                            'NAME': ':memory:',
                        }
                    }
                )
            
            django.setup()
            
            # Import and use MigrationLoader
            from django.db.migrations.loader import MigrationLoader
            from django.db import connection
            
            # Create loader
            loader = MigrationLoader(connection, ignore_no_migrations=True)
            
            # Check if testapp is in unmigrated_apps (should be False for namespace package with migrations)
            return 'testapp' not in loader.unmigrated_apps
        finally:
            sys.path[:] = original_sys_path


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
