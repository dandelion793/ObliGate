import os
import sys
import tempfile
import shutil
import subprocess
import importlib.util
from pathlib import Path

def probe_01_subparser_missing_required_arg_cli():
    """
    O01: CommandParser should preserve missing_args_message and called_from_command_line when creating subparsers
    so that missing required arguments to subparsers show human-readable usage messages instead of stack traces.
    This probe tests the CLI case: ./manage.py cheeses create (missing 'name' argument) should show usage, not stacktrace.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create manage.py
        manage_py = tmpdir / "manage.py"
        manage_py.write_text('''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''')
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/cheeses.py - the command from the change request
        cheeses_py = cmds_dir / "cheeses.py"
        cheeses_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create")
        create.add_argument("name")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Make manage.py executable
        manage_py.chmod(0o755)
        
        # Run the command that should show usage, not stacktrace
        # ./manage.py cheeses create (missing 'name' argument)
        result = subprocess.run(
            [sys.executable, str(manage_py), "cheeses", "create"],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return the stderr output which should contain the usage message, not a stacktrace
        # The expected behavior is that it shows "error: the following arguments are required: name"
        # and NOT a full stacktrace with CommandError
        return result.stderr.strip()

def probe_02_subparser_missing_required_arg_programmatic():
    """
    O03: CommandParser should continue to raise CommandError with 'Error: ' prefix when called programmatically
    (called_from_command_line=False) and missing arguments occur in subparsers.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/cheeses.py
        cheeses_py = cmds_dir / "cheeses.py"
        cheeses_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create")
        create.add_argument("name")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Add tmpdir to Python path and configure Django
        sys.path.insert(0, str(tmpdir))
        os.environ["DJANGO_SETTINGS_MODULE"] = "settings"
        
        # Import Django and run the test
        import django
        django.setup()
        
        from django.core.management import call_command
        from django.core.management.base import CommandError
        
        # Try to call the command programmatically with missing 'name' argument
        # This should raise CommandError with 'Error: ' prefix, not a stacktrace
        try:
            call_command('cheeses', 'create')
            return None  # Should not reach here
        except CommandError as e:
            # Return the string representation of the exception
            return str(e)
        finally:
            # Clean up sys.path
            if str(tmpdir) in sys.path:
                sys.path.remove(str(tmpdir))

def probe_03_no_subparser_missing_arg_cli():
    """
    PRESERVE: CommandParser should continue to work with existing management commands that don't use subparsers,
    preserving all current behavior for those cases. Test basic command without subparsers.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create manage.py
        manage_py = tmpdir / "manage.py"
        manage_py.write_text('''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''')
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/simple.py - simple command without subparsers
        simple_py = cmds_dir / "simple.py"
        simple_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument("required_arg")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Make manage.py executable
        manage_py.chmod(0o755)
        
        # Run the command that should show usage for missing required argument
        # ./manage.py simple (missing 'required_arg')
        result = subprocess.run(
            [sys.executable, str(manage_py), "simple"],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return stderr - should contain usage message, not stacktrace
        return result.stderr.strip()

def probe_04_subparser_missing_subcommand_cli():
    """
    PRESERVE: The case mentioned in the change request that already works correctly:
    ./manage.py cheeses (missing subcommand) should show usage message, not stacktrace.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create manage.py
        manage_py = tmpdir / "manage.py"
        manage_py.write_text('''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''')
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/cheeses.py
        cheeses_py = cmds_dir / "cheeses.py"
        cheeses_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create")
        create.add_argument("name")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Make manage.py executable
        manage_py.chmod(0o755)
        
        # Run the command that should show usage for missing subcommand
        # ./manage.py cheeses (missing subcommand)
        result = subprocess.run(
            [sys.executable, str(manage_py), "cheeses"],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return stderr - should contain usage message with subcommand options
        return result.stderr.strip()

def probe_05_subparser_with_optional_args_cli():
    """
    O05: The subparser creation mechanism should maintain backward compatibility with all existing Django management commands that use subparsers.
    Test a subparser with optional arguments to ensure no regression.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create manage.py
        manage_py = tmpdir / "manage.py"
        manage_py.write_text('''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''')
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/testsub.py
        testsub_py = cmds_dir / "testsub.py"
        testsub_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create")
        create.add_argument("name")
        create.add_argument("--verbose", action="store_true")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Make manage.py executable
        manage_py.chmod(0o755)
        
        # Run the command with optional arg to ensure it works
        # ./manage.py testsub create testname --verbose
        result = subprocess.run(
            [sys.executable, str(manage_py), "testsub", "create", "testname", "--verbose"],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Should succeed with no error output
        return result.stderr.strip()

def probe_06_subparser_missing_required_arg_cli_with_help():
    """
    O04: CommandParser should continue to call super().error() when called from command line
    and missing arguments occur in subparsers, so the standard argparse usage message is displayed.
    Test that the usage message includes the subcommand help.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create manage.py
        manage_py = tmpdir / "manage.py"
        manage_py.write_text('''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''')
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/helpsub.py
        helpsub_py = cmds_dir / "helpsub.py"
        helpsub_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create", help="Create a cheese")
        create.add_argument("name", help="Name of the cheese")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Make manage.py executable
        manage_py.chmod(0o755)
        
        # Run the command that should show usage with help text
        # ./manage.py helpsub create (missing 'name')
        result = subprocess.run(
            [sys.executable, str(manage_py), "helpsub", "create"],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return stderr - should contain usage message with help text
        return result.stderr.strip()

def probe_07_subparser_called_from_command_line_flag():
    """
    O01: Verify that the called_from_command_line flag is properly preserved in subparsers.
    This probe checks that the subparser inherits the flag from the parent CommandParser.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/flagtest.py
        flagtest_py = cmds_dir / "flagtest.py"
        flagtest_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create")
        create.add_argument("name")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Add tmpdir to Python path and configure Django
        sys.path.insert(0, str(tmpdir))
        os.environ["DJANGO_SETTINGS_MODULE"] = "settings"
        
        # Import Django and run the test
        import django
        django.setup()
        
        # Import the command and check its parser creation
        from myapp.management.commands.flagtest import Command
        cmd = Command()
        
        # Create parser and check if subparsers get the called_from_command_line flag
        # We'll check by looking at the parser's error method behavior indirectly
        # via the actual command execution flow
        try:
            # This will trigger the error handling path
            from django.core.management import call_command
            call_command('flagtest', 'create')
            return None  # Should not reach here
        except Exception as e:
            # Return the type of exception to verify it's CommandError vs SystemExit
            return type(e).__name__
        finally:
            # Clean up sys.path
            if str(tmpdir) in sys.path:
                sys.path.remove(str(tmpdir))

def probe_08_subparser_missing_required_arg_cli_detailed():
    """
    O01: Additional verification that missing required args in subparsers show human-readable messages.
    Check that the error message contains the expected format without stacktrace elements.
    """
    # Create minimal Django project structure in temp dir
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create manage.py
        manage_py = tmpdir / "manage.py"
        manage_py.write_text('''#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
''')
        
        # Create settings.py
        settings_py = tmpdir / "settings.py"
        settings_py.write_text('''import os
SECRET_KEY = 'test'
DEBUG = True
ALLOWED_HOSTS = ['localhost']
INSTALLED_APPS = ['myapp']
''')
        
        # Create myapp directory
        myapp_dir = tmpdir / "myapp"
        myapp_dir.mkdir()
        
        # Create myapp/__init__.py
        (myapp_dir / "__init__.py").write_text('')
        
        # Create myapp/management directory
        mgmt_dir = myapp_dir / "management"
        mgmt_dir.mkdir()
        (mgmt_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands directory
        cmds_dir = mgmt_dir / "commands"
        cmds_dir.mkdir()
        (cmds_dir / "__init__.py").write_text('')
        
        # Create myapp/management/commands/detailed.py
        detailed_py = cmds_dir / "detailed.py"
        detailed_py.write_text('''from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(required=True, dest='subcommand')
        create = subparsers.add_parser("create")
        create.add_argument("name")
        create.add_argument("--type", default="cheddar")
    
    def handle(self, *args, **options):
        pass
''')
        
        # Make manage.py executable
        manage_py.chmod(0o755)
        
        # Run the command that should show usage for missing 'name'
        # ./manage.py detailed create (missing 'name')
        result = subprocess.run(
            [sys.executable, str(manage_py), "detailed", "create"],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return the full stderr output for analysis
        return result.stderr.strip()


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
