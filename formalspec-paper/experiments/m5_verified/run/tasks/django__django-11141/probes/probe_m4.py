import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_namespace_package_detection():
    """
    O01: Detect namespace packages (without __file__) as valid migrations packages
    Checks that module_has_submodule returns True for namespace packages when __file__ is None
    """
    from django.utils.module_loading import module_has_submodule
    
    # Create a mock namespace package (no __file__, has __path__)
    mock_package = MagicMock()
    mock_package.__name__ = 'testapp.migrations'
    mock_package.__path__ = ['/path/to/migrations']
    mock_package.__file__ = None
    
    # This should not raise and should return True if pkgutil-based detection works
    result = module_has_submodule(mock_package, '0001_initial')
    return result

def probe_02_migrations_module_without_init():
    """
    O02: Allow migrations directories without __init__.py files
    Tests MigrationLoader.migrations_module() behavior for app with namespace migrations
    """
    from django.db.migrations.loader import MigrationLoader
    
    # Mock settings and apps to simulate an app with namespace migrations
    mock_settings = MagicMock()
    mock_settings.MIGRATION_MODULES = {}
    
    # Mock apps.get_app_config().name to return a package name
    mock_app_config = MagicMock()
    mock_app_config.name = 'testapp'
    mock_app_config.label = 'testapp'
    
    # Mock apps.get_app_configs() to return our mock app
    import django.apps
    original_get_app_configs = django.apps.apps.get_app_configs
    django.apps.apps.get_app_configs = lambda: [mock_app_config]
    
    try:
        # Test migrations_module method
        module_name, explicit = MigrationLoader.migrations_module('testapp')
        return {'module_name': module_name, 'explicit': explicit}
    finally:
        django.apps.apps.get_app_configs = original_get_app_configs

def probe_03_loader_handles_none_file():
    """
    O03: Remove __file__ attribute check in MigrationLoader.load_disk()
    Verifies that loader does not reject modules with __file__ == None
    """
    from django.db.migrations.loader import MigrationLoader
    from django.conf import settings
    
    # Mock a module with no __file__ but with __path__
    mock_module = MagicMock()
    mock_module.__file__ = None
    mock_module.__path__ = ['/fake/path']
    
    # Mock import_module to return our mock module
    with patch('django.db.migrations.loader.import_module') as mock_import:
        mock_import.return_value = mock_module
        
        # Mock sys.modules to avoid real imports
        with patch('django.db.migrations.loader.sys') as mock_sys:
            mock_sys.modules = {}
            
            # Mock apps.get_app_configs() to return an app config
            mock_app_config = MagicMock()
            mock_app_config.label = 'testapp'
            mock_app_config.name = 'testapp'
            
            import django.apps
            original_get_app_configs = django.apps.apps.get_app_configs
            django.apps.apps.get_app_configs = lambda: [mock_app_config]
            
            try:
                # Create loader and call load_disk - this should not add to unmigrated_apps
                # due to __file__ check failure
                loader = MigrationLoader(connection=MagicMock())
                loader.unmigrated_apps = set()
                loader.migrated_apps = set()
                
                # Mock the migrations_module method to return our module name
                with patch.object(MigrationLoader, 'migrations_module') as mock_mig_mod:
                    mock_mig_mod.return_value = ('testapp.migrations', False)
                    
                    # Call load_disk - this will trigger the __file__ check logic
                    loader.load_disk()
                    
                    # Check if testapp was added to unmigrated_apps due to __file__ check
                    # If the fix is applied, it should be in migrated_apps instead
                    return {
                        'unmigrated_apps': list(loader.unmigrated_apps),
                        'migrated_apps': list(loader.migrated_apps),
                        'has_file_attr': hasattr(mock_module, '__file__'),
                        'file_is_none': mock_module.__file__ is None
                    }
            finally:
                django.apps.apps.get_app_configs = original_get_app_configs

def probe_04_pkgutil_iter_modules_used():
    """
    O04: Migration file discovery uses pkgutil.iter_modules() instead of filesystem access
    Confirms that pkgutil.iter_modules is called with module.__path__ for namespace packages
    """
    import pkgutil
    from django.db.migrations.loader import MigrationLoader
    
    # Mock a namespace module
    mock_module = MagicMock()
    mock_module.__file__ = None
    mock_module.__path__ = ['/fake/migrations/path']
    
    # Mock pkgutil.iter_modules to capture usage
    captured_args = []
    original_iter_modules = pkgutil.iter_modules
    
    def mock_iter_modules(path, prefix=''):
        captured_args.append({'path': path, 'prefix': prefix})
        # Return some fake migrations
        return [('loader', '0001_initial', False), ('loader', '0002_add_field', False)]
    
    pkgutil.iter_modules = mock_iter_modules
    
    try:
        # Mock import_module to return our mock module
        with patch('django.db.migrations.loader.import_module') as mock_import:
            mock_import.return_value = mock_module
            
            # Mock apps.get_app_configs()
            mock_app_config = MagicMock()
            mock_app_config.label = 'testapp'
            mock_app_config.name = 'testapp'
            
            import django.apps
            original_get_app_configs = django.apps.apps.get_app_configs
            django.apps.apps.get_app_configs = lambda: [mock_app_config]
            
            try:
                loader = MigrationLoader(connection=MagicMock())
                loader.unmigrated_apps = set()
                loader.migrated_apps = set()
                
                with patch.object(MigrationLoader, 'migrations_module') as mock_mig_mod:
                    mock_mig_mod.return_value = ('testapp.migrations', False)
                    
                    # This should trigger pkgutil.iter_modules call
                    loader.load_disk()
                    
                    return {
                        'pkgutil_called': len(captured_args) > 0,
                        'captured_args': captured_args,
                        'migration_count': len(loader.disk_migrations) if hasattr(loader, 'disk_migrations') else 0
                    }
            finally:
                django.apps.apps.get_app_configs = original_get_app_configs
    finally:
        pkgutil.iter_modules = original_iter_modules

def probe_05_migrate_command_accepts_namespace():
    """
    O05: migrate command works on namespace packages (implicit or otherwise)
    Tests the full migrate command flow with a namespace package scenario
    """
    from django.core.management.commands.migrate import Command
    from django.db.migrations.loader import MigrationLoader
    
    # Mock the loader to simulate namespace package behavior
    mock_loader = MagicMock()
    mock_loader.migrated_apps = {'testapp'}
    mock_loader.unmigrated_apps = set()
    mock_loader.disk_migrations = {}
    mock_loader.graph.leaf_nodes.return_value = [('testapp', '0001_initial')]
    
    # Mock MigrationExecutor to return our mock loader
    mock_executor = MagicMock()
    mock_executor.loader = mock_loader
    mock_executor.migration_plan.return_value = []
    
    # Mock connection
    mock_connection = MagicMock()
    
    # Patch the executor creation
    with patch('django.core.management.commands.migrate.MigrationExecutor') as mock_executor_class:
        mock_executor_class.return_value = mock_executor
        
        # Mock the loader's __init__ to avoid real database calls
        with patch('django.db.migrations.loader.MigrationLoader.__init__') as mock_loader_init:
            mock_loader_init.return_value = None
            
            # Create command and handle with minimal options
            cmd = Command()
            
            # Capture stdout
            old_stdout = sys.stdout
            captured_output = io.StringIO()
            sys.stdout = captured_output
            
            try:
                # This should not raise an exception about __file__ missing
                cmd.handle(app_label=None, migration_name=None, database='default', 
                          interactive=False, verbosity=0, fake=False, fake_initial=False,
                          plan=False, run_syncdb=False)
                
                output = captured_output.getvalue()
                return {
                    'success': True,
                    'output_length': len(output),
                    'has_error': 'AttributeError' in output or '__file__' in output
                }
            except Exception as e:
                return {
                    'success': False,
                    'exception_type': type(e).__name__,
                    'exception_str': str(e)
                }
            finally:
                sys.stdout = old_stdout

def probe_06_module_has_submodule_with_namespace():
    """
    PRESERVE: module_has_submodule works correctly for namespace packages
    Ensures existing behavior is preserved while supporting namespace packages
    """
    from django.utils.module_loading import module_has_submodule
    
    # Mock a proper namespace package (no __file__, has __path__)
    mock_package = MagicMock()
    mock_package.__name__ = 'testapp.migrations'
    mock_package.__path__ = ['/fake/path']
    mock_package.__file__ = None
    
    # This should work with importlib.util.find_spec for namespace packages
    result = module_has_submodule(mock_package, '0001_initial')
    return result

def probe_07_loader_detects_conflicts_with_namespace():
    """
    PRESERVE: detect_conflicts works correctly with namespace packages
    Ensures conflict detection logic remains intact
    """
    from django.db.migrations.loader import MigrationLoader
    
    # Mock loader with some migrations
    mock_loader = MigrationLoader(connection=MagicMock(), load=False)
    mock_loader.graph = MagicMock()
    mock_loader.graph.leaf_nodes.return_value = [('testapp', '0001_initial'), ('testapp', '0002_second')]
    
    conflicts = mock_loader.detect_conflicts()
    return {'conflicts': conflicts, 'has_testapp_conflict': 'testapp' in conflicts}

def probe_08_loader_build_graph_with_namespace():
    """
    PRESERVE: build_graph works correctly with namespace packages
    Ensures graph building logic remains intact
    """
    from django.db.migrations.loader import MigrationLoader
    
    # Mock loader with minimal setup
    mock_loader = MigrationLoader(connection=MagicMock(), load=False)
    mock_loader.disk_migrations = {}
    mock_loader.unmigrated_apps = set()
    mock_loader.migrated_apps = {'testapp'}
    
    # Mock graph
    mock_loader.graph = MagicMock()
    mock_loader.graph.nodes = {}
    
    try:
        mock_loader.build_graph()
        return {'graph_built': True, 'graph_nodes_count': len(mock_loader.graph.nodes)}
    except Exception as e:
        return {'graph_built': False, 'exception': type(e).__name__}

def probe_09_migrate_command_plan_output():
    """
    PRESERVE: --plan option produces correct output format
    Ensures plan functionality remains unchanged
    """
    from django.core.management.commands.migrate import Command
    
    cmd = Command()
    
    # Mock executor and loader for plan mode
    mock_executor = MagicMock()
    mock_executor.loader.graph.leaf_nodes.return_value = [('auth', '0001_initial')]
    mock_executor.migration_plan.return_value = []
    
    with patch('django.core.management.commands.migrate.MigrationExecutor') as mock_executor_class:
        mock_executor_class.return_value = mock_executor
        
        # Capture output
        old_stdout = sys.stdout
        captured_output = io.StringIO()
        sys.stdout = captured_output
        
        try:
            cmd.handle(plan=True, database='default', interactive=False, verbosity=1)
            output = captured_output.getvalue()
            return {
                'plan_output_contains': 'Planned operations:' in output,
                'output_length': len(output),
                'has_no_planned': 'No planned migration operations.' in output
            }
        finally:
            sys.stdout = old_stdout

def probe_10_loader_applied_migrations():
    """
    PRESERVE: applied_migrations retrieval works correctly
    Ensures database interaction for applied migrations remains intact
    """
    from django.db.migrations.loader import MigrationLoader
    from django.db.migrations.recorder import MigrationRecorder
    
    # Mock connection and recorder
    mock_connection = MagicMock()
    mock_recorder = MagicMock()
    mock_recorder.applied_migrations.return_value = {}
    
    with patch('django.db.migrations.loader.MigrationRecorder') as mock_recorder_class:
        mock_recorder_class.return_value = mock_recorder
        
        loader = MigrationLoader(connection=mock_connection, load=False)
        loader.applied_migrations = {}
        
        # This should not break with namespace package changes
        try:
            loader.build_graph()
            return {'applied_migrations_loaded': True}
        except Exception as e:
            return {'applied_migrations_loaded': False, 'exception': type(e).__name__}

def probe_11_migrate_command_syncdb():
    """
    PRESERVE: run_syncdb functionality remains intact
    Ensures syncdb-style operation continues to work
    """
    from django.core.management.commands.migrate import Command
    
    cmd = Command()
    
    # Mock sync_apps method
    with patch.object(Command, 'sync_apps') as mock_sync_apps:
        mock_sync_apps.return_value = None
        
        try:
            cmd.handle(run_syncdb=True, database='default', interactive=False, verbosity=0)
            return {'syncdb_called': mock_sync_apps.called}
        except Exception as e:
            return {'syncdb_called': False, 'exception': type(e).__name__}

def probe_12_loader_check_consistent_history():
    """
    PRESERVE: check_consistent_history validation remains intact
    Ensures consistency checking logic is preserved
    """
    from django.db.migrations.loader import MigrationLoader
    
    mock_loader = MigrationLoader(connection=MagicMock(), load=False)
    mock_loader.graph = MagicMock()
    mock_loader.graph.node_map = {}
    mock_loader.applied_migrations = {}
    
    try:
        mock_loader.check_consistent_history(MagicMock())
        return {'consistency_check_passed': True}
    except Exception as e:
        return {'consistency_check_passed': False, 'exception': type(e).__name__}

def probe_13_migrate_command_verbosity_levels():
    """
    PRESERVE: verbosity levels work correctly
    Ensures different verbosity levels produce expected output
    """
    from django.core.management.commands.migrate import Command
    
    cmd = Command()
    
    # Test different verbosity levels
    results = {}
    for verbosity in [0, 1, 2]:
        cmd.verbosity = verbosity
        
        # Mock executor to avoid real work
        with patch('django.core.management.commands.migrate.MigrationExecutor') as mock_executor_class:
            mock_executor = MagicMock()
            mock_executor.loader.graph.leaf_nodes.return_value = [('auth', '0001_initial')]
            mock_executor.migration_plan.return_value = []
            mock_executor_class.return_value = mock_executor
            
            # Capture output
            old_stdout = sys.stdout
            captured_output = io.StringIO()
            sys.stdout = captured_output
            
            try:
                cmd.handle(database='default', interactive=False, verbosity=verbosity)
                output = captured_output.getvalue()
                results[f'verbosity_{verbosity}'] = {
                    'output_length': len(output),
                    'has_migrate_heading': 'Running migrations:' in output or 'Operations to perform:' in output
                }
            finally:
                sys.stdout = old_stdout
    
    return results

def probe_14_loader_get_migration_by_prefix():
    """
    PRESERVE: get_migration_by_prefix works correctly
    Ensures migration lookup by prefix remains intact
    """
    from django.db.migrations.loader import MigrationLoader
    
    mock_loader = MigrationLoader(connection=MagicMock(), load=False)
    mock_loader.disk_migrations = {('testapp', '0001_initial'): MagicMock()}
    
    try:
        result = mock_loader.get_migration_by_prefix('testapp', '0001')
        return {'found_migration': result is not None}
    except Exception as e:
        return {'found_migration': False, 'exception': type(e).__name__}

def probe_15_migrate_command_fake_option():
    """
    PRESERVE: --fake option works correctly
    Ensures fake migration execution remains intact
    """
    from django.core.management.commands.migrate import Command
    
    cmd = Command()
    
    # Mock executor
    with patch('django.core.management.commands.migrate.MigrationExecutor') as mock_executor_class:
        mock_executor = MagicMock()
        mock_executor.migrate.return_value = MagicMock()
        mock_executor_class.return_value = mock_executor
        
        try:
            cmd.handle(fake=True, database='default', interactive=False, verbosity=0)
            return {'fake_executed': mock_executor.migrate.called}
        except Exception as e:
            return {'fake_executed': False, 'exception': type(e).__name__}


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
