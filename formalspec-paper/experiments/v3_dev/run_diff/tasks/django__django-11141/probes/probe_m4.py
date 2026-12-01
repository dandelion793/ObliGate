import sys
import tempfile
import os
from importlib import import_module
from unittest.mock import patch, MagicMock

def probe_01_namespace_package_no_file():
    """
    O01: load_disk should not skip apps with migrations modules that have no __file__ attribute (namespace packages)
    O01 [A vs B vs C vs D]: All patches remove the __file__ check, but unchanged code skips namespace packages.
    This probe creates a mock namespace package (no __file__) and verifies it's processed as migrated.
    """
    # Create a temporary namespace package structure: tmp/mypkg/__init__.py (empty) and tmp/mypkg/migrations/
    # But we'll simulate by mocking the module to have no __file__ but have __path__
    original_modules = sys.modules.copy()
    
    try:
        # Create mock namespace package
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/mypkg/migrations']
        mock_module.__file__ = None  # This is the key for namespace packages
        
        # Mock app config
        mock_app_config = MagicMock()
        mock_app_config.label = 'mypkg'
        mock_app_config.name = 'mypkg'
        mock_app_config.module = MagicMock()
        
        # Mock apps.get_app_configs() to return our mock app
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            # Mock settings.MIGRATION_MODULES to point to our module
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    # Mock import_module to return our mock module
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        # Mock pkgutil.iter_modules to return some migration names
                        with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
                            mock_iter_modules.return_value = [('loader', '0001_initial', False)]
                            
                            # Import and run load_disk
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            # Observe whether mypkg is in migrated_apps (should be for patched versions, not for unchanged)
                            return {
                                'migrated_apps': list(loader.migrated_apps),
                                'unmigrated_apps': list(loader.unmigrated_apps),
                                'has_mypkg_in_migrated': 'mypkg' in loader.migrated_apps,
                                'has_mypkg_in_unmigrated': 'mypkg' in loader.unmigrated_apps
                            }
    finally:
        # Restore modules
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_02_regular_package_with_file():
    """
    O02: load_disk should continue to process apps with migrations modules that have a __file__ attribute
    PRESERVE: This tests existing behavior for regular packages - should work identically in all cases
    """
    original_modules = sys.modules.copy()
    
    try:
        # Create mock regular package (with __file__)
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/mypkg/migrations']
        mock_module.__file__ = '/tmp/mypkg/migrations/__init__.py'
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'regularpkg'
        mock_app_config.name = 'regularpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
                            mock_iter_modules.return_value = [('loader', '0001_initial', False)]
                            
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            return {
                                'migrated_apps': list(loader.migrated_apps),
                                'unmigrated_apps': list(loader.unmigrated_apps),
                                'has_regularpkg_in_migrated': 'regularpkg' in loader.migrated_apps,
                                'has_regularpkg_in_unmigrated': 'regularpkg' in loader.unmigrated_apps
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_03_pkgutil_used_for_namespace():
    """
    O03: load_disk should use pkgutil.iter_modules(module.__path__) to discover migrations in namespace packages
    O03 [C]: Patch C adds additional logic that might affect this, but the core requirement is that
    pkgutil.iter_modules is called with module.__path__ for namespace packages.
    This probe verifies the call is made with __path__ when __file__ is None.
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/ns/migrations']
        mock_module.__file__ = None
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'nspkg'
        mock_app_config.name = 'nspkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        # Track if pkgutil.iter_modules was called with __path__
                        iter_modules_calls = []
                        
                        def capture_iter_modules(path, *args, **kwargs):
                            iter_modules_calls.append(('path', path))
                            return [('loader', '0001_initial', False)]
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules', side_effect=capture_iter_modules):
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            try:
                                loader.load_disk()
                            except Exception:
                                pass  # We just want to see the call pattern
                            
                            return {
                                'iter_modules_calls': iter_modules_calls,
                                'calls_with_path': [call for call in iter_modules_calls if call[0] == 'path'],
                                'path_used': iter_modules_calls[0][1] if iter_modules_calls else None
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_04_ask_initial_fallback_logic():
    """
    O04: ask_initial method should continue to work correctly for both regular and namespace packages,
    using existing fallback logic that checks __path__ when __file__ is not available
    O04 [A vs B vs C vs D]: All patches remove the __file__ check in load_disk, but ask_initial logic
    is in questioner.py which isn't patched. This tests the fallback behavior exists and works.
    """
    # Since questioner.py isn't shown in the diff, we test the documented fallback behavior
    # by checking if the module_has_submodule utility (which uses __path__ fallback) works
    
    # Mock a module with __path__ but no __file__
    mock_module = MagicMock()
    mock_module.__path__ = ['/tmp/test/migrations']
    mock_module.__file__ = None
    
    # Test module_has_submodule function from utils/module_loading.py
    from django.utils.module_loading import module_has_submodule
    
    # This should work for namespace packages via __path__ fallback
    result = module_has_submodule(mock_module, '0001_initial')
    
    return {
        'module_has_submodule_result': result,
        'mock_module_has_path': hasattr(mock_module, '__path__'),
        'mock_module_has_no_file': getattr(mock_module, '__file__', 'present') is None
    }


def probe_05_empty_migrations_directory():
    """
    O01 [C]: Patch C adds logic to check if migration_names is empty and mark as unmigrated.
    This tests behavior when namespace package has empty migrations directory.
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/empty/migrations']
        mock_module.__file__ = None
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'emptypkg'
        mock_app_config.name = 'emptypkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
                            # Return empty list for empty directory
                            mock_iter_modules.return_value = []
                            
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            return {
                                'emptypkg_in_migrated': 'emptypkg' in loader.migrated_apps,
                                'emptypkg_in_unmigrated': 'emptypkg' in loader.unmigrated_apps,
                                'migration_names_count': 0
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_06_non_package_module():
    """
    PRESERVE: Module is not a package (e.g., migrations.py file instead of directory)
    Should still be marked as unmigrated in all versions
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__file__ = '/tmp/mypkg/migrations.py'
        # No __path__ attribute
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'nonpkg'
        mock_app_config.name = 'nonpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        from django.db.migrations.loader import MigrationLoader
                        loader = MigrationLoader(connection=MagicMock())
                        loader.load_disk()
                        
                        return {
                            'nonpkg_in_migrated': 'nonpkg' in loader.migrated_apps,
                            'nonpkg_in_unmigrated': 'nonpkg' in loader.unmigrated_apps,
                            'nonpkg_has_path': hasattr(mock_module, '__path__')
                        }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_07_explicit_migration_module_setting():
    """
    PRESERVE: Test behavior when MIGRATION_MODULES is explicitly set
    Should work the same in all versions
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/explicit/migrations']
        mock_module.__file__ = '/tmp/explicit/migrations/__init__.py'
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'explicitpkg'
        mock_app_config.name = 'explicitpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            # Set explicit migration module
            with patch('django.conf.settings.MIGRATION_MODULES', {'explicitpkg': 'custom.migrations'}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
                            mock_iter_modules.return_value = [('loader', '0001_initial', False)]
                            
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            return {
                                'explicitpkg_in_migrated': 'explicitpkg' in loader.migrated_apps,
                                'explicitpkg_in_unmigrated': 'explicitpkg' in loader.unmigrated_apps,
                                'explicit_setting_used': True
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_08_import_error_handling():
    """
    PRESERVE: Test ImportError handling for missing migrations module
    Should work the same in all versions
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_app_config = MagicMock()
        mock_app_config.label = 'brokenpkg'
        mock_app_config.name = 'brokenpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.side_effect = ImportError("No module named 'brokenpkg.migrations'")
                        
                        from django.db.migrations.loader import MigrationLoader
                        loader = MigrationLoader(connection=MagicMock(), ignore_no_migrations=True)
                        loader.load_disk()
                        
                        return {
                            'brokenpkg_in_migrated': 'brokenpkg' in loader.migrated_apps,
                            'brokenpkg_in_unmigrated': 'brokenpkg' in loader.unmigrated_apps,
                            'ignore_no_migrations_used': True
                        }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_09_namespace_with_multiple_paths():
    """
    O01 [C]: Patch C adds logic that might interact differently with namespace packages
    that have multiple __path__ entries (split namespace packages)
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/ns1/migrations', '/tmp/ns2/migrations']
        mock_module.__file__ = None
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'splitns'
        mock_app_config.name = 'splitns'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
                            # Simulate finding migrations in first path
                            mock_iter_modules.return_value = [('loader', '0001_initial', False)]
                            
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            return {
                                'splitns_in_migrated': 'splitns' in loader.migrated_apps,
                                'splitns_in_unmigrated': 'splitns' in loader.unmigrated_apps,
                                'path_length': len(mock_module.__path__)
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_10_reload_behavior():
    """
    PRESERVE: Test that reload is only called when module was already loaded
    Should work the same in all versions
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/reload/migrations']
        mock_module.__file__ = '/tmp/reload/migrations/__init__.py'
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'reloadpkg'
        mock_app_config.name = 'reloadpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        # Simulate module was already loaded
                        with patch('django.db.migrations.loader.reload') as mock_reload:
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            return {
                                'reload_called': mock_reload.called,
                                'was_loaded_flag': True
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_11_migrations_module_detection():
    """
    O03 [A vs B vs C vs D]: All patches remove the __file__ check, but we need to verify
    that pkgutil.iter_modules is actually called for namespace packages in load_disk
    """
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/detect/migrations']
        mock_module.__file__ = None
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'detectpkg'
        mock_app_config.name = 'detectpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        # Capture iter_modules calls
                        iter_calls = []
                        
                        def track_iter_modules(path, *args, **kwargs):
                            iter_calls.append(('path', path))
                            return [('loader', '0001_initial', False)]
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules', side_effect=track_iter_modules):
                            from django.db.migrations.loader import MigrationLoader
                            loader = MigrationLoader(connection=MagicMock())
                            loader.load_disk()
                            
                            return {
                                'iter_modules_called': len(iter_calls) > 0,
                                'iter_modules_path': iter_calls[0][1] if iter_calls else None,
                                'namespace_handled': mock_module.__file__ is None
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


def probe_12_migrate_command_integration():
    """
    O01 [A vs B vs C vs D]: Test end-to-end behavior through migrate command
    This probes whether the migrate command can process namespace packages
    """
    # Since we can't easily run the full migrate command in a test, we simulate
    # the key part: MigrationExecutor(loader) where loader.load_disk() is called
    
    original_modules = sys.modules.copy()
    
    try:
        mock_module = MagicMock()
        mock_module.__path__ = ['/tmp/cmd/migrations']
        mock_module.__file__ = None
        
        mock_app_config = MagicMock()
        mock_app_config.label = 'cmdpkg'
        mock_app_config.name = 'cmdpkg'
        mock_app_config.module = MagicMock()
        
        with patch('django.apps.apps.get_app_configs') as mock_get_app_configs:
            mock_get_app_configs.return_value = [mock_app_config]
            
            with patch('django.conf.settings.MIGRATION_MODULES', {}):
                with patch('django.db.migrations.loader.apps.get_app_config') as mock_get_app_config:
                    mock_get_app_config.return_value = mock_app_config
                    
                    with patch('django.db.migrations.loader.import_module') as mock_import_module:
                        mock_import_module.return_value = mock_module
                        
                        with patch('django.db.migrations.loader.pkgutil.iter_modules') as mock_iter_modules:
                            mock_iter_modules.return_value = [('loader', '0001_initial', False)]
                            
                            # Import and create executor
                            from django.db.migrations.executor import MigrationExecutor
                            from django.db import connections
                            
                            # Mock connection
                            mock_connection = MagicMock()
                            mock_connection.alias = 'default'
                            
                            # Create executor which will call loader.load_disk()
                            executor = MigrationExecutor(mock_connection)
                            
                            return {
                                'executor_created': True,
                                'loader_built_graph': hasattr(executor.loader, 'graph'),
                                'cmdpkg_in_migrated': 'cmdpkg' in getattr(executor.loader, 'migrated_apps', set())
                            }
    finally:
        sys.modules.clear()
        sys.modules.update(original_modules)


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
