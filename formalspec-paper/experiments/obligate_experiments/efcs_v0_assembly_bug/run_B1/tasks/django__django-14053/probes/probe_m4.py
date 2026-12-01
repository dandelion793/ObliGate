import io
import sys
from unittest.mock import patch, MagicMock

def probe_b1g0_01_duplicate_yields():
    """
    O01: post_process should yield each original filename exactly once when processing files with nested references.
    Observes the number of yields for a single adjustable file across multiple passes.
    """
    # Import inside function to avoid issues with module state
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.conf import settings
    
    # Mock settings for static URL
    original_static_url = getattr(settings, 'STATIC_URL', None)
    if original_static_url is None:
        settings.STATIC_URL = '/static/'
    
    try:
        # Create a mock storage that inherits from HashedFilesMixin
        class TestStorage(HashedFilesMixin):
            def __init__(self):
                # Mock the required parent init
                self.hashed_files = {}
                self._patterns = {}
                # Set up minimal patterns for CSS
                self.patterns = (
                    ("*.css", (
                        r"""(url\(['"]{0,1}\s*(.*?)["']{0,1}\))""",
                    )),
                )
                super().__init__()
            
            def exists(self, name):
                return False
            
            def _save(self, name, content):
                return name
            
            def open(self, name):
                # Mock content for a CSS file with a reference
                content = b"body { background: url('test.png'); }"
                return io.BytesIO(content)
            
            def delete(self, name):
                pass
        
        storage = TestStorage()
        
        # Simulate paths with one adjustable file (CSS) and one non-adjustable
        paths = {
            'test.css': (storage, 'test.css'),
            'test.js': (storage, 'test.js'),
        }
        
        # Capture yields
        yields = []
        try:
            for result in storage.post_process(paths, dry_run=True):
                yields.append(result)
        except Exception:
            # Some patches might raise errors differently
            pass
        
        # Count how many times 'test.css' appears as the first element
        css_yields = [y for y in yields if y and len(y) >= 1 and y[0] == 'test.css']
        
        return len(css_yields)
    finally:
        if original_static_url is None:
            delattr(settings, 'STATIC_URL')
        else:
            settings.STATIC_URL = original_static_url

def probe_b1g0_02_max_passes_error():
    """
    O04: post_process should preserve behavior of raising RuntimeError when max passes exceeded.
    O06: Preserve max_post_process_passes class attribute (default 5).
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    # Override to force max passes exceeded
    storage.max_post_process_passes = 0
    
    paths = {'test.css': (storage, 'test.css')}
    
    # Capture all yields
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception as e:
        return str(type(e))
    
    # Look for the RuntimeError in yields
    for y in yields:
        if len(y) >= 3 and isinstance(y[2], RuntimeError) and 'Max post-process passes exceeded' in str(y[2]):
            return 'RuntimeError'
    
    return 'no_error'

def probe_b1g0_03_dry_run_behavior():
    """
    O05: Preserve dry_run behavior - no processing occurs and nothing is yielded when dry_run=True.
    PRESERVE: This tests existing behavior that must be maintained.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    paths = {'test.css': (storage, 'test.css')}
    
    # With dry_run=True, should yield nothing
    yields = list(storage.post_process(paths, dry_run=True))
    
    return len(yields)

def probe_b1g0_04_tuple_structure():
    """
    O03: Preserve yielding (name, hashed_name, processed) tuples.
    PRESERVE: This tests existing behavior that must be maintained.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    paths = {'test.css': (storage, 'test.css')}
    
    try:
        # Get first yield
        gen = storage.post_process(paths, dry_run=True)
        first = next(gen)
        # Check structure
        if len(first) == 3 and isinstance(first[0], str) and isinstance(first[1], str) and isinstance(first[2], (bool, Exception)):
            return 'correct_tuple'
        return f'wrong_length_{len(first)}'
    except StopIteration:
        return 'no_yield'
    except Exception as e:
        return f'exception_{type(e).__name__}'

def probe_b1g0_05_keep_intermediate_files():
    """
    O07: Preserve keep_intermediate_files class attribute behavior (default True).
    PRESERVE: This tests existing behavior that must be maintained.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    # Check default value
    return HashedFilesMixin.keep_intermediate_files

def probe_b1g0_06_manifest_storage_inheritance():
    """
    O08: ManifestStaticFilesStorage should continue to inherit from ManifestFilesMixin and StaticFilesStorage.
    PRESERVE: This tests existing behavior that must be maintained.
    """
    from django.contrib.staticfiles.storage import ManifestStaticFilesStorage, ManifestFilesMixin, StaticFilesStorage
    
    # Check inheritance
    bases = ManifestStaticFilesStorage.__bases__
    has_manifest_mixin = any(issubclass(base, ManifestFilesMixin) for base in bases)
    has_static_files_storage = any(issubclass(base, StaticFilesStorage) for base in bases)
    
    return (has_manifest_mixin, has_static_files_storage)

def probe_b1g0_07_adjustable_vs_non_adjustable():
    """
    O01 [A vs D]: Different handling of adjustable vs non-adjustable files.
    Tests whether non-adjustable files are yielded in first pass and adjustable only at end.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            # Only .css files are adjustable
            self.patterns = (
                ("*.css", (r"url\((.*?)\)",)),
                ("*.js", ()),  # No patterns for JS, so not adjustable
            )
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            if name.endswith('.css'):
                return io.BytesIO(b"body { background: url('test.png'); }")
            else:
                return io.BytesIO(b"console.log('test');")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    paths = {
        'style.css': (storage, 'style.css'),
        'script.js': (storage, 'script.js'),
    }
    
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    # Count yields for each file type
    css_count = sum(1 for y in yields if y and y[0] == 'style.css')
    js_count = sum(1 for y in yields if y and y[0] == 'script.js')
    
    return (css_count, js_count)

def probe_b1g0_08_error_handling_order():
    """
    O01 [C vs D]: Different error handling - C yields errors immediately, D yields them immediately too but with different logic.
    Tests order of error yields vs final results.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            # Return content that will cause an error in processing
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    # Force an error by making _post_process return an exception
    # We'll mock the _post_process method to return an exception on second call
    original_post_process = storage._post_process
    
    def mock_post_process(paths, adjustable_paths, hashed_files):
        # First call returns normal result
        if not hasattr(mock_post_process, 'called'):
            mock_post_process.called = True
            # Return normal result for first call
            for name in paths:
                yield name, f"{name}.hash", True, False
        else:
            # Second call returns exception
            for name in paths:
                yield name, None, ValueError("Test error"), False
    
    storage._post_process = mock_post_process
    
    paths = {'test.css': (storage, 'test.css')}
    
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    # Check if error appears before or after other yields
    error_positions = []
    for i, y in enumerate(yields):
        if len(y) >= 3 and isinstance(y[2], Exception):
            error_positions.append(i)
    
    return error_positions

def probe_b1g0_09_final_hash_consistency():
    """
    O01 [B vs C]: Different approaches to tracking final hashes - B tracks changes, C stores final state.
    Tests whether the same file yields the same hash across all passes or just the final one.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    paths = {'test.css': (storage, 'test.css')}
    
    # Capture all yields
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    # Extract hashes for test.css
    hashes = [y[1] for y in yields if y and len(y) >= 2 and y[0] == 'test.css' and y[1] is not None]
    
    return hashes

def probe_b1g0_10_multiple_adjustable_files():
    """
    O01 [A vs C]: Different ordering of final yields - A yields in adjustable_paths order, C sorts by path level.
    Tests ordering of final yields for multiple adjustable files.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    # Multiple adjustable files at different path depths
    paths = {
        'a.css': (storage, 'a.css'),
        'dir/b.css': (storage, 'dir/b.css'),
        'dir/sub/c.css': (storage, 'dir/sub/c.css'),
    }
    
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    # Extract order of adjustable files in yields
    adjustable_order = [y[0] for y in yields if y and y[0] in paths and y[0].endswith('.css')]
    
    return adjustable_order

def probe_b1g0_11_runtime_error_message():
    """
    O04: Preserve exact RuntimeError message 'Max post-process passes exceeded.'.
    PRESERVE: This tests existing behavior that must be maintained.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    # Check the exact message in the code
    # Since we can't access the source, we'll test by triggering it
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    storage.max_post_process_passes = 0
    
    paths = {'test.css': (storage, 'test.css')}
    
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    # Look for the exact message
    for y in yields:
        if len(y) >= 3 and isinstance(y[2], RuntimeError):
            return str(y[2])
    
    return 'no_runtime_error'

def probe_b1g0_12_dry_run_with_errors():
    """
    O05 [A vs D]: Different error handling in dry_run mode - both should handle errors the same way.
    Tests that errors are still yielded in dry_run mode.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    # Mock _post_process to return an error
    def mock_post_process(paths, adjustable_paths, hashed_files):
        for name in paths:
            yield name, None, ValueError("Dry run error"), False
    
    storage._post_process = mock_post_process
    
    paths = {'test.css': (storage, 'test.css')}
    
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    error_count = sum(1 for y in yields if len(y) >= 3 and isinstance(y[2], Exception))
    
    return error_count

def probe_b1g0_13_non_adjustable_file_processing():
    """
    O01 [A vs B]: A yields non-adjustable files in first pass, B yields all files including non-adjustable in every pass.
    Tests count of non-adjustable file yields.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            # No patterns for .txt files, so they're non-adjustable
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"plain text")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    paths = {
        'test.txt': (storage, 'test.txt'),
        'style.css': (storage, 'style.css'),
    }
    
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    txt_count = sum(1 for y in yields if y and y[0] == 'test.txt')
    
    return txt_count

def probe_b1g0_14_intermediate_file_tracking():
    """
    O07 [B vs C]: Different approaches to tracking intermediate files - B tracks hash changes, C stores final state.
    Tests whether intermediate files are tracked correctly when hashes change.
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class TestStorage(HashedFilesMixin):
        def __init__(self):
            self.hashed_files = {}
            self._patterns = {}
            self.patterns = (("*.css", (r"url\((.*?)\)",)),)
            super().__init__()
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            return name
        
        def open(self, name):
            return io.BytesIO(b"body { background: url('test.png'); }")
        
        def delete(self, name):
            pass
    
    storage = TestStorage()
    paths = {'test.css': (storage, 'test.css')}
    
    # Capture all yields
    yields = []
    try:
        for result in storage.post_process(paths, dry_run=True):
            yields.append(result)
    except Exception:
        pass
    
    # Count total yields for this file
    test_css_yields = [y for y in yields if y and y[0] == 'test.css']
    
    return len(test_css_yields)

def probe_b1g0_15_manifest_storage_post_process():
    """
    O08: ManifestStaticFilesStorage should work correctly with fixed post_process.
    Tests that ManifestStaticFilesStorage's post_process works without crashing.
    """
    try:
        from django.contrib.staticfiles.storage import ManifestStaticFilesStorage
        from django.conf import settings
        
        # Mock settings
        original_static_url = getattr(settings, 'STATIC_URL', None)
        if original_static_url is None:
            settings.STATIC_URL = '/static/'
        
        try:
            storage = ManifestStaticFilesStorage()
            # Try to call post_process with minimal args
            # We need to provide a paths dict
            paths = {'test.css': (storage, 'test.css')}
            
            # This should not crash
            gen = storage.post_process(paths, dry_run=True)
            # Try to get first item
            try:
                first = next(gen)
                return 'success'
            except StopIteration:
                return 'empty_generator'
            except Exception as e:
                return f'exception_{type(e).__name__}'
        finally:
            if original_static_url is None:
                delattr(settings, 'STATIC_URL')
            else:
                settings.STATIC_URL = original_static_url
    except ImportError:
        return 'import_error'
    except Exception as e:
        return f'exception_{type(e).__name__}'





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
