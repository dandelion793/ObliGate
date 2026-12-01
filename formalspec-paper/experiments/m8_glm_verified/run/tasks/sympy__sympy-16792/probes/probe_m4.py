"""
Behaviour probes for the autowrap/cython MatrixSymbol bug fix.
Each probe observes; it never asserts.
"""


def probe_01_matrix_not_in_expr_dims():
    """O01: MatrixSymbol arg not in expr should have dimensions metadata in Routine arguments."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])

    for arg in routine.arguments:
        if str(arg.name) == 'x':
            return arg.dimensions is not None
    return None


def probe_02_matrix_in_expr_dims():
    """O03: MatrixSymbol arg that appears in expr should have dimensions metadata (preserve)."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = x[0, 0]
    routine = make_routine('autofunc', expr, args=[x])

    for arg in routine.arguments:
        if str(arg.name) == 'x':
            return arg.dimensions is not None
    return None


def probe_03_scalar_not_in_expr_dims():
    """O04: Scalar Symbol arg not in expr should have None dimensions (preserve)."""
    from sympy.utilities.codegen import make_routine
    from sympy import Symbol

    y = Symbol('y')
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[y])

    for arg in routine.arguments:
        if str(arg.name) == 'y':
            return arg.dimensions
    return None


def probe_04_scalar_in_expr_dims():
    """PRESERVE: Scalar Symbol arg that appears in expr should have None dimensions."""
    from sympy.utilities.codegen import make_routine
    from sympy import Symbol

    y = Symbol('y')
    expr = y + 1.0
    routine = make_routine('autofunc', expr, args=[y])

    for arg in routine.arguments:
        if str(arg.name) == 'y':
            return arg.dimensions
    return None


def probe_05_c_prototype_matrix_not_in_expr():
    """O01: C prototype for MatrixSymbol not in expr should use pointer type."""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])
    gen = CCodeGen()
    prototype = gen.get_prototype(routine)
    return prototype


def probe_06_c_prototype_matrix_in_expr():
    """O03: C prototype for MatrixSymbol in expr should use pointer type (preserve)."""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = x[0, 0]
    routine = make_routine('autofunc', expr, args=[x])
    gen = CCodeGen()
    prototype = gen.get_prototype(routine)
    return prototype


def probe_07_c_prototype_scalar_not_in_expr():
    """O04: C prototype for scalar Symbol not in expr should use scalar type (preserve)."""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import Symbol

    y = Symbol('y')
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[y])
    gen = CCodeGen()
    prototype = gen.get_prototype(routine)
    return prototype


def probe_08_mixed_args_matrix_unused():
    """O01,O05: Mixed args where one MatrixSymbol is unused and one scalar is used."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol, Symbol

    x = MatrixSymbol('x', 3, 1)
    y = Symbol('y')
    expr = y + 1.0
    routine = make_routine('autofunc', expr, args=[x, y])

    result = {}
    for arg in routine.arguments:
        name = str(arg.name)
        result[name] = arg.dimensions is not None if name == 'x' else arg.dimensions
    return result


def probe_09_matrix_shape_1x1_not_in_expr():
    """O01: MatrixSymbol with shape (1,1) not in expr should still be array."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 1, 1)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])

    for arg in routine.arguments:
        if str(arg.name) == 'x':
            return arg.dimensions is not None
    return None


def probe_10_matrix_large_shape_not_in_expr():
    """O01: MatrixSymbol with larger shape not in expr should be array."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 10, 5)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])

    for arg in routine.arguments:
        if str(arg.name) == 'x':
            return {'has_dims': arg.dimensions is not None,
                    'dims': str(arg.dimensions) if arg.dimensions else None}
    return None


def probe_11_two_matrix_one_used_one_unused():
    """O01,O05: Two MatrixSymbol args, one used in expr, one unused."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    z = MatrixSymbol('z', 3, 3)
    expr = x[0, 0]
    routine = make_routine('autofunc', expr, args=[x, z])

    result = {}
    for arg in routine.arguments:
        name = str(arg.name)
        result[name] = arg.dimensions is not None
    return result


def probe_12_autowrap_cython_matrix_not_in_expr():
    """O02: autowrap with cython backend, MatrixSymbol not in expr, call with numpy array."""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np

    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    f = autowrap(expr, args=(x,), backend='cython')
    result = f(np.array([[1.0, 2.0]]))
    return float(result)


def probe_13_autowrap_cython_matrix_in_expr():
    """O03: autowrap with cython backend, MatrixSymbol in expr, call with numpy array (preserve)."""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np

    x = MatrixSymbol('x', 2, 1)
    expr = x[0, 0]
    f = autowrap(expr, args=(x,), backend='cython')
    result = f(np.array([[3.0, 5.0]]))
    return float(result)


def probe_14_autowrap_cython_scalar_not_in_expr():
    """O04: autowrap with cython backend, scalar Symbol not in expr (preserve)."""
    from sympy.utilities.autowrap import autowrap
    from sympy import Symbol

    y = Symbol('y')
    expr = 1.0
    f = autowrap(expr, args=(y,), backend='cython')
    result = f(42.0)
    return float(result)


def probe_15_matrix_arg_datatype_not_in_expr():
    """O01: Check the C datatype string for MatrixSymbol arg not in expr."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])

    for arg in routine.arguments:
        if str(arg.name) == 'x':
            return {'datatype': arg.get_datatype('c'), 'dimensions': arg.dimensions}
    return None


def probe_16_routine_arg_count_matrix_not_in_expr():
    """O05: Routine should still list MatrixSymbol as argument even when not in expr."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])

    return {'num_args': len(routine.arguments),
            'arg_names': [str(a.name) for a in routine.arguments]}


def probe_17_autowrap_cython_mixed_args():
    """O02,O04: autowrap cython with both MatrixSymbol (unused) and scalar (used)."""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Symbol
    import numpy as np

    x = MatrixSymbol('x', 2, 1)
    y = Symbol('y')
    expr = y + 1.0
    f = autowrap(expr, args=(x, y), backend='cython')
    result = f(np.array([[1.0, 2.0]]), 7.0)
    return float(result)


def probe_18_matrix_not_in_expr_result_value():
    """O01: The result variable of the routine should still be correct when MatrixSymbol unused."""
    from sympy.utilities.codegen import make_routine
    from sympy import MatrixSymbol

    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    routine = make_routine('autofunc', expr, args=[x])

    return {'num_results': len(routine.results),
            'result_exprs': [str(r.expr) for r in routine.results]}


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
