import sys
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_string_comparison_bug():
    """O01: verify_needs_extensions uses string comparison instead of proper version comparison"""
    # Import inside function to avoid early failure if module doesn't exist yet
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Mock extension with version '0.10.0' and requirement '0.6.0'
    # This should pass with proper version comparison but fails with string comparison
    mock_extension = MagicMock()
    mock_extension.version = '0.10.0'
    
    # Capture stderr to observe error message format
    stderr = StringIO()
    with patch('sys.stderr', stderr):
        try:
            # This call should succeed with proper version comparison
            # but will raise VersionRequirementError with string comparison
            verify_needs_extensions({'sphinx_gallery.gen_gallery': '0.6.0'}, 
                                  {'sphinx_gallery.gen_gallery': mock_extension})
            return "no_error"
        except VersionRequirementError as e:
            return str(e)

def probe_02_looseversion_usage():
    """O02: verify_needs_extensions uses LooseVersion for version comparison"""
    # Import inside function
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Test that '0.10.0' >= '0.6.0' works correctly
    mock_extension = MagicMock()
    mock_extension.version = '0.10.0'
    
    try:
        verify_needs_extensions({'sphinx_gallery.gen_gallery': '0.6.0'}, 
                              {'sphinx_gallery.gen_gallery': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_03_preserve_simple_versions():
    """PRESERVE: verify_needs_extensions preserves behavior for simple versions like '1.0' vs '1.1'"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Simple version comparison that should work both before and after
    mock_extension = MagicMock()
    mock_extension.version = '1.1'
    
    try:
        verify_needs_extensions({'test_ext': '1.0'}, {'test_ext': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_04_preserve_major_versions():
    """PRESERVE: verify_needs_extensions preserves behavior for major versions like '2.0' vs '2.5'"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    mock_extension = MagicMock()
    mock_extension.version = '2.5'
    
    try:
        verify_needs_extensions({'test_ext': '2.0'}, {'test_ext': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_05_preserve_exact_match():
    """PRESERVE: verify_needs_extensions preserves behavior for exact version matches"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    mock_extension = MagicMock()
    mock_extension.version = '0.6.0'
    
    try:
        verify_needs_extensions({'test_ext': '0.6.0'}, {'test_ext': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_06_multiple_dots_handling():
    """O05: verify_needs_extensions handles version strings with multiple dots correctly"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Test various multi-dot versions
    test_cases = [
        ('0.6.0', '0.10.0'),  # should pass
        ('1.2.3', '1.10.0'),  # should pass
        ('2.0.0', '2.1.0'),   # should pass
        ('0.9.0', '0.10.0'),  # should pass
    ]
    
    results = []
    for req, ext_ver in test_cases:
        mock_extension = MagicMock()
        mock_extension.version = ext_ver
        try:
            verify_needs_extensions({'test_ext': req}, {'test_ext': mock_extension})
            results.append(f"{req}_vs_{ext_ver}:success")
        except VersionRequirementError:
            results.append(f"{req}_vs_{ext_ver}:failure")
    
    return results

def probe_07_edge_case_zero_prefix():
    """O01: verify_needs_extensions handles zero-prefixed versions correctly"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Test edge case with leading zeros
    mock_extension = MagicMock()
    mock_extension.version = '0.10.0'
    
    try:
        verify_needs_extensions({'test_ext': '0.6.0'}, {'test_ext': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_08_edge_case_single_digit():
    """O01: verify_needs_extensions handles single-digit vs multi-digit correctly"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # '0.6' vs '0.10' - the core bug case
    mock_extension = MagicMock()
    mock_extension.version = '0.10'
    
    try:
        verify_needs_extensions({'test_ext': '0.6'}, {'test_ext': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_09_edge_case_patch_version():
    """O05: verify_needs_extensions handles patch versions correctly"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Test patch version comparisons
    mock_extension = MagicMock()
    mock_extension.version = '1.2.10'
    
    try:
        verify_needs_extensions({'test_ext': '1.2.3'}, {'test_ext': mock_extension})
        return "success"
    except VersionRequirementError:
        return "failure"

def probe_10_error_message_format_unchanged():
    """O04: verify_needs_extensions does not change error message format"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Mock extension with too-old version to trigger error
    mock_extension = MagicMock()
    mock_extension.version = '0.5.0'
    
    try:
        verify_needs_extensions({'sphinx_gallery.gen_gallery': '0.6.0'}, 
                              {'sphinx_gallery.gen_gallery': mock_extension})
        return "no_error"
    except VersionRequirementError as e:
        # Return just the error message content without formatting
        msg = str(e)
        # Extract the core parts that should be preserved
        return {
            'contains_project_name': 'sphinx_gallery.gen_gallery' in msg,
            'contains_required_version': '0.6.0' in msg,
            'contains_actual_version': '0.5.0' in msg,
            'message_length': len(msg),
            'message_starts_with': msg.split('.')[0] if '.' in msg else msg
        }

def probe_11_multiple_extensions():
    """O03: verify_needs_extensions preserves behavior when checking multiple extensions"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Test with multiple extensions, some passing, some failing
    mock_ext1 = MagicMock()
    mock_ext1.version = '0.10.0'  # should pass for req '0.6.0'
    mock_ext2 = MagicMock()
    mock_ext2.version = '1.5'     # should pass for req '1.0'
    
    try:
        verify_needs_extensions({
            'sphinx_gallery.gen_gallery': '0.6.0',
            'some_other_ext': '1.0'
        }, {
            'sphinx_gallery.gen_gallery': mock_ext1,
            'some_other_ext': mock_ext2
        })
        return "all_success"
    except VersionRequirementError:
        return "some_failure"

def probe_12_version_comparison_consistency():
    """O02: verify_needs_extensions uses consistent version comparison across all cases"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Test consistency across various version pairs
    test_cases = [
        ('0.1', '0.2'),   # should pass
        ('0.9', '0.10'),  # should pass (the bug case)
        ('1.0', '1.1'),   # should pass
        ('1.9', '1.10'),  # should pass
        ('2.0', '2.5'),   # should pass
        ('0.10', '0.6'),  # should fail (req > actual)
    ]
    
    results = []
    for req, ext_ver in test_cases:
        mock_extension = MagicMock()
        mock_extension.version = ext_ver
        try:
            verify_needs_extensions({'test_ext': req}, {'test_ext': mock_extension})
            results.append(f"{req}_vs_{ext_ver}:pass")
        except VersionRequirementError:
            results.append(f"{req}_vs_{ext_ver}:fail")
    
    return results

def probe_13_no_version_attribute():
    """O03: verify_needs_extensions preserves behavior when extension has no version attribute"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    # Mock extension without version attribute
    mock_extension = MagicMock()
    # Don't set version attribute
    
    try:
        verify_needs_extensions({'test_ext': '1.0'}, {'test_ext': mock_extension})
        return "no_version_handled"
    except AttributeError:
        return "attribute_error"
    except VersionRequirementError:
        return "version_requirement_error"

def probe_14_empty_requirements():
    """O03: verify_needs_extensions preserves behavior with empty requirements dict"""
    from sphinx.extension import verify_needs_extensions
    
    # Empty requirements should not cause errors
    try:
        verify_needs_extensions({}, {})
        return "empty_success"
    except Exception as e:
        return f"empty_error:{type(e).__name__}"

def probe_15_none_version():
    """O03: verify_needs_extensions preserves behavior when extension version is None"""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError
    
    mock_extension = MagicMock()
    mock_extension.version = None
    
    try:
        verify_needs_extensions({'test_ext': '1.0'}, {'test_ext': mock_extension})
        return "none_version_handled"
    except TypeError:
        return "type_error"
    except VersionRequirementError:
        return "version_requirement_error"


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
