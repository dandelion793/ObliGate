import io
import json
import os
import re
import sys
from unittest.mock import Mock, patch

import io
import sys
from unittest.mock import patch, MagicMock

def probe_efcs_s0_r1_dry_run_false_yields():
    """
    O05: post_process should yield when dry_run=False (preserve behavior)
    """
    import io
    import os
    
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            # Return different content for different files to enable hashing differences
            if name == 'test.css':
                return io.BytesIO(b"body { color: red; }")
            elif name == 'test.js':
                return io.BytesIO(b"console.log('hello');")
            else:
                return io.BytesIO(b"")
        
        def exists(self, name):
            return False
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    # Create paths with both non-adjustable and adjustable files
    # Adjustable files are those that contain references to other static files (e.g., CSS with url() references)
    # The patches differ in how they handle files that appear in multiple passes
    # We need at least one file that is in adjustable_paths to trigger the multi-pass logic
    mixin = HashedFilesMixin()
    mixin._patterns = {
        'css': {'*': True},
        'js': {'*': True},
    }
    # Set max_post_process_passes to 2 to ensure multiple passes occur
    mixin.max_post_process_passes = 2
    
    # Create paths where some files are "adjustable" (i.e., contain references that need resolution)
    # The patches use `adjustable_paths` parameter to determine which files get multiple passes
    # We need to pass an `adjustable_paths` dict containing at least one file to trigger the differing logic
    paths = {
        'test.css': (MockStorage(), 'test.css'),
        'test.js': (MockStorage(), 'test.js'),
    }
    
    # Pass adjustable_paths containing at least one file to trigger the multi-pass logic
    # This is the key: the patches only diverge when adjustable_paths is non-empty
    adjustable_paths = {'test.css': (MockStorage(), 'test.css')}
    
    yields = []
    try:
        # Call post_process with dry_run=False and adjustable_paths
        for item in mixin.post_process(paths, adjustable_paths=adjustable_paths, dry_run=False):
            yields.append(item)
    except Exception as e:
        # Capture exception info to distinguish patches that yield errors differently
        yields.append(('ERROR', type(e).__name__, str(e)))
    
    # Return detailed information about what was yielded, including counts per filename
    # This will reveal differences: Patch A/D yield non-adjustable files immediately and adjustable ones once at end
    # Patch B yields only when hashed_name changes (so may yield same file multiple times if hash changes)
    # Patch C collects all and yields once at end (sorted by path depth)
    filename_counts = {}
    for item in yields:
        if isinstance(item, tuple) and len(item) >= 2 and isinstance(item[0], str):
            name = item[0]
            filename_counts[name] = filename_counts.get(name, 0) + 1
    
    return {
        'non_dry_run_yields_count': len(yields),
        'non_dry_run_yields': bool(yields),
        'yields': yields,
        'filename_counts': filename_counts,
        'adjustable_paths_count': len(adjustable_paths),
        'paths_count': len(paths),
    }

def probe_efcs_s0_r2_dry_run_false_yields():
    """
    O05: post_process should yield when dry_run=False (preserve behavior)
    """
    import io
    import os
    
    from django.contrib.staticfiles.storage import HashedFilesMixin
    
    class MockStorage:
        def __init__(self):
            self._files = {}
        
        def open(self, name):
            # Return content that contains a reference to another static file (making it "adjustable")
            # This triggers the multi-pass logic and ensures _post_process returns different hashed names across passes
            if name == 'test.css':
                # Contains a url() reference to another file, so it's adjustable
                return io.BytesIO(b"body { background: url('logo.png'); color: red; }")
            elif name == 'test.js':
                return io.BytesIO(b"console.log('hello');")
            elif name == 'logo.png':
                # This referenced file must exist in paths for the hashing logic to resolve references
                return io.BytesIO(b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR")
            else:
                return io.BytesIO(b"")
        
        def exists(self, name):
            # Simulate that logo.png exists so references can be resolved
            return name == 'logo.png'
        
        def _save(self, name, content):
            self._files[name] = content.read()
            return name
        
        def clean_name(self, name):
            return name.replace('\\', '/')
        
        def hash_key(self, name):
            return name
    
    # Create storage instance with realistic patterns that match CSS files
    mixin = HashedFilesMixin()
    mixin._patterns = {
        'css': {'*': True},
        'js': {'*': True},
        'png': {'*': True},
    }
    # Set max_post_process_passes to 2 to ensure multiple passes occur
    mixin.max_post_process_passes = 2
    
    # Create paths where 'test.css' is adjustable because it contains a url() reference
    # and 'logo.png' is included so the reference resolution can happen
    # The patches differ in how they handle yielding for adjustable files across passes
    paths = {
        'test.css': (MockStorage(), 'test.css'),
        'test.js': (MockStorage(), 'test.js'),
        'logo.png': (MockStorage(), 'logo.png'),
    }
    
    # adjustable_paths should contain files that need multiple passes due to references
    # 'test.css' contains a url('logo.png') reference, so it's adjustable
    # This is the key trigger for the differing logic in all patches
    adjustable_paths = {'test.css': (MockStorage(), 'test.css')}
    
    # Patch B specifically checks for hashed_name changes, so we need to ensure
    # that the hashed_name actually changes between passes. To do this, we make
    # the hashing depend on content that changes when references are resolved.
    # We'll use a custom storage that returns different content on subsequent reads
    # to simulate the effect of reference resolution changing the file content.
    
    class ContentChangingStorage(MockStorage):
        def __init__(self):
            super().__init__()
            self.read_count = {}
        
        def open(self, name):
            self.read_count[name] = self.read_count.get(name, 0) + 1
            # First read: original content with reference
            # Second read: content with reference resolved (different hash)
            if name == 'test.css':
                if self.read_count[name] == 1:
                    # Original content with url('logo.png')
                    return io.BytesIO(b"body { background: url('logo.png'); color: red; }")
                else:
                    # After processing, the url is replaced with hashed version
                    # This would produce a different hash, triggering Patch B's conditional yield
                    return io.BytesIO(b"body { background: url('logo.1234567890ab.png'); color: red; }")
            elif name == 'logo.png':
                return io.BytesIO(b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR")
            else:
                return io.BytesIO(b"")
        
        def exists(self, name):
            return name == 'logo.png'
    
    # Use the content-changing storage for test.css to ensure hashed_name changes between passes
    paths = {
        'test.css': (ContentChangingStorage(), 'test.css'),
        'test.js': (MockStorage(), 'test.js'),
        'logo.png': (MockStorage(), 'logo.png'),
    }
    adjustable_paths = {'test.css': (ContentChangingStorage(), 'test.css')}
    
    yields = []
    try:
        # Call post_process with dry_run=False and adjustable_paths
        for item in mixin.post_process(paths, adjustable_paths=adjustable_paths, dry_run=False):
            yields.append(item)
    except Exception as e:
        # Capture exception info to distinguish patches that yield errors differently
        yields.append(('ERROR', type(e).__name__, str(e)))
    
    # Return detailed information about what was yielded, including counts per filename
    # and the sequence of yields to distinguish ordering differences (Patch C sorts by path depth)
    filename_sequence = []
    for item in yields:
        if isinstance(item, tuple) and len(item) >= 2 and isinstance(item[0], str):
            name = item[0]
            filename_sequence.append(name)
    
    # Count yields per filename
    filename_counts = {}
    for item in yields:
        if isinstance(item, tuple) and len(item) >= 2 and isinstance(item[0], str):
            name = item[0]
            filename_counts[name] = filename_counts.get(name, 0) + 1
    
    # Also capture the full yield tuples to see differences in hashed_name values and ordering
    full_yields = []
    for item in yields:
        if isinstance(item, tuple) and len(item) >= 3:
            # Normalize to avoid byte/string differences in representation
            name = str(item[0]) if item[0] is not None else None
            hashed_name = str(item[1]) if item[1] is not None else None
            processed_type = type(item[2]).__name__ if not isinstance(item[2], (str, bool, type(None))) else str(item[2])
            full_yields.append((name, hashed_name, processed_type))
        else:
            full_yields.append(str(item))
    
    return {
        'non_dry_run_yields_count': len(yields),
        'non_dry_run_yields': bool(yields),
        'yields': yields,
        'filename_counts': filename_counts,
        'filename_sequence': filename_sequence,
        'full_yields': full_yields,
        'adjustable_paths_count': len(adjustable_paths),
        'paths_count': len(paths),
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
