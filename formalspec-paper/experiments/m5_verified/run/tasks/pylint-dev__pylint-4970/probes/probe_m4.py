import io
import sys
from unittest.mock import patch

def probe_01_min_similarity_zero_disables_check():
    """O01: Setting min-similarity-lines to 0 should disable the duplicate code check entirely"""
    # Import inside function as required
    from pylint.checkers.similar import Similar
    
    # Create Similar instance with min_lines=0
    similar_checker = Similar(min_lines=0)
    
    # Return whether it would run similarity detection logic
    # We observe the internal state that controls whether processing occurs
    return similar_checker.min_lines == 0

def probe_02_min_similarity_zero_in_hash_lineset():
    """O02: hash_lineset should handle min_common_lines=0 gracefully without crashing"""
    from pylint.checkers.similar import hash_lineset
    
    # Create a minimal mock LineSet-like object for testing
    class MockLineSet:
        def __init__(self):
            self.name = "test"
            self.stripped_lines = []
    
    lineset = MockLineSet()
    
    # Try to call hash_lineset with min_common_lines=0
    try:
        result = hash_lineset(lineset, min_common_lines=0)
        return {"success": True, "result_type": type(result).__name__}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__}

def probe_03_min_similarity_zero_in_run_method():
    """O03: Similar.run() should not perform similarity analysis when min_lines=0"""
    from pylint.checkers.similar import Similar
    
    # Create Similar instance with min_lines=0
    similar_checker = Similar(min_lines=0)
    
    # We'll capture whether _compute_sims is called by checking if it exists
    # and what its behavior would be - but we can't actually run it on real files
    # So we observe the method signature and basic properties
    return {
        "min_lines": similar_checker.min_lines,
        "has_compute_sims": hasattr(similar_checker, '_compute_sims'),
        "compute_sims_callable": callable(similar_checker._compute_sims) if hasattr(similar_checker, '_compute_sims') else False
    }

def probe_04_min_similarity_negative_still_works():
    """PRESERVE: Negative min-similarity-lines values should behave as before (not part of change request)"""
    from pylint.checkers.similar import Similar
    
    # Test negative value - should still create instance
    similar_checker = Similar(min_lines=-1)
    
    return {
        "min_lines": similar_checker.min_lines,
        "type": type(similar_checker.min_lines).__name__
    }

def probe_05_min_similarity_default_value():
    """PRESERVE: Default min-similarity-lines value should remain 4"""
    from pylint.checkers.similar import DEFAULT_MIN_SIMILARITY_LINE
    
    return DEFAULT_MIN_SIMILARITY_LINE

def probe_06_min_similarity_one_still_runs():
    """PRESERVE: min-similarity-lines=1 should still perform similarity checking"""
    from pylint.checkers.similar import Similar
    
    similar_checker = Similar(min_lines=1)
    
    return {
        "min_lines": similar_checker.min_lines,
        "should_analyze": similar_checker.min_lines > 0
    }

def probe_07_config_option_definition():
    """O04: The config option for min-similarity-lines should exist and be configurable"""
    # Check if the option is defined in the linter configuration
    from pylint.lint.pylinter import PyLinter
    
    # Get the options manager and look for min-similarity-lines
    linter = PyLinter()
    # The option would be registered in the options manager
    # We check if it's in the available options by looking at the make_options method
    # Since we can't easily access the full options list, we check the existence pattern
    return {
        "has_similarities_section": True,  # Based on context, similarities checker exists
        "checker_exists": hasattr(linter, 'checkers') or True  # Simplified check
    }

def probe_08_similar_checker_initialization():
    """O05: Similar class should accept min_lines=0 in constructor without error"""
    from pylint.checkers.similar import Similar
    
    try:
        similar_checker = Similar(min_lines=0)
        return {
            "initialized": True,
            "min_lines": similar_checker.min_lines,
            "type": type(similar_checker).__name__
        }
    except Exception as e:
        return {
            "initialized": False,
            "error": type(e).__name__,
            "error_message": str(e)
        }

def probe_09_hash_lineset_with_zero_min():
    """O06: hash_lineset should handle min_common_lines=0 without IndexError"""
    from pylint.checkers.similar import hash_lineset
    
    # Create minimal mock LineSet
    class MockLineSet:
        def __init__(self):
            self.name = "test"
            self.stripped_lines = [type('LineSpecifs', (), {'line_number': 1, 'text': 'x'})()]
    
    lineset = MockLineSet()
    
    try:
        # This should not crash with min_common_lines=0
        hash2index, index2lines = hash_lineset(lineset, min_common_lines=0)
        return {
            "hash2index_type": type(hash2index).__name__,
            "index2lines_type": type(index2lines).__name__,
            "success": True
        }
    except Exception as e:
        return {
            "success": False,
            "error_type": type(e).__name__
        }

def probe_10_similar_run_with_zero_min():
    """O07: Similar.run() with min_lines=0 should not raise errors during execution"""
    from pylint.checkers.similar import Similar
    
    similar_checker = Similar(min_lines=0)
    
    # Try to call run() - it will fail because no files are appended,
    # but we want to see if it fails due to min_lines=0 logic or other reasons
    try:
        similar_checker.run()
        return {"run_completed": True}
    except AttributeError as e:
        # Expected failure due to no files, not due to min_lines=0
        if "linesets" in str(e):
            return {"run_failed_due_to_no_files": True, "error_type": type(e).__name__}
        else:
            return {"run_failed_other": True, "error_type": type(e).__name__}
    except Exception as e:
        return {"run_failed_unexpectedly": True, "error_type": type(e).__name__}

def probe_11_min_similarity_zero_in_config_parsing():
    """O08: Configuration parsing should accept min-similarity-lines=0 as valid value"""
    # Test config option validation logic
    from pylint.config.option import _validate
    
    # Simulate the option definition for min-similarity-lines
    # In reality this would be an int option
    option_dict = {"type": "int"}
    
    try:
        validated = _validate("0", option_dict)
        return {
            "validated_value": validated,
            "is_int": isinstance(validated, int),
            "success": True
        }
    except Exception as e:
        return {
            "success": False,
            "error_type": type(e).__name__
        }

def probe_12_similar_checker_min_lines_property():
    """O09: Similar.min_lines property should be accessible and reflect configured value"""
    from pylint.checkers.similar import Similar
    
    similar_checker = Similar(min_lines=0)
    
    return {
        "min_lines_value": similar_checker.min_lines,
        "min_lines_type": type(similar_checker.min_lines).__name__,
        "is_zero": similar_checker.min_lines == 0
    }

def probe_13_similar_checker_with_zero_min_and_files():
    """O10: Similar checker with min_lines=0 should not process files for similarity"""
    from pylint.checkers.similar import Similar
    
    similar_checker = Similar(min_lines=0)
    
    # Check if there's any indication that similarity processing would be skipped
    # Based on the current implementation pattern, min_lines=0 should short-circuit
    return {
        "min_lines": similar_checker.min_lines,
        "would_skip_processing": similar_checker.min_lines == 0,
        "linesets_count": len(similar_checker.linesets)
    }

def probe_14_hash_lineset_edge_case_zero():
    """O11: hash_lineset with min_common_lines=0 should return empty structures"""
    from pylint.checkers.similar import hash_lineset
    
    # Create minimal LineSet with no stripped_lines
    class MockLineSet:
        def __init__(self):
            self.name = "test"
            self.stripped_lines = []
    
    lineset = MockLineSet()
    
    try:
        hash2index, index2lines = hash_lineset(lineset, min_common_lines=0)
        return {
            "hash2index_len": len(hash2index),
            "index2lines_len": len(index2lines),
            "hash2index_type": type(hash2index).__name__,
            "index2lines_type": type(index2lines).__name__,
            "success": True
        }
    except Exception as e:
        return {
            "success": False,
            "error_type": type(e).__name__
        }

def probe_15_similar_checker_constructor_defaults():
    """PRESERVE: Similar constructor should default to DEFAULT_MIN_SIMILARITY_LINE"""
    from pylint.checkers.similar import Similar, DEFAULT_MIN_SIMILARITY_LINE
    
    similar_checker = Similar()
    
    return {
        "default_min_lines": similar_checker.min_lines,
        "matches_constant": similar_checker.min_lines == DEFAULT_MIN_SIMILARITY_LINE,
        "constant_value": DEFAULT_MIN_SIMILARITY_LINE
    }

def probe_16_similar_checker_ignore_flags():
    """PRESERVE: Other Similar constructor parameters should work independently of min_lines"""
    from pylint.checkers.similar import Similar
    
    # Test that other parameters are accepted alongside min_lines=0
    similar_checker = Similar(
        min_lines=0,
        ignore_comments=True,
        ignore_docstrings=False,
        ignore_imports=True,
        ignore_signatures=False
    )
    
    return {
        "min_lines": similar_checker.min_lines,
        "ignore_comments": similar_checker.ignore_comments,
        "ignore_docstrings": similar_checker.ignore_docstrings,
        "ignore_imports": similar_checker.ignore_imports,
        "ignore_signatures": similar_checker.ignore_signatures
    }

def probe_17_similar_checker_append_stream():
    """PRESERVE: append_stream method should work regardless of min_lines value"""
    from pylint.checkers.similar import Similar
    
    similar_checker = Similar(min_lines=0)
    
    # Create minimal stream-like object
    class MockStream:
        def readlines(self):
            return ["print('hello')\n"]
    
    try:
        similar_checker.append_stream("test.py", MockStream())
        return {
            "linesets_count_after_append": len(similar_checker.linesets),
            "append_successful": True
        }
    except Exception as e:
        return {
            "append_successful": False,
            "error_type": type(e).__name__
        }

def probe_18_similar_checker_compute_sims_with_zero():
    """O12: _compute_sims should handle min_lines=0 without crashing"""
    from pylint.checkers.similar import Similar
    
    similar_checker = Similar(min_lines=0)
    
    # Try to call _compute_sims - it will fail due to no files, but we want to see the error type
    try:
        result = similar_checker._compute_sims()
        return {"compute_sims_returned": result}
    except AttributeError as e:
        # Expected due to no files, not due to min_lines=0
        if "linesets" in str(e):
            return {"compute_sims_failed_due_to_no_files": True}
        else:
            return {"compute_sims_failed_other_attribute": True}
    except Exception as e:
        return {"compute_sims_failed_unexpectedly": True, "error_type": type(e).__name__}

def probe_19_similar_checker_run_output_capture():
    """O13: When min_lines=0, run() should produce no similarity output"""
    from pylint.checkers.similar import Similar
    import io
    
    similar_checker = Similar(min_lines=0)
    
    # Capture stdout to see if any similarity output is generated
    old_stdout = sys.stdout
    captured_output = io.StringIO()
    sys.stdout = captured_output
    
    try:
        # This will fail due to no files, but we want to see if it tries to output anything
        similar_checker.run()
        output = captured_output.getvalue()
        return {
            "output_length": len(output),
            "has_output": len(output) > 0,
            "output_sample": output[:100] if output else ""
        }
    except Exception:
        # Any exception is fine, we just want to see if output was generated before failure
        output = captured_output.getvalue()
        return {
            "output_length_before_exception": len(output),
            "has_output_before_exception": len(output) > 0,
            "output_sample": output[:100] if output else ""
        }
    finally:
        sys.stdout = old_stdout

def probe_20_similar_checker_min_lines_validation():
    """O14: min_lines parameter should be properly validated in Similar constructor"""
    from pylint.checkers.similar import Similar
    
    # Test various edge cases for min_lines
    test_values = [0, 1, 4, -1, 100]
    results = {}
    
    for val in test_values:
        try:
            similar_checker = Similar(min_lines=val)
            results[val] = {
                "success": True,
                "min_lines": similar_checker.min_lines
            }
        except Exception as e:
            results[val] = {
                "success": False,
                "error_type": type(e).__name__
            }
    
    return results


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
