import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_duplicate_yields():
    """
    O01: post_process should yield each original filename exactly once when processing files with nested references.
    Detects duplicate yields for the same filename in the output stream.
    """
    # Mock a minimal HashedFilesMixin subclass and storage that can be tested
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            # Avoid calling super().__init__ which requires settings
            self.hashed_files = {}
            self._patterns = {}
            self.max_post_process_passes = 5
            self.keep_intermediate_files = True
    
    # Create mock paths dict: {name: (storage, path)}
    # We'll simulate two files: one adjustable (CSS), one not (JS)
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { color: red; }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {
        'admin/css/base.css': (mock_storage, 'admin/css/base.css'),
        'admin/js/admin.js': (mock_storage, 'admin/js/admin.js'),
    }
    
    # Capture yields
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Count per-filename yields
    from collections import Counter
    name_counts = Counter(name for name, _, _ in yields)
    duplicates = [name for name, count in name_counts.items() if count > 1]
    
    return {
        'yields_count': len(yields),
        'duplicate_filenames': duplicates,
        'name_counts': dict(name_counts),
    }

def probe_02_adjustable_only_once():
    """
    O01 [A vs D]: Adjustable files should be yielded only once at the end, not during intermediate passes.
    Tests behavior with adjustable files (CSS) that require multiple passes.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 2
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { background: url('logo.png'); }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {
        'admin/css/base.css': (mock_storage, 'admin/css/base.css'),
    }
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Count how many times 'admin/css/base.css' appears
    base_css_yields = [item for item in yields if item[0] == 'admin/css/base.css']
    
    return {
        'base_css_yields_count': len(base_css_yields),
        'total_yields': len(yields),
        'all_filenames': [item[0] for item in yields],
    }

def probe_03_yield_structure():
    """
    O03: post_process should yield (name, hashed_name, processed) tuples.
    Verifies structure and types of yielded items.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.max_post_process_passes = 5
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"test")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "test.txt"
    
    paths = {'test.txt': (mock_storage, 'test.txt')}
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Check first yield structure
    if yields:
        first = yields[0]
        return {
            'has_three_elements': len(first) == 3,
            'first_is_string': isinstance(first[0], str),
            'second_is_string_or_none': isinstance(first[1], (str, type(None))),
            'third_is_bool_or_exception': isinstance(first[2], (bool, Exception)) or first[2] is None,
        }
    else:
        return {'no_yields': True}

def probe_04_max_passes_error():
    """
    O04: post_process should raise RuntimeError('Max post-process passes exceeded.') when max passes exceeded.
    Tests error propagation in yield stream.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 1  # Force failure
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { background: url('logo.png'); }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {'admin/css/base.css': (mock_storage, 'admin/css/base.css')}
    
    storage = TestStorage()
    yields = []
    error_found = False
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
            if isinstance(item[2], RuntimeError) and 'Max post-process passes exceeded.' in str(item[2]):
                error_found = True
    except Exception as e:
        if 'Max post-process passes exceeded.' in str(e):
            error_found = True
    
    return {
        'error_found': error_found,
        'yields_before_error': len(yields),
        'last_yield': yields[-1] if yields else None,
    }

def probe_05_dry_run_no_yields():
    """
    O05: post_process should yield nothing when dry_run=True.
    PRESERVE: dry_run behavior must remain unchanged.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.max_post_process_passes = 5
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"test")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "test.txt"
    
    paths = {'test.txt': (mock_storage, 'test.txt')}
    
    storage = TestStorage()
    yields = []
    for item in storage.post_process(paths, dry_run=True):
        yields.append(item)
    
    return {'yields_count': len(yields), 'dry_run_active': True}

def probe_06_max_passes_attribute():
    """
    O06: max_post_process_passes class attribute must preserve default value 5.
    PRESERVE: default value must remain 5.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    return {'max_post_process_passes': HashedFilesMixin.max_post_process_passes}

def probe_07_keep_intermediate_files_default():
    """
    O07: keep_intermediate_files class attribute must preserve default value True.
    PRESERVE: default value must remain True.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    return {'keep_intermediate_files': HashedFilesMixin.keep_intermediate_files}

def probe_08_manifest_inheritance():
    """
    O08: ManifestStaticFilesStorage must continue to inherit from ManifestFilesMixin and StaticFilesStorage.
    PRESERVE: inheritance chain must remain intact.
    """
    from django.contrib.staticfiles.storage import ManifestStaticFilesStorage, ManifestFilesMixin, StaticFilesStorage
    
    bases = ManifestStaticFilesStorage.__bases__
    has_manifest_mixin = any(issubclass(base, ManifestFilesMixin) for base in bases)
    has_static_files_storage = any(issubclass(base, StaticFilesStorage) for base in bases)
    
    return {
        'inherits_from_manifest_mixin': has_manifest_mixin,
        'inherits_from_static_files_storage': has_static_files_storage,
        'bases': [b.__name__ for b in bases],
    }

def probe_09_no_adjustable_files():
    """
    O01 [B vs C]: Behavior when no adjustable files exist (no CSS patterns matched).
    Should yield all files exactly once, no duplicates.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}  # No patterns => no adjustable files
            self.max_post_process_passes = 5
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"test")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "test.txt"
    
    paths = {
        'test.txt': (mock_storage, 'test.txt'),
        'app.js': (mock_storage, 'app.js'),
    }
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    names = [item[0] for item in yields]
    name_counts = {}
    for name in names:
        name_counts[name] = name_counts.get(name, 0) + 1
    
    return {
        'yields_count': len(yields),
        'name_counts': name_counts,
        'all_names_unique': len(names) == len(set(names)),
    }

def probe_10_exception_propagation():
    """
    O01 [D]: Errors must be yielded immediately (not deferred) so collectstatic raises them before final yields.
    Tests that RuntimeError appears before final file yields.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 1
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { background: url('logo.png'); }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {'admin/css/base.css': (mock_storage, 'admin/css/base.css')}
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Find first error and check if it's before any non-error yields for same file
    error_positions = [i for i, item in enumerate(yields) if isinstance(item[2], RuntimeError)]
    non_error_positions = [i for i, item in enumerate(yields) if not isinstance(item[2], RuntimeError)]
    
    return {
        'error_positions': error_positions,
        'non_error_positions': non_error_positions,
        'error_before_non_error': bool(error_positions and non_error_positions and error_positions[0] < non_error_positions[0]),
    }

def probe_11_empty_paths():
    """
    O01 [A vs C]: Behavior with empty paths dict.
    Should yield nothing.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.max_post_process_passes = 5
            self.keep_intermediate_files = True
    
    storage = TestStorage()
    yields = []
    for item in storage.post_process({}, dry_run=True):
        yields.append(item)
    
    return {'yields_count': len(yields), 'paths_empty': True}

def probe_12_adjustable_with_errors():
    """
    O01 [D]: When errors occur during adjustable file processing, they must be yielded immediately.
    Tests mixed success/error case.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 2
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { background: url('logo.png'); }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    # Simulate one file that fails in _post_process
    paths = {'admin/css/base.css': (mock_storage, 'admin/css/base.css')}
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    errors = [item for item in yields if isinstance(item[2], Exception)]
    
    return {
        'error_count': len(errors),
        'total_yields': len(yields),
        'errors_first': bool(errors and yields.index(errors[0]) == 0),
    }

def probe_13_nested_references():
    """
    O02: Must preserve multiple internal passes for nested references.
    Tests that multiple passes actually occur (via substitution tracking).
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 3
            self.keep_intermediate_files = True
    
    # Mock storage that simulates substitution happening in second pass
    mock_storage = MagicMock()
    mock_storage.open.side_effect = [
        ContentFile(b"body { background: url('logo.png'); }"),
        ContentFile(b"body { background: url('logo.abc123.png'); }"),
    ]
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {'admin/css/base.css': (mock_storage, 'admin/css/base.css')}
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Count how many times base.css appears — should be 1 in A/D, possibly more in B/C
    base_css_yields = [item for item in yields if item[0] == 'admin/css/base.css']
    
    return {
        'base_css_yields_count': len(base_css_yields),
        'total_yields': len(yields),
        'pass_simulation_worked': len(yields) > 0,
    }

def probe_14_final_hashed_name():
    """
    O03 [C]: Final yield must use the last computed hashed_name, not intermediate ones.
    Tests that the final yield uses the most recent hash.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 2
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { background: url('logo.png'); }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {'admin/css/base.css': (mock_storage, 'admin/css/base.css')}
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Get all hashed_names for base.css
    base_css_hashes = [item[1] for item in yields if item[0] == 'admin/css/base.css' and item[1]]
    
    return {
        'base_css_hashes': base_css_hashes,
        'unique_hashes_count': len(set(base_css_hashes)),
        'final_hash': base_css_hashes[-1] if base_css_hashes else None,
    }

def probe_15_runtime_error_message():
    """
    O04 [A vs D]: RuntimeError message must be exactly 'Max post-process passes exceeded.'
    Tests string equality.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    from django.core.files.storage import FileSystemStorage
    
    class TestStorage(HashedFilesMixin, FileSystemStorage):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {
                '*.css': [(r'url\((.*?)\)', 'url("%s")')]
            }
            self.max_post_process_passes = 1
            self.keep_intermediate_files = True
    
    mock_storage = MagicMock()
    mock_storage.open.return_value = ContentFile(b"body { background: url('logo.png'); }")
    mock_storage.exists.return_value = False
    mock_storage._save.return_value = "admin/css/base.css"
    
    paths = {'admin/css/base.css': (mock_storage, 'admin/css/base.css')}
    
    storage = TestStorage()
    yields = []
    try:
        for item in storage.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    errors = [item for item in yields if isinstance(item[2], RuntimeError)]
    
    if errors:
        msg = str(errors[0][2])
        return {
            'error_message': msg,
            'exact_match': msg == 'Max post-process passes exceeded.',
        }
    else:
        return {'error_message': None, 'exact_match': False}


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
