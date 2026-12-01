import sys
import tempfile
import os
import json
from io import StringIO

def probe_01_manifest_key_in_galaxy_yml():
    """O01: Implement support for a new manifest key in the `galaxy.yml` file that accepts a dictionary for configuring file inclusion and exclusion rules."""
    # Try to import ManifestControl to see if it exists
    try:
        from ansible.galaxy.collection import ManifestControl
        return {"has_ManifestControl": True}
    except ImportError:
        return {"has_ManifestControl": False}

def probe_02_manifest_directives_list():
    """O01: Ensure manifest directives support a directives list, allowing users to specify inclusion (`include`, `recursive-include`) and exclusion (`exclude`, `recursive-exclude`, `global-exclude`) patterns."""
    try:
        from ansible.galaxy.collection import ManifestControl
        mc = ManifestControl(directives=["include *.py", "exclude tests/"])
        return {"directives": mc.directives, "omit_default_directives": mc.omit_default_directives}
    except (ImportError, TypeError):
        return {"error": "ManifestControl not available or invalid instantiation"}

def probe_03_omit_default_directives_bool():
    """O01: Handle the `omit_default_directives` boolean, when true, all default inclusion rules are ignored."""
    try:
        from ansible.galaxy.collection import ManifestControl
        mc = ManifestControl(omit_default_directives=True)
        return {"omit_default_directives": mc.omit_default_directives}
    except (ImportError, TypeError):
        return {"error": "ManifestControl not available or invalid instantiation"}

def probe_04_manifest_replaces_build_ignore():
    """O01: Use the manifest directives to control which files and directories are included in the collection artifact when the manifest key is present, replacing the behavior of `build_ignore`."""
    # Check if _build_files_manifest accepts manifest param
    try:
        from ansible.galaxy.collection import _build_files_manifest
        import inspect
        sig = inspect.signature(_build_files_manifest)
        has_manifest_param = 'manifest' in sig.parameters
        return {"has_manifest_param": has_manifest_param}
    except (ImportError, ValueError):
        return {"has_manifest_param": False}

def probe_05_distlib_dependency_required():
    """O01: Require the `distlib` dependency when processing manifest directives; raise an error and halt the build if it is missing."""
    try:
        import distlib
        return {"has_distlib": True}
    except ImportError:
        return {"has_distlib": False}

def probe_06_build_files_manifest_routes_to_distlib():
    """O01: The `_build_files_manifest` function must accept the manifest dictionary as an additional parameter and route the processing to `_build_files_manifest_distlib` when `manifest` is provided."""
    try:
        from ansible.galaxy.collection import _build_files_manifest
        import inspect
        sig = inspect.signature(_build_files_manifest)
        params = list(sig.parameters.keys())
        # Check if it accepts manifest and whether _build_files_manifest_distlib exists
        has_manifest = 'manifest' in params
        try:
            from ansible.galaxy.collection import _build_files_manifest_distlib
            has_distlib_func = True
        except ImportError:
            has_distlib_func = False
        return {"has_manifest_param": has_manifest, "has_distlib_func": has_distlib_func}
    except (ImportError, ValueError):
        return {"has_manifest_param": False, "has_distlib_func": False}

def probe_07_inclusion_exclusion_handling():
    """O01: Implement correct inclusion and exclusion handling for files and directories according to the specified manifest directives."""
    # Try to instantiate ManifestControl with various directive types
    try:
        from ansible.galaxy.collection import ManifestControl
        directives = [
            "include README.md",
            "recursive-include docs *.rst",
            "exclude *.tmp",
            "recursive-exclude tests *",
            "global-exclude __pycache__"
        ]
        mc = ManifestControl(directives=directives)
        return {"directive_count": len(mc.directives), "first_directive": mc.directives[0] if mc.directives else None}
    except (ImportError, TypeError):
        return {"error": "ManifestControl not available or invalid instantiation"}

def probe_08_manifest_entries_include_type_and_checksum():
    """O01: Ensure manifest entries include file type and SHA256 checksum for files, and type for directories."""
    # Check expected keys in manifest entry structure
    try:
        from ansible.galaxy.collection import FileManifestEntryType
        # Since we can't instantiate type aliases directly, check if the type annotation exists
        return {"has_FileManifestEntryType": True}
    except ImportError:
        return {"has_FileManifestEntryType": False}

def probe_09_empty_manifest_dictionary():
    """O01: Support empty or minimal manifest dictionaries, producing a valid artifact manifest."""
    try:
        from ansible.galaxy.collection import ManifestControl
        mc = ManifestControl()
        return {"empty_directives": mc.directives, "default_omit": mc.omit_default_directives}
    except (ImportError, TypeError):
        return {"error": "ManifestControl not available"}

def probe_10_custom_directives_ordering():
    """O01: Allow insertion of custom manifest directives in addition to default directives, with proper ordering (defaults first, then user-supplied, then final exclusions)."""
    try:
        from ansible.galaxy.collection import ManifestControl
        mc = ManifestControl(directives=["include *.txt"])
        # We can't test ordering without actual processing, but we can verify the structure supports it
        return {"custom_directives_supported": True}
    except (ImportError, TypeError):
        return {"custom_directives_supported": False}

def probe_11_manifest_control_dataclass():
    """O01: A new public class `ManifestControl` is introduced in `lib/ansible/galaxy/collection/__init__.py` as a @dataclass."""
    try:
        from ansible.galaxy.collection import ManifestControl
        # Check if it's a dataclass by looking for __dataclass_fields__
        has_dataclass = hasattr(ManifestControl, '__dataclass_fields__')
        return {"is_dataclass": has_dataclass}
    except ImportError:
        return {"is_dataclass": False}

def probe_12_manifest_control_post_init():
    """O01: ManifestControl method: `__post_init__`. Allow a dict representing this dataclass to be splatted directly."""
    try:
        from ansible.galaxy.collection import ManifestControl
        # Test dict unpacking
        data = {"directives": ["include *.py"], "omit_default_directives": True}
        mc = ManifestControl(**data)
        return {"post_init_works": True, "directives": mc.directives, "omit_default_directives": mc.omit_default_directives}
    except (ImportError, TypeError, ValueError):
        return {"post_init_works": False}

def probe_13_preserve_build_files_manifest_signature():
    """PRESERVE: _build_files_manifest function signature unchanged for non-manifest cases."""
    try:
        from ansible.galaxy.collection import _build_files_manifest
        import inspect
        sig = inspect.signature(_build_files_manifest)
        # Original signature should have at least src_path, artifacts_manager, collection_meta
        params = list(sig.parameters.keys())
        required_params = ['src_path', 'artifacts_manager', 'collection_meta']
        has_required = all(p in params for p in required_params)
        return {"has_required_params": has_required, "param_count": len(params)}
    except (ImportError, ValueError):
        return {"has_required_params": False}

def probe_14_preserve_MANIFEST_FORMAT_constant():
    """PRESERVE: MANIFEST_FORMAT constant remains defined and unchanged."""
    try:
        from ansible.galaxy.collection import MANIFEST_FORMAT
        return {"MANIFEST_FORMAT": MANIFEST_FORMAT}
    except ImportError:
        return {"MANIFEST_FORMAT": None}

def probe_15_preserve_MANIFEST_FILENAME_constant():
    """PRESERVE: MANIFEST_FILENAME constant remains defined and unchanged."""
    try:
        from ansible.galaxy.collection import MANIFEST_FILENAME
        return {"MANIFEST_FILENAME": MANIFEST_FILENAME}
    except ImportError:
        return {"MANIFEST_FILENAME": None}

def probe_16_preserve_verify_local_collection_signature():
    """PRESERVE: verify_local_collection function signature and basic behavior unchanged."""
    try:
        from ansible.galaxy.collection import verify_local_collection
        import inspect
        sig = inspect.signature(verify_local_collection)
        params = list(sig.parameters.keys())
        # Should have local_collection, remote_collection, artifacts_manager
        has_expected = all(p in params for p in ['local_collection', 'remote_collection', 'artifacts_manager'])
        return {"has_expected_params": has_expected}
    except (ImportError, ValueError):
        return {"has_expected_params": False}

def probe_17_manifest_control_attributes():
    """O01: ManifestControl attributes: `directives` <list[str]> and `omit_default_directives` <bool>."""
    try:
        from ansible.galaxy.collection import ManifestControl
        mc = ManifestControl()
        return {
            "directives_type": type(mc.directives).__name__,
            "omit_default_directives_type": type(mc.omit_default_directives).__name__,
            "directives_default": mc.directives,
            "omit_default_directives_default": mc.omit_default_directives
        }
    except (ImportError, TypeError):
        return {"error": "ManifestControl not available"}

def probe_18_manifest_control_defaults():
    """O01: ManifestControl attributes defaults: `directives` defaults to empty list, `omit_default_directives` defaults to False."""
    try:
        from ansible.galaxy.collection import ManifestControl
        mc = ManifestControl()
        return {
            "directives_is_empty_list": mc.directives == [],
            "omit_default_directives_is_false": mc.omit_default_directives is False
        }
    except (ImportError, TypeError):
        return {"error": "ManifestControl not available"}

def probe_19_distlib_import_error_handling():
    """O01: Raise an error and halt the build if distlib is missing when manifest is used."""
    # Simulate missing distlib by temporarily removing it from sys.modules
    original_distlib = sys.modules.pop('distlib', None)
    try:
        # Try to import something that would require distlib
        from ansible.galaxy.collection import _build_files_manifest_distlib
        return {"distlib_required_for_distlib_func": True}
    except ImportError:
        return {"distlib_required_for_distlib_func": False}
    finally:
        if original_distlib is not None:
            sys.modules['distlib'] = original_distlib

def probe_20_manifest_control_dict_splatting():
    """O01: ManifestControl __post_init__ allows a dict representing this dataclass to be splatted directly."""
    try:
        from ansible.galaxy.collection import ManifestControl
        data = {"directives": ["exclude *.log"], "omit_default_directives": True}
        mc = ManifestControl(**data)
        # Verify the values were set correctly
        return {
            "splatting_works": True,
            "directives": mc.directives,
            "omit_default_directives": mc.omit_default_directives
        }
    except (ImportError, TypeError, ValueError) as e:
        return {"splatting_works": False, "error": str(e)}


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
