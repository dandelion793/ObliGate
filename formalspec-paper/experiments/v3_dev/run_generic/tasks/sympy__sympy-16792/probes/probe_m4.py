"""
PROBES for autowrap cython backend array argument handling change request.
Each probe observes behavior without asserting; returns plain data or raises exceptions.
"""

def probe_01_array_arg_unused_in_expr():
    """O01: autowrap with MatrixSymbol arg not in expr should generate pointer signature"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    # Create minimal failing case: array arg not used in expression
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    
    # We'll capture the generated C code signature by inspecting the routine
    # Since we can't easily get the C code without compilation, we use the codegen path
    from sympy.utilities.codegen import make_routine, C99CodeGen
    from sympy.utilities.autowrap import CythonCodeWrapper
    
    # Create routine manually to inspect argument types
    routine = make_routine('autofunc', expr, args=[x])
    
    # Get C prototype generator
    generator = C99CodeGen()
    
    # Get the prototype string
    prototype = generator.get_prototype(routine)
    
    # Extract the parameter part (between parentheses)
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    
    # Check if x is declared as pointer (double *x) rather than scalar (double x)
    # For MatrixSymbol, it should be pointer type
    return param_part


def probe_02_array_arg_used_in_expr():
    """O02: autowrap with MatrixSymbol arg used in expr should still generate pointer signature"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    # Case where x appears in expression
    x = MatrixSymbol('x', 2, 1)
    expr = x[0, 0]
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_03_scalar_arg():
    """O03: autowrap with scalar Symbol arg should generate scalar signature"""
    from sympy.utilities.autowrap import autowrap
    from sympy import Symbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    # Scalar symbol
    x = Symbol('x')
    expr = x + 1
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_04_expr_1p0_with_matrix_arg():
    """O04: autowrap with expr=1.0 and MatrixSymbol arg should generate double *x"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    
    # Check if it contains "*x" (pointer) rather than "x" as scalar
    # This is the key observation for O04
    return param_part


def probe_05_call_with_numpy_array():
    """O05: generated wrapper should successfully call with numpy array when arg unused"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    # This will attempt actual compilation and calling
    # We'll catch exceptions but let them propagate as observations
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    
    # Use dummy wrapper to avoid actual compilation for probe
    from sympy.utilities.autowrap import DummyWrapper
    from sympy.utilities.codegen import C99CodeGen
    
    # Create routine
    from sympy.utilities.codegen import make_routine
    routine = make_routine('autofunc', expr, args=[x])
    
    # Use dummy wrapper to get what would be generated
    wrapper = DummyWrapper(C99CodeGen())
    
    # The dummy wrapper doesn't compile, but we can check if it would set up args correctly
    # Instead, we'll check the routine's argument types directly
    arg = routine.arguments[0]
    
    # Check if argument is recognized as array type
    from sympy.matrices import MatrixSymbol
    is_matrix_symbol = isinstance(arg.name, MatrixSymbol)
    
    # Also check dimensions
    has_dimensions = hasattr(arg, 'dimensions') and arg.dimensions is not None
    
    return {
        'is_matrix_symbol': is_matrix_symbol,
        'has_dimensions': has_dimensions,
        'arg_name': str(arg.name),
        'arg_type': type(arg).__name__
    }


def probe_06_multiple_array_args_unused():
    """O01: multiple MatrixSymbol args not in expr should all be pointers"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 2, 1)
    y = MatrixSymbol('y', 3, 2)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x, y])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_07_mixed_scalar_and_array_args():
    """O01,O03: mixed scalar and array args should have correct signatures"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Symbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 2, 1)
    y = Symbol('y')
    expr = y + 1.0
    
    routine = make_routine('autofunc', expr, args=[x, y])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_08_empty_matrix_symbol():
    """O01: MatrixSymbol with 0 dimensions should still be handled"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    # MatrixSymbol with 0 rows or columns
    x = MatrixSymbol('x', 0, 1)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_09_large_matrix_symbol():
    """O01: Large MatrixSymbol should still generate pointer signature"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 100, 100)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_10_matrix_symbol_with_complex_shape():
    """O01: MatrixSymbol with symbolic dimensions should be handled"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Symbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    n = Symbol('n')
    x = MatrixSymbol('x', n, 2)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_11_preserve_scalar_behavior():
    """PRESERVE: Scalar Symbol with no dimensions should remain scalar"""
    from sympy.utilities.codegen import make_routine, C99CodeGen
    from sympy import Symbol
    
    x = Symbol('x')
    expr = x**2
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_12_preserve_matrix_behavior_used():
    """PRESERVE: MatrixSymbol used in expression should still work as before"""
    from sympy.utilities.codegen import make_routine, C99CodeGen
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 3, 3)
    expr = x[0, 0] + x[1, 1]
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_13_preserve_output_argument_behavior():
    """PRESERVE: OutputArgument should still work as before"""
    from sympy.utilities.codegen import make_routine, C99CodeGen, OutputArgument, InputArgument, Variable
    from sympy import Symbol
    
    x = Symbol('x')
    y = Symbol('y')
    
    # Create output argument
    out_var = Variable(y, dimensions=(1,))
    out_arg = OutputArgument(y, y, x, dimensions=(1,))
    
    # This is a bit artificial but tests the codegen path
    routine = make_routine('autofunc', x, args=[InputArgument(x), out_arg])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_14_matrix_symbol_1d():
    """O01: 1D MatrixSymbol should generate pointer"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 5, 1)  # column vector
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_15_matrix_symbol_row_vector():
    """O01: Row vector MatrixSymbol should generate pointer"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 1, 5)  # row vector
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_16_nested_matrix_symbol():
    """O01: MatrixSymbol in nested context should still be pointer"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 2, 2)
    # Create expression that doesn't use x but has it as arg
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_17_matrix_symbol_with_name_conflict():
    """O01: MatrixSymbol with same name as scalar should be distinguished"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Symbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x_mat = MatrixSymbol('x', 2, 1)
    x_sym = Symbol('x')
    
    # Use matrix symbol only
    routine = make_routine('autofunc', 1.0, args=[x_mat])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_18_matrix_symbol_zero_size():
    """O01: MatrixSymbol with zero size should still be pointer"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 0, 0)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_19_matrix_symbol_non_numeric():
    """O01: MatrixSymbol with non-numeric entries should still be pointer"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    from sympy.utilities.codegen import make_routine, C99CodeGen
    
    x = MatrixSymbol('x', 2, 2)
    expr = 1.0
    
    routine = make_routine('autofunc', expr, args=[x])
    generator = C99CodeGen()
    prototype = generator.get_prototype(routine)
    
    start = prototype.find('(')
    end = prototype.rfind(')')
    if start == -1 or end == -1:
        return "NO_PROTOTYPE"
    
    param_part = prototype[start+1:end].strip()
    return param_part


def probe_20_preserve_cython_wrapper_structure():
    """PRESERVE: CythonCodeWrapper should maintain its structure"""
    from sympy.utilities.autowrap import CythonCodeWrapper
    from sympy.utilities.codegen import C99CodeGen
    
    # Just check basic instantiation works
    wrapper = CythonCodeWrapper(C99CodeGen())
    
    return {
        'has_setup_template': hasattr(wrapper, 'setup_template'),
        'has_pyx_imports': hasattr(wrapper, 'pyx_imports'),
        'has_pyx_header': hasattr(wrapper, 'pyx_header'),
        'has_pyx_func': hasattr(wrapper, 'pyx_func')
    }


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
