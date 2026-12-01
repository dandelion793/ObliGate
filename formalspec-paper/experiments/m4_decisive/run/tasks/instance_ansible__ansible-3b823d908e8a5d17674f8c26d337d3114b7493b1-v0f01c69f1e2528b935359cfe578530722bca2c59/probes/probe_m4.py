import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock

def probe_01_signature_accepts_cache_param():
    """O01: DataLoader.load_from_file must accept a `cache` parameter with at least the values 'none' and 'vaulted'."""
    from lib.ansible.parsing.dataloader import DataLoader
    # Check signature via inspection would require inspect module, but we can test callability
    # Instead, try to call with cache param and see if it's accepted (no TypeError for unexpected kwarg)
    # We'll use a mock file and minimal setup
    dl = DataLoader()
    # Try to get signature info by checking if cache is in __code__.co_varnames (simple heuristic)
    # Since we can't import inspect in probe, we test actual call with cache param on patched method
    # But better: check if method has cache in its signature by accessing __code__ if available
    try:
        sig = DataLoader.load_from_file.__code__.co_varnames
        return 'cache' in sig
    except AttributeError:
        return False

def probe_02_cache_none_does_not_use_internal_cache():
    """O01: When called with cache='none', must not add any entry to internal file cache."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    # Create a temporary file
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        # Call with cache='none'
        # We need to patch _get_file_contents to avoid actual file I/O and capture whether cache was used
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                try:
                    result = dl.load_from_file(temp_path, cache='none')
                except TypeError:
                    # If 'cache' param not accepted, this will raise, which is observable
                    return "cache_param_not_accepted"
        # Check cache state
        cache_size = len(dl._FILE_CACHE)
        return cache_size
    finally:
        os.unlink(temp_path)

def probe_03_cache_vaulted_on_vaulted_file_populates_cache():
    """O01: When called with cache='vaulted' on a vaulted file, must add parsed result to internal file cache."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    # Create a fake vaulted file content (simplified)
    vault_header = b"$ANSIBLE_VAULT;1.1;AES256\n"
    # We'll mock is_encrypted_file and _decrypt_if_vault_data to simulate vaulted file
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
        f.write(vault_header + b"fake_encrypted_content")
        temp_path = f.name
    try:
        with patch('lib.ansible.parsing.dataloader.is_encrypted_file') as mock_is_enc:
            mock_is_enc.return_value = True
            with patch.object(dl, '_decrypt_if_vault_data') as mock_decrypt:
                mock_decrypt.return_value = (b"key: value", False)
                with patch.object(dl, 'load') as mock_load:
                    mock_load.return_value = {"key": "value"}
                    try:
                        result = dl.load_from_file(temp_path, cache='vaulted')
                        cache_size = len(dl._FILE_CACHE)
                        return cache_size
                    except Exception as e:
                        return f"exception: {type(e).__name__}"
    finally:
        os.unlink(temp_path)

def probe_04_cache_vaulted_on_non_vaulted_file_does_not_populate_cache():
    """O01: When called with cache='vaulted' on a non-vaulted file, must not add to internal file cache (only vaulted files are cached)."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        # Mock _get_file_contents to return non-vaulted data
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                try:
                    result = dl.load_from_file(temp_path, cache='vaulted')
                    cache_size = len(dl._FILE_CACHE)
                    return cache_size
                except Exception as e:
                    return f"exception: {type(e).__name__}"
    finally:
        os.unlink(temp_path)

def probe_05_subsequent_cache_vaulted_returns_cached_result():
    """O01: When a file has already been loaded with cache='vaulted', subsequent call must return cached result."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        # First call
        with patch('lib.ansible.parsing.dataloader.is_encrypted_file') as mock_is_enc:
            mock_is_enc.return_value = False
            with patch.object(dl, '_get_file_contents') as mock_get:
                mock_get.return_value = (b"key: value", True)
                with patch.object(dl, 'load') as mock_load:
                    mock_load.return_value = {"key": "value"}
                    result1 = dl.load_from_file(temp_path, cache='vaulted')
        
        # Second call - should use cache
        with patch.object(dl, '_get_file_contents') as mock_get2:
            mock_get2.return_value = (b"should_not_be_used", True)
            with patch.object(dl, 'load') as mock_load2:
                mock_load2.return_value = {"should_not_be_used": True}
                result2 = dl.load_from_file(temp_path, cache='vaulted')
        
        # Check if _get_file_contents was called only once (we can't observe calls directly, so check cache size)
        # But we can check that result2 equals result1 (deep equality)
        return result1 == result2
    finally:
        os.unlink(temp_path)

def probe_06_cache_none_always_bypasses_cache():
    """O01: When only cache='none' is used, internal file cache must remain empty."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        # Call twice with cache='none'
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                dl.load_from_file(temp_path, cache='none')
                dl.load_from_file(temp_path, cache='none')
        return len(dl._FILE_CACHE)
    finally:
        os.unlink(temp_path)

def probe_07_cache_vaulted_on_vaulted_file_creates_cache_entry():
    """O01: Internal file cache must contain an entry if cache='vaulted' is used on a vaulted file."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
        f.write(b"$ANSIBLE_VAULT;1.1;AES256\nfake")
        temp_path = f.name
    try:
        with patch('lib.ansible.parsing.dataloader.is_encrypted_file') as mock_is_enc:
            mock_is_enc.return_value = True
            with patch.object(dl, '_decrypt_if_vault_data') as mock_decrypt:
                mock_decrypt.return_value = (b"key: value", False)
                with patch.object(dl, 'load') as mock_load:
                    mock_load.return_value = {"key": "value"}
                    dl.load_from_file(temp_path, cache='vaulted')
        return list(dl._FILE_CACHE.keys())
    finally:
        os.unlink(temp_path)

def probe_08_cache_param_rejects_invalid_values():
    """O01: Function must handle invalid cache values gracefully (e.g., raise TypeError or ignore)."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        # Try invalid cache value
        try:
            dl.load_from_file(temp_path, cache='invalid')
            return "accepted_invalid"
        except (TypeError, ValueError) as e:
            return f"rejected_invalid_{type(e).__name__}"
        except Exception as e:
            return f"other_exception_{type(e).__name__}"
    finally:
        os.unlink(temp_path)

def probe_09_default_cache_behavior_unchanged():
    """PRESERVE: Default cache=True behavior must remain unchanged (backward compatibility)."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                # Call with default cache (True)
                result1 = dl.load_from_file(temp_path)
                # Call again - should hit cache
                result2 = dl.load_from_file(temp_path)
        return result1 == result2
    finally:
        os.unlink(temp_path)

def probe_10_unsafe_flag_still_works_with_new_cache_param():
    """PRESERVE: unsafe flag must still work correctly with new cache parameter."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                # Call with unsafe=True and cache='none'
                result = dl.load_from_file(temp_path, cache='none', unsafe=True)
                # Should be same object (not deep copied)
                return type(result).__name__
    finally:
        os.unlink(temp_path)

def probe_11_json_only_flag_still_works_with_new_cache_param():
    """PRESERVE: json_only flag must still work correctly with new cache parameter."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write('{"key": "value"}')
        temp_path = f.name
    try:
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b'{"key": "value"}', True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                try:
                    result = dl.load_from_file(temp_path, cache='none', json_only=True)
                    return "json_only_works"
                except Exception as e:
                    return f"json_only_failed_{type(e).__name__}"
    finally:
        os.unlink(temp_path)

def probe_12_file_not_found_still_raises_correctly():
    """PRESERVE: FileNotFoundError equivalent must still be raised for missing files."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    try:
        dl.load_from_file("/non/existent/file", cache='none')
        return "no_exception"
    except Exception as e:
        return type(e).__name__

def probe_13_cache_none_on_vaulted_file_still_decrypts_each_time():
    """O01: cache='none' on vaulted file must decrypt each time (no caching), observable via call count."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='wb', delete=False) as f:
        f.write(b"$ANSIBLE_VAULT;1.1;AES256\nfake")
        temp_path = f.name
    try:
        call_count = 0
        def mock_decrypt(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            return (b"key: value", False)
        
        with patch('lib.ansible.parsing.dataloader.is_encrypted_file') as mock_is_enc:
            mock_is_enc.return_value = True
            with patch.object(dl, '_decrypt_if_vault_data', side_effect=mock_decrypt):
                with patch.object(dl, 'load') as mock_load:
                    mock_load.return_value = {"key": "value"}
                    dl.load_from_file(temp_path, cache='none')
                    dl.load_from_file(temp_path, cache='none')
        return call_count
    finally:
        os.unlink(temp_path)

def probe_14_cache_vaulted_on_same_file_twice_returns_same_object_id():
    """O01: Subsequent cache='vaulted' calls on same file should return same object (not deep copy) when unsafe=False."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        with patch('lib.ansible.parsing.dataloader.is_encrypted_file') as mock_is_enc:
            mock_is_enc.return_value = False
            with patch.object(dl, '_get_file_contents') as mock_get:
                mock_get.return_value = (b"key: value", True)
                with patch.object(dl, 'load') as mock_load:
                    mock_load.return_value = {"key": "value"}
                    result1 = dl.load_from_file(temp_path, cache='vaulted')
                    result2 = dl.load_from_file(temp_path, cache='vaulted')
        return id(result1) == id(result2)
    finally:
        os.unlink(temp_path)

def probe_15_cache_none_with_unicode_filename():
    """O01: cache='none' must work with unicode filenames."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    # Create temp file with unicode name
    with tempfile.NamedTemporaryFile(mode='w', suffix='测试.yml', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                result = dl.load_from_file(temp_path, cache='none')
        return isinstance(result, dict)
    finally:
        os.unlink(temp_path)

def probe_16_cache_vaulted_with_empty_string_filename():
    """O01: cache='vaulted' must handle empty string filename appropriately (should raise)."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    try:
        dl.load_from_file("", cache='vaulted')
        return "no_exception"
    except Exception as e:
        return type(e).__name__

def probe_17_cache_param_backward_compatibility_with_bool():
    """O01: cache parameter must still accept boolean values (True/False) for backward compatibility."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                # Try with cache=True (old way)
                result1 = dl.load_from_file(temp_path, cache=True)
                # Try with cache=False (old way)
                result2 = dl.load_from_file(temp_path, cache=False)
        return (isinstance(result1, dict), isinstance(result2, dict))
    finally:
        os.unlink(temp_path)

def probe_18_cache_none_does_not_call_path_dwim_twice():
    """O01: cache='none' should not cause redundant path resolution."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("key: value")
        temp_path = f.name
    try:
        call_count = 0
        original_path_dwim = dl.path_dwim
        def counting_path_dwim(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            return original_path_dwim(*args, **kwargs)
        dl.path_dwim = counting_path_dwim
        
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                dl.load_from_file(temp_path, cache='none')
                dl.load_from_file(temp_path, cache='none')
        return call_count
    finally:
        os.unlink(temp_path)
        dl.path_dwim = original_path_dwim

def probe_19_cache_vaulted_respects_basedir():
    """O01: cache='vaulted' must respect basedir setting when caching."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    dl.set_basedir("/tmp")
    with tempfile.NamedTemporaryFile(mode='w', delete=False, dir="/tmp") as f:
        f.write("key: value")
        temp_path = f.name
    try:
        with patch.object(dl, '_get_file_contents') as mock_get:
            mock_get.return_value = (b"key: value", True)
            with patch.object(dl, 'load') as mock_load:
                mock_load.return_value = {"key": "value"}
                dl.load_from_file(os.path.basename(temp_path), cache='vaulted')
        # Check if cache key uses resolved path
        cache_keys = list(dl._FILE_CACHE.keys())
        return [k for k in cache_keys if "/tmp" in k]
    finally:
        os.unlink(temp_path)

def probe_20_cache_none_on_relative_path():
    """O01: cache='none' must work correctly with relative paths."""
    from lib.ansible.parsing.dataloader import DataLoader
    dl = DataLoader()
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_path = os.path.join(tmpdir, "test.yml")
        with open(temp_path, "w") as f:
            f.write("key: value")
        try:
            with patch.object(dl, '_get_file_contents') as mock_get:
                mock_get.return_value = (b"key: value", True)
                with patch.object(dl, 'load') as mock_load:
                    mock_load.return_value = {"key": "value"}
                    result = dl.load_from_file("test.yml", cache='none')
            return isinstance(result, dict)
        except Exception as e:
            return f"exception_{type(e).__name__}"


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
