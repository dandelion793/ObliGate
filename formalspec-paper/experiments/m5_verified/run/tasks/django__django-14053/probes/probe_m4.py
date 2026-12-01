import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_duplicate_yields_in_post_process():
    """
    O01: HashedFilesMixin.post_process() must not yield the same original filename multiple times.
    Observes the number of yields per unique original filename during post_process execution.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    # Create minimal mock storage that implements required methods
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
            self._calls = []
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    # Create test files data
    paths = {
        'admin/css/base.css': (MagicMock(), 'admin/css/base.css'),
        'admin/css/dashboard.css': (MagicMock(), 'admin/css/dashboard.css'),
    }
    
    # Mock file contents
    base_content = b"body { background: url('logo.png'); }"
    dashboard_content = b"a { color: red; }"
    
    # Set up storage with mock files
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"")
    
    # Capture yields
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    # Count occurrences per original filename
    from collections import defaultdict
    counts = defaultdict(int)
    for original_name, _, _ in yields:
        if isinstance(original_name, str) and original_name:
            counts[original_name] += 1
    
    return dict(counts)

def probe_02_post_process_yield_count_vs_file_count():
    """
    O02: The number of yields from post_process must equal the number of distinct files processed.
    Observes ratio of total yields to distinct original filenames.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'style.css': (MagicMock(), 'style.css'),
        'script.js': (MagicMock(), 'script.js'),
        'image.png': (MagicMock(), 'image.png'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"")
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    distinct_files = len(set(original for original, _, _ in yields if isinstance(original, str)))
    total_yields = len(yields)
    
    return {
        'total_yields': total_yields,
        'distinct_files': distinct_files,
        'ratio': total_yields / distinct_files if distinct_files else 0
    }

def probe_03_intermediate_files_not_yielded():
    """
    O03: Intermediate files (not original input files) must never be yielded as original filenames.
    Observes whether any yielded original filename is not in the input paths dictionary.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    # Input paths - only these should appear as original names in yields
    input_paths = {
        'admin/css/base.css': (MagicMock(), 'admin/css/base.css'),
        'admin/js/core.js': (MagicMock(), 'admin/js/core.js'),
    }
    
    storage = MockStorage()
    for name, (_, _) in input_paths.items():
        storage._files[name] = ContentFile(b"")
    
    yields = []
    try:
        processor = storage.post_process(input_paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    # Check which original names are NOT in input paths
    invalid_originals = []
    for original_name, _, _ in yields:
        if isinstance(original_name, str) and original_name not in input_paths:
            invalid_originals.append(original_name)
    
    return {
        'invalid_originals': invalid_originals,
        'all_originals_valid': len(invalid_originals) == 0
    }

def probe_04_no_yields_for_non_adjustable_files():
    """
    O04: Files not matching adjustable patterns must be yielded exactly once.
    Observes yield count for a non-adjustable file (e.g., .png).
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    # Non-adjustable file (not in patterns - .png is not in patterns)
    paths = {
        'logo.png': (MagicMock(), 'logo.png'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"PNGDATA")
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    logo_yields = [item for item in yields if item[0] == 'logo.png']
    
    return {
        'logo_yields_count': len(logo_yields),
        'expected_once': len(logo_yields) == 1
    }

def probe_05_adjustable_files_yielded_once():
    """
    O05: Adjustable files (e.g., .css) must be yielded exactly once despite multiple passes.
    Observes yield count for an adjustable file (.css) that requires processing.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    # Adjustable file (.css)
    paths = {
        'style.css': (MagicMock(), 'style.css'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"body { background: url('bg.png'); }")
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    css_yields = [item for item in yields if item[0] == 'style.css']
    
    return {
        'css_yields_count': len(css_yields),
        'expected_once': len(css_yields) == 1
    }

def probe_06_empty_paths_handling():
    """
    O06: post_process with empty paths dictionary must not yield anything.
    Observes yield count when paths is empty.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
        
        def _save(self, name, content):
            return name
        
        def exists(self, name):
            return False
        
        def delete(self, name):
            pass
        
        def open(self, name):
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    storage = MockStorage()
    paths = {}
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    return len(yields)

def probe_07_dry_run_consistency():
    """
    O07: post_process behavior must be identical between dry_run=True and dry_run=False for yield pattern.
    Observes whether yield pattern differs between dry_run modes.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'test.css': (MagicMock(), 'test.css'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"a { color: red; }")
    
    # Get yields for dry_run=True
    dry_yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            dry_yields.append(item)
    except Exception:
        pass
    
    # Get yields for dry_run=False (mocking to avoid actual I/O)
    real_yields = []
    try:
        processor = storage.post_process(paths, dry_run=False)
        for item in processor:
            real_yields.append(item)
    except Exception:
        pass
    
    return {
        'dry_run_count': len(dry_yields),
        'real_run_count': len(real_yields),
        'same_count': len(dry_yields) == len(real_yields)
    }

def probe_08_max_passes_exceeded_handling():
    """
    O08: When max_post_process_passes is exceeded, post_process must yield error but not duplicate files.
    Observes yield behavior when max_post_process_passes is set to 0.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self.max_post_process_passes = 0
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'style.css': (MagicMock(), 'style.css'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"body { background: url('bg.png'); }")
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception as e:
        yields.append(('ERROR', str(type(e)), str(e)))
    
    # Count how many times 'style.css' appears
    style_css_count = sum(1 for item in yields if isinstance(item, tuple) and len(item) > 0 and item[0] == 'style.css')
    
    return {
        'style_css_count': style_css_count,
        'error_yielded': any('All' in str(item[0]) for item in yields if isinstance(item, tuple))
    }

def probe_09_subclass_manifest_storage_behavior():
    """
    O09: ManifestStaticFilesStorage (subclass) must inherit corrected post_process behavior.
    Observes yield count from ManifestFilesMixin.post_process.
    """
    from django.contrib.staticfiles.storage import ManifestFilesMixin
    from django.core.files.base import ContentFile
    
    class MockManifestStorage(ManifestFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'manifest_test.css': (MagicMock(), 'manifest_test.css'),
    }
    
    storage = MockManifestStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"a { color: blue; }")
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    test_css_count = sum(1 for item in yields if isinstance(item, tuple) and len(item) > 0 and item[0] == 'manifest_test.css')
    
    return {
        'manifest_test_css_count': test_css_count,
        'expected_once': test_css_count == 1
    }

def probe_10_cached_storage_behavior():
    """
    O10: CachedStaticFilesStorage (implied by HashedFilesMixin usage) must have same yield semantics.
    Since CachedStaticFilesStorage isn't directly imported, we test HashedFilesMixin directly with caching-like setup.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockCachedStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'cached.css': (MagicMock(), 'cached.css'),
    }
    
    storage = MockCachedStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"/* cached */")
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception:
        pass
    
    cached_css_count = sum(1 for item in yields if isinstance(item, tuple) and len(item) > 0 and item[0] == 'cached.css')
    
    return {
        'cached_css_count': cached_css_count,
        'expected_once': cached_css_count == 1
    }

def probe_11_error_path_yield_behavior():
    """
    O11: When post_process encounters an error (e.g., ValueError), it must not yield duplicate files before error.
    Observes yield count before exception in error scenario.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
            self.error_on_next = False
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                if self.error_on_next:
                    self.error_on_next = False
                    raise ValueError("Simulated processing error")
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'error.css': (MagicMock(), 'error.css'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"body { background: url('missing.png'); }")
    
    # Force error on second pass
    storage.error_on_next = True
    
    yields = []
    try:
        processor = storage.post_process(paths, dry_run=True)
        for item in processor:
            yields.append(item)
    except Exception as e:
        yields.append(('EXCEPTION', type(e).__name__, str(e)))
    
    error_css_count = sum(1 for item in yields if isinstance(item, tuple) and len(item) > 0 and item[0] == 'error.css')
    
    return {
        'error_css_count': error_css_count,
        'exception_occurred': any('EXCEPTION' in str(item[0]) for item in yields)
    }

def probe_12_collectstatic_stats_consistency():
    """
    PRESERVE: collectstatic's stats calculation must remain consistent with yield count.
    This preserves the existing contract that len(post_processed_files) equals number of yields.
    """
    from django.contrib.staticfiles.management.commands.collectstatic import Command
    from django.contrib.staticfiles.storage import StaticFilesStorage
    
    # Mock command to observe how it counts post-processed files
    cmd = Command()
    cmd.post_processed_files = []
    
    # Simulate what collectstatic does with a simple yield sequence
    test_yields = [
        ('file1.css', 'file1.abc123.css', True),
        ('file2.js', 'file2.def456.js', True),
        ('file3.png', 'file3.ghi789.png', True),
    ]
    
    for original_path, processed_path, processed in test_yields:
        if processed:
            cmd.post_processed_files.append(original_path)
    
    return {
        'post_processed_files_count': len(cmd.post_processed_files),
        'expected_match': len(cmd.post_processed_files) == len(test_yields)
    }

def probe_13_preserve_hashed_files_state():
    """
    PRESERVE: hashed_files dictionary must still be updated correctly after post_process.
    This preserves the state update behavior regardless of yield count changes.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def _save(self, name, content):
            self._files[name] = content
            return name
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._files.pop(name, None)
        
        def open(self, name):
            if name in self._files:
                return self._files[name]
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    paths = {
        'preserve.css': (MagicMock(), 'preserve.css'),
    }
    
    storage = MockStorage()
    for name, (_, _) in paths.items():
        storage._files[name] = ContentFile(b"a { color: green; }")
    
    # Run post_process to populate hashed_files
    try:
        list(storage.post_process(paths, dry_run=True))
    except Exception:
        pass
    
    # Check if hashed_files was updated
    return {
        'hashed_files_populated': len(storage.hashed_files) > 0,
        'hashed_files_keys': list(storage.hashed_files.keys())
    }

def probe_14_preserve_url_converter_functionality():
    """
    PRESERVE: url_converter must still work correctly for CSS references.
    This preserves the core URL replacement functionality.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.conf import settings
    from unittest.mock import patch
    
    # Mock settings for STATIC_URL
    with patch('django.conf.settings.STATIC_URL', '/static/'):
        class MockStorage(HashedFilesMixin):
            def __init__(self):
                super().__init__()
            
            def _url(self, *args, **kwargs):
                return '/static/hashed.css'
            
            def _save(self, name, content):
                return name
            
            def exists(self, name):
                return False
            
            def delete(self, name):
                pass
            
            def open(self, name):
                raise FileNotFoundError
            
            def path(self, name):
                return f"/tmp/{name}"
        
        storage = MockStorage()
        # Test url_converter creation
        try:
            converter = storage.url_converter('test.css', {})
            # Try basic conversion
            result = converter(('url("logo.png")', 'logo.png'))
            return {'converter_exists': True, 'converter_result': result}
        except Exception as e:
            return {'converter_exists': False, 'error': str(e)}

def probe_15_preserve_stored_name_resolution():
    """
    PRESERVE: stored_name method must still resolve correct hashed names.
    This preserves the manifest lookup and fallback behavior.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self.hashed_files = {'test.css': 'test.123456.css'}
        
        def _save(self, name, content):
            return name
        
        def exists(self, name):
            return False
        
        def delete(self, name):
            pass
        
        def open(self, name):
            raise FileNotFoundError
        
        def path(self, name):
            return f"/tmp/{name}"
    
    storage = MockStorage()
    try:
        result = storage.stored_name('test.css')
        return {'stored_name_result': result, 'expected': 'test.123456.css'}
    except Exception as e:
        return {'stored_name_result': None, 'error': str(e)}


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
