import os
import tempfile
import shutil


def _ensure_django():
    from django.conf import settings
    if not settings.configured:
        settings.configure(DEBUG=False, STATIC_URL='/static/')


def _make_storage_class(**kwargs):
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.storage import FileSystemStorage

    class TestStorage(HashedFilesMixin, FileSystemStorage):
        pass

    for k, v in kwargs.items():
        setattr(TestStorage, k, v)

    return TestStorage


def _build_paths(source_storage):
    paths = {}
    _, files = source_storage.listdir('')
    for f in files:
        paths[f] = (source_storage, f)
    return paths


def _run_post_process(files_dict, storage_kwargs=None):
    """Helper: create source files, run post_process, return (yields, storage)."""
    _ensure_django()
    kw = storage_kwargs or {}
    TestStorage = _make_storage_class(**kw)

    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    try:
        for name, content in files_dict.items():
            full = os.path.join(src, name)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            mode = 'wb' if isinstance(content, bytes) else 'w'
            with open(full, mode) as f:
                f.write(content)

        from django.core.files.storage import FileSystemStorage
        src_st = FileSystemStorage(location=src)
        dst_st = TestStorage(location=dst)

        paths = _build_paths(src_st)
        results = list(dst_st.post_process(paths))
        return results, dst_st
    except Exception:
        shutil.rmtree(src, ignore_errors=True)
        shutil.rmtree(dst, ignore_errors=True)
        raise


def _cleanup_storage(storage):
    try:
        loc = storage.location
        if loc and os.path.isdir(loc):
            shutil.rmtree(loc, ignore_errors=True)
    except Exception:
        pass


# ── O01: each original file name yielded at most once ──────────────────────

def probe_01_adjustable_yield_counts():
    """O01: Count how many times each adjustable file name appears in post_process yields."""
    files = {
        'main.css': '@import "base.css";\nbody{margin:0}',
        'base.css': 'body{padding:0}',
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    counts = {}
    for name, hashed_name, processed in yields:
        if name != 'All':
            counts[name] = counts.get(name, 0) + 1
    return counts


def probe_02_mixed_file_yield_counts():
    """O01: Yield counts for a mix of adjustable and non-adjustable files."""
    files = {
        'style.css': '@import "other.css";',
        'other.css': 'body{color:red}',
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    counts = {}
    for name, hashed_name, processed in yields:
        if name != 'All':
            counts[name] = counts.get(name, 0) + 1
    return counts


def probe_03_max_yield_per_name():
    """O01: Maximum number of times any single original name is yielded."""
    files = {
        'a.css': '@import "b.css";',
        'b.css': 'body{color:red}',
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    counts = {}
    for name, _, _ in yields:
        if name != 'All':
            counts[name] = counts.get(name, 0) + 1
    return max(counts.values()) if counts else 0


# ── O02: yielded hashed name is the final one ──────────────────────────────

def probe_04_yielded_hashed_name_matches_final():
    """O02: Each yielded hashed_name should match the final entry in hashed_files."""
    files = {
        'a.css': '@import "b.css";',
        'b.css': '@import "c.css";',
        'c.css': 'body{color:blue}',
    }
    yields, st = _run_post_process(files)
    final = dict(st.hashed_files)
    _cleanup_storage(st)
    mismatches = []
    for name, hashed_name, processed in yields:
        if name != 'All' and name in final:
            if hashed_name != final[name]:
                mismatches.append((name, hashed_name, final[name]))
    return mismatches


def probe_05_intermediate_names_not_yielded():
    """O02: No intermediate (non-final) hashed names should appear in yields."""
    files = {
        'a.css': '@import "b.css";',
        'b.css': '@import "c.css";',
        'c.css': 'body{color:blue}',
    }
    yields, st = _run_post_process(files)
    final = dict(st.hashed_files)
    _cleanup_storage(st)
    intermediate_yielded = []
    for name, hashed_name, processed in yields:
        if name != 'All' and name in final and hashed_name != final[name]:
            intermediate_yielded.append(name)
    return intermediate_yielded


# ── O03: post_processed_files has no duplicates ────────────────────────────

def probe_06_post_processed_duplicate_count():
    """O03: Simulate collect() logic; count duplicate original paths in post_processed list."""
    files = {
        'style.css': '@import "base.css";',
        'base.css': 'body{margin:0}',
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    post_processed = []
    for original_path, processed_path, processed in yields:
        if isinstance(processed, Exception):
            continue
        if processed:
            post_processed.append(original_path)
    dup_count = len(post_processed) - len(set(post_processed))
    return dup_count


# ── O04: non-adjustable files yielded exactly once ─────────────────────────

def probe_07_non_adjustable_yield_count():
    """O04: A non-adjustable file (PNG) should be yielded exactly once."""
    files = {
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    count = sum(1 for n, _, _ in yields if n == 'icon.png')
    return count


def probe_08_non_adjustable_processed_flag():
    """O04: Non-adjustable file should have processed=True on its single yield."""
    files = {
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    for name, hashed_name, processed in yields:
        if name == 'icon.png':
            return processed
    return None


# ── O05: multi-pass substitution continues to work ─────────────────────────

def probe_09_nested_references_resolved():
    """O05: Nested CSS references (a->b->c) should be fully resolved after post_process."""
    files = {
        'a.css': '@import "b.css";',
        'b.css': '@import "c.css";',
        'c.css': 'body{color:blue}',
    }
    yields, st = _run_post_process(files)
    final = dict(st.hashed_files)
    _cleanup_storage(st)
    # Check that hashed_files has entries for all three files
    return sorted(final.keys())


def probe_10_multi_pass_actually_iterates():
    """O05: When substitutions are needed, more than one _post_process call occurs."""
    _ensure_django()

    call_count = [0]
    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.storage import FileSystemStorage

    class InstrumentedStorage(HashedFilesMixin, FileSystemStorage):
        def _post_process(self, paths, adjustable_paths, hashed_files):
            call_count[0] += 1
            return super()._post_process(paths, adjustable_paths, hashed_files)

    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    try:
        for name, content in {
            'a.css': '@import "b.css";',
            'b.css': '@import "c.css";',
            'c.css': 'body{color:blue}',
        }.items():
            with open(os.path.join(src, name), 'w') as f:
                f.write(content)

        from django.core.files.storage import FileSystemStorage as FS
        src_st = FS(location=src)
        dst_st = InstrumentedStorage(location=dst)
        paths = _build_paths(src_st)
        list(dst_st.post_process(paths))
        _cleanup_storage(dst_st)
        return call_count[0]
    except Exception:
        shutil.rmtree(src, ignore_errors=True)
        shutil.rmtree(dst, ignore_errors=True)
        raise


# ── O06: RuntimeError yield when max passes exceeded ───────────────────────

def probe_11_runtime_error_on_circular():
    """O06: Circular imports should produce a RuntimeError yield with name 'All'."""
    _ensure_django()

    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.storage import FileSystemStorage

    class LowMaxStorage(HashedFilesMixin, FileSystemStorage):
        max_post_process_passes = 2

    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    try:
        with open(os.path.join(src, 'a.css'), 'w') as f:
            f.write('@import "b.css";')
        with open(os.path.join(src, 'b.css'), 'w') as f:
            f.write('@import "a.css";')

        from django.core.files.storage import FileSystemStorage as FS
        src_st = FS(location=src)
        dst_st = LowMaxStorage(location=dst)
        paths = _build_paths(src_st)
        yields = list(dst_st.post_process(paths))
        _cleanup_storage(dst_st)

        for name, hashed_name, processed in yields:
            if name == 'All' and isinstance(processed, RuntimeError):
                return True
        return False
    except Exception:
        shutil.rmtree(src, ignore_errors=True)
        shutil.rmtree(dst, ignore_errors=True)
        raise


def probe_12_runtime_error_message():
    """O06: The RuntimeError message should be 'Max post-process passes exceeded.'"""
    _ensure_django()

    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.storage import FileSystemStorage

    class LowMaxStorage(HashedFilesMixin, FileSystemStorage):
        max_post_process_passes = 2

    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    try:
        with open(os.path.join(src, 'a.css'), 'w') as f:
            f.write('@import "b.css";')
        with open(os.path.join(src, 'b.css'), 'w') as f:
            f.write('@import "a.css";')

        from django.core.files.storage import FileSystemStorage as FS
        src_st = FS(location=src)
        dst_st = LowMaxStorage(location=dst)
        paths = _build_paths(src_st)
        yields = list(dst_st.post_process(paths))
        _cleanup_storage(dst_st)

        for name, hashed_name, processed in yields:
            if name == 'All' and isinstance(processed, RuntimeError):
                return str(processed)
        return None
    except Exception:
        shutil.rmtree(src, ignore_errors=True)
        shutil.rmtree(dst, ignore_errors=True)
        raise


# ── O07: _post_process returns 4-tuples ────────────────────────────────────

def probe_13_post_process_internal_tuple_length():
    """O07: _post_process should yield 4-tuples (name, hashed_name, processed, substitutions)."""
    _ensure_django()

    from django.contrib.staticfiles.storage import HashedFilesMixin
    from django.core.files.storage import FileSystemStorage

    class TestStorage(HashedFilesMixin, FileSystemStorage):
        pass

    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    try:
        with open(os.path.join(src, 'style.css'), 'w') as f:
            f.write('body{color:red}')
        with open(os.path.join(src, 'icon.png'), 'wb') as f:
            f.write(b'\x89PNG\r\n\x1a\n' + b'\x00' * 16)

        from django.core.files.storage import FileSystemStorage as FS
        src_st = FS(location=src)
        dst_st = TestStorage(location=dst)
        paths = _build_paths(src_st)

        from django.contrib.staticfiles.utils import matches_patterns
        adjustable_paths = [p for p in paths if matches_patterns(p, dst_st._patterns)]
        hashed_files = {}
        results = list(dst_st._post_process(paths, adjustable_paths, hashed_files))
        _cleanup_storage(dst_st)

        lengths = set()
        for item in results:
            lengths.add(len(item))
        return sorted(lengths)
    except Exception:
        shutil.rmtree(src, ignore_errors=True)
        shutil.rmtree(dst, ignore_errors=True)
        raise


# ── PRESERVE: hashed_files dict populated after post_process ───────────────

def probe_14_hashed_files_populated():
    """PRESERVE: hashed_files dict should contain entries for all processed files."""
    files = {
        'style.css': '@import "base.css";',
        'base.css': 'body{margin:0}',
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    keys = sorted(st.hashed_files.keys())
    _cleanup_storage(st)
    return keys


# ── PRESERVE: dry_run produces no yields ───────────────────────────────────

def probe_15_dry_run_no_yields():
    """PRESERVE: post_process with dry_run=True should yield nothing."""
    _ensure_django()
    TestStorage = _make_storage_class()

    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    try:
        with open(os.path.join(src, 'style.css'), 'w') as f:
            f.write('body{color:red}')

        from django.core.files.storage import FileSystemStorage
        src_st = FileSystemStorage(location=src)
        dst_st = TestStorage(location=dst)
        paths = _build_paths(src_st)
        yields = list(dst_st.post_process(paths, dry_run=True))
        _cleanup_storage(dst_st)
        return len(yields)
    except Exception:
        shutil.rmtree(src, ignore_errors=True)
        shutil.rmtree(dst, ignore_errors=True)
        raise


# ── PRESERVE: CSS content has references replaced ──────────────────────────

def probe_16_content_substitution_applied():
    """PRESERVE: After post_process, saved CSS file should contain hashed references."""
    files = {
        'main.css': '@import "base.css";',
        'base.css': 'body{margin:0}',
    }
    yields, st = _run_post_process(files)
    final = dict(st.hashed_files)
    _cleanup_storage(st)
    # Check that base.css has a hashed name different from the original
    base_hashed = final.get('base.css', '')
    return base_hashed != 'base.css' and '.' in base_hashed


# ── PRESERVE: non-adjustable files appear in yields ────────────────────────

def probe_17_non_adjustable_in_yield_names():
    """PRESERVE: Non-adjustable files should appear in the yield output."""
    files = {
        'style.css': 'body{color:red}',
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    names = [n for n, _, _ in yields if n != 'All']
    return names


# ── O01/O04 edge: CSS with no references yielded once ─────────────────────

def probe_18_css_no_refs_yield_count():
    """O01/O04: A CSS file with no @import/url should be yielded exactly once."""
    files = {
        'simple.css': 'body { color: red; }',
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    count = sum(1 for n, _, _ in yields if n == 'simple.css')
    return count


# ── O03: total post_processed count matches distinct file count ────────────

def probe_19_post_processed_count_vs_distinct():
    """O03: len(post_processed) should equal number of distinct processed files."""
    files = {
        'a.css': '@import "b.css";',
        'b.css': 'body{color:red}',
        'c.css': 'body{margin:0}',
        'icon.png': b'\x89PNG\r\n\x1a\n' + b'\x00' * 16,
    }
    yields, st = _run_post_process(files)
    _cleanup_storage(st)
    post_processed = []
    for original_path, processed_path, processed in yields:
        if isinstance(processed, Exception):
            continue
        if processed:
            post_processed.append(original_path)
    return {
        'total': len(post_processed),
        'distinct': len(set(post_processed)),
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
