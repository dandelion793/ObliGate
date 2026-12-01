# probe_module_common.py

def probe_01_queue_based_resolution():
    """O01: Dependency resolution must use a queue-based processing approach to discover and resolve all `module_utils` dependencies, replacing the previous recursive implementation."""
    # We observe whether ModuleDepFinder uses a queue (list/deque) rather than recursion
    # by checking for queue-like attributes or methods in its implementation
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        # Check if the class has a queue attribute or uses collections.deque/list as work queue
        import inspect
        source = inspect.getsource(ModuleDepFinder.__init__)
        # Look for queue initialization patterns
        has_queue_init = 'self._queue =' in source or 'self.queue =' in source or 'deque(' in source
        has_recursive_call = 'def _resolve' in source and 'self._resolve(' in source
        return {
            'has_queue_init': has_queue_init,
            'has_recursive_call': has_recursive_call,
            'source_lines': len(source.splitlines())
        }
    except (ImportError, OSError):
        return {'error': 'ModuleDepFinder not importable'}


def probe_02_locator_classes_exist():
    """O01: Each `module_utils` import must be processed through specialized locator classes that handle legacy (`ansible.module_utils`) and collection (`ansible_collections`) paths differently."""
    try:
        from lib.ansible.executor.module_common import ModuleUtilLocatorBase, LegacyModuleUtilLocator, CollectionModuleUtilLocator
        return {
            'base_exists': hasattr(ModuleUtilLocatorBase, '__init__'),
            'legacy_exists': hasattr(LegacyModuleUtilLocator, '__init__'),
            'collection_exists': hasattr(CollectionModuleUtilLocator, '__init__'),
            'base_mro': [c.__name__ for c in ModuleUtilLocatorBase.__mro__[:3]]
        }
    except ImportError as e:
        return {'error': str(e), 'missing': 'locator_classes'}


def probe_03_ambiguous_import_handling():
    """O01: For ambiguous imports, where the imported name could be either a module or an attribute, ambiguity handling must only treat imports as ambiguous when they target paths more than one level below `module_utils`."""
    try:
        from lib.ansible.executor.module_common import ModuleUtilLocatorBase
        # Test with various fq_name_parts to see how ambiguity is determined
        # According to requirement: only ambiguous when >1 level below module_utils
        # i.e., ansible.module_utils.six -> not ambiguous (1 level)
        #       ansible.module_utils.six.moves -> ambiguous (2 levels)
        test_cases = [
            ('ansible', 'module_utils', 'six'),
            ('ansible', 'module_utils', 'six', 'moves'),
            ('ansible', 'module_utils', 'basic'),
            ('ansible', 'module_utils', 'common', 'text', 'converters'),
        ]
        results = []
        for parts in test_cases:
            try:
                # Try to instantiate with is_ambiguous=False and check behavior
                locator = ModuleUtilLocatorBase(parts, is_ambiguous=False)
                # If it accepts the constructor, check if it has ambiguity detection logic
                has_attr = hasattr(locator, 'is_ambiguous')
                results.append({'parts': parts, 'has_is_ambiguous_attr': has_attr})
            except Exception as e:
                results.append({'parts': parts, 'error': str(e)})
        return results
    except ImportError as e:
        return {'error': str(e)}


def probe_04_init_py_synthesis():
    """O01: When a `module_utils` package or subpackage path contains missing intermediate `__init__.py` files, payload assembly must automatically synthesize and include empty `__init__.py` files for each missing level in the generated payload."""
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        # Check if ModuleDepFinder has synthesis logic
        import inspect
        source = inspect.getsource(ModuleDepFinder._process_module_utils)
        has_synthesis = ('__init__.py' in source and 'synthesize' in source) or ('empty' in source and '__init__' in source)
        return {'has_synthesis_logic': has_synthesis, 'source_snippet': source[:200]}
    except (ImportError, OSError):
        return {'error': 'ModuleDepFinder not available'}


def probe_05_redirect_shim_generation():
    """O01: All redirect entries in collection metadata under `plugin_routing.module_utils` must be resolved by generating Python shim files that import the redirect target and expose it under the original module name."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        # Check if CollectionModuleUtilLocator has shim generation capability
        import inspect
        source = inspect.getsource(CollectionModuleUtilLocator.__init__)
        has_shim = 'shim' in source.lower() or 'generate' in source.lower() and 'import' in source.lower()
        return {'has_shim_generation': has_shim, 'source_length': len(source)}
    except ImportError as e:
        return {'error': str(e)}


def probe_06_fqcn_expansion():
    """O01: For redirects using FQCN format, the system must expand them to full collection paths (`ansible_collections.ns.coll.plugins.module_utils.module`)."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        # Check if FQCN expansion logic exists
        import inspect
        source = inspect.getsource(CollectionModuleUtilLocator._resolve_redirect)
        has_fqcn_expand = 'ansible_collections' in source and 'expand' in source
        return {'has_fqcn_expansion': has_fqcn_expand}
    except (ImportError, AttributeError):
        # _resolve_redirect may not exist yet
        try:
            from lib.ansible.executor.module_common import CollectionModuleUtilLocator
            return {'has_resolve_redirect_method': hasattr(CollectionModuleUtilLocator, '_resolve_redirect')}
        except ImportError:
            return {'error': 'CollectionModuleUtilLocator not importable'}


def probe_07_deprecation_warning_emission():
    """O01: When processing a redirect that contains deprecation metadata, redirect handling must emit the deprecation warning immediately when the redirect is processed, including the warning text, removal version, and removal date."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        # Check for deprecation warning emission in redirect handling
        import inspect
        methods = [m for m in dir(CollectionModuleUtilLocator) if 'redirect' in m.lower()]
        has_deprecation = False
        for method in methods:
            try:
                source = inspect.getsource(getattr(CollectionModuleUtilLocator, method))
                if 'deprecat' in source.lower() or 'warning' in source.lower() and 'display' in source.lower():
                    has_deprecation = True
                    break
            except (OSError, TypeError):
                continue
        return {'has_deprecation_emission': has_deprecation, 'redirect_methods': methods}
    except ImportError as e:
        return {'error': str(e)}


def probe_08_tombstone_error_handling():
    """O01: When processing a redirect that contains tombstone metadata indicating removal, redirect handling must raise an AnsibleError with the tombstone message, removal information, and collection context."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        import inspect
        methods = [m for m in dir(CollectionModuleUtilLocator) if 'redirect' in m.lower()]
        has_tombstone = False
        for method in methods:
            try:
                source = inspect.getsource(getattr(CollectionModuleUtilLocator, method))
                if 'AnsibleError' in source and ('tombstone' in source.lower() or 'removed' in source.lower()):
                    has_tombstone = True
                    break
            except (OSError, TypeError):
                continue
        return {'has_tombstone_handling': has_tombstone}
    except ImportError as e:
        return {'error': str(e)}


def probe_09_relative_import_handling():
    """O01: The `ModuleDepFinder` must correctly handle relative imports in package `__init__.py` files by adjusting the relative level calculation when processing package initialization code versus regular modules."""
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        import inspect
        source = inspect.getsource(ModuleDepFinder._process_module_utils)
        has_relative_logic = 'relative' in source.lower() and ('__init__' in source or 'package' in source)
        return {'has_relative_import_handling': has_relative_logic}
    except (ImportError, OSError):
        return {'error': 'ModuleDepFinder not available'}


def probe_10_error_message_format():
    """O01: Error messages for unresolved module_utils dependencies must follow the format: \"Could not find imported module support code for {module_fqn}. Looked for ({candidate_names})\" where candidate_names is a list of all attempted import paths."""
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        import inspect
        # Look for error message construction
        source = inspect.getsource(ModuleDepFinder._resolve_module_utils)
        has_format_string = 'Could not find imported module support code for' in source
        return {'has_correct_error_format': has_format_string}
    except (ImportError, OSError, AttributeError):
        return {'error': 'ModuleDepFinder._resolve_module_utils not found'}


def probe_11_collection_location_error():
    """O01: When a redirect references a collection that cannot be loaded, the error message must contain the phrase \"unable to locate collection {collection_fqcn}\"."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        import inspect
        source = inspect.getsource(CollectionModuleUtilLocator._resolve_redirect)
        has_collection_error = 'unable to locate collection' in source.lower()
        return {'has_collection_location_error': has_collection_error}
    except (ImportError, OSError, AttributeError):
        return {'error': 'CollectionModuleUtilLocator._resolve_redirect not found'}


def probe_12_base_package_inclusion():
    """O01: The base package files `ansible/__init__.py` and `ansible/module_utils/__init__.py` must always be included in the generated module payload regardless of discovered dependencies."""
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        import inspect
        source = inspect.getsource(ModuleDepFinder._assemble_payload)
        has_base_inclusion = ('ansible/__init__.py' in source and 'ansible/module_utils/__init__.py' in source)
        return {'has_base_package_inclusion': has_base_inclusion}
    except (ImportError, OSError, AttributeError):
        return {'error': 'ModuleDepFinder._assemble_payload not found'}


def probe_13_six_normalization():
    """O01: Import normalization must handle special cases like `ansible.module_utils.six` by normalizing all six submodule imports to the base six module to avoid runtime import conflicts."""
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        import inspect
        source = inspect.getsource(ModuleDepFinder._normalize_import)
        has_six_normalization = 'six' in source.lower() and 'normalize' in source.lower()
        return {'has_six_normalization': has_six_normalization}
    except (ImportError, OSError, AttributeError):
        return {'error': 'ModuleDepFinder._normalize_import not found'}


def probe_14_resolution_modes():
    """O01: Each locator class must support both redirect-first and local-first resolution modes, with legacy `module_utils` using local-first (allowing local overrides) and collection `module_utils` using redirect-first."""
    try:
        from lib.ansible.executor.module_common import LegacyModuleUtilLocator, CollectionModuleUtilLocator
        # Check if constructors accept mode parameters
        import inspect
        legacy_source = inspect.getsource(LegacyModuleUtilLocator.__init__)
        collection_source = inspect.getsource(CollectionModuleUtilLocator.__init__)
        legacy_local_first = 'local_first' in legacy_source or 'mode' in legacy_source
        collection_redirect_first = 'redirect_first' in collection_source or 'mode' in collection_source
        return {
            'legacy_supports_local_first': legacy_local_first,
            'collection_supports_redirect_first': collection_redirect_first
        }
    except ImportError as e:
        return {'error': str(e)}


def probe_15_package_hierarchy_synthesis():
    """O01: For collection `module_utils` paths shorter than the full plugin path, package synthesis must synthesize empty package `__init__.py` files to maintain the required package hierarchy structure."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        import inspect
        source = inspect.getsource(CollectionModuleUtilLocator._synthesize_package_structure)
        has_hierarchy_synthesis = 'synthesize' in source.lower() and 'package' in source.lower() and '__init__' in source
        return {'has_hierarchy_synthesis': has_hierarchy_synthesis}
    except (ImportError, OSError, AttributeError):
        return {'error': 'CollectionModuleUtilLocator._synthesize_package_structure not found'}


def probe_16_candidate_names_joined_method():
    """PRESERVE: Verify that candidate_names_joined method exists and returns list of strings as specified."""
    try:
        from lib.ansible.executor.module_common import ModuleUtilLocatorBase
        # Check if the method exists and has expected signature
        has_method = hasattr(ModuleUtilLocatorBase, 'candidate_names_joined')
        if has_method:
            sig = getattr(ModuleUtilLocatorBase.candidate_names_joined, '__doc__', '')
            returns_list = 'List[str]' in sig or 'list of strings' in sig.lower()
            return {'has_method': True, 'returns_list': returns_list, 'docstring': sig[:100]}
        return {'has_method': False}
    except ImportError as e:
        return {'error': str(e)}


def probe_17_legacy_locator_input_validation():
    """PRESERVE: Verify LegacyModuleUtilLocator accepts specified inputs: fq_name_parts, is_ambiguous, mu_paths, child_is_redirected."""
    try:
        from lib.ansible.executor.module_common import LegacyModuleUtilLocator
        import inspect
        sig = inspect.signature(LegacyModuleUtilLocator.__init__)
        params = list(sig.parameters.keys())
        return {
            'has_fq_name_parts': 'fq_name_parts' in params,
            'has_is_ambiguous': 'is_ambiguous' in params,
            'has_mu_paths': 'mu_paths' in params,
            'has_child_is_redirected': 'child_is_redirected' in params,
            'param_count': len(params)
        }
    except ImportError as e:
        return {'error': str(e)}


def probe_18_collection_locator_input_validation():
    """PRESERVE: Verify CollectionModuleUtilLocator accepts specified inputs: fq_name_parts, is_ambiguous, child_is_redirected."""
    try:
        from lib.ansible.executor.module_common import CollectionModuleUtilLocator
        import inspect
        sig = inspect.signature(CollectionModuleUtilLocator.__init__)
        params = list(sig.parameters.keys())
        return {
            'has_fq_name_parts': 'fq_name_parts' in params,
            'has_is_ambiguous': 'is_ambiguous' in params,
            'has_child_is_redirected': 'child_is_redirected' in params,
            'param_count': len(params)
        }
    except ImportError as e:
        return {'error': str(e)}


def probe_19_module_dep_finder_location():
    """PRESERVE: Verify ModuleDepFinder is defined at the expected location."""
    try:
        from lib.ansible.executor.module_common import ModuleDepFinder
        import inspect
        file_path = inspect.getfile(ModuleDepFinder)
        line_no = inspect.getsourcelines(ModuleDepFinder)[1]
        return {
            'file_path': file_path,
            'line_number': line_no,
            'class_name': ModuleDepFinder.__name__
        }
    except ImportError as e:
        return {'error': str(e)}


def probe_20_collection_meta_import():
    """PRESERVE: Verify collection metadata utilities are importable from expected location."""
    try:
        from lib.ansible.utils.collection_loader._collection_meta import _meta_yml_to_dict
        return {
            'has_meta_yml_to_dict': callable(_meta_yml_to_dict),
            'function_name': _meta_yml_to_dict.__name__
        }
    except ImportError as e:
        return {'error': str(e)}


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
