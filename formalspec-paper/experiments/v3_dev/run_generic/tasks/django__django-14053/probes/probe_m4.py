import io
import json
import os
import re
import sys
from unittest.mock import Mock, patch

def probe_01_duplicate_yields():
    """
    O01: post_process should yield each original filename exactly once when processing files with nested references
    Observes duplicate yields for the same filename in post_process output
    """
    # Import inside function to avoid early import errors
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    # Create a minimal mock storage that implements required methods
    class MockStorage:
        def __init__(self):
            self._files = {}
            self._deleted = []
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return name in self._files
        
        def delete(self, name):
            self._deleted.append(name)
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    # Create HashedFilesMixin instance
    mixin = HashedFilesMixin()
    mixin.max_post_process_passes = 2
    mixin.keep_intermediate_files = True
    mixin._patterns = {
        '*.css': [(re.compile(r'url\((.*?)\)'), 'url("%s")')]
    }
    
    # Mock paths dictionary: {name: (storage, path)}
    paths = {
        'test.css': (MockStorage(), 'test.css'),
    }
    
    # Capture yields
    yields = []
    try:
        for item in mixin.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Count occurrences of each original filename
    filename_counts = {}
    for name, _, _ in yields:
        filename_counts[name] = filename_counts.get(name, 0) + 1
    
    # Return counts for all filenames
    return filename_counts

def probe_02_single_yield_for_simple_case():
    """
    O01: post_process should yield each original filename exactly once when processing files with nested references
    Tests simple case with no nested references - should yield exactly once
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    mixin = HashedFilesMixin()
    mixin.max_post_process_passes = 1
    mixin.keep_intermediate_files = False
    mixin._patterns = {}
    
    paths = {
        'simple.css': (MockStorage(), 'simple.css'),
    }
    
    yields = []
    try:
        for item in mixin.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Count unique filenames yielded
    filenames = [name for name, _, _ in yields]
    return {'filenames': filenames, 'count': len(filenames), 'unique_count': len(set(filenames))}

def probe_03_yield_tuple_format():
    """
    O03: post_process should preserve yielding (name, hashed_name, processed) tuples
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    mixin = HashedFilesMixin()
    mixin._patterns = {}
    
    paths = {
        'test.css': (MockStorage(), 'test.css'),
    }
    
    yields = []
    try:
        for item in mixin.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    # Check format of first yield if any
    if yields:
        first = yields[0]
        return {
            'length': len(first),
            'types': [type(x).__name__ for x in first],
            'first_is_tuple': isinstance(first, tuple)
        }
    return {'yields': len(yields)}

def probe_04_max_passes_exception():
    """
    O04: post_process should raise RuntimeError('Max post-process passes exceeded.') when max passes exceeded
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    mixin = HashedFilesMixin()
    mixin.max_post_process_passes = 1
    mixin._patterns = {}
    
    # Create paths that would require multiple passes (simulate substitution needed)
    paths = {
        'test.css': (MockStorage(), 'test.css'),
    }
    
    # We'll catch the exception and return its string representation
    try:
        # Force the exception by mocking _post_process to always return substitutions
        with patch.object(mixin, '_post_process') as mock_post:
            mock_post.return_value = [('test.css', 'test.abc123.css', True, True)]
            list(mixin.post_process(paths, dry_run=True))
        return {'exception_raised': False}
    except RuntimeError as e:
        return {'exception_message': str(e), 'exception_type': type(e).__name__}
    except Exception as e:
        return {'other_exception': type(e).__name__, 'message': str(e)}

def probe_05_dry_run_no_yields():
    """
    O05: post_process should yield nothing when dry_run=True
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    mixin = HashedFilesMixin()
    mixin._patterns = {}
    
    paths = {
        'test.css': (MockStorage(), 'test.css'),
    }
    
    yields = []
    try:
        for item in mixin.post_process(paths, dry_run=True):
            yields.append(item)
    except Exception:
        pass
    
    return {'dry_run_yields_count': len(yields), 'dry_run_yields': yields}

def probe_06_dry_run_false_yields():
    """
    O05: post_process should yield when dry_run=False (preserve behavior)
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    mixin = HashedFilesMixin()
    mixin._patterns = {}
    
    paths = {
        'test.css': (MockStorage(), 'test.css'),
    }
    
    yields = []
    try:
        for item in mixin.post_process(paths, dry_run=False):
            yields.append(item)
    except Exception:
        pass
    
    return {'non_dry_run_yields_count': len(yields), 'non_dry_run_yields': bool(yields)}

def probe_07_max_passes_attribute():
    """
    O06: post_process should preserve max_post_process_passes class attribute (default value 5)
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    return {'max_post_process_passes': HashedFilesMixin.max_post_process_passes}

def probe_08_keep_intermediate_files_attribute():
    """
    O07: post_process should preserve keep_intermediate_files class attribute (default value True)
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    return {'keep_intermediate_files': HashedFilesMixin.keep_intermediate_files}

def probe_09_manifest_storage_inheritance():
    """
    O08: ManifestStaticFilesStorage should continue to inherit from ManifestFilesMixin and StaticFilesStorage
    """
    from django.contrib.staticfiles.storage import ManifestStaticFilesStorage, ManifestFilesMixin, StaticFilesStorage
    # Check MRO to verify inheritance
    mro = ManifestStaticFilesStorage.__mro__
    return {
        'inherits_from_manifest_files_mixin': ManifestFilesMixin in mro,
        'inherits_from_static_files_storage': StaticFilesStorage in mro,
        'mro_names': [cls.__name__ for cls in mro]
    }

def probe_10_post_process_signature():
    """
    PRESERVE: post_process method signature should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    import inspect
    sig = inspect.signature(HashedFilesMixin.post_process)
    params = list(sig.parameters.keys())
    return {
        'parameters': params,
        'has_paths': 'paths' in params,
        'has_dry_run': 'dry_run' in params,
        'has_options': '**options' in str(sig)
    }

def probe_11_patterns_attribute():
    """
    PRESERVE: patterns class attribute should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    patterns = HashedFilesMixin.patterns
    return {
        'patterns_length': len(patterns),
        'first_pattern': patterns[0] if patterns else None,
        'patterns_type': type(patterns).__name__
    }

def probe_12_default_template():
    """
    PRESERVE: default_template class attribute should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    return {'default_template': HashedFilesMixin.default_template}

def probe_13_hashed_name_behavior():
    """
    PRESERVE: hashed_name method behavior should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    class MockStorage(HashedFilesMixin):
        def __init__(self):
            super().__init__()
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    storage = MockStorage()
    # Test basic hashed_name call
    try:
        result = storage.hashed_name('test.css', ContentFile(b"content"))
        return {'hashed_name_result': result, 'result_type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_14_file_hash_behavior():
    """
    PRESERVE: file_hash method behavior should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.base import ContentFile
    
    mixin = HashedFilesMixin()
    content = ContentFile(b"test content")
    try:
        result = mixin.file_hash('test.txt', content)
        return {'file_hash_result': result, 'result_type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_15_url_converter_behavior():
    """
    PRESERVE: url_converter method behavior should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    import re
    
    mixin = HashedFilesMixin()
    # Create minimal hashed_files dict
    hashed_files = {}
    
    try:
        converter = mixin.url_converter('test.css', hashed_files)
        # Test that it's callable
        is_callable = callable(converter)
        # Test basic structure
        return {'is_callable': is_callable, 'type': type(converter).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_16_post_process_returns_generator():
    """
    PRESERVE: post_process should return a generator/iterator
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            return io.BytesIO(b"body { color: red; }")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    mixin = HashedFilesMixin()
    mixin._patterns = {}
    
    paths = {
        'test.css': (MockStorage(), 'test.css'),
    }
    
    try:
        result = mixin.post_process(paths, dry_run=True)
        return {
            'is_iterator': hasattr(result, '__iter__') and hasattr(result, '__next__'),
            'is_generator': type(result).__name__ == 'generator',
            'has_iter_method': hasattr(result, '__iter__')
        }
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_17_clean_name_behavior():
    """
    PRESERVE: clean_name method behavior should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    mixin = HashedFilesMixin()
    test_cases = ['test\\path.css', 'test/path.css', 'test\\mixed/path.css']
    results = []
    for case in test_cases:
        try:
            result = mixin.clean_name(case)
            results.append({'input': case, 'output': result})
        except Exception as e:
            results.append({'input': case, 'error': str(e)})
    
    return {'clean_name_results': results}

def probe_18_hash_key_behavior():
    """
    PRESERVE: hash_key method behavior should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    mixin = HashedFilesMixin()
    test_cases = ['test.css', 'path/test.css', '']
    results = []
    for case in test_cases:
        try:
            result = mixin.hash_key(case)
            results.append({'input': case, 'output': result})
        except Exception as e:
            results.append({'input': case, 'error': str(e)})
    
    return {'hash_key_results': results}

def probe_19_stored_name_behavior():
    """
    PRESERVE: stored_name method behavior should remain unchanged
    """
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    mixin = HashedFilesMixin()
    try:
        # This might fail without proper setup, but we want to observe the behavior
        result = mixin.stored_name('test.css')
        return {'stored_name_result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_20_manifest_files_mixin_post_process():
    """
    PRESERVE: ManifestFilesMixin.post_process should delegate to super().post_process
    """
    from django.contrib.staticfiles.storage import ManifestFilesMixin
    
    # Check if ManifestFilesMixin.post_process calls super().post_process
    # We'll inspect the source or check behavior
    import inspect
    try:
        source = inspect.getsource(ManifestFilesMixin.post_process)
        calls_super = 'super().post_process' in source or 'yield from super()' in source
        return {'calls_super': calls_super, 'source_length': len(source)}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}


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
