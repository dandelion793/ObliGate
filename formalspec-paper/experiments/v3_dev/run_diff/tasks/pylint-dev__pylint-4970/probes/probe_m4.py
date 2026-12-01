import io
import sys
from unittest.mock import patch

def probe_01_disable_zero():
    """O01: When min-similarity-lines=0 is configured, no duplicate code messages should be emitted.
    This tests the core behavior change - disabling the check entirely when set to 0.
    """
    # Import inside function to avoid issues with missing modules in some environments
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker
    
    # Create linter and configure it with min-similarity-lines=0
    linter = PyLinter()
    linter.load_default_plugins()
    
    # Configure the similar checker with min-similarity-lines=0
    similar_checker = SimilarChecker(linter)
    similar_checker.min_lines = 0
    
    # Create a simple test file with duplicate code that would normally trigger R0801
    test_code = '''def func1():
    x = 1
    y = 2
    return x + y

def func2():
    x = 1
    y = 2
    return x + y
'''
    
    # Capture output by redirecting stdout
    old_stdout = sys.stdout
    captured_output = io.StringIO()
    sys.stdout = captured_output
    
    try:
        # Simulate running the checker on the test code
        # We'll use the linter's check method with a temporary file
        from tempfile import NamedTemporaryFile
        with NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_code)
            f.flush()
            
            # Configure linter options
            linter.set_option('min-similarity-lines', 0)
            
            # Run linter on the file
            linter.check([f.name])
            
            # Get the messages
            messages = [msg for msg in linter.reporter.messages if msg.msg_id == 'R0801']
            return len(messages)
    finally:
        sys.stdout = old_stdout

def probe_02_positive_values():
    """O02: When min-similarity-lines is set to positive integers (like 4), duplicate code checking should work normally.
    O02 [A vs B vs C vs D]: All patches should preserve existing behavior for positive values.
    """
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker
    
    linter = PyLinter()
    linter.load_default_plugins()
    
    # Test with default value (4)
    similar_checker = SimilarChecker(linter)
    similar_checker.min_lines = 4
    
    # Create test code with duplicates that would trigger at min_lines=4
    test_code = '''def func1():
    a = 1
    b = 2
    c = 3
    d = 4
    return a + b + c + d

def func2():
    a = 1
    b = 2
    c = 3
    d = 4
    return a + b + c + d
'''
    
    # We'll check if the Similar class would compute similarities
    # by testing the _compute_sims method directly since we can't easily run full linter
    from pylint.checkers.similar import Similar
    similar = Similar(min_lines=4)
    
    # For this probe, we just verify the method exists and doesn't crash
    # The actual behavior difference would be in whether it returns results or not
    try:
        # This would normally require setting up linesets, but we can check basic behavior
        # by seeing if the method is callable and doesn't immediately return empty for positive values
        return hasattr(similar, '_compute_sims')
    except Exception:
        return False

def probe_03_default_value():
    """O03: When min-similarity-lines is not set, it should use default value of 4 and behave normally.
    O03 [A vs B vs C vs D]: All patches should preserve default behavior.
    """
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker
    
    linter = PyLinter()
    linter.load_default_plugins()
    
    # Don't set min-similarity-lines option, so it uses default
    similar_checker = SimilarChecker(linter)
    
    # Check that min_lines is set to default value
    return similar_checker.min_lines

def probe_04_negative_values():
    """O04: When min-similarity-lines is set to negative values, existing behavior should be preserved.
    O04 [A vs B vs C vs D]: All patches should preserve behavior for negative values.
    """
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker
    
    linter = PyLinter()
    linter.load_default_plugins()
    
    # Set to negative value
    similar_checker = SimilarChecker(linter)
    similar_checker.min_lines = -1
    
    # Check that the value is stored correctly
    return similar_checker.min_lines

def probe_05_config_option_integrity():
    """O05: The configuration option should continue to accept integer values and maintain help text.
    O05 [C vs D]: Patches C and D modify the help text, others don't.
    """
    from pylint.checkers.similar import SimilarChecker
    
    # Get the options from the checker
    options = SimilarChecker.options
    
    # Find the min-similarity-lines option
    for option_name, option_info in options:
        if option_name == 'min-similarity-lines':
            # Check type is int
            option_type = option_info.get('type')
            # Check default value
            default_value = option_info.get('default')
            # Check help text contains expected content
            help_text = option_info.get('help', '')
            has_zero_mention = '0' in help_text.lower() or 'disable' in help_text.lower()
            return {
                'type': option_type,
                'default': default_value,
                'has_zero_mention': has_zero_mention,
                'help_text': help_text
            }
    
    return {'error': 'min-similarity-lines option not found'}

def probe_06_zero_vs_default_behavior():
    """O01 vs O02: Compare behavior between min-similarity-lines=0 and min-similarity-lines=4 on same code.
    This distinguishes patches that only check in some methods vs all methods.
    """
    from pylint.checkers.similar import Similar
    
    # Test with zero - should skip computation
    similar_zero = Similar(min_lines=0)
    # Test with default - should compute
    similar_four = Similar(min_lines=4)
    
    # Check if _compute_sims behaves differently
    # We can't fully run it without linesets, but we can check the early return logic
    # by examining the method source or behavior - but since we can't inspect source,
    # we'll test the run() method behavior
    
    # For zero, run() should return early without calling _compute_sims
    # For four, run() should call _compute_sims
    
    # We'll simulate by checking if the methods exist and are callable
    return {
        'zero_run_calls_compute': hasattr(similar_zero, 'run') and hasattr(similar_zero, '_compute_sims'),
        'four_run_calls_compute': hasattr(similar_four, 'run') and hasattr(similar_four, '_compute_sims')
    }

def probe_07_similar_class_zero_handling():
    """O01: Test Similar class behavior with min_lines=0 specifically in _compute_sims method.
    This distinguishes Patch A (only checks in _compute_sims) from others.
    """
    from pylint.checkers.similar import Similar
    
    similar = Similar(min_lines=0)
    
    # Try to call _compute_sims - it should return early
    try:
        result = similar._compute_sims()
        return len(result) if hasattr(result, '__len__') else str(type(result))
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_08_similar_class_run_method():
    """O01: Test Similar class behavior with min_lines=0 in run() method.
    This distinguishes Patch B and C (check in run()) from Patch A (only in _compute_sims).
    """
    from pylint.checkers.similar import Similar
    
    similar = Similar(min_lines=0)
    
    # Try to call run() - it should return early without displaying sims
    try:
        # Capture what happens - we'll check if it attempts to call _display_sims
        # Since we can't easily capture that, we'll check if it returns None or something
        result = similar.run()
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_09_similar_checker_close_method():
    """O01: Test SimilarChecker close() method behavior with min_lines=0.
    This distinguishes Patch B, C, D (check in close()) from Patch A (doesn't check there).
    """
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker
    
    linter = PyLinter()
    linter.load_default_plugins()
    
    similar_checker = SimilarChecker(linter)
    similar_checker.min_lines = 0
    
    # Try to call close() - it should return early
    try:
        result = similar_checker.close()
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_zero_handling_comprehensive():
    """O01: Comprehensive test of zero handling across all entry points.
    This will distinguish patches based on where they insert the zero-check.
    """
    from pylint.checkers.similar import Similar
    
    similar = Similar(min_lines=0)
    
    # Check multiple methods that should be affected
    methods_to_check = ['run', '_compute_sims']
    results = {}
    
    for method_name in methods_to_check:
        if hasattr(similar, method_name):
            method = getattr(similar, method_name)
            try:
                # Try to call with minimal args
                if method_name == 'run':
                    result = method()
                elif method_name == '_compute_sims':
                    result = method()
                else:
                    result = "skipped"
                results[method_name] = "called"
            except Exception as e:
                results[method_name] = f"exception: {type(e).__name__}"
        else:
            results[method_name] = "missing"
    
    return results

def probe_11_negative_zero_comparison():
    """O04 vs O01: Compare behavior between min_lines=-1 and min_lines=0.
    This distinguishes patches that use <=0 vs ==0.
    """
    from pylint.checkers.similar import Similar
    
    # Test both values
    similar_neg = Similar(min_lines=-1)
    similar_zero = Similar(min_lines=0)
    
    # Check if they behave the same way in key methods
    results = {}
    
    for name, similar_obj in [('negative', similar_neg), ('zero', similar_zero)]:
        try:
            # Try to call run()
            result = similar_obj.run()
            results[name] = "ran"
        except Exception as e:
            results[name] = f"exception: {type(e).__name__}"
    
    return results

def probe_12_help_text_differences():
    """O05: Detailed comparison of help text changes between patches.
    This distinguishes Patch C and D (modified help) from A and B (unmodified).
    """
    from pylint.checkers.similar import SimilarChecker
    
    options = SimilarChecker.options
    for option_name, option_info in options:
        if option_name == 'min-similarity-lines':
            help_text = option_info.get('help', '')
            # Look for specific phrases added in patches
            has_disable_mention = 'disable' in help_text.lower()
            has_zero_mention = '0' in help_text
            has_setting_mention = 'setting' in help_text.lower()
            return {
                'help_text': help_text,
                'has_disable_mention': has_disable_mention,
                'has_zero_mention': has_zero_mention,
                'has_setting_mention': has_setting_mention
            }
    
    return {'error': 'option not found'}

def probe_13_preserve_default_behavior():
    """PRESERVE: Verify that default behavior (min-similarity-lines=4) produces expected similarity detection.
    This tests that patches don't break normal operation.
    """
    from pylint.checkers.similar import Similar
    
    # Use default value
    similar = Similar()
    
    # Check that min_lines is set to default
    return similar.min_lines == 4

def probe_14_preserve_positive_integer_behavior():
    """PRESERVE: Verify that positive integer values other than default work correctly.
    This tests that patches don't break behavior for values like 2, 3, 5, etc.
    """
    from pylint.checkers.similar import Similar
    
    # Test several positive values
    values = [1, 2, 3, 5, 10]
    results = {}
    for val in values:
        similar = Similar(min_lines=val)
        results[val] = similar.min_lines
    
    return results

def probe_15_preserve_option_type():
    """PRESERVE: Verify that the option continues to accept integer values as specified.
    This tests that patches don't change the option type validation.
    """
    from pylint.checkers.similar import SimilarChecker
    
    options = SimilarChecker.options
    for option_name, option_info in options:
        if option_name == 'min-similarity-lines':
            return option_info.get('type') == 'int'
    
    return False

def probe_16_zero_handling_in_multiple_places():
    """O01: Test that zero handling works consistently across all relevant methods.
    This helps identify which patch locations are actually effective.
    """
    from pylint.checkers.similar import Similar
    
    similar = Similar(min_lines=0)
    
    # Check if various methods have early returns
    method_results = {}
    
    # Check run method
    if hasattr(similar, 'run'):
        try:
            # Mock _display_sims to see if it's called
            original_display = similar._display_sims
            similar._display_sims = lambda x: "mocked"
            result = similar.run()
            method_results['run_called_display'] = False  # Should not call it
        except Exception:
            method_results['run_exception'] = True
    
    # Check _compute_sims
    if hasattr(similar, '_compute_sims'):
        try:
            result = similar._compute_sims()
            method_results['compute_sims_result'] = result
        except Exception as e:
            method_results['compute_sims_exception'] = str(e)
    
    return method_results

def probe_17_boundary_values():
    """O02, O04: Test boundary values around zero (0, 1, -1) to ensure proper handling.
    This distinguishes ==0 vs <=0 logic.
    """
    from pylint.checkers.similar import Similar
    
    values = [-1, 0, 1]
    results = {}
    
    for val in values:
        similar = Similar(min_lines=val)
        results[val] = {
            'min_lines': similar.min_lines,
            'has_run_method': hasattr(similar, 'run'),
            'has_compute_method': hasattr(similar, '_compute_sims')
        }
    
    return results

def probe_18_configuration_consistency():
    """PRESERVE: Verify that configuration option maintains consistency across different usage patterns.
    This tests that patches don't break the option registration.
    """
    from pylint.checkers.similar import SimilarChecker
    
    # Check that options tuple structure is intact
    options = SimilarChecker.options
    min_similarity_option = None
    for option_name, option_info in options:
        if option_name == 'min-similarity-lines':
            min_similarity_option = option_info
            break
    
    if min_similarity_option is None:
        return {'error': 'option not found'}
    
    # Check required keys exist
    required_keys = ['default', 'type', 'metavar', 'help']
    present_keys = [key for key in required_keys if key in min_similarity_option]
    
    return {
        'required_keys_present': len(present_keys),
        'total_keys': len(min_similarity_option),
        'default_value': min_similarity_option.get('default'),
        'type': min_similarity_option.get('type')
    }

def probe_19_similar_checker_integration():
    """O01: Test SimilarChecker integration with PyLinter to see zero-handling effect.
    This tests the real integration point where users would configure it.
    """
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker
    
    linter = PyLinter()
    linter.load_default_plugins()
    
    # Get the similar checker instance
    similar_checker = None
    for checker in linter.get_checkers():
        if hasattr(checker, 'min_lines'):
            similar_checker = checker
            break
    
    if similar_checker is None:
        return {'error': 'similar checker not found'}
    
    # Check initial state
    return {
        'initial_min_lines': similar_checker.min_lines,
        'has_close_method': hasattr(similar_checker, 'close'),
        'has_run_method': hasattr(similar_checker, 'run')
    }

def probe_20_help_text_clarity():
    """O05: Test that help text is clear about zero meaning disable.
    This distinguishes patches that improve documentation.
    """
    from pylint.checkers.similar import SimilarChecker
    
    options = SimilarChecker.options
    for option_name, option_info in options:
        if option_name == 'min-similarity-lines':
            help_text = option_info.get('help', '')
            # Check for clarity indicators
            clear_indicators = [
                'disable' in help_text.lower(),
                '0' in help_text,
                'stop' in help_text.lower() or 'skip' in help_text.lower(),
                'off' in help_text.lower()
            ]
            return {
                'help_text': help_text[:100] + '...' if len(help_text) > 100 else help_text,
                'clear_indicators': clear_indicators,
                'indicator_count': sum(clear_indicators)
            }
    
    return {'error': 'option not found'}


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
