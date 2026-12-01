# PROBES for module_common module_utils resolution changes

import ast
import sys
from io import StringIO

def probe_01_locator_base_exists():
    """PRESERVE: ModuleUtilLocatorBase class should be importable if defined"""
    try:
        from ansible.executor.module_common import ModuleUtilLocatorBase
        return {'exists': True, 'has_candidate_names_joined': hasattr(ModuleUtilLocatorBase, 'candidate_names_joined')}
    except ImportError:
        return {'exists': False, 'has_candidate_names_joined': False}

def probe_02_legacy_locator_exists():
    """PRESERVE: LegacyModuleUtilLocator class should be importable if defined"""
    try:
        from ansible.executor.module_common import LegacyModuleUtilLocator
        return {'exists': True}
    except ImportError:
        return {'exists': False}

def probe_03_collection_locator_exists():
    """PRESERVE: CollectionModuleUtilLocator class should be importable if defined"""
    try:
        from ansible.executor.module_common import CollectionModuleUtilLocator
        return {'exists': True}
    except ImportError:
        return {'exists': False}

def probe_04_module_dep_finder_init_signature():
    """O01: ModuleDepFinder must support queue-based processing (not recursive) - check init signature"""
    try:
        from ansible.executor.module_common import ModuleDepFinder
        # Check if it has is_pkg_init parameter in __init__
        import inspect
        sig = inspect.signature(ModuleDepFinder.__init__)
        params = list(sig.parameters.keys())
        return {'has_is_pkg_init': 'is_pkg_init' in params, 'param_count': len(params)}
    except ImportError:
        return {'has_is_pkg_init': False, 'param_count': 0}

def probe_05_six_normalization():
    """O01: ansible.module_utils.six.* imports must normalize to base six module"""
    try:
        from ansible.executor.module_common import ModuleDepFinder
        # Create a fake AST node for 'from ansible.module_utils.six.moves import urllib'
        source = "from ansible.module_utils.six.moves import urllib"
        tree = ast.parse(source)
        finder = ModuleDepFinder(module_fqn='test_module')
        finder.visit(tree)
        # Check if submodules contains only the base six module
        if hasattr(finder, 'submodules'):
            submodules = list(finder.submodules)
            six_modules = [s for s in submodules if len(s) >= 3 and s[0:3] == ('ansible', 'module_utils', 'six')]
            return {'submodules': [tuple(s) for s in submodules], 'six_modules': six_modules}
        else:
            return {'submodules': [], 'six_modules': []}
    except Exception as e:
        return {'error': str(e), 'submodules': []}

def probe_06_relative_import_in_init():
    """O01: ModuleDepFinder must adjust relative level calculation for __init__.py files"""
    try:
        from ansible.executor.module_common import ModuleDepFinder
        # Create AST for relative import in __init__.py context
        source = "from .submod import x"
        tree = ast.parse(source)
        # Simulate __init__.py context
        finder = ModuleDepFinder(module_fqn='ansible.module_utils.test.__init__')
        finder.visit(tree)
        # Check if resolve_from_fqn was adjusted
        if hasattr(finder, 'module_fqn') and finder.module_fqn == 'ansible.module_utils.test.__init__':
            return {'module_fqn': finder.module_fqn, 'resolved_as_package': True}
        else:
            return {'module_fqn': getattr(finder, 'module_fqn', None), 'resolved_as_package': False}
    except Exception as e:
        return {'error': str(e)}

def probe_07_candidate_names_ambiguous():
    """O01: candidate_names_joined must handle ambiguous imports correctly"""
    try:
        from ansible.executor.module_common import ModuleUtilLocatorBase
        # Test with ambiguous import (more than one level below module_utils)
        locator = ModuleUtilLocatorBase(('ansible', 'module_utils', 'common', 'file', 'FileTransaction'), is_ambiguous=True)
        names = locator.candidate_names_joined()
        return {'names': names, 'count': len(names), 'is_ambiguous': True}
    except Exception as e:
        return {'error': str(e), 'names': []}

def probe_08_candidate_names_unambiguous():
    """O01: candidate_names_joined must handle unambiguous imports correctly"""
    try:
        from ansible.executor.module_common import ModuleUtilLocatorBase
        # Test with unambiguous import (exactly at module_utils level)
        locator = ModuleUtilLocatorBase(('ansible', 'module_utils', 'basic'), is_ambiguous=False)
        names = locator.candidate_names_joined()
        return {'names': names, 'count': len(names), 'is_ambiguous': False}
    except Exception as e:
        return {'error': str(e), 'names': []}

def probe_09_queue_import():
    """O01: Dependency resolution must use queue-based processing (check for queue import)"""
    try:
        import queue
        return {'queue_available': True}
    except ImportError:
        try:
            from collections import deque
            return {'deque_available': True, 'queue_available': False}
        except ImportError:
            return {'queue_available': False, 'deque_available': False}

def probe_10_redirect_handling():
    """O01: Redirect handling must emit deprecation warnings or raise AnsibleError for tombstones"""
    try:
        from ansible.executor.module_common import _handle_redirect
        return {'has_handle_redirect': True}
    except ImportError:
        return {'has_handle_redirect': False}

def probe_11_error_message_format():
    """O01: Error messages must follow specific format for unresolved dependencies"""
    try:
        # Try to trigger an error by creating invalid import
        from ansible.executor.module_common import ModuleDepFinder
        # This will likely not raise error directly, so check for expected message pattern in code
        # Instead, check if the expected string exists in the module
        import ansible.executor.module_common as mc
        source = mc.__loader__.get_source(mc.__name__)
        has_pattern = 'Could not find imported module support code for' in source
        return {'has_error_pattern': has_pattern}
    except Exception as e:
        return {'error': str(e), 'has_error_pattern': False}

def probe_12_init_py_synthesis():
    """O01: Payload assembly must synthesize empty __init__.py files for missing levels"""
    try:
        from ansible.executor.module_common import ModuleDepFinder
        # Check if there's logic for synthesizing __init__.py
        import inspect
        source = inspect.getsource(ModuleDepFinder)
        has_synthesis = '__init__.py' in source and ('synthesize' in source or 'empty' in source)
        return {'has_synthesis_logic': has_synthesis}
    except Exception as e:
        return {'error': str(e), 'has_synthesis_logic': False}

def probe_13_redirect_first_vs_local_first():
    """O01: Locator classes must support redirect-first and local-first modes"""
    try:
        from ansible.executor.module_common import LegacyModuleUtilLocator, CollectionModuleUtilLocator
        # Check if they have different resolution modes
        legacy_has_local_first = hasattr(LegacyModuleUtilLocator, '_locate') or hasattr(LegacyModuleUtilLocator, 'resolve')
        collection_has_redirect_first = hasattr(CollectionModuleUtilLocator, '_resolve_redirect') or hasattr(CollectionModuleUtilLocator, 'resolve_redirect')
        return {'legacy_local_first': legacy_has_local_first, 'collection_redirect_first': collection_has_redirect_first}
    except ImportError as e:
        return {'legacy_local_first': False, 'collection_redirect_first': False, 'error': str(e)}

def probe_14_fqcn_expansion():
    """O01: Redirects using FQCN format must expand to full collection paths"""
    try:
        from ansible.executor.module_common import CollectionModuleUtilLocator
        # Check if FQCN expansion logic exists
        import inspect
        source = inspect.getsource(CollectionModuleUtilLocator)
        has_expansion = 'ansible_collections' in source and ('expand' in source or 'FQCN' in source)
        return {'has_fqcn_expansion': has_expansion}
    except ImportError as e:
        return {'has_fqcn_expansion': False, 'error': str(e)}

def probe_15_base_packages_included():
    """O01: ansible/__init__.py and ansible/module_utils/__init__.py must always be included"""
    try:
        import ansible
        import ansible.module_utils
        ansible_init = hasattr(ansible, '__init__') or hasattr(ansible, '__file__')
        mu_init = hasattr(ansible.module_utils, '__init__') or hasattr(ansible.module_utils, '__file__')
        return {'ansible_init_exists': ansible_init, 'mu_init_exists': mu_init}
    except ImportError as e:
        return {'ansible_init_exists': False, 'mu_init_exists': False, 'error': str(e)}

def probe_16_ambiguous_import_threshold():
    """O01: Ambiguity handling only for paths more than one level below module_utils"""
    try:
        from ansible.executor.module_common import ModuleUtilLocatorBase
        # Test with different depths
        depth2 = ModuleUtilLocatorBase(('ansible', 'module_utils', 'basic'), is_ambiguous=True)
        depth3 = ModuleUtilLocatorBase(('ansible', 'module_utils', 'common', 'file'), is_ambiguous=True)
        depth4 = ModuleUtilLocatorBase(('ansible', 'module_utils', 'common', 'file', 'Class'), is_ambiguous=True)
        
        names2 = depth2.candidate_names_joined()
        names3 = depth3.candidate_names_joined()
        names4 = depth4.candidate_names_joined()
        
        return {
            'depth2_count': len(names2),
            'depth3_count': len(names3),
            'depth4_count': len(names4),
            'depth2_names': names2,
            'depth3_names': names3,
            'depth4_names': names4
        }
    except Exception as e:
        return {'error': str(e)}

def probe_17_collection_redirect_resolution():
    """O01: Collection redirects must be resolved by generating Python shim files"""
    try:
        from ansible.executor.module_common import InternalRedirectModuleInfo
        # Check if shim generation exists
        import inspect
        source = inspect.getsource(InternalRedirectModuleInfo)
        has_shim = 'shim' in source or 'import' in source and 'redirect' in source
        return {'has_shim_generation': has_shim}
    except ImportError as e:
        return {'has_shim_generation': False, 'error': str(e)}

def probe_18_module_utils_path_handling():
    """O01: Collection module_utils paths shorter than full plugin path must synthesize __init__.py"""
    try:
        from ansible.executor.module_common import CollectionModuleInfo
        # Check if CollectionModuleInfo handles partial paths
        import inspect
        source = inspect.getsource(CollectionModuleInfo)
        has_partial_path_handling = 'resource_base_path' in source or 'synthes' in source
        return {'has_partial_path_handling': has_partial_path_handling}
    except ImportError as e:
        return {'has_partial_path_handling': False, 'error': str(e)}

def probe_19_redirect_metadata_handling():
    """O01: Redirect handling must process deprecation and tombstone metadata"""
    try:
        from ansible.executor.module_common import _handle_redirect
        # Check if metadata handling exists
        import inspect
        source = inspect.getsource(_handle_redirect)
        has_deprecation = 'deprecation' in source or 'warning' in source
        has_tombstone = 'tombstone' in source or 'AnsibleError' in source
        return {'has_deprecation': has_deprecation, 'has_tombstone': has_tombstone}
    except ImportError as e:
        return {'has_deprecation': False, 'has_tombstone': False, 'error': str(e)}

def probe_20_collection_loader_integration():
    """PRESERVE: Collection loader integration must remain functional"""
    try:
        from ansible.utils.collection_loader._collection_finder import _get_collection_metadata
        return {'collection_loader_exists': True}
    except ImportError:
        return {'collection_loader_exists': False}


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
