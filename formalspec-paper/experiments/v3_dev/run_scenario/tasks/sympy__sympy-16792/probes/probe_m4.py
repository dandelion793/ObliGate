import tempfile
import os
import shutil
import sys
from contextlib import contextmanager

@contextmanager
def temporary_directory():
    temp_dir = tempfile.mkdtemp()
    try:
        yield temp_dir
    finally:
        try:
            shutil.rmtree(temp_dir)
        except OSError:
            pass

def probe_01_unused_matrix_arg():
    """O01: autowrap with cython backend generates pointer for MatrixSymbol args even when unused in expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    f = autowrap(expr, args=(x,), backend='cython')
    
    # This should return 1.0 without TypeError
    return f(np.array([[1.0, 2.0]]))

def probe_02_used_matrix_arg():
    """PRESERVE: autowrap with cython backend works correctly when matrix arg is used in expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = x[0,0]
    f = autowrap(expr, args=(x,), backend='cython')
    
    # This should return 1.0 as expected
    return f(np.array([[1.0, 2.0]]))

def probe_03_scalar_arg():
    """O03: autowrap preserves scalar argument behavior (scalar args remain scalars)"""
    from sympy.utilities.autowrap import autowrap
    from sympy import symbols
    import numpy as np
    
    x = symbols('x')
    expr = x + 1
    f = autowrap(expr, args=(x,), backend='cython')
    
    # Scalar argument should work as before
    return f(1.0)

def probe_04_matrix_arg_signature():
    """O04: Cython backend generates double *x instead of double x for MatrixSymbol args"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    # We can't directly inspect the generated C code, but we can test that
    # the function call succeeds where it previously failed with TypeError
    # This is the key observable behavior described in O04
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    f = autowrap(expr, args=(x,), backend='cython')
    
    # If the signature is correct (double *x), this should work
    # If it's incorrect (double x), it would raise TypeError
    return f(np.array([[1.0, 2.0]]))

def probe_05_numpy_array_call():
    """O05: generated Cython wrapper successfully calls with numpy arrays when args are unused"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 3, 2)
    expr = 42.0
    f = autowrap(expr, args=(x,), backend='cython')
    
    # Call with numpy array - should succeed and return 42.0
    return f(np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]))

def probe_06_different_matrix_shape():
    """O01: Test with different matrix shape to confirm general applicability"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 1, 3)  # row vector
    expr = 3.14
    f = autowrap(expr, args=(x,), backend='cython')
    
    return f(np.array([[1.0, 2.0, 3.0]]))

def probe_07_multiple_unused_matrix_args():
    """O01: Multiple MatrixSymbol args, all unused in expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = MatrixSymbol('y', 1, 2)
    expr = 100.0
    f = autowrap(expr, args=(x, y), backend='cython')
    
    return f(np.array([[1.0, 2.0]]), np.array([[3.0, 4.0]]))

def probe_08_mixed_used_unused():
    """O02: Preserve behavior when some args are used and others are not"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = MatrixSymbol('y', 2, 1)
    expr = x[0,0] + 5.0  # only uses x, not y
    f = autowrap(expr, args=(x, y), backend='cython')
    
    return f(np.array([[1.0, 2.0]]), np.array([[10.0, 20.0]]))

def probe_09_scalar_and_matrix_mixed():
    """O03 and O01: Mixed scalar and matrix arguments"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, symbols
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    s = symbols('s')
    expr = s + 1.0
    f = autowrap(expr, args=(x, s), backend='cython')
    
    return f(np.array([[1.0, 2.0]]), 42.0)

def probe_10_matrix_arg_with_different_dtype():
    """O01: MatrixSymbol with integer dimensions still gets pointer declaration"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 4, 4)
    expr = 0.0
    f = autowrap(expr, args=(x,), backend='cython')
    
    return f(np.ones((4, 4)))

def probe_11_small_matrix_arg():
    """O01: 1x1 matrix argument (edge case of matrix)"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 1, 1)
    expr = 99.0
    f = autowrap(expr, args=(x,), backend='cython')
    
    return f(np.array([[5.0]]))

def probe_12_unused_matrix_arg_complex_expr():
    """O01: Unused matrix arg with more complex constant expression"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, pi, E
    import numpy as np
    
    x = MatrixSymbol('x', 2, 2)
    expr = pi * E
    f = autowrap(expr, args=(x,), backend='cython')
    
    return f(np.array([[1.0, 2.0], [3.0, 4.0]]))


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
