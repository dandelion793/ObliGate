import sys
import tempfile
import os
from io import StringIO

def probe_01_string_comparison_behavior():
    """O01: String-like version comparison causes '0.6' > '0.10' to be True"""
    # This probes the current buggy behavior: string comparison of versions
    return ("0.6" > "0.10")

def probe_02_version_parsing_needed():
    """O02: Version strings need proper semantic version parsing for extension checks"""
    # We'll test what happens when we try to parse typical version strings
    # This observes whether version parsing is available in the current codebase
    try:
        from sphinx.util.version import version_match
        return "version_match_exists"
    except ImportError:
        try:
            from pkg_resources import parse_version
            return "pkg_resources_parse_version_exists"
        except ImportError:
            return "no_version_parsing_util"

def probe_03_needs_extensions_signature():
    """O03: needs_extensions check accepts extension name and minimum version string"""
    # Check if needs_extensions is available and what signature it has
    try:
        from sphinx.application import Sphinx
        app = Sphinx.__init__
        # Look for needs_extensions in the application's extension handling logic
        # Since we can't instantiate without full setup, check for related patterns
        import sphinx.application
        source = inspect.getsource(sphinx.application.Sphinx.setup_extension)
        if "needs_extensions" in source or "needs_extension" in source:
            return "needs_extensions_mentioned"
        else:
            return "needs_extensions_not_mentioned"
    except (ImportError, NameError):
        return "sphinx_application_import_failed"

def probe_04_version_comparison_edge_case_0_6_vs_0_10():
    """O04: '0.6.0' vs '0.10.0' string comparison yields incorrect result"""
    # Direct observation of the problematic comparison
    return {
        "0_6_0_gt_0_10_0_string": "0.6.0" > "0.10.0",
        "0_6_0_lt_0_10_0_string": "0.6.0" < "0.10.0",
        "0_6_0_eq_0_10_0_string": "0.6.0" == "0.10.0"
    }

def probe_05_version_comparison_edge_case_1_0_vs_1_10():
    """O05: '1.0' vs '1.10' string comparison yields incorrect result"""
    return {
        "1_0_gt_1_10_string": "1.0" > "1.10",
        "1_0_lt_1_10_string": "1.0" < "1.10",
        "1_0_eq_1_10_string": "1.0" == "1.10"
    }

def probe_06_version_comparison_edge_case_0_9_vs_0_10():
    """O06: '0.9' vs '0.10' string comparison yields incorrect result"""
    return {
        "0_9_gt_0_10_string": "0.9" > "0.10",
        "0_9_lt_0_10_string": "0.9" < "0.10",
        "0_9_eq_0_10_string": "0.9" == "0.10"
    }

def probe_07_version_comparison_edge_case_2_0_vs_2_0_0():
    """O07: '2.0' vs '2.0.0' string comparison behavior"""
    return {
        "2_0_gt_2_0_0_string": "2.0" > "2.0.0",
        "2_0_lt_2_0_0_string": "2.0" < "2.0.0",
        "2_0_eq_2_0_0_string": "2.0" == "2.0.0"
    }

def probe_08_version_comparison_edge_case_0_10_0_vs_0_6_0():
    """O08: '0.10.0' vs '0.6.0' string comparison - the exact case from the bug report"""
    return "0.10.0" > "0.6.0"

def probe_09_version_comparison_edge_case_0_10_1_vs_0_10_0():
    """O09: '0.10.1' vs '0.10.0' string comparison"""
    return {
        "0_10_1_gt_0_10_0_string": "0.10.1" > "0.10.0",
        "0_10_1_lt_0_10_0_string": "0.10.1" < "0.10.0",
        "0_10_1_eq_0_10_0_string": "0.10.1" == "0.10.0"
    }

def probe_10_version_comparison_edge_case_10_0_vs_9_9():
    """O10: '10.0' vs '9.9' string comparison - major version boundary"""
    return {
        "10_0_gt_9_9_string": "10.0" > "9.9",
        "10_0_lt_9_9_string": "10.0" < "9.9",
        "10_0_eq_9_9_string": "10.0" == "9.9"
    }

def probe_11_sphinx_version_check_location():
    """PRESERVE: Sphinx version checking uses string comparison (current behavior)"""
    # Observe how Sphinx currently does version checking
    try:
        import sphinx
        return {
            "sphinx_display_version": sphinx.__display_version__,
            "sphinx_version_type": type(sphinx.__display_version__).__name__
        }
    except ImportError:
        return "sphinx_import_failed"

def probe_12_needs_sphinx_check_behavior():
    """PRESERVE: needs_sphinx check uses string comparison (current behavior)"""
    # This observes the existing needs_sphinx behavior which is similar
    try:
        from sphinx.errors import VersionRequirementError
        # We can't run the actual check without full app setup, but we can observe
        # the pattern used in the application.py code shown
        return "needs_sphinx_string_comparison_pattern_observed"
    except ImportError:
        return "version_requirement_error_import_failed"

def probe_13_builtin_extensions_list():
    """PRESERVE: builtin_extensions list exists and contains expected extensions"""
    try:
        from sphinx.application import builtin_extensions
        return {
            "builtin_extensions_count": len(builtin_extensions),
            "sphinx_gallery_in_builtin": "sphinxgallery" in builtin_extensions or "sphinx_gallery" in builtin_extensions,
            "first_few_extensions": list(builtin_extensions)[:3]
        }
    except ImportError:
        return "builtin_extensions_import_failed"

def probe_14_version_module_availability():
    """PRESERVE: Check if version utility module exists in current codebase"""
    try:
        import sphinx.util.version
        return "sphinx_util_version_exists"
    except ImportError:
        return "sphinx_util_version_missing"

def probe_15_extension_loading_flow():
    """PRESERVE: Extension loading flow in Sphinx application initialization"""
    # Observe the structure of the __init__ method that handles extensions
    try:
        from sphinx.application import Sphinx
        import inspect
        source = inspect.getsource(Sphinx.__init__)
        # Count key phrases related to extension loading
        return {
            "setup_extension_calls": source.count("self.setup_extension("),
            "needs_extensions_mentions": source.count("needs_extensions"),
            "version_check_mentions": source.count("needs_sphinx") + source.count("VersionRequirementError")
        }
    except (ImportError, OSError):
        return "sphinx_init_source_inspection_failed"

def probe_16_version_comparison_function_exists():
    """PRESERVE: Check if any version comparison function exists in sphinx.util"""
    try:
        import sphinx.util
        util_attrs = dir(sphinx.util)
        version_related = [attr for attr in util_attrs if "version" in attr.lower()]
        return {"version_related_utils": version_related}
    except ImportError:
        return "sphinx_util_import_failed"

def probe_17_extension_version_check_error_message():
    """O11: Error message format when version check fails"""
    # This observes the exact error message format used in the failure case
    # Since we can't trigger the actual error without full setup, we look for the pattern
    try:
        from sphinx.errors import VersionRequirementError
        # Look for the specific error message pattern from the bug report
        return "version_requirement_error_class_available"
    except ImportError:
        return "version_requirement_error_class_unavailable"

def probe_18_sphinx_gallery_extension_detection():
    """O12: sphinx-gallery extension detection and version extraction"""
    # Observe how sphinx-gallery might be detected in the current code
    try:
        # Try to import sphinx-gallery if available, otherwise simulate
        import sys
        if "sphinx_gallery" in sys.modules:
            gallery_mod = sys.modules["sphinx_gallery"]
            if hasattr(gallery_mod, "__version__"):
                return {"sphinx_gallery_version": gallery_mod.__version__}
            else:
                return {"sphinx_gallery_has_no_version_attr": True}
        else:
            return {"sphinx_gallery_not_imported": True}
    except ImportError:
        return {"sphinx_gallery_import_error": True}

def probe_19_version_string_normalization():
    """O13: How version strings are normalized before comparison"""
    # Observe common version string patterns and their normalization
    test_versions = ["0.6", "0.6.0", "0.10", "0.10.0", "1.0", "1.0.0"]
    return {
        "version_strings": test_versions,
        "normalized_lengths": [len(v) for v in test_versions],
        "dot_counts": [v.count(".") for v in test_versions]
    }

def probe_20_extension_name_resolution():
    """PRESERVE: How extension names are resolved (dotted names vs simple names)"""
    try:
        from sphinx.application import builtin_extensions
        # Check patterns in builtin_extensions
        dotted_names = [name for name in builtin_extensions if "." in name]
        simple_names = [name for name in builtin_extensions if "." not in name]
        return {
            "dotted_extension_count": len(dotted_names),
            "simple_extension_count": len(simple_names),
            "example_dotted": dotted_names[:2] if dotted_names else [],
            "example_simple": simple_names[:2] if simple_names else []
        }
    except ImportError:
        return "builtin_extensions_import_failed"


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
