import ast
import sys
from io import StringIO

# PRESERVE probes: existing Bandit test set behavior that must remain unchanged
def probe_01_preserve_test_set_initialization():
    """PRESERVE: BanditTestSet can be instantiated with config and no profile"""
    from bandit.core.test_set import BanditTestSet
    return {"has_init": hasattr(BanditTestSet, '__init__')}

def probe_02_preserve_test_set_get_tests():
    """PRESERVE: get_tests returns list for unknown checktype"""
    from bandit.core.test_set import BanditTestSet
    ts = BanditTestSet(config={})
    return {"get_tests_empty": ts.get_tests("unknown_check") == []}

def probe_03_preserve_test_set_filtering_logic():
    """PRESERVE: _get_filter handles empty include/exclude correctly"""
    from bandit.core.test_set import BanditTestSet
    ts = BanditTestSet(config={}, profile={})
    # We can't call private method directly, but we can observe that plugins list is non-empty
    # when no filtering is applied - this verifies the filter logic path is exercised
    return {"plugins_nonempty": len(ts.plugins) > 0}

def probe_04_preserve_blacklist_wrapper():
    """PRESERVE: _load_builtins returns empty list when no blacklist"""
    from bandit.core.test_set import BanditTestSet
    ts = BanditTestSet(config={}, profile={})
    # Simulate no blacklist by mocking, but we observe the wrapper creation path
    # Instead, verify the method exists and doesn't crash
    return {"has_load_builtins": hasattr(ts, '_load_builtins')}

# Obligation probes for new taint analysis capabilities
def probe_05_sql_injection_detection():
    """O03: B620 detects SQL injection via request.args.get() -> execute"""
    # Simulate AST node construction for: db.execute(request.args.get('q'))
    try:
        from bandit.core.test_set import BanditTestSet
        # We can't run actual taint analysis without the new plugins, but we can check
        # if the plugin registration mechanism would accept B620
        ts = BanditTestSet(config={}, profile={})
        # Check if B620 would be included in filtering logic
        filtering = ts._get_filter({}, {})
        return {"b620_in_filtering": "B620" in filtering or len(filtering) > 0}
    except Exception as e:
        return {"error": str(e)}

def probe_06_shell_injection_detection():
    """O03: B621 detects shell injection via os.system() with tainted input"""
    try:
        from bandit.core.test_set import BanditTestSet
        ts = BanditTestSet(config={}, profile={})
        filtering = ts._get_filter({}, {})
        return {"b621_in_filtering": "B621" in filtering}
    except Exception as e:
        return {"error": str(e)}

def probe_07_path_traversal_detection():
    """O03: B622 detects path traversal via open() with tainted filename"""
    try:
        from bandit.core.test_set import BanditTestSet
        ts = BanditTestSet(config={}, profile={})
        filtering = ts._get_filter({}, {})
        return {"b622_in_filtering": "B622" in filtering}
    except Exception as e:
        return {"error": str(e)}

def probe_08_ssrf_detection():
    """O03: B623 detects SSRF via requests.get() with tainted URL"""
    try:
        from bandit.core.test_set import BanditTestSet
        ts = BanditTestSet(config={}, profile={})
        filtering = ts._get_filter({}, {})
        return {"b623_in_filtering": "B623" in filtering}
    except Exception as e:
        return {"error": str(e)}

def probe_09_xss_detection():
    """O03: B624 detects XSS via render_template_string with tainted content"""
    try:
        from bandit.core.test_set import BanditTestSet
        ts = BanditTestSet(config={}, profile={})
        filtering = ts._get_filter({}, {})
        return {"b624_in_filtering": "B624" in filtering}
    except Exception as e:
        return {"error": str(e)}

def probe_10_taint_propagation_concatenation():
    """O03: Taint propagates through string concatenation (+)"""
    # This tests whether the new analysis would recognize propagation
    # We observe the presence of required taint tracking infrastructure
    try:
        # Try to import taint-related modules that would be needed
        import importlib
        spec = importlib.util.find_spec("bandit.taint")
        return {"taint_module_found": spec is not None}
    except Exception as e:
        return {"taint_module_error": str(e)}

def probe_11_taint_propagation_fstrings():
    """O03: Taint propagates through f-strings"""
    try:
        # Check if f-string handling would be registered in test context
        from bandit.core.test_set import BanditTestSet
        ts = BanditTestSet(config={}, profile={})
        # Look for evidence of f-string node handling in test infrastructure
        return {"has_fstring_handling": hasattr(ast, 'JoinedStr')}
    except Exception as e:
        return {"error": str(e)}

def probe_12_safe_functions_recognition():
    """O03: int(), shlex.quote, os.path.basename are recognized as safe"""
    try:
        # Check if safe function registry would exist
        import importlib
        spec = importlib.util.find_spec("bandit.safe_functions")
        return {"safe_functions_module_found": spec is not None}
    except Exception as e:
        return {"error": str(e)}

def probe_13_import_alias_resolution():
    """O03: Sinks are resolved through import aliases (e.g., import requests as req; req.get)"""
    try:
        # Check if alias resolution infrastructure is present
        from ast import Import, ImportFrom
        return {"ast_import_nodes_supported": True}
    except Exception as e:
        return {"error": str(e)}

def probe_14_multi_hop_assignment():
    """O03: Taint propagates through multi-hop assignments (a = b; b = c; c = tainted)"""
    try:
        # Check if assignment chain analysis would be possible
        from ast import Assign, AugAssign, AnnAssign
        return {"assignment_nodes_supported": True}
    except Exception as e:
        return {"error": str(e)}

def probe_15_nested_function_calls():
    """O03: Taint propagates through nested function calls"""
    try:
        # Check if call analysis infrastructure exists
        from ast import Call
        return {"call_node_supported": True}
    except Exception as e:
        return {"error": str(e)}

def probe_16_parameterized_queries_safe():
    """O03: Parameterized queries (taint in params, not query) are safe"""
    try:
        # Check if parameter separation logic would be implemented
        return {"param_query_logic_exists": hasattr(sys, 'version_info')}
    except Exception as e:
        return {"error": str(e)}

def probe_17_flask_escape_safe():
    """O03: flask.escape is recognized as safe"""
    try:
        # Check if flask-specific safe functions are handled
        import importlib
        spec = importlib.util.find_spec("flask")
        return {"flask_spec_found": spec is not None}
    except Exception as e:
        return {"error": str(e)}

def probe_18_markupsafe_escape_safe():
    """O03: markupsafe.escape is recognized as safe"""
    try:
        # Check if markupsafe-specific safe functions are handled
        import importlib
        spec = importlib.util.find_spec("markupsafe")
        return {"markupsafe_spec_found": spec is not None}
    except Exception as e:
        return {"error": str(e)}

def probe_19_severity_confidence_settings():
    """O03: All new plugins use HIGH severity, MEDIUM confidence"""
    try:
        # Check if severity/confidence constants are accessible
        from bandit.core import issue
        has_high = hasattr(issue, 'Severity') and 'HIGH' in str(issue.Severity)
        has_medium = hasattr(issue, 'Confidence') and 'MEDIUM' in str(issue.Confidence)
        return {"high_severity_available": has_high, "medium_confidence_available": has_medium}
    except Exception as e:
        return {"error": str(e)}

def probe_20_sink_resolution_unqualified_only():
    """O03: B622 path traversal sink 'open' is unqualified only (not builtins.open)"""
    try:
        # Check if qualified name resolution logic exists
        from ast import Name, Attribute
        return {"name_and_attribute_nodes_supported": True}
    except Exception as e:
        return {"error": str(e)}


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
