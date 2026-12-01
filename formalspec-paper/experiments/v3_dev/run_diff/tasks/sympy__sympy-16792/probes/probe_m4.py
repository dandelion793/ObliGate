def probe_01_array_arg_unused_in_expr():
    """O01: autowrap with cython backend generates pointer for MatrixSymbol argument even when expr doesn't depend on it.
    Tests the minimal counterexample from the change request.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    # This is the failing case: array argument not used in expression
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        # If we get here, the function was created successfully
        # Now check if the generated C signature has pointer notation
        # We can't inspect the C code directly, but we can observe behavior:
        # - If it works with numpy array, it likely has correct signature
        # - If it fails with TypeError about scalars, it has wrong signature
        result = f(np.array([[1.0, 2.0]]))
        return {'success': True, 'result': float(result)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_02_array_arg_used_in_expr():
    """O02: autowrap preserves existing behavior when array arguments appear in expression.
    Tests the working case from the change request.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = x[0, 0]  # depends on x
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(np.array([[1.0, 2.0]]))
        return {'success': True, 'result': float(result)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_03_scalar_arg():
    """O03: autowrap preserves existing behavior for scalar arguments.
    Tests that scalar arguments still generate scalar parameter declarations.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import symbols
    import numpy as np
    
    x, y = symbols('x y')
    expr = x + y
    try:
        f = autowrap(expr, args=(x, y), backend='cython')
        result = f(1.0, 2.0)
        return {'success': True, 'result': float(result)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_04_matrix_symbol_shape_1x1():
    """O04: Cython backend handles 1x1 MatrixSymbol correctly when unused in expr.
    Tests edge case of single-element matrix.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 1, 1)
    expr = 42.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(np.array([[5.0]]))
        return {'success': True, 'result': float(result)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_05_multiple_array_args_unused():
    """O05: Generated Cython wrapper successfully calls with multiple unused array arguments.
    Tests case with multiple MatrixSymbol arguments not used in expression.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = MatrixSymbol('y', 3, 2)
    expr = 123.0
    try:
        f = autowrap(expr, args=(x, y), backend='cython')
        result = f(np.array([[1.0, 2.0]]), np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]))
        return {'success': True, 'result': float(result)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_06_mixed_array_and_scalar_args():
    """PRESERVE: Behavior with mixed array and scalar arguments remains unchanged.
    Tests that scalar arguments are still handled correctly alongside array arguments.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, symbols
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = symbols('y')
    expr = y + 1.0
    try:
        f = autowrap(expr, args=(x, y), backend='cython')
        result = f(np.array([[1.0, 2.0]]), 5.0)
        return {'success': True, 'result': float(result)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_07_array_arg_with_different_shape():
    """O01 [A vs B vs C vs D]: Different patches may handle shape information differently.
    Tests 3x2 matrix to see if dimensions are properly captured.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 3, 2)
    expr = 99.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        # Try with correct shape
        arr = np.ones((3, 2))
        result = f(arr)
        return {'success': True, 'result': float(result), 'shape_handled': True}
    except ValueError as e:
        if "shape" in str(e).lower():
            return {'success': False, 'error_type': 'shape_mismatch', 'message': str(e)}
        else:
            return {'success': False, 'error_type': 'value_error', 'message': str(e)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_08_indexed_base_argument():
    """PRESERVE: Behavior with IndexedBase arguments remains unchanged.
    Tests that IndexedBase usage still works as before.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import IndexedBase, Idx
    import numpy as np
    
    x = IndexedBase('x')
    i = Idx('i', 3)
    expr = x[i]
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        arr = np.array([1.0, 2.0, 3.0])
        result = f(arr)
        return {'success': True, 'result': [float(r) for r in result]}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_09_empty_matrix_symbol():
    """O01 [C vs others]: Patch C explicitly handles argument_sequence for MatrixSymbol,
    which might affect empty cases differently.
    Tests MatrixSymbol with zero dimensions (edge case).
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    # Create MatrixSymbol with 0 dimensions - this is unusual but tests robustness
    try:
        x = MatrixSymbol('x', 0, 1)
        expr = 1.0
        f = autowrap(expr, args=(x,), backend='cython')
        return {'success': True, 'handled_zero_dim': True}
    except (ValueError, TypeError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_10_two_dimensional_array_unused():
    """O04 [B vs D]: Patches B and D both modify multiple routine methods,
    while A and C only modify one - this might cause different behavior for 2D arrays.
    Tests 2x2 matrix symbol not used in expression.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 2)
    expr = 7.5
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        arr = np.array([[1.0, 2.0], [3.0, 4.0]])
        result = f(arr)
        return {'success': True, 'result': float(result)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_11_array_arg_with_complex_shape():
    """O01 [A vs C]: Patch A uses indexed_base_map while Patch C uses array_symbols map,
    which might behave differently with complex shapes.
    Tests MatrixSymbol with symbolic dimensions.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Symbol
    import numpy as np
    
    n = Symbol('n')
    x = MatrixSymbol('x', n, 1)
    expr = 42.0
    try:
        # This might fail with symbolic dimensions, but we want to see how patches differ
        f = autowrap(expr, args=(x,), backend='cython')
        return {'success': True, 'symbolic_dims_handled': True}
    except (ValueError, TypeError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_12_multiple_backend_consistency():
    """PRESERVE: Behavior across backends remains consistent for scalar cases.
    Tests that cython backend behaves like other backends for scalar-only cases.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import symbols
    
    x, y = symbols('x y')
    expr = x * y + 1
    try:
        # Test cython backend
        f_cython = autowrap(expr, args=(x, y), backend='cython')
        result_cython = f_cython(2.0, 3.0)
        
        # For comparison, we'd need other backends, but we focus on cython consistency
        return {'success': True, 'cython_result': float(result_cython)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_13_array_arg_with_transpose():
    """O02 [B vs C]: Different patches may handle array dependencies differently
    when expression contains transpose operations.
    Tests array argument used via transpose in expression.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = x.T * x  # depends on x through transpose
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        arr = np.array([[1.0], [2.0]])
        result = f(arr)
        return {'success': True, 'result': float(result)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_14_nested_array_operations():
    """O01 [D vs others]: Patch D applies the same logic to all routine methods,
    which might affect nested array operations differently.
    Tests more complex array expression structure.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Matrix
    import numpy as np
    
    x = MatrixSymbol('x', 2, 2)
    # Create expression that's more complex but still doesn't use x
    expr = Matrix([[1, 0], [0, 1]])  # identity matrix, not depending on x
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        arr = np.array([[1.0, 2.0], [3.0, 4.0]])
        result = f(arr)
        return {'success': True, 'result_shape': result.shape if hasattr(result, 'shape') else 'scalar'}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_15_array_arg_with_broadcasting():
    """O05 [A vs B]: Patch A introduces indexed_base_map handling which might affect
    broadcasting behavior differently than Patch B's direct MatrixSymbol check.
    Tests array argument with broadcasting-compatible shapes.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 1, 3)  # row vector
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        # Try with 1D array that should broadcast
        arr = np.array([1.0, 2.0, 3.0])
        result = f(arr)
        return {'success': True, 'result': float(result), '1d_input_handled': True}
    except ValueError as e:
        if "shape" in str(e).lower():
            return {'success': False, 'error_type': 'shape_mismatch', 'message': str(e)}
        else:
            return {'success': False, 'error_type': 'value_error', 'message': str(e)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_16_no_arguments():
    """PRESERVE: Behavior with no arguments remains unchanged.
    Tests edge case of autowrap with no arguments.
    """
    from sympy.utilities.autowrap import autowrap
    
    expr = 42.0
    try:
        f = autowrap(expr, args=(), backend='cython')
        result = f()
        return {'success': True, 'result': float(result)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_17_array_arg_with_large_dimensions():
    """O01 [C vs D]: Patch C builds array_symbols from expressions and argument_sequence,
    while Patch D only checks isinstance(symbol, MatrixSymbol) - this might differ for large dimensions.
    Tests with larger matrix to stress dimension handling.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 10, 5)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        # Create large array
        arr = np.ones((10, 5))
        result = f(arr)
        return {'success': True, 'result': float(result), 'large_dims_handled': True}
    except MemoryError:
        return {'success': False, 'error_type': 'memory_error'}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_18_array_arg_with_float_dimensions():
    """O01 [A vs B]: Patch A handles IndexedBase specially while Patch B doesn't,
    which might cause different behavior when dimensions are floats.
    Tests MatrixSymbol with float dimensions (should be caught as error).
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    
    try:
        # This should fail gracefully
        x = MatrixSymbol('x', 2.5, 1)  # invalid dimension
        expr = 1.0
        f = autowrap(expr, args=(x,), backend='cython')
        return {'success': False, 'unexpected_success': True}
    except (ValueError, TypeError) as e:
        return {'success': True, 'error_expected': True, 'error_type': type(e).__name__}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_19_mixed_matrix_and_scalar_expressions():
    """O02 [B vs C]: Different patches may handle mixed dependencies differently.
    Tests expression that depends on some args but not others.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, symbols
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = symbols('y')
    expr = y + 1.0  # depends on y but not x
    try:
        f = autowrap(expr, args=(x, y), backend='cython')
        result = f(np.array([[1.0, 2.0]]), 5.0)
        return {'success': True, 'result': float(result), 'mixed_deps_handled': True}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_20_array_arg_with_complex_expression():
    """O04 [A vs D]: Patch A has special indexed_base_map handling while Patch D doesn't,
    which might affect complex expression parsing.
    Tests array argument with complex but unused expression.
    """
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, sin, pi
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = sin(pi/2)  # complex expression but no dependency on x
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(np.array([[1.0, 2.0]]))
        return {'success': True, 'result': float(result)}
    except TypeError as e:
        if "only size-1 arrays can be converted to Python scalars" in str(e):
            return {'success': False, 'error_type': 'scalar_conversion'}
        else:
            return {'success': False, 'error_type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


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
