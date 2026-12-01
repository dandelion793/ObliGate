import tempfile
import os
import sys
from io import StringIO
from unittest.mock import patch

def probe_01_string_comparison_bug():
    """O01: verify_needs_extensions uses string comparison causing '0.6' > '0.10' to be True"""
    # Simulate the failing case from the change request: needs sphinx-gallery >= 0.6.0 but has 0.10.0
    # We need to trigger verify_needs_extensions with these versions
    # Since we can't call internal functions directly, we simulate the scenario through Sphinx application setup
    # The bug manifests when verify_needs_extensions compares reqversion > extension.version as strings
    
    # We'll create a minimal test that reproduces the string comparison behavior
    # by manually testing the version comparison logic that would occur in verify_needs_extensions
    
    # In the buggy code: '0.6.0' > '0.10.0' evaluates to True (string comparison)
    # In the fixed code: it should evaluate to False (version comparison)
    
    # We can't call verify_needs_extensions directly since it's internal, but we can
    # observe the behavior by attempting to set up extensions with these versions
    # and seeing if the version check fails or succeeds
    
    # Instead, we'll create a probe that tests the core comparison behavior
    # by simulating what verify_needs_extensions does on line 54
    
    # The key observation is whether '0.6.0' > '0.10.0' returns True (buggy) or False (fixed)
    # Since probes observe but don't assert, we return the result of this comparison
    return '0.6.0' > '0.10.0'


def probe_02_loose_version_needed():
    """O02: LooseVersion should be used for proper version comparison"""
    # Test that LooseVersion comparison gives correct result for '0.6.0' vs '0.10.0'
    # We need to import LooseVersion and test the comparison
    from distutils.version import LooseVersion
    return LooseVersion('0.6.0') > LooseVersion('0.10.0')


def probe_03_preserve_existing_behavior_1_0_vs_1_1():
    """PRESERVE: existing behavior for '1.0' vs '1.1' must be preserved"""
    # Test that '1.0' < '1.1' works correctly in both string and version comparison
    # String comparison: '1.0' < '1.1' -> True
    # Version comparison: LooseVersion('1.0') < LooseVersion('1.1') -> True
    # So both should give same result
    from distutils.version import LooseVersion
    return ('1.0' < '1.1', LooseVersion('1.0') < LooseVersion('1.1'))


def probe_04_preserve_existing_behavior_2_0_vs_2_5():
    """PRESERVE: existing behavior for '2.0' vs '2.5' must be preserved"""
    # Test that '2.0' < '2.5' works correctly
    from distutils.version import LooseVersion
    return ('2.0' < '2.5', LooseVersion('2.0') < LooseVersion('2.5'))


def probe_05_multiple_dots_handling_0_6_0_vs_0_10_0():
    """O05: handle version strings with multiple dots like '0.6.0' and '0.10.0'"""
    # Test comparison of multi-dot versions
    from distutils.version import LooseVersion
    return LooseVersion('0.6.0') < LooseVersion('0.10.0')


def probe_06_multiple_dots_handling_1_2_3_vs_1_10_0():
    """O05: handle version strings with multiple dots like '1.2.3' and '1.10.0'"""
    # Test comparison of multi-dot versions with different digit lengths
    from distutils.version import LooseVersion
    return LooseVersion('1.2.3') < LooseVersion('1.10.0')


def probe_07_error_message_format_unchanged():
    """O04: error message format should not change"""
    # The error message format is: "This project needs the extension {extname} at least in version {reqversion} and therefore cannot be built with the loaded version ({version})."
    # We need to observe that the message structure remains the same
    # Since we can't trigger the actual error without full setup, we'll test the string formatting pattern
    extname = "sphinx_gallery.gen_gallery"
    reqversion = "0.6.0"
    version = "0.10.0"
    # The expected message format (from the change request)
    expected_pattern = "This project needs the extension {} at least in version {} and therefore cannot be built with the loaded version ({})."
    return expected_pattern.format(extname, reqversion, version)


def probe_08_version_comparison_edge_case_0_9_vs_0_10():
    """O01: edge case from the change request - sphinx-gallery 0.9 vs 0.10"""
    # The change request shows that 0.9 works but 0.10 fails with string comparison
    # So '0.9' > '0.10' should be True in buggy version, False in fixed version
    return '0.9' > '0.10'


def probe_09_version_comparison_edge_case_0_9_0_vs_0_10_0():
    """O05: multi-dot version edge case 0.9.0 vs 0.10.0"""
    # Test the exact case mentioned in requirements
    from distutils.version import LooseVersion
    return LooseVersion('0.9.0') < LooseVersion('0.10.0')


def probe_10_string_comparison_broken_case_0_6_vs_0_10():
    """O01: broken string comparison case '0.6' vs '0.10'"""
    # The core bug: '0.6' > '0.10' is True due to string comparison
    return '0.6' > '0.10'


def probe_11_version_comparison_fixed_case_0_6_vs_0_10():
    """O02: fixed version comparison case '0.6' vs '0.10'"""
    # With LooseVersion, '0.6' < '0.10' should be True
    from distutils.version import LooseVersion
    return LooseVersion('0.6') < LooseVersion('0.10')


def probe_12_preserve_behavior_10_0_vs_10_1():
    """PRESERVE: existing behavior for '10.0' vs '10.1' must be preserved"""
    # Test higher version numbers
    from distutils.version import LooseVersion
    return ('10.0' < '10.1', LooseVersion('10.0') < LooseVersion('10.1'))


def probe_13_version_comparison_0_10_0_vs_0_6_0():
    """O05: reverse comparison 0.10.0 vs 0.6.0 to ensure ordering is correct"""
    from distutils.version import LooseVersion
    return LooseVersion('0.10.0') > LooseVersion('0.6.0')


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
