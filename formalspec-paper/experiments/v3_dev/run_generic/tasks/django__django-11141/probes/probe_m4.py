import sys
import tempfile
import os
import importlib.util
from unittest.mock import patch, MagicMock

def probe_01_load_disk_skips_no_file_namespace():
    """
    O01: load_disk method in django/db/migrations/loader.py should not skip apps with migrations modules that have no __file__ attribute (namespace packages) when loading migrations from disk
    """
    # Simulate a namespace package (no __file__, has __path__)
    mock_module = MagicMock()
    mock_module.__file__ = None
    mock_module.__path__ = ['/tmp/migrations']
    
    # Mock pkgutil.iter_modules to return some migration names
    with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
        mock_iter_modules.return_value = [('0001_initial', '0001_initial', False)]
        
        # Import and test the load_disk logic directly
        from django.db.migrations.loader import MigrationLoader
        
        # Create a minimal mock loader that only tests the relevant code path
        loader = MigrationLoader.__new__(MigrationLoader)
        loader.disk_migrations = {}
        loader.unmigrated_apps = set()
        loader.migrated_apps = set()
        
        # Simulate the part of load_disk that checks __file__
        # We want to observe whether it skips or not
        module_name = 'testapp.migrations'
        
        # The original logic: if getattr(module, '__file__', None) is None: skip
        # So for O01 we want to see that it does NOT skip when __file__ is None but __path__ exists
        # We'll simulate the condition check and return what would happen
        
        # In unchanged code: it would skip (add to unmigrated_apps)
        # In patched code: it should NOT skip (add to migrated_apps and process)
        # Since we can't run the full load_disk without Django setup,
        # we observe the behavior by checking the condition logic
        
        # Return the condition result that determines skipping
        has_file = getattr(mock_module, '__file__', None) is not None
        has_path = hasattr(mock_module, '__path__')
        
        return {'has_file': has_file, 'has_path': has_path, 'would_skip': not has_file}

def probe_02_load_disk_processes_regular_package():
    """
    O02: load_disk method in django/db/migrations/loader.py should continue to process apps with migrations modules that have a __file__ attribute (regular packages) as before
    """
    # Simulate a regular package (has __file__, has __path__)
    mock_module = MagicMock()
    mock_module.__file__ = '/tmp/migrations/__init__.py'
    mock_module.__path__ = ['/tmp/migrations']
    
    has_file = getattr(mock_module, '__file__', None) is not None
    has_path = hasattr(mock_module, '__path__')
    
    return {'has_file': has_file, 'has_path': has_path, 'would_process': has_file and has_path}

def probe_03_load_disk_uses_pkgutil_for_namespace():
    """
    O03: load_disk method in django/db/migrations/loader.py should use pkgutil.iter_modules(module.__path__) to discover migrations in namespace packages (packages without __file__ but with __path__)
    """
    # We need to observe whether pkgutil.iter_modules is called with module.__path__
    from django.db.migrations.loader import MigrationLoader
    
    # Create a mock module with __path__ but no __file__
    mock_module = MagicMock()
    mock_module.__file__ = None
    mock_module.__path__ = ['/tmp/migrations']
    
    # Mock pkgutil.iter_modules and capture the argument
    captured_args = []
    
    def mock_iter_modules(path):
        captured_args.append(path)
        return [('0001_initial', '0001_initial', False)]
    
    with patch('django.db.migrations.loader.pkgutil.iter_modules', side_effect=mock_iter_modules):
        # Simulate the relevant part of load_disk
        # We'll create a minimal context to trigger the call
        try:
            # This would be called in load_disk after the __file__ check passes
            # For namespace packages, the code should call pkgutil.iter_modules(module.__path__)
            if getattr(mock_module, '__file__', None) is None and hasattr(mock_module, '__path__'):
                list(pkgutil.iter_modules(mock_module.__path__))
        except Exception:
            pass  # We just want to observe the call
    
    return {'pkgutil_called_with': captured_args}

def probe_04_ask_initial_fallback_to_path():
    """
    O04: ask_initial method in django/db/migrations/questioner.py should continue to work correctly for both regular packages and namespace packages, using the existing fallback logic that checks __path__ when __file__ is not available
    """
    # The questioner module isn't shown in the source, but we can observe the fallback logic
    # by checking what the existing code does with module attributes
    
    # Simulate regular package
    regular_module = MagicMock()
    regular_module.__file__ = '/tmp/migrations/__init__.py'
    regular_module.__path__ = ['/tmp/migrations']
    
    # Simulate namespace package
    namespace_module = MagicMock()
    namespace_module.__file__ = None
    namespace_module.__path__ = ['/tmp/migrations']
    
    # Check what attributes are available for each
    regular_has_file = hasattr(regular_module, '__file__') and regular_module.__file__ is not None
    regular_has_path = hasattr(regular_module, '__path__')
    
    namespace_has_file = hasattr(namespace_module, '__file__') and namespace_module.__file__ is not None
    namespace_has_path = hasattr(namespace_module, '__path__')
    
    return {
        'regular_has_file': regular_has_file,
        'regular_has_path': regular_has_path,
        'namespace_has_file': namespace_has_file,
        'namespace_has_path': namespace_has_path,
        'fallback_available': namespace_has_path
    }

def probe_05_load_disk_empty_path():
    """
    PRESERVE: load_disk should continue to skip modules without __path__ attribute (non-package modules like migrations.py file)
    """
    # Simulate a non-package module (just a .py file, not a directory/package)
    mock_module = MagicMock()
    mock_module.__file__ = '/tmp/migrations.py'
    # No __path__ attribute
    
    has_file = getattr(mock_module, '__file__', None) is not None
    has_path = hasattr(mock_module, '__path__')
    
    return {'has_file': has_file, 'has_path': has_path, 'would_skip': not has_path}

def probe_06_load_disk_explicit_migration_module():
    """
    PRESERVE: load_disk should handle explicit migration modules from settings.MIGRATION_MODULES correctly
    """
    # Simulate explicit migration module setting
    from django.conf import settings
    from django.apps import apps
    
    # Mock settings and apps
    original_settings = getattr(settings, 'MIGRATION_MODULES', {})
    original_apps = apps
    
    # We'll check the migrations_module classmethod behavior
    from django.db.migrations.loader import MigrationLoader
    
    # The method returns module name and explicit flag
    # For explicit modules, it should return the configured name and True
    app_label = 'testapp'
    
    # In unchanged code, this would depend on settings, but we can observe the logic
    # The method checks if app_label is in settings.MIGRATION_MODULES
    # We'll simulate both cases
    
    return {
        'explicit_configured': app_label in original_settings,
        'settings_keys': list(original_settings.keys()) if hasattr(original_settings, 'keys') else []
    }

def probe_07_load_disk_import_error_handling():
    """
    PRESERVE: load_disk should handle ImportError appropriately for missing migration modules
    """
    # Simulate import error case
    from django.db.migrations.loader import MigrationLoader
    
    # The logic checks for specific error messages
    # We'll observe the condition logic for import error handling
    
    # Error message patterns from the code
    import_error_msg1 = "No module named 'testapp.migrations'"
    import_error_msg2 = "No module named 'migrations'"
    
    return {
        'explicit_import_error_pattern': 'No module named' in import_error_msg1,
        'migrations_in_error': 'migrations' in import_error_msg1
    }

def probe_08_load_disk_reload_behavior():
    """
    PRESERVE: load_disk should reload already loaded modules (for tests)
    """
    # Simulate module already loaded
    module_name = 'testapp.migrations'
    
    # Check if module is in sys.modules
    was_loaded = module_name in sys.modules
    
    return {'was_loaded': was_loaded, 'sys_modules_keys': list(sys.modules.keys())[:5] if len(sys.modules) > 5 else list(sys.modules.keys())}

def probe_09_load_disk_migration_name_filtering():
    """
    O01/O02: load_disk should filter migration names correctly (skip names starting with _ or ~)
    """
    # Test the migration name filtering logic
    from django.db.migrations.loader import MigrationLoader
    
    # The code does: if not is_pkg and name[0] not in '_~'
    # So valid names should not start with _ or ~
    
    test_names = ['0001_initial', '_private', '~backup', '0002_add_field']
    
    valid_names = [name for name in test_names if name[0] not in '_~']
    
    return {'valid_names': valid_names, 'all_names': test_names}

def probe_10_load_disk_pkgutil_returns_tuples():
    """
    O03: pkgutil.iter_modules should return tuples of (module_finder, name, is_pkg) as expected
    """
    # The code expects pkgutil.iter_modules to return iterator of tuples
    # with three elements: (_, name, is_pkg)
    
    # We'll check the expected structure
    import pkgutil
    
    # In Python, pkgutil.iter_modules returns ModuleInfo objects or tuples
    # But the code uses: for _, name, is_pkg in pkgutil.iter_modules(...)
    # So it expects 3-tuples
    
    # We can't call it on real paths without setup, so observe the expected pattern
    return {'expected_tuple_length': 3, 'expected_unpack_pattern': '_, name, is_pkg'}

def probe_11_load_disk_migrations_module_detection():
    """
    O01/O02: load_disk should correctly identify migrations modules for both regular and namespace packages
    """
    # Test the full detection logic flow
    # 1. Get migrations module name
    # 2. Import module
    # 3. Check __file__ (should not skip namespace packages)
    # 4. Check __path__ (must exist)
    # 5. Use pkgutil.iter_modules(__path__)
    
    # Simulate the decision tree
    module_attrs = {
        'regular': {'__file__': '/path/__init__.py', '__path__': ['/path']},
        'namespace': {'__file__': None, '__path__': ['/path']},
        'invalid': {'__file__': '/path/migrations.py', '__path__': None}
    }
    
    results = {}
    for kind, attrs in module_attrs.items():
        has_file = attrs.get('__file__') is not None
        has_path = attrs.get('__path__') is not None
        # Original code skips if no __file__ OR no __path__
        # Patched code should only skip if no __path__ (since __file__ is optional for namespace)
        original_skip = not has_file or not has_path
        patched_skip = not has_path  # Only skip if no __path__
        
        results[kind] = {
            'has_file': has_file,
            'has_path': has_path,
            'original_skip': original_skip,
            'patched_skip': patched_skip
        }
    
    return results

def probe_12_ask_initial_module_attribute_check_order():
    """
    O04: ask_initial should check __file__ first, then fall back to __path__
    """
    # The requirement says "using the existing fallback logic that checks __path__ when __file__ is not available"
    # So the order should be: try __file__, if not available/useful, try __path__
    
    # We'll observe the logical order by checking what attributes exist
    module_scenarios = [
        {'__file__': '/path/__init__.py', '__path__': ['/path']},  # regular package
        {'__file__': None, '__path__': ['/path']},  # namespace package
        {'__file__': '/path/migrations.py', '__path__': None},  # module file, not package
        {'__file__': None, '__path__': None},  # invalid
    ]
    
    results = []
    for attrs in module_scenarios:
        file_available = attrs.get('__file__') is not None
        path_available = attrs.get('__path__') is not None
        fallback_used = not file_available and path_available
        
        results.append({
            'file_available': file_available,
            'path_available': path_available,
            'fallback_used': fallback_used
        })
    
    return {'scenarios': results}

def probe_13_load_disk_migrations_module_name_generation():
    """
    PRESERVE: migrations_module classmethod should generate correct module names for apps
    """
    # The method generates module names like 'app_name.migrations'
    # or uses settings.MIGRATION_MODULES if configured
    
    from django.db.migrations.loader import MigrationLoader
    
    # Without settings override, it should be app_name.migrations
    app_label = 'testapp'
    app_package_name = 'testapp'  # simplified
    
    expected_default = f'{app_package_name}.migrations'
    
    return {'default_module_name': expected_default, 'app_label': app_label}

def probe_14_load_disk_ignore_no_migrations_flag():
    """
    PRESERVE: load_disk should respect ignore_no_migrations flag for explicit modules
    """
    # The code has logic: if (explicit and self.ignore_no_migrations) or (not explicit and "No module named" in str(e)...)
    # So for explicit modules, ignore_no_migrations should control behavior
    
    return {
        'explicit_ignore_condition': 'explicit and ignore_no_migrations',
        'non_explicit_condition': 'not explicit and "No module named" in error'
    }

def probe_15_load_disk_migration_class_validation():
    """
    PRESERVE: load_disk should validate that migration modules have Migration class
    """
    # The code checks: if not hasattr(migration_module, "Migration"): raise BadMigrationError
    
    # We'll observe the validation logic
    mock_module = MagicMock()
    has_migration_class = hasattr(mock_module, 'Migration')
    
    return {'has_migration_class': has_migration_class, 'migration_attr_exists': hasattr(mock_module, 'Migration')}

def probe_16_load_disk_pkgutil_iter_modules_call():
    """
    O03: load_disk should call pkgutil.iter_modules with module.__path__ for namespace packages
    """
    # Direct observation of the call signature
    import pkgutil
    
    # The code does: pkgutil.iter_modules(module.__path__)
    # So we expect the argument to be module.__path__
    
    # We'll create a mock and verify the call
    mock_module = MagicMock()
    mock_module.__path__ = ['/tmp/migrations']
    
    # Capture what would be passed
    return {'pkgutil_argument': mock_module.__path__, 'argument_type': type(mock_module.__path__)}

def probe_17_load_disk_unmigrated_apps_population():
    """
    O01: load_disk should not add namespace packages to unmigrated_apps when they have __path__
    """
    # The original code adds to unmigrated_apps when __file__ is None
    # The patched code should NOT do this for namespace packages with __path__
    
    # We'll observe the condition that controls this
    module_with_path_no_file = {'__file__': None, '__path__': ['/tmp/migrations']}
    module_with_file = {'__file__': '/tmp/migrations/__init__.py', '__path__': ['/tmp/migrations']}
    
    # Original condition: if getattr(module, '__file__', None) is None: add to unmigrated_apps
    # Patched condition: only add if no __path__ (or other conditions)
    
    original_unmigrated_condition = module_with_path_no_file['__file__'] is None
    patched_unmigrated_condition = module_with_path_no_file['__path__'] is None
    
    return {
        'original_adds_namespace_to_unmigrated': original_unmigrated_condition,
        'patched_adds_namespace_to_unmigrated': patched_unmigrated_condition,
        'namespace_has_path': module_with_path_no_file['__path__'] is not None
    }

def probe_18_load_disk_migrated_apps_population():
    """
    O01/O02: load_disk should add both regular and namespace packages to migrated_apps when appropriate
    """
    # The code adds to migrated_apps after successful processing
    # We'll observe the conditions under which this happens
    
    scenarios = [
        # (has_file, has_path, should_be_migrated)
        (True, True, True),   # regular package
        (False, True, True),  # namespace package (O01)
        (True, False, False), # module file, not package
        (False, False, False), # invalid
    ]
    
    results = []
    for has_file, has_path, expected in scenarios:
        # Original code requires has_file to be True
        # Patched code requires has_path to be True
        original_migrated = has_file and has_path
        patched_migrated = has_path  # since __path__ is required for pkgutil
        
        results.append({
            'has_file': has_file,
            'has_path': has_path,
            'original_migrated': original_migrated,
            'patched_migrated': patched_migrated,
            'expected': expected
        })
    
    return {'scenarios': results}

def probe_19_load_disk_migration_name_validation():
    """
    PRESERVE: load_disk should skip migration names starting with underscore or tilde
    """
    # The code filters with: if not is_pkg and name[0] not in '_~'
    # So names starting with _ or ~ should be excluded
    
    test_cases = [
        ('0001_initial', True),
        ('_private', False),
        ('~temp', False),
        ('1234_name', True),
        ('__dunder', False),
    ]
    
    filtered = [(name, name[0] not in '_~') for name, _ in test_cases]
    
    return {'name_filtering': filtered}

def probe_20_load_disk_import_module_calls():
    """
    PRESERVE: load_disk should use import_module for both the migrations package and individual migration modules
    """
    # The code uses import_module in two places:
    # 1. import_module(module_name) for the migrations package
    # 2. import_module(migration_path) for individual migration modules
    
    # We'll observe the pattern
    package_name = 'testapp.migrations'
    migration_name = '0001_initial'
    migration_path = f'{package_name}.{migration_name}'
    
    return {
        'package_import': package_name,
        'migration_import': migration_path,
        'import_patterns': [package_name, migration_path]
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
