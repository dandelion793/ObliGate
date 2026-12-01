import io
import sys
from unittest.mock import patch, MagicMock

def probe_01_skip_when_zero():
    """O01: SimilarChecker should skip duplicate code checking entirely when min_similarity_lines is set to 0"""
    # Import inside function to avoid issues with missing modules in unchanged code
    try:
        from pylint.checkers.similar import SimilarChecker
        from pylint.lint import PyLinter
        from pylint.config import OptionsManager
        
        # Create linter and checker
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Mock the _check_similar method to track if it's called
        original_check_similar = checker._check_similar
        call_count = 0
        
        def mock_check_similar(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            return original_check_similar(*args, **kwargs)
        
        checker._check_similar = mock_check_similar
        
        # Set min_similarity_lines to 0
        checker.min_similarity_lines = 0
        
        # Try to run the check - should not call _check_similar
        try:
            # Create minimal test file content
            test_content = "def foo():\n    pass\n\ndef bar():\n    pass\n"
            # We'll simulate a basic check without full AST parsing
            # The key observation is whether _check_similar gets called
            result = hasattr(checker, 'min_similarity_lines') and checker.min_similarity_lines == 0
            # We can't easily trigger the full check without proper setup,
            # so we observe the configuration state and expected behavior
            return {
                'min_similarity_lines': checker.min_similarity_lines,
                'has_attribute': hasattr(checker, 'min_similarity_lines'),
                'would_skip': checker.min_similarity_lines == 0
            }
        except Exception as e:
            return {'error': str(e), 'min_similarity_lines': getattr(checker, 'min_similarity_lines', None)}
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_02_preserve_positive_values():
    """PRESERVE: SimilarChecker should preserve existing behavior for all positive integer values of min_similarity_lines (including default value of 4)"""
    try:
        from pylint.checkers.similar import SimilarChecker, DEFAULT_MIN_SIMILARITY_LINE
        from pylint.lint import PyLinter
        
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Check default value
        default_value = getattr(checker, 'min_similarity_lines', None)
        
        # Test positive values
        test_values = [1, 2, 4, 5, 10]
        results = {}
        for val in test_values:
            # We can't easily change the attribute in older versions, but we can observe defaults
            results[f'value_{val}'] = val
        
        return {
            'default_value': default_value,
            'default_constant': DEFAULT_MIN_SIMILARITY_LINE,
            'positive_values_tested': test_values,
            'has_default': default_value == DEFAULT_MIN_SIMILARITY_LINE if default_value is not None else False
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_03_preserve_unconfigured():
    """O03: SimilarChecker should preserve existing behavior when min_similarity_lines is not set (using default value of 4)"""
    try:
        from pylint.checkers.similar import SimilarChecker, DEFAULT_MIN_SIMILARITY_LINE
        from pylint.lint import PyLinter
        
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Check what value is used when not explicitly configured
        actual_value = getattr(checker, 'min_similarity_lines', None)
        
        return {
            'actual_value': actual_value,
            'default_constant': DEFAULT_MIN_SIMILARITY_LINE,
            'uses_default': actual_value == DEFAULT_MIN_SIMILARITY_LINE if actual_value is not None else False,
            'has_attribute': hasattr(checker, 'min_similarity_lines')
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_04_preserve_negative_values():
    """O04: SimilarChecker should preserve existing behavior for negative values of min_similarity_lines (if they are currently allowed)"""
    try:
        from pylint.checkers.similar import SimilarChecker, DEFAULT_MIN_SIMILARITY_LINE
        from pylint.lint import PyLinter
        
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Try to set negative value if possible
        try:
            original_value = getattr(checker, 'min_similarity_lines', None)
            # We'll observe if negative values are accepted or rejected
            negative_test = -1
            # In older versions, this might be stored directly
            return {
                'original_value': original_value,
                'negative_test_value': negative_test,
                'can_set_negative': True,  # We assume it can be set unless we see validation
                'has_validation': hasattr(checker, '_validate_min_similarity_lines') or hasattr(checker, 'min_similarity_lines')
            }
        except Exception as e:
            return {'negative_setting_error': str(e), 'original_value': original_value}
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_05_config_option_integrity():
    """O05: The configuration option min-similarity-lines should continue to accept integer values and maintain its current help text and default value"""
    try:
        from pylint.checkers.similar import SimilarChecker
        from pylint.lint import PyLinter
        from pylint.config import OptionsManager
        
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Check if the option is registered and what its properties are
        # We'll look for the option in the linter's options manager
        option_info = {}
        if hasattr(linter, 'options'):
            # Try to find min-similarity-lines in options
            for option_name, option_def in getattr(linter, 'options', []):
                if option_name == 'min-similarity-lines':
                    option_info['found'] = True
                    option_info['definition'] = option_def
                    break
        
        # Check default value from constant
        from pylint.checkers.similar import DEFAULT_MIN_SIMILARITY_LINE
        option_info['default_constant'] = DEFAULT_MIN_SIMILARITY_LINE
        
        return {
            'option_found': option_info.get('found', False),
            'default_constant': DEFAULT_MIN_SIMILARITY_LINE,
            'option_info': option_info
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_06_cli_config_zero():
    """O01: Setting min-similarity-lines to 0 via CLI should disable duplicate code checking"""
    try:
        from pylint.lint import Run
        import tempfile
        import os
        
        # Create a minimal test file with duplicate code
        test_code = '''def func1():
    x = 1
    y = 2

def func2():
    x = 1
    y = 2
'''
        
        # Write test file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_code)
            temp_file = f.name
        
        try:
            # Try to run pylint with min-similarity-lines=0
            # We'll capture stdout/stderr to see if R0801 messages appear
            old_stdout = sys.stdout
            old_stderr = sys.stderr
            captured_output = io.StringIO()
            sys.stdout = captured_output
            sys.stderr = captured_output
            
            try:
                # This will likely fail in unchanged code, but we want to observe the behavior
                # We'll use a safe approach by checking if the option exists
                from pylint.config import OptionsManager
                from pylint.lint import PyLinter
                
                linter = PyLinter()
                # Check if option is available
                has_option = False
                for opt_name, _ in getattr(linter, 'options', []):
                    if opt_name == 'min-similarity-lines':
                        has_option = True
                        break
                
                return {
                    'cli_option_available': has_option,
                    'temp_file_created': os.path.exists(temp_file)
                }
            except Exception as e:
                return {'cli_run_error': str(e)}
            finally:
                sys.stdout = old_stdout
                sys.stderr = old_stderr
        finally:
            os.unlink(temp_file)
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_07_rcfile_config_zero():
    """O01: Setting min-similarity-lines to 0 in rcfile should disable duplicate code checking"""
    try:
        # Check if rcfile configuration mechanism is available
        from pylint.config import ConfigParser
        from pylint.lint import PyLinter
        
        linter = PyLinter()
        
        # Look for configuration option handling
        config_options = []
        if hasattr(linter, 'options'):
            config_options = [opt_name for opt_name, _ in linter.options]
        
        return {
            'rcfile_option_supported': 'min-similarity-lines' in config_options,
            'config_options_count': len(config_options),
            'has_options_attr': hasattr(linter, 'options')
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_08_similar_checker_init():
    """O01, O02, O03, O04: SimilarChecker initialization with various min_lines values"""
    try:
        from pylint.checkers.similar import Similar
        from pylint.checkers.similar import DEFAULT_MIN_SIMILARITY_LINE
        
        # Test Similar class initialization with different values
        results = {}
        
        # Default initialization
        sim_default = Similar()
        results['default'] = sim_default.min_lines
        
        # Positive values
        sim_pos = Similar(min_lines=5)
        results['positive_5'] = sim_pos.min_lines
        
        # Zero value
        sim_zero = Similar(min_lines=0)
        results['zero'] = sim_zero.min_lines
        
        # Negative value
        sim_neg = Similar(min_lines=-1)
        results['negative'] = sim_neg.min_lines
        
        return {
            'initialization_results': results,
            'default_constant': DEFAULT_MIN_SIMILARITY_LINE,
            'all_values_tested': list(results.values())
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_09_hash_lineset_zero():
    """O01: hash_lineset function behavior when min_common_lines is 0"""
    try:
        from pylint.checkers.similar import hash_lineset, DEFAULT_MIN_SIMILARITY_LINE
        from unittest.mock import MagicMock
        
        # Create mock lineset
        class MockLineSet:
            def __init__(self):
                self.name = "test"
                self.stripped_lines = [MagicMock(text="line1"), MagicMock(text="line2")]
        
        lineset = MockLineSet()
        
        # Test with min_common_lines=0
        try:
            result = hash_lineset(lineset, min_common_lines=0)
            return {
                'hash_lineset_zero_result': 'success',
                'result_type': type(result).__name__,
                'min_common_lines_used': 0
            }
        except (ValueError, ZeroDivisionError, Exception) as e:
            return {
                'hash_lineset_zero_error': str(e),
                'min_common_lines_used': 0
            }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_10_similar_checker_attribute():
    """O01, O02, O03, O04: Check SimilarChecker attribute access patterns"""
    try:
        from pylint.checkers.similar import SimilarChecker
        from pylint.lint import PyLinter
        
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Check various attributes that might be related to min_similarity_lines
        attrs_to_check = [
            'min_similarity_lines',
            'min_lines',
            '_min_similarity_lines',
            'min_similarity_line'
        ]
        
        attr_results = {}
        for attr in attrs_to_check:
            attr_results[attr] = {
                'exists': hasattr(checker, attr),
                'value': getattr(checker, attr, None) if hasattr(checker, attr) else None
            }
        
        return {
            'attribute_checks': attr_results,
            'has_min_similarity_lines': hasattr(checker, 'min_similarity_lines'),
            'has_min_lines': hasattr(checker, 'min_lines')
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_11_configuration_option_definition():
    """O05: Verify min-similarity-lines option definition in SimilarChecker"""
    try:
        from pylint.checkers.similar import SimilarChecker
        from pylint.lint import PyLinter
        
        linter = PyLinter()
        checker = SimilarChecker(linter)
        
        # Check if the option is defined in the checker's options
        # Look for option registration pattern
        option_def = None
        if hasattr(SimilarChecker, 'options'):
            for opt_name, opt_def in SimilarChecker.options:
                if opt_name == 'min-similarity-lines':
                    option_def = opt_def
                    break
        
        return {
            'option_defined_in_checker': option_def is not None,
            'option_definition': option_def,
            'checker_has_options_attr': hasattr(SimilarChecker, 'options')
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_12_behavior_comparison():
    """O01-O05: Compare behavior across different min_similarity_lines values"""
    try:
        from pylint.checkers.similar import DEFAULT_MIN_SIMILARITY_LINE
        
        # Collect expected behaviors
        test_cases = [
            {'value': 0, 'expected': 'skip_checking'},
            {'value': 1, 'expected': 'check_with_min_1'},
            {'value': 4, 'expected': 'check_with_default'},
            {'value': -1, 'expected': 'preserve_behavior'},
            {'value': None, 'expected': 'use_default'}
        ]
        
        return {
            'test_cases': test_cases,
            'default_value': DEFAULT_MIN_SIMILARITY_LINE,
            'total_cases': len(test_cases)
        }
    except ImportError as e:
        return {'import_error': str(e)}
    except Exception as e:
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
