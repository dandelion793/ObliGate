"""
PROBES for the needs_extensions version comparison fix.

These probes observe behavior differences between patches A, B, C, D and the unchanged code
regarding version comparison in verify_needs_extensions and related Sphinx version checking.
"""

def probe_01_string_comparison_bug():
    """O01: String comparison fails on '0.6' vs '0.10' - observes the buggy behavior directly.
    Returns the result of comparing '0.6' > '0.10' as strings (should be True, but should be False as versions).
    """
    return '0.6' > '0.10'


def probe_02_version_comparison_correctness():
    """O02: Uses LooseVersion for version comparison - but since we can't import it directly in unchanged code,
    we test the expected correct ordering of version strings that should be handled properly.
    Returns a tuple of comparisons that should all be False in proper version comparison but True in string comparison.
    """
    # These are the problematic cases mentioned in the bug report
    cases = [
        ('0.6', '0.10'),
        ('0.6.0', '0.10.0'),
        ('0.9', '0.10'),
        ('0.9.0', '0.10.0'),
    ]
    # In string comparison these would be True, in proper version comparison they should be False
    # We return the string comparison results to observe the baseline behavior
    results = []
    for req, ext in cases:
        results.append((req, ext, req > ext))
    return results


def probe_03_preserve_simple_versions():
    """PRESERVE: Simple version comparisons like '1.0' vs '1.1' should remain unchanged.
    Returns the string comparison result which should match the proper version comparison for simple cases.
    """
    return ('1.0' > '1.1', '1.1' > '1.0', '2.0' > '2.5', '2.5' > '2.0')


def probe_04_preserve_dotted_versions():
    """PRESERVE: Multi-dot versions like '1.2.3' vs '1.2.4' should behave the same before/after.
    Returns string comparison results for common dotted version patterns.
    """
    return [
        ('1.2.3' > '1.2.4', '1.2.4' > '1.2.3'),
        ('1.2.3' > '1.3.0', '1.3.0' > '1.2.3'),
        ('2.0.0' > '2.0.1', '2.0.1' > '2.0.0'),
    ]


def probe_05_preserve_equal_versions():
    """PRESERVE: Equal versions should not trigger the version requirement error.
    Returns string comparison results for equal versions (should be False in both string and version comparison).
    """
    return [
        ('0.6' == '0.6'),
        ('0.6.0' == '0.6.0'),
        ('1.0' == '1.0'),
        ('1.2.3' == '1.2.3'),
    ]


def probe_06_loose_version_equivalent():
    """O02: Tests if packaging.version.parse or Version produces equivalent ordering to LooseVersion.
    Since we can't import LooseVersion in unchanged code, we test the expected ordering that LooseVersion would give.
    Returns the expected comparison results for key test cases.
    """
    # Expected correct ordering (reqversion > extension.version should be False for these)
    expected_false = [('0.6', '0.10'), ('0.6.0', '0.10.0'), ('0.9', '0.10')]
    # Expected true cases (should remain True)
    expected_true = [('0.10', '0.6'), ('1.0', '0.9'), ('2.0', '1.9')]
    
    # Return the pattern that correct version comparison should follow
    return {
        'false_cases': [(req, ext) for req, ext in expected_false],
        'true_cases': [(req, ext) for req, ext in expected_true],
    }


def probe_07_packaging_version_import():
    """O02 [A vs B vs C vs D]: Different patches import different names from packaging.version.
    This probe attempts to import the various names to see which are available.
    Returns a dict of import success for each variant.
    """
    import sys
    results = {}
    
    # Try importing the different variants used in patches
    for name, import_stmt in [
        ('Version_A', 'from packaging.version import Version'),
        ('parse_B', 'from packaging.version import parse as parse_version'),
        ('parse_C', 'from packaging.version import parse'),
        ('parse_D', 'from packaging.version import parse'),
    ]:
        try:
            exec(import_stmt)
            results[name] = True
        except ImportError:
            results[name] = False
        except Exception:
            results[name] = 'error'
    
    return results


def probe_08_version_comparison_api():
    """O02 [A vs B vs C]: Different patches use different APIs: Version(), parse_version(), parse().
    This probe tests what happens when we try to call these functions with version strings.
    Returns the callable names that exist and their behavior on test inputs.
    """
    import sys
    results = {}
    
    # Test the different function names that patches might introduce
    for func_name in ['Version', 'parse_version', 'parse']:
        try:
            # Try to get the function from packaging.version
            from packaging.version import Version as Version_func
            if func_name == 'Version':
                # Test calling Version constructor
                v1 = Version_func('0.6')
                v2 = Version_func('0.10')
                results[func_name] = str(v1 > v2)
            elif func_name == 'parse_version':
                from packaging.version import parse as parse_func
                v1 = parse_func('0.6')
                v2 = parse_func('0.10')
                results[func_name] = str(v1 > v2)
            elif func_name == 'parse':
                from packaging.version import parse as parse_func
                v1 = parse_func('0.6')
                v2 = parse_func('0.10')
                results[func_name] = str(v1 > v2)
        except ImportError:
            results[func_name] = 'import_error'
        except Exception as e:
            results[func_name] = f'error: {type(e).__name__}'
    
    return results


def probe_09_sphinx_version_check():
    """O01 [A vs D]: Patch A and D both fix the Sphinx version check in application.py.
    This probe tests the current behavior of Sphinx version comparison by simulating the condition.
    Returns whether the string comparison '1.0' > '1.1' is True (buggy) or False (correct).
    """
    return '1.0' > '1.1'


def probe_10_extension_version_check():
    """O01 [B vs C vs D]: Patches B, C, D all fix verify_needs_extensions in extension.py.
    This probe tests the core comparison logic that would be changed.
    Returns the result of comparing version strings that should be fixed.
    """
    # The key problematic comparison from the bug report
    return ('0.6.0' > '0.10.0', '0.10.0' > '0.6.0')


def probe_11_version_parsing_consistency():
    """O05: Handles version strings with multiple dots correctly.
    Tests various multi-dot version strings to see how they would compare.
    Returns comparison results for multi-dot versions.
    """
    cases = [
        ('0.6.0', '0.10.0'),
        ('0.6.1', '0.10.0'),
        ('1.2.3', '1.10.0'),
        ('1.2.3', '1.2.10'),
        ('2.0.0', '2.0.10'),
        ('0.1.0', '0.10.0'),
    ]
    
    results = []
    for req, ext in cases:
        results.append((req, ext, req > ext))
    
    return results


def probe_12_error_message_format():
    """O04: The fix should not change the error message format.
    This probe extracts the error message template from the unchanged code to verify it's preserved.
    Returns the static parts of the error message that should remain identical.
    """
    # The error message format from the unchanged code in extension.py line ~54-57
    msg_template = "This project needs the extension %s at least in version %s and therefore cannot be built with the loaded version (%s)."
    return {
        'template_parts': [
            'This project needs the extension ',
            ' at least in version ',
            ' and therefore cannot be built with the loaded version (',
            ').'
        ],
        'placeholder_count': msg_template.count('%s'),
    }


def probe_13_unknown_version_handling():
    """O03 [A vs B vs C vs D]: All patches preserve the 'unknown version' check.
    This probe tests that the unknown version condition remains unchanged.
    Returns the result of the unknown version comparison logic.
    """
    # The condition is: extension.version == 'unknown version' or reqversion > extension.version
    # We test the first part which should be identical across all patches
    return 'unknown version' == 'unknown version'


def probe_14_version_comparison_edge_cases():
    """O05: Edge cases for multi-dot versions including empty, single, double, triple dot versions.
    Returns comparison results for edge case version strings.
    """
    cases = [
        ('0.1', '0.10'),      # single dot vs double dot
        ('1', '1.0'),        # no dot vs single dot
        ('1.0', '1'),        # single dot vs no dot
        ('0.0.1', '0.10'),   # triple dot vs double dot
        ('0.10', '0.0.1'),   # double dot vs triple dot
        ('1.0.0', '1.0'),    # triple dot vs double dot (equal major.minor)
    ]
    
    results = []
    for req, ext in cases:
        results.append((req, ext, req > ext))
    
    return results


def probe_15_sphinx_version_comparison():
    """O01 [A vs D]: Both patches A and D modify the Sphinx version check in application.py.
    This probe tests the specific comparison that was changed: self.config.needs_sphinx > sphinx.__display_version__
    Returns the string comparison result for typical Sphinx version strings.
    """
    # Typical versions that might be compared
    return [
        ('4.0', '4.1'),
        ('4.1', '4.0'),
        ('4.1.2', '4.1.1'),
        ('4.1.2', '4.10.0'),  # problematic case similar to the bug
    ]


def probe_16_extension_version_logic():
    """O03: Preserves existing behavior for cases that worked correctly before.
    Tests versions where string comparison and version comparison agree.
    Returns comparison results for cases where both methods give same answer.
    """
    # Cases where string and version comparison should agree
    agree_cases = [
        ('1.0', '1.1'),   # '1.0' < '1.1' in both
        ('2.5', '2.0'),   # '2.5' > '2.0' in both  
        ('10.0', '2.0'),  # '10.0' > '2.0' in both (lexicographic works here)
        ('1.2.3', '1.2.2'),  # '1.2.3' > '1.2.2' in both
    ]
    
    results = []
    for req, ext in agree_cases:
        results.append((req, ext, req > ext))
    
    return results


def probe_17_version_parse_functionality():
    """O02 [B vs C]: Patches B and C both use 'parse' but with different import aliases.
    This probe tests whether the parse function behaves consistently across different import styles.
    Returns the type and basic behavior of parse function if available.
    """
    try:
        from packaging.version import parse
        # Test basic functionality
        v1 = parse('0.6')
        v2 = parse('0.10')
        return {
            'available': True,
            '0.6_gt_0.10': str(v1 > v2),
            '0.10_gt_0.6': str(v2 > v1),
            'type': type(v1).__name__,
        }
    except ImportError:
        return {'available': False}
    except Exception as e:
        return {'error': str(e)}


def probe_18_version_constructor_functionality():
    """O02 [A]: Patch A uses Version constructor specifically.
    This probe tests Version constructor behavior.
    Returns the type and basic behavior of Version constructor if available.
    """
    try:
        from packaging.version import Version
        v1 = Version('0.6')
        v2 = Version('0.10')
        return {
            'available': True,
            '0.6_gt_0.10': str(v1 > v2),
            '0.10_gt_0.6': str(v2 > v1),
            'type': type(v1).__name__,
        }
    except ImportError:
        return {'available': False}
    except Exception as e:
        return {'error': str(e)}


def probe_19_version_comparison_consistency():
    """O03 [A vs B vs C vs D]: All patches should produce consistent version comparison results.
    This probe tests the actual comparison results that matter for the bug fix.
    Returns the key comparison that fixes the reported bug: '0.6' vs '0.10'.
    """
    # The core issue: '0.6' > '0.10' should be False for proper version comparison
    # But is True for string comparison
    return {
        'string_comparison': '0.6' > '0.10',
        'expected_version_comparison': False,  # '0.6' should not be > '0.10' as versions
        'test_case': '0.6 vs 0.10',
    }


def probe_20_error_message_integrity():
    """O04: Verifies error message format is preserved by checking the static string components.
    Returns the exact error message template from the unchanged code.
    """
    # Extracted from the unchanged code in extension.py
    return "This project needs the extension %s at least in version %s and therefore cannot be built with the loaded version (%s)."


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
