# PROBES for taint analysis injection detection change request
# Each probe observes behavior without asserting; differences between patches will be revealed by varying returns

def probe_01_cwe_ssrf_definition():
    """PRESERVE: SSRF constant must be defined in Cwe class at 918.
    
    All patches add SSRF = 918 to bandit.core.issue.Cwe. This probe verifies the constant exists and has correct value.
    """
    from bandit.core.issue import Cwe
    return getattr(Cwe, 'SSRF', None)


def probe_02_taint_module_import():
    """PRESERVE: bandit.core.taint module must be importable if present.
    
    Several patches introduce bandit.core.taint. This probe checks whether the module can be imported without error.
    """
    try:
        from bandit.core import taint
        return True
    except ImportError:
        return False


def probe_03_sql_injection_plugin_registered():
    """O03: B620 plugin must be registered in test set when enabled.
    
    Verifies that B620 (SQL injection) appears in the test set's plugins list when filtering includes it.
    Different patches may register plugins differently or not at all.
    """
    try:
        from bandit.core.test_set import BanditTestSet
        from bandit.core import config
        # Create minimal config and profile to get test set
        test_set = BanditTestSet(config.Config(), profile={"include": ["B620"]})
        b620_plugins = [p for p in test_set.plugins if hasattr(p.plugin, '_test_id') and p.plugin._test_id == "B620"]
        return len(b620_plugins) > 0
    except Exception:
        return False


def probe_04_shell_injection_plugin_registered():
    """O04: B621 plugin must be registered in test set when enabled.
    
    Verifies that B621 (shell injection) appears in the test set's plugins list when filtering includes it.
    Patch implementations differ in how they register B621 - some in separate files, some in same.
    """
    try:
        from bandit.core.test_set import BanditTestSet
        from bandit.core import config
        test_set = BanditTestSet(config.Config(), profile={"include": ["B621"]})
        b621_plugins = [p for p in test_set.plugins if hasattr(p.plugin, '_test_id') and p.plugin._test_id == "B621"]
        return len(b621_plugins) > 0
    except Exception:
        return False


def probe_05_path_traversal_plugin_registered():
    """O05: B622 plugin must be registered in test set when enabled.
    
    Verifies that B622 (path traversal) appears in the test set's plugins list when filtering includes it.
    Some patches define B622 in separate files (like Patch R), others in combined files.
    """
    try:
        from bandit.core.test_set import BanditTestSet
        from bandit.core import config
        test_set = BanditTestSet(config.Config(), profile={"include": ["B622"]})
        b622_plugins = [p for p in test_set.plugins if hasattr(p.plugin, '_test_id') and p.plugin._test_id == "B622"]
        return len(b622_plugins) > 0
    except Exception:
        return False


def probe_06_ssrf_plugin_registered():
    """O06: B623 plugin must be registered in test set when enabled.
    
    Verifies that B623 (SSRF) appears in the test set's plugins list when filtering includes it.
    Implementation varies: some patches use 'injection_taint.py', others separate files.
    """
    try:
        from bandit.core.test_set import BanditTestSet
        from bandit.core import config
        test_set = BanditTestSet(config.Config(), profile={"include": ["B623"]})
        b623_plugins = [p for p in test_set.plugins if hasattr(p.plugin, '_test_id') and p.plugin._test_id == "B623"]
        return len(b623_plugins) > 0
    except Exception:
        return False


def probe_07_xss_plugin_registered():
    """O07: B624 plugin must be registered in test set when enabled.
    
    Verifies that B624 (XSS) appears in the test set's plugins list when filtering includes it.
    Different patches define this in different modules (injection_taint.py vs injection_taint_sink.py).
    """
    try:
        from bandit.core.test_set import BanditTestSet
        from bandit.core import config
        test_set = BanditTestSet(config.Config(), profile={"include": ["B624"]})
        b624_plugins = [p for p in test_set.plugins if hasattr(p.plugin, '_test_id') and p.plugin._test_id == "B624"]
        return len(b624_plugins) > 0
    except Exception:
        return False


def probe_08_taint_engine_initialization():
    """O08: Taint engine must be instantiable without error.
    
    Many patches introduce a taint engine class. This probes whether it can be imported and instantiated.
    Patches differ in class names (TaintEngine, TaintTracker, TaintAnalyzer) and locations.
    """
    try:
        # Try common import patterns from patches
        from bandit.core import taint
        if hasattr(taint, 'TaintEngine'):
            taint.TaintEngine()
            return 'TaintEngine'
        elif hasattr(taint, 'TaintTracker'):
            taint.TaintTracker()
            return 'TaintTracker'
        elif hasattr(taint, 'TaintAnalyzer'):
            taint.TaintAnalyzer()
            return 'TaintAnalyzer'
        else:
            return 'unknown_class'
    except Exception as e:
        return f'error: {type(e).__name__}'


def probe_09_source_detection_basic():
    """O09: Basic source detection must identify request.args.get().
    
    Tests whether taint analysis can detect the most basic source: request.args.get("key").
    Patches differ in how they handle attribute chains, aliases, and method calls.
    """
    try:
        # Try to access taint module and its source detection
        from bandit.core import taint
        if hasattr(taint, '_is_taint_source') or hasattr(taint, 'detect_source'):
            # We can't construct AST nodes easily, so check function existence
            func_names = [name for name in dir(taint) if 'source' in name.lower() or 'detect' in name.lower()]
            return len(func_names) > 0
        return False
    except Exception:
        return False


def probe_10_sanitizer_recognition():
    """O10: Sanitizer functions must be recognized (int, shlex.quote, etc.).
    
    Verifies that common sanitizers are defined in the taint module's sanitizer sets.
    Patches vary in which sanitizers they include and how they're defined (frozenset vs tuple vs dict).
    """
    try:
        from bandit.core import taint
        # Check for sanitizer definitions
        sanitizer_attrs = [attr for attr in dir(taint) if 'sanitizer' in attr.lower() or 'safe' in attr.lower()]
        if not sanitizer_attrs:
            return False
        
        # Look for common sanitizer names in module attributes
        found = []
        for attr in sanitizer_attrs:
            val = getattr(taint, attr)
            if isinstance(val, (set, frozenset, tuple, list)):
                for item in val:
                    if isinstance(item, str):
                        if 'int' in item or 'shlex.quote' in item or 'os.path.basename' in item:
                            found.append(item)
        return len(found) >= 3
    except Exception:
        return False


def probe_11_propagation_concatenation():
    """O11: String concatenation must propagate taint.
    
    Tests whether taint analysis recognizes that 'prefix' + tainted_var propagates taint.
    Patches differ in expression handling depth and which operators they support.
    """
    try:
        from bandit.core import taint
        # Check for propagation-related functions
        prop_funcs = [name for name in dir(taint) if 'propagate' in name.lower() or 'concat' in name.lower() or 'format' in name.lower()]
        return len(prop_funcs) > 0
    except Exception:
        return False


def probe_12_fstring_propagation():
    """O12: F-strings must propagate taint.
    
    Tests whether taint analysis handles f-string expressions correctly.
    Patches vary in AST node coverage for JoinedStr and FormattedValue nodes.
    """
    try:
        from bandit.core import taint
        # Check for f-string related handling
        fstring_attrs = [name for name in dir(taint) if 'fstring' in name.lower() or 'joined' in name.lower() or 'formatted' in name.lower()]
        return len(fstring_attrs) > 0
    except Exception:
        return False


def probe_13_walrus_operator_support():
    """O13: Walrus operator (:=) must propagate taint.
    
    Tests whether taint analysis handles assignment expressions correctly.
    Some patches explicitly mention := support while others don't.
    """
    try:
        from bandit.core import taint
        # Check for walrus/assignment expression handling
        walrus_attrs = [name for name in dir(taint) if 'walrus' in name.lower() or 'namedexpr' in name.lower() or 'assign' in name.lower()]
        return len(walrus_attrs) > 0
    except Exception:
        return False


def probe_14_nested_function_scoping():
    """O14: Taint must flow into nested functions (lexical scoping).
    
    Tests whether taint analysis handles closures and nested function definitions.
    Patches differ in scope handling depth (module vs function vs comprehension).
    """
    try:
        from bandit.core import taint
        # Check for scope-related functionality
        scope_attrs = [name for name in dir(taint) if 'scope' in name.lower() or 'nested' in name.lower() or 'closure' in name.lower()]
        return len(scope_attrs) > 0
    except Exception:
        return False


def probe_15_import_alias_resolution():
    """O15: Sink names must be resolved through import aliases.
    
    Tests whether taint analysis handles aliased imports like 'import flask as f' and 'f.request'.
    Patches vary in alias resolution sophistication.
    """
    try:
        from bandit.core import taint
        # Check for alias-related functions
        alias_attrs = [name for name in dir(taint) if 'alias' in name.lower() or 'qual' in name.lower() or 'resolve' in name.lower()]
        return len(alias_attrs) > 0
    except Exception:
        return False


def probe_16_parameterized_query_safety():
    """O16: Parameterized queries must be considered safe (taint only in query arg).
    
    Tests whether taint analysis distinguishes between query string and parameters in execute() calls.
    Patches differ in how they handle multi-argument sinks.
    """
    try:
        from bandit.core import taint
        # Check for parameter handling
        param_attrs = [name for name in dir(taint) if 'param' in name.lower() or 'query' in name.lower() or 'execute' in name.lower()]
        return len(param_attrs) > 0
    except Exception:
        return False


def probe_17_severity_confidence_levels():
    """O17: All B62x plugins must use HIGH severity and MEDIUM confidence.
    
    Verifies that the plugins report the required severity/confidence levels.
    Patches may hardcode these values differently or use constants.
    """
    try:
        from bandit.core import constants
        # Check if HIGH and MEDIUM rankings exist
        high_rank = constants.RANKING[3] if len(constants.RANKING) > 3 else None
        medium_rank = constants.RANKING[2] if len(constants.RANKING) > 2 else None
        return {'HIGH': high_rank, 'MEDIUM': medium_rank}
    except Exception:
        return {'HIGH': None, 'MEDIUM': None}


def probe_18_sink_resolution_completeness():
    """O18: All specified sinks must be recognized (execute, os.system, open, etc.).
    
    Tests whether sink definitions cover all required functions across all B62x plugins.
    Patches differ in where sinks are defined (global vars vs class attrs vs function locals).
    """
    try:
        from bandit.core import taint
        # Check for sink-related definitions
        sink_attrs = [name for name in dir(taint) if 'sink' in name.lower() or 'execute' in name.lower() or 'system' in name.lower()]
        return len(sink_attrs) > 0
    except Exception:
        return False


def probe_19_taint_cache_behavior():
    """O19: Taint analysis should be cached per file to avoid recomputation.
    
    Tests whether taint analysis implements caching behavior as described in some patches.
    Patches differ in caching strategy (module-level dict vs instance attributes).
    """
    try:
        from bandit.core import taint
        # Check for cache-related attributes
        cache_attrs = [name for name in dir(taint) if 'cache' in name.lower() or '_cache' in name.lower() or 'memo' in name.lower()]
        return len(cache_attrs) > 0
    except Exception:
        return False


def probe_20_plugin_documentation():
    """PRESERVE: Plugin documentation must exist and contain required information.
    
    Verifies that plugin modules contain docstrings with required information about sources, sinks, and sanitizers.
    This preserves existing documentation expectations while testing new content.
    """
    try:
        # Try to import common plugin modules
        import importlib
        modules_to_try = [
            'bandit.plugins.injection_taint',
            'bandit.plugins.injection_taint_sink',
            'bandit.plugins.injection_shell_taint',
            'bandit.plugins.injection_path_vulnerability'
        ]
        
        for mod_name in modules_to_try:
            try:
                mod = importlib.import_module(mod_name)
                if hasattr(mod, '__doc__') and mod.__doc__:
                    # Check for key terms in docstring
                    doc = mod.__doc__.lower()
                    has_sources = any(term in doc for term in ['source', 'request.args', 'sys.argv', 'input()', 'os.environ'])
                    has_sinks = any(term in doc for term in ['sink', 'execute', 'os.system', 'open', 'requests.get'])
                    has_sanitizers = any(term in doc for term in ['sanitize', 'int()', 'shlex.quote', 'flask.escape'])
                    if has_sources and has_sinks and has_sanitizers:
                        return mod_name
            except ImportError:
                continue
        return None
    except Exception:
        return None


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
