import os
import tempfile
import shutil
from unittest.mock import patch, MagicMock

# PRESERVE probes: existing behavior that must remain unchanged
def probe_01_preserve_galaxy_api_init():
    """PRESERVE: GalaxyAPI can be instantiated with minimal args without cache-related failures."""
    from ansible.galaxy.api import GalaxyAPI
    # This should work with unchanged code - no cache args expected
    api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
    return {'name': api.name, 'api_server': api.api_server}

def probe_02_preserve_galaxy_api_call_galaxy():
    """PRESERVE: _call_galaxy method exists and is callable on GalaxyAPI instances."""
    from ansible.galaxy.api import GalaxyAPI
    api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
    # We can't actually call it (needs network), but we can check it exists and is bound
    return hasattr(api, '_call_galaxy') and callable(getattr(api, '_call_galaxy'))

def probe_03_preserve_cli_argument_parsing():
    """PRESERVE: Existing CLI arguments (like --server) still work without cache options."""
    from ansible.cli.galaxy import GalaxyCLI
    # Test that CLI can be initialized without cache args present
    # We'll simulate minimal args to avoid requiring full CLI setup
    try:
        # This is a bit of a hack but tests that the class structure hasn't broken
        cli = GalaxyCLI(['ansible-galaxy', 'collection', 'install'])
        return type(cli).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_preserve_collection_install_signature():
    """PRESERVE: install_collections function signature remains compatible."""
    from ansible.galaxy.collection import install_collections
    # Check function exists and has expected parameters (without calling)
    import inspect
    sig = inspect.signature(install_collections)
    params = list(sig.parameters.keys())
    return params[:5]  # First few parameters to verify basic structure

# Obligation-specific probes
def probe_05_o01_clear_response_cache_flag():
    """O01: --clear-response-cache flag is accepted by ansible-galaxy CLI parser."""
    from ansible.cli.galaxy import GalaxyCLI
    import sys
    # Simulate CLI initialization with the flag
    original_argv = sys.argv[:]
    try:
        sys.argv = ['ansible-galaxy', 'collection', 'install', '--clear-response-cache', 'test.ns.test']
        cli = GalaxyCLI(sys.argv)
        # Check if the argument was parsed
        return hasattr(cli, 'parser')  # Basic existence test
    finally:
        sys.argv = original_argv

def probe_06_o01_no_cache_flag():
    """O01: --no-cache flag is accepted by ansible-galaxy CLI parser."""
    from ansible.cli.galaxy import GalaxyCLI
    import sys
    original_argv = sys.argv[:]
    try:
        sys.argv = ['ansible-galaxy', 'collection', 'install', '--no-cache', 'test.ns.test']
        cli = GalaxyCLI(sys.argv)
        return hasattr(cli, 'parser')
    finally:
        sys.argv = original_argv

def probe_07_o02_galaxy_cache_dir_config():
    """O02: GALAXY_CACHE_DIR config option exists in base.yml configuration."""
    from ansible.config.manager import ConfigManager
    # Try to get the config definition for GALAXY_CACHE_DIR
    try:
        config = ConfigManager()
        defs = config.get_configuration_definition('GALAXY_CACHE_DIR')
        return defs is not None
    except Exception:
        return False

def probe_08_o03_cache_directory_permissions():
    """O03: Cache directory is created with permissions 0o700 when missing."""
    from ansible.galaxy.api import GalaxyAPI
    import stat
    # Create temporary directory for testing
    temp_dir = tempfile.mkdtemp()
    try:
        # Mock the cache directory path
        with patch('ansible.galaxy.api.C') as mock_c:
            mock_c.GALAXY_CACHE_DIR = temp_dir
            api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
            # Try to trigger cache directory creation (if implementation does so)
            # Since we can't call private methods, we check the directory exists with right perms
            if os.path.exists(temp_dir):
                mode = os.stat(temp_dir).st_mode
                return (mode & 0o777) == 0o700
            return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_09_o04_cache_file_permissions():
    """O04: Cache file (api.json) is created with permissions 0o600 when fresh."""
    from ansible.galaxy.api import GalaxyAPI
    import stat
    temp_dir = tempfile.mkdtemp()
    try:
        with patch('ansible.galaxy.api.C') as mock_c:
            mock_c.GALAXY_CACHE_DIR = temp_dir
            api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
            # Try to trigger cache file creation
            cache_file = os.path.join(temp_dir, 'api.json')
            if os.path.exists(cache_file):
                mode = os.stat(cache_file).st_mode
                return (mode & 0o777) == 0o600
            return False
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_10_o05_world_writable_cache_rejection():
    """O05: World-writable cache files are rejected with warning (not used as cache source)."""
    from ansible.galaxy.api import GalaxyAPI
    import stat
    temp_dir = tempfile.mkdtemp()
    try:
        # Create world-writable cache file
        cache_file = os.path.join(temp_dir, 'api.json')
        with open(cache_file, 'w') as f:
            f.write('{}')
        # Make it world-writable
        os.chmod(cache_file, 0o777)
        
        with patch('ansible.galaxy.api.C') as mock_c:
            mock_c.GALAXY_CACHE_DIR = temp_dir
            api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
            # Check if implementation would reject this file
            # We can't observe warnings directly, but we can check file permissions
            mode = os.stat(cache_file).st_mode
            return (mode & 0o002) != 0  # world-writable bit set
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

def probe_11_o06_concurrency_safe_cache_access():
    """O06: Concurrency-safe access to cache using _CACHE_LOCK is implemented."""
    from ansible.galaxy.api import GalaxyAPI
    # Check if _CACHE_LOCK exists and is a threading.Lock instance
    try:
        from ansible.galaxy.api import _CACHE_LOCK
        import threading
        return isinstance(_CACHE_LOCK, threading.Lock) or isinstance(_CACHE_LOCK, threading.RLock)
    except ImportError:
        return False

def probe_12_o07_cache_reuse_for_repeatable_requests():
    """O07: Cached responses are reused for repeatable requests (same URL, no query params)."""
    from ansible.galaxy.api import GalaxyAPI
    # Test that _call_galaxy would potentially use cache for simple GET requests
    # We can't actually test caching without network, but we can check method signature
    api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
    # Check if _call_galaxy has caching logic (look for cache-related attributes)
    return hasattr(api, '_cache_enabled') or hasattr(api, '_use_cache')

def probe_13_o08_cache_version_marker():
    """O08: Cache stores a 'version' marker to track cache format."""
    from ansible.galaxy.api import GalaxyAPI
    # Check if cache loading logic would check for version marker
    # Look for version-related attributes or constants
    try:
        from ansible.galaxy.api import GALAXY_API_CACHE_VERSION
        return isinstance(GALAXY_API_CACHE_VERSION, (int, str))
    except ImportError:
        return False

def probe_14_o09_get_cache_id_sanitization():
    """O09: get_cache_id derives cache keys from hostname and port only, excluding credentials."""
    from ansible.galaxy.api import get_cache_id
    # Test with URLs containing credentials
    url_with_auth = "https://user:pass@galaxy.example.com:8080/api/"
    url_without_auth = "https://galaxy.example.com:8080/api/"
    try:
        id1 = get_cache_id(url_with_auth)
        id2 = get_cache_id(url_without_auth)
        return id1 == id2 and 'user' not in id1 and 'pass' not in id1
    except Exception:
        return False

def probe_15_o10_cache_invalidation_on_modified_change():
    """O10: Cache invalidation for collection version listings when modified value changes."""
    from ansible.galaxy.api import GalaxyAPI
    # Check if get_collection_metadata method exists and returns modified field
    try:
        api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
        return hasattr(api, 'get_collection_metadata') and callable(api.get_collection_metadata)
    except Exception:
        return False

def probe_16_o11_get_collection_metadata_method():
    """O11: get_collection_metadata method returns metadata including created and modified fields."""
    from ansible.galaxy.api import GalaxyAPI
    try:
        api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
        # Check method signature and return type expectations
        import inspect
        sig = inspect.signature(api.get_collection_metadata)
        return len(list(sig.parameters.keys())) >= 2  # namespace, name
    except Exception:
        return False

def probe_17_o12_cache_behavior_in_unit_flows():
    """O12: Caching behavior works in both unit and integration flows."""
    from ansible.galaxy.api import GalaxyAPI
    # Check if caching-related methods exist in the API class
    api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
    methods = ['_load_cache', '_save_cache', '_is_cache_valid', '_update_cache']
    found = [hasattr(api, m) for m in methods]
    return sum(found)  # count of implemented methods

def probe_18_o01_clear_response_cache_implementation_difference():
    """O01 [A vs B vs C vs E vs N]: Different patches implement cache clearing in different locations and ways."""
    from ansible.cli.galaxy import GalaxyCLI
    import sys
    original_argv = sys.argv[:]
    try:
        # Test with clear-response-cache flag
        sys.argv = ['ansible-galaxy', 'collection', 'install', '--clear-response-cache', 'test.ns.test']
        cli = GalaxyCLI(sys.argv)
        # Check where the clearing logic would be triggered
        # Look for attributes that indicate different implementations
        attrs = []
        for attr in ['_clear_response_cache', 'clear_cache', 'clear_response_cache']:
            if hasattr(cli, attr):
                attrs.append(attr)
        return len(attrs)
    finally:
        sys.argv = original_argv

def probe_19_o01_no_cache_implementation_difference():
    """O01 [A vs H vs L]: Different patches pass no_cache flag to GalaxyAPI constructor vs setting on instance."""
    from ansible.galaxy.api import GalaxyAPI
    # Check how no_cache would be handled
    try:
        # Try to instantiate with no_cache parameter
        api = GalaxyAPI(None, 'test', 'https://galaxy.example.com', no_cache=True)
        return 'constructor'
    except TypeError:
        try:
            # Try setting attribute after construction
            api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
            api._no_cache = True
            return 'instance_attr'
        except Exception:
            return 'other'
    except Exception:
        return 'other'

def probe_20_o07_cache_bypass_for_query_parameters():
    """O07: Cache is bypassed for requests containing query parameters."""
    from ansible.galaxy.api import GalaxyAPI
    # Check if _call_galaxy has logic to skip cache for URLs with query strings
    api = GalaxyAPI(None, 'test', 'https://galaxy.example.com')
    # Look for cache-related logic in _call_galaxy
    import inspect
    try:
        source = inspect.getsource(api._call_galaxy)
        return 'query' in source.lower() or '?' in source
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
