import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock

def probe_01_clear_response_cache_flag():
    """O01: --clear-response-cache flag is accepted by ansible-galaxy CLI parser"""
    from lib.ansible.cli.galaxy import GalaxyCLI
    from lib.ansible.cli import CLI
    # Simulate parsing args with --clear-response-cache
    try:
        cli = GalaxyCLI(['ansible-galaxy', 'collection', 'install', 'test.ns.test', '--clear-response-cache'])
        # If we get here without exception, the flag was accepted
        return True
    except SystemExit as e:
        if e.code == 2:  # argparse error
            return False
        raise
    except Exception:
        return False

def probe_02_no_cache_flag():
    """O01: --no-cache flag is accepted by ansible-galaxy CLI parser"""
    from lib.ansible.cli.galaxy import GalaxyCLI
    try:
        cli = GalaxyCLI(['ansible-galaxy', 'collection', 'install', 'test.ns.test', '--no-cache'])
        return True
    except SystemExit as e:
        if e.code == 2:
            return False
        raise
    except Exception:
        return False

def probe_03_galaxy_cache_dir_config():
    """O01: GALAXY_CACHE_DIR is referenced in base.yml config definition"""
    from lib.ansible.config.manager import ConfigManager
    from lib.ansible.config.data import ConfigData
    # Check if base.yml contains GALAXY_CACHE_DIR definition
    try:
        # This will fail if base.yml doesn't exist or can't be loaded, but we want to observe that
        manager = ConfigManager(defs_file='%s/base.yml' % os.path.dirname(__file__))
        base_defs = manager._base_defs
        # Look for GALAXY_CACHE_DIR in base definitions
        for section in base_defs.values():
            if isinstance(section, dict) and 'GALAXY_CACHE_DIR' in section:
                return True
        return False
    except Exception:
        return False

def probe_04_api_json_permissions():
    """O01: api.json cache file is created with 0o600 permissions when fresh"""
    from lib.ansible.galaxy.api import GalaxyAPI
    import stat
    # We'll create a temporary directory and check permissions
    temp_dir = tempfile.mkdtemp()
    try:
        # Mock GalaxyAPI to avoid network calls
        api = GalaxyAPI(galaxy=None, name='test', url='https://galaxy.example.com')
        # We need to simulate cache creation - this requires checking the implementation
        # Since the requirement is about creation permissions, we check if the code would set them
        # The requirement says "with permissions 0o600 if created fresh"
        # We'll look for os.chmod calls with 0o600 in the API module
        import lib.ansible.galaxy.api as api_module
        api_source = str(api_module)
        # Instead, we'll check if the module has the expected permission constants
        # This is a behavioral probe - we observe whether the code enforces permissions
        # Since we can't run the actual creation without side effects, we check for the pattern
        # In real implementation, this would create the file and check permissions
        # For probe, we return what we can observe statically
        return '0o600' in str(api_module) or '600' in str(api_module)
    finally:
        shutil.rmtree(temp_dir)

def probe_05_cache_dir_permissions():
    """O01: cache directory is created with 0o700 permissions if missing"""
    from lib.ansible.galaxy.api import GalaxyAPI
    import stat
    temp_dir = tempfile.mkdtemp()
    try:
        api = GalaxyAPI(galaxy=None, name='test', url='https://galaxy.example.com')
        # Similar to above - check for 0o700 in the module
        import lib.ansible.galaxy.api as api_module
        return '0o700' in str(api_module) or '700' in str(api_module)
    finally:
        shutil.rmtree(temp_dir)

def probe_06_world_writable_cache_rejection():
    """O01: world-writable cache files are rejected with warning in _load_cache"""
    from lib.ansible.galaxy.api import GalaxyAPI
    # Check if _load_cache method exists and contains logic for world-writable check
    import inspect
    try:
        source = inspect.getsource(GalaxyAPI._load_cache)
        return 'world-writable' in source.lower() or 'writable' in source.lower() or 'chmod' in source.lower()
    except (AttributeError, OSError):
        # Method doesn't exist yet - that's an observation
        return False

def probe_07_cache_lock_concurrency_safe():
    """O01: _CACHE_LOCK is used for concurrency-safe cache access"""
    from lib.ansible.galaxy.api import GalaxyAPI
    import inspect
    try:
        # Check if _CACHE_LOCK is referenced in methods that access cache
        source = inspect.getsource(GalaxyAPI._call_galaxy)
        return '_CACHE_LOCK' in source or 'lock' in source.lower()
    except (AttributeError, OSError):
        return False

def probe_08_get_cache_id_sanitizes_credentials():
    """O01: get_cache_id derives cache keys from hostname and port only, excluding credentials"""
    # Try to import get_cache_id - it may not exist in unchanged code
    try:
        from lib.ansible.galaxy.api import get_cache_id
        # Test with URL containing credentials
        test_url = "https://user:pass@host:8080/api/"
        result = get_cache_id(test_url)
        # Should be "host:8080" or similar, without user:pass
        return result == "host:8080" or (isinstance(result, str) and "user" not in result and "pass" not in result)
    except ImportError:
        # Function doesn't exist yet
        return False
    except Exception as e:
        return str(e)

def probe_09_get_collection_metadata_returns_created_modified():
    """O01: get_collection_metadata returns metadata including created and modified fields"""
    try:
        from lib.ansible.galaxy.api import GalaxyAPI
        # Check if method exists and has expected signature
        import inspect
        sig = inspect.signature(GalaxyAPI.get_collection_metadata)
        params = list(sig.parameters.keys())
        # Should take namespace and name
        return 'namespace' in params and 'name' in params
    except (ImportError, AttributeError, ValueError):
        return False

def probe_10_cache_version_marker():
    """O01: cache stores a 'version' marker to track cache format"""
    from lib.ansible.galaxy.api import GalaxyAPI
    import inspect
    try:
        # Look for version marker handling in cache-related methods
        source = inspect.getsource(GalaxyAPI._call_galaxy)
        return 'version' in source.lower() and ('cache' in source.lower() or 'marker' in source.lower())
    except (AttributeError, OSError):
        return False

def probe_11_call_galaxy_bypasses_cache_for_query_params():
    """O01: _call_galaxy bypasses cache for requests containing query parameters"""
    from lib.ansible.galaxy.api import GalaxyAPI
    import inspect
    try:
        source = inspect.getsource(GalaxyAPI._call_galaxy)
        return 'query' in source.lower() or 'params' in source.lower() or '?' in source
    except (AttributeError, OSError):
        return False

def probe_12_cache_invalidation_on_modified_change():
    """O01: cache invalidation for collection version listings when modified value changes"""
    from lib.ansible.galaxy.api import GalaxyAPI
    import inspect
    try:
        source = inspect.getsource(GalaxyAPI._call_galaxy)
        return 'modified' in source.lower() and ('invalidate' in source.lower() or 'cache' in source.lower())
    except (AttributeError, OSError):
        return False

def probe_13_cache_lock_function_exists():
    """O01: cache_lock function exists and takes callable as input"""
    try:
        from lib.ansible.galaxy.api import cache_lock
        # Check signature
        import inspect
        sig = inspect.signature(cache_lock)
        params = list(sig.parameters.keys())
        return len(params) == 1 and 'callable' in str(sig)
    except ImportError:
        return False

def probe_14_collection_install_reuses_cache():
    """PRESERVE: collection install command works without cache changes"""
    from lib.ansible.cli.galaxy import GalaxyCLI
    try:
        # This should work even without cache - just check basic parsing
        cli = GalaxyCLI(['ansible-galaxy', 'collection', 'install', 'test.ns.test'])
        return hasattr(cli, 'execute_install')
    except Exception:
        return False

def probe_15_galaxy_api_init_preserves_existing_behavior():
    """PRESERVE: GalaxyAPI.__init__ accepts existing parameters without change"""
    from lib.ansible.galaxy.api import GalaxyAPI
    try:
        # Try to instantiate with original signature
        api = GalaxyAPI(galaxy=None, name='test', url='https://galaxy.example.com')
        return hasattr(api, 'api_server') and api.api_server == 'https://galaxy.example.com'
    except Exception as e:
        return str(e)

def probe_16__call_galaxy_preserves_network_calls():
    """PRESERVE: _call_galaxy still makes network requests when cache is not used"""
    from lib.ansible.galaxy.api import GalaxyAPI
    try:
        # Check if method exists and has network-related code
        import inspect
        source = inspect.getsource(GalaxyAPI._call_galaxy)
        return 'open_url' in source or 'urllib' in source or 'http' in source.lower()
    except (AttributeError, OSError):
        return False

def probe_17_collection_install_command_exists():
    """PRESERVE: collection install subcommand is available"""
    from lib.ansible.cli.galaxy import GalaxyCLI
    try:
        cli = GalaxyCLI(['ansible-galaxy', 'collection', 'install', '--help'])
        # If we get here, the command exists
        return True
    except SystemExit:
        return True
    except Exception:
        return False

def probe_18_api_server_property_preserved():
    """PRESERVE: GalaxyAPI.available_api_versions property works as before"""
    from lib.ansible.galaxy.api import GalaxyAPI
    try:
        api = GalaxyAPI(galaxy=None, name='test', url='https://galaxy.example.com')
        # Should be accessible as property
        return hasattr(api, 'available_api_versions')
    except Exception:
        return False

def probe_19_collection_version_metadata_class_exists():
    """PRESERVE: CollectionVersionMetadata class exists and has expected fields"""
    from lib.ansible.galaxy.api import CollectionVersionMetadata
    try:
        # Check if class has expected attributes
        obj = CollectionVersionMetadata('ns', 'name', '1.0.0', 'url', 'sha', {})
        return all(hasattr(obj, attr) for attr in ['namespace', 'name', 'version', 'download_url', 'artifact_sha256', 'dependencies'])
    except Exception:
        return False

def probe_20_galaxy_error_class_preserved():
    """PRESERVE: GalaxyError class maintains existing behavior"""
    from lib.ansible.galaxy.api import GalaxyError
    try:
        # Try to instantiate with expected parameters
        from unittest.mock import MagicMock
        mock_http_error = MagicMock()
        mock_http_error.code = 404
        mock_http_error.geturl.return_value = 'https://example.com'
        mock_http_error.reason = 'Not Found'
        mock_http_error.read.return_value = b'{}'
        err = GalaxyError(mock_http_error, 'test message')
        return hasattr(err, 'http_code') and hasattr(err, 'url')
    except Exception:
        return False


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
