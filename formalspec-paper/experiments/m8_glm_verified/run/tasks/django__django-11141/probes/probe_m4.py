import inspect
import types
from unittest.mock import patch, MagicMock


def probe_01_source_file_check():
    """O01: Check if __file__ attribute check exists in MigrationLoader.load_disk source"""
    from django.db.migrations.loader import MigrationLoader
    source = inspect.getsource(MigrationLoader.load_disk)
    has_file_check = "getattr(module, '__file__', None)" in source
    return has_file_check


def probe_02_source_path_check():
    """O02: Check if __path__ attribute check exists in MigrationLoader.load_disk source"""
    from django.db.migrations.loader import MigrationLoader
    source = inspect.getsource(MigrationLoader.load_disk)
    has_path_check = "hasattr(module, '__path__')" in source
    return has_path_check


def probe_03_source_iter_modules():
    """O03: Check if pkgutil.iter_modules is used in MigrationLoader.load_disk source"""
    from django.db.migrations.loader import MigrationLoader
    source = inspect.getsource(MigrationLoader.load_disk)
    has_iter_modules = "pkgutil.iter_modules" in source
    return has_iter_modules


def probe_04_namespace_pkg_behavior():
    """O01: Namespace package (no __file__, has __path__) - check migrated vs unmigrated"""
    from django.db.migrations.loader import MigrationLoader

    ns_module = types.ModuleType('nsapp.migrations')
    ns_module.__path__ = ['/fake/path/nsapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'nsapp'
    mock_config.name = 'nsapp'

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', return_value=ns_module):
            with patch('django.db.migrations.loader.pkgutil') as mock_pkgutil:
                mock_pkgutil.iter_modules.return_value = []
                with patch('django.db.migrations.loader.settings') as mock_settings:
                    mock_settings.MIGRATION_MODULES = {}
                    loader = MigrationLoader(connection=None, load=False)
                    loader.load_disk()
                    return {
                        'unmigrated_apps': sorted(loader.unmigrated_apps),
                        'migrated_apps': sorted(loader.migrated_apps),
                    }


def probe_05_no_path_module_unmigrated():
    """O02: Module without __path__ (e.g. migrations.py file) should be in unmigrated_apps"""
    from django.db.migrations.loader import MigrationLoader

    mod_module = types.ModuleType('modapp.migrations')
    mod_module.__file__ = '/fake/path/modapp/migrations.py'

    mock_config = MagicMock()
    mock_config.label = 'modapp'
    mock_config.name = 'modapp'

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', return_value=mod_module):
            with patch('django.db.migrations.loader.settings') as mock_settings:
                mock_settings.MIGRATION_MODULES = {}
                loader = MigrationLoader(connection=None, load=False)
                loader.load_disk()
                return {
                    'unmigrated_apps': sorted(loader.unmigrated_apps),
                    'migrated_apps': sorted(loader.migrated_apps),
                }


def probe_06_regular_package_migrated():
    """PRESERVE: Regular package (has __file__ and __path__) should be in migrated_apps"""
    from django.db.migrations.loader import MigrationLoader

    pkg_module = types.ModuleType('pkgapp.migrations')
    pkg_module.__file__ = '/fake/path/pkgapp/migrations/__init__.py'
    pkg_module.__path__ = ['/fake/path/pkgapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'pkgapp'
    mock_config.name = 'pkgapp'

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', return_value=pkg_module):
            with patch('django.db.migrations.loader.pkgutil') as mock_pkgutil:
                mock_pkgutil.iter_modules.return_value = []
                with patch('django.db.migrations.loader.settings') as mock_settings:
                    mock_settings.MIGRATION_MODULES = {}
                    loader = MigrationLoader(connection=None, load=False)
                    loader.load_disk()
                    return {
                        'unmigrated_apps': sorted(loader.unmigrated_apps),
                        'migrated_apps': sorted(loader.migrated_apps),
                    }


def probe_07_none_module_name_unmigrated():
    """PRESERVE: App with None migrations module should be in unmigrated_apps"""
    from django.db.migrations.loader import MigrationLoader

    mock_config = MagicMock()
    mock_config.label = 'noneapp'
    mock_config.name = 'noneapp'

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.settings') as mock_settings:
            mock_settings.MIGRATION_MODULES = {'noneapp': None}
            loader = MigrationLoader(connection=None, load=False)
            loader.load_disk()
            return {
                'unmigrated_apps': sorted(loader.unmigrated_apps),
                'migrated_apps': sorted(loader.migrated_apps),
            }


def probe_08_import_error_unmigrated():
    """PRESERVE: App with ImportError for migrations module should be in unmigrated_apps"""
    from django.db.migrations.loader import MigrationLoader

    mock_config = MagicMock()
    mock_config.label = 'errapp'
    mock_config.name = 'errapp'

    def mock_import(name):
        raise ImportError("No module named 'errapp.migrations'")

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', side_effect=mock_import):
            with patch('django.db.migrations.loader.settings') as mock_settings:
                mock_settings.MIGRATION_MODULES = {}
                loader = MigrationLoader(connection=None, load=False)
                loader.load_disk()
                return {
                    'unmigrated_apps': sorted(loader.unmigrated_apps),
                    'migrated_apps': sorted(loader.migrated_apps),
                }


def probe_09_file_none_with_path():
    """O01: Module with __file__=None and __path__ (edge case) - check migrated vs unmigrated"""
    from django.db.migrations.loader import MigrationLoader

    edge_module = types.ModuleType('edgeapp.migrations')
    edge_module.__file__ = None
    edge_module.__path__ = ['/fake/path/edgeapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'edgeapp'
    mock_config.name = 'edgeapp'

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', return_value=edge_module):
            with patch('django.db.migrations.loader.pkgutil') as mock_pkgutil:
                mock_pkgutil.iter_modules.return_value = []
                with patch('django.db.migrations.loader.settings') as mock_settings:
                    mock_settings.MIGRATION_MODULES = {}
                    loader = MigrationLoader(connection=None, load=False)
                    loader.load_disk()
                    return {
                        'unmigrated_apps': sorted(loader.unmigrated_apps),
                        'migrated_apps': sorted(loader.migrated_apps),
                    }


def probe_10_questioner_source_fallback():
    """O04: Check if __path__ fallback exists in MigrationQuestioner.ask_initial source"""
    from django.db.migrations.questioner import MigrationQuestioner
    source = inspect.getsource(MigrationQuestioner.ask_initial)
    has_path_fallback = 'hasattr(migrations_module, "__path__")' in source
    has_file_check = 'getattr(migrations_module, "__file__", None)' in source
    return {
        'has_path_fallback': has_path_fallback,
        'has_file_check': has_file_check,
    }


def probe_11_questioner_namespace_empty():
    """O04: Questioner ask_initial with empty namespace package (only __init__.py)"""
    from django.db.migrations.questioner import MigrationQuestioner

    ns_module = types.ModuleType('nsapp.migrations')
    ns_module.__path__ = ['/fake/path/nsapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'nsapp'

    questioner = MigrationQuestioner()

    with patch('django.db.migrations.questioner.apps.get_app_config', return_value=mock_config):
        with patch('django.db.migrations.questioner.MigrationLoader.migrations_module', return_value=('nsapp.migrations', False)):
            with patch('django.db.migrations.questioner.importlib.import_module', return_value=ns_module):
                with patch('django.db.migrations.questioner.os.listdir', return_value=['__init__.py']):
                    return questioner.ask_initial('nsapp')


def probe_12_questioner_namespace_with_migrations():
    """O04: Questioner ask_initial with namespace package that has migration files"""
    from django.db.migrations.questioner import MigrationQuestioner

    ns_module = types.ModuleType('nsapp.migrations')
    ns_module.__path__ = ['/fake/path/nsapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'nsapp'

    questioner = MigrationQuestioner()

    with patch('django.db.migrations.questioner.apps.get_app_config', return_value=mock_config):
        with patch('django.db.migrations.questioner.MigrationLoader.migrations_module', return_value=('nsapp.migrations', False)):
            with patch('django.db.migrations.questioner.importlib.import_module', return_value=ns_module):
                with patch('django.db.migrations.questioner.os.listdir', return_value=['__init__.py', '0001_initial.py']):
                    return questioner.ask_initial('nsapp')


def probe_13_questioner_namespace_multi_path():
    """O04: Questioner with namespace package having multiple __path__ entries returns False"""
    from django.db.migrations.questioner import MigrationQuestioner

    ns_module = types.ModuleType('nsapp.migrations')
    ns_module.__path__ = ['/path1/nsapp/migrations', '/path2/nsapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'nsapp'

    questioner = MigrationQuestioner()

    with patch('django.db.migrations.questioner.apps.get_app_config', return_value=mock_config):
        with patch('django.db.migrations.questioner.MigrationLoader.migrations_module', return_value=('nsapp.migrations', False)):
            with patch('django.db.migrations.questioner.importlib.import_module', return_value=ns_module):
                return questioner.ask_initial('nsapp')


def probe_14_questioner_regular_package():
    """PRESERVE: Questioner ask_initial with regular package uses __file__ branch"""
    from django.db.migrations.questioner import MigrationQuestioner

    pkg_module = types.ModuleType('pkgapp.migrations')
    pkg_module.__file__ = '/fake/path/pkgapp/migrations/__init__.py'
    pkg_module.__path__ = ['/fake/path/pkgapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'pkgapp'

    questioner = MigrationQuestioner()

    with patch('django.db.migrations.questioner.apps.get_app_config', return_value=mock_config):
        with patch('django.db.migrations.questioner.MigrationLoader.migrations_module', return_value=('pkgapp.migrations', False)):
            with patch('django.db.migrations.questioner.importlib.import_module', return_value=pkg_module):
                with patch('django.db.migrations.questioner.os.listdir', return_value=['__init__.py']):
                    return questioner.ask_initial('pkgapp')


def probe_15_namespace_pkg_with_migrations():
    """O03/O05: Namespace package with migration files discovered via pkgutil.iter_modules"""
    from django.db.migrations.loader import MigrationLoader

    ns_module = types.ModuleType('nsapp.migrations')
    ns_module.__path__ = ['/fake/path/nsapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'nsapp'
    mock_config.name = 'nsapp'

    mock_migration_info = [('/fake/path/nsapp/migrations', '0001_initial', False)]

    mock_migration_module = types.ModuleType('nsapp.migrations.0001_initial')

    class FakeMigration:
        def __init__(self, name, app_label):
            self.name = name
            self.app_label = app_label
            self.dependencies = []
            self.run_before = []
            self.replaces = None

    mock_migration_module.Migration = FakeMigration

    def mock_import_module(name):
        if name == 'nsapp.migrations':
            return ns_module
        elif name == 'nsapp.migrations.0001_initial':
            return mock_migration_module
        raise ImportError("No module named %s" % name)

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', side_effect=mock_import_module):
            with patch('django.db.migrations.loader.pkgutil') as mock_pkgutil:
                mock_pkgutil.iter_modules.return_value = mock_migration_info
                with patch('django.db.migrations.loader.settings') as mock_settings:
                    mock_settings.MIGRATION_MODULES = {}
                    loader = MigrationLoader(connection=None, load=False)
                    loader.load_disk()
                    return {
                        'unmigrated_apps': sorted(loader.unmigrated_apps),
                        'migrated_apps': sorted(loader.migrated_apps),
                        'disk_migration_keys': sorted(str(k) for k in loader.disk_migrations.keys()),
                    }


def probe_16_regular_pkg_with_migrations():
    """PRESERVE: Regular package with migration files discovered via pkgutil.iter_modules"""
    from django.db.migrations.loader import MigrationLoader

    pkg_module = types.ModuleType('pkgapp.migrations')
    pkg_module.__file__ = '/fake/path/pkgapp/migrations/__init__.py'
    pkg_module.__path__ = ['/fake/path/pkgapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'pkgapp'
    mock_config.name = 'pkgapp'

    mock_migration_info = [('/fake/path/pkgapp/migrations', '0001_initial', False)]

    mock_migration_module = types.ModuleType('pkgapp.migrations.0001_initial')

    class FakeMigration:
        def __init__(self, name, app_label):
            self.name = name
            self.app_label = app_label
            self.dependencies = []
            self.run_before = []
            self.replaces = None

    mock_migration_module.Migration = FakeMigration

    def mock_import_module(name):
        if name == 'pkgapp.migrations':
            return pkg_module
        elif name == 'pkgapp.migrations.0001_initial':
            return mock_migration_module
        raise ImportError("No module named %s" % name)

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', side_effect=mock_import_module):
            with patch('django.db.migrations.loader.pkgutil') as mock_pkgutil:
                mock_pkgutil.iter_modules.return_value = mock_migration_info
                with patch('django.db.migrations.loader.settings') as mock_settings:
                    mock_settings.MIGRATION_MODULES = {}
                    loader = MigrationLoader(connection=None, load=False)
                    loader.load_disk()
                    return {
                        'unmigrated_apps': sorted(loader.unmigrated_apps),
                        'migrated_apps': sorted(loader.migrated_apps),
                        'disk_migration_keys': sorted(str(k) for k in loader.disk_migrations.keys()),
                    }


def probe_17_namespace_pkg_build_graph():
    """O05: Namespace package app should be in migrated_apps after full build_graph"""
    from django.db.migrations.loader import MigrationLoader

    ns_module = types.ModuleType('nsapp.migrations')
    ns_module.__path__ = ['/fake/path/nsapp/migrations']

    mock_config = MagicMock()
    mock_config.label = 'nsapp'
    mock_config.name = 'nsapp'

    with patch('django.db.migrations.loader.apps') as mock_apps:
        mock_apps.get_app_configs.return_value = [mock_config]
        mock_apps.get_app_config.return_value = mock_config
        with patch('django.db.migrations.loader.import_module', return_value=ns_module):
            with patch('django.db.migrations.loader.pkgutil') as mock_pkgutil:
                mock_pkgutil.iter_modules.return_value = []
                with patch('django.db.migrations.loader.settings') as mock_settings:
                    mock_settings.MIGRATION_MODULES = {}
                    loader = MigrationLoader(connection=None, load=True)
                    return {
                        'unmigrated_apps': sorted(loader.unmigrated_apps),
                        'migrated_apps': sorted(loader.migrated_apps),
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
