"""
Behaviour probes for the MatrixSymbol difference printing change request.
Each probe observes output through the public API and returns what it sees.
"""

def probe_01_str_matadd_subtraction():
    """O01: str printer for A - A*B - B should print as 'A - A*B - B' not '(-1)*B + (-1)*A*B + A'"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)


def probe_02_str_matadd_simple_sub():
    """O01: str printer for A - B (simple matrix subtraction)"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)


def probe_03_str_matadd_positive():
    """O05: str printer for A + B (all positive coefficients)"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + B
    return str(expr)


def probe_04_latex_matadd_subtraction():
    """O02: latex printer for A - A*B - B should use minus not -1 coefficient"""
    from sympy import MatrixSymbol
    from sympy.printing.latex import latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)


def probe_05_latex_matadd_positive():
    """O05: latex printer for A + B (all positive coefficients)"""
    from sympy import MatrixSymbol
    from sympy.printing.latex import latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + B
    return latex(expr)


def probe_06_pretty_matadd_subtraction():
    """O03: pretty printer for A - A*B - B should use minus not -B + -A*B"""
    from sympy import MatrixSymbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    pp = PrettyPrinter({"use_unicode": True})
    return pp.doprint(expr)


def probe_07_pretty_matadd_positive():
    """O05: pretty printer for A + B (all positive coefficients)"""
    from sympy import MatrixSymbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + B
    pp = PrettyPrinter({"use_unicode": True})
    return pp.doprint(expr)


def probe_08_str_matmul():
    """PRESERVE: str printer for MatMul A*B must remain unchanged"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return str(expr)


def probe_09_latex_matmul():
    """PRESERVE: latex printer for MatMul A*B must remain unchanged"""
    from sympy import MatrixSymbol
    from sympy.printing.latex import latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return latex(expr)


def probe_10_pretty_matmul():
    """PRESERVE: pretty printer for MatMul A*B must remain unchanged"""
    from sympy import MatrixSymbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    pp = PrettyPrinter({"use_unicode": True})
    return pp.doprint(expr)


def probe_11_str_matpow():
    """PRESERVE: str printer for MatPow A**2 must remain unchanged"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    expr = A**2
    return str(expr)


def probe_12_str_transpose():
    """PRESERVE: str printer for Transpose(A) must remain unchanged"""
    from sympy import MatrixSymbol
    from sympy.matrices.expressions.transpose import Transpose
    A = MatrixSymbol('A', 2, 2)
    expr = Transpose(A)
    return str(expr)


def probe_13_str_inverse():
    """PRESERVE: str printer for Inverse(A) must remain unchanged"""
    from sympy import MatrixSymbol
    from sympy.matrices.expressions.inverse import Inverse
    A = MatrixSymbol('A', 2, 2)
    expr = Inverse(A)
    return str(expr)


def probe_14_str_add_comparison():
    """O04: str printer for regular Add a - a*b - b (baseline for how _print_Add handles negatives)"""
    from sympy import Symbol
    a = Symbol('a')
    b = Symbol('b')
    expr = a - a*b - b
    return str(expr)


def probe_15_latex_add_comparison():
    """O04: latex printer for regular Add a - a*b - b (baseline for how _print_Add handles negatives)"""
    from sympy import Symbol
    from sympy.printing.latex import latex
    a = Symbol('a')
    b = Symbol('b')
    expr = a - a*b - b
    return latex(expr)


def probe_16_pretty_add_comparison():
    """O04: pretty printer for regular Add a - a*b - b (baseline for how _print_Add handles negatives)"""
    from sympy import Symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    a = Symbol('a')
    b = Symbol('b')
    expr = a - a*b - b
    pp = PrettyPrinter({"use_unicode": True})
    return pp.doprint(expr)


def probe_17_str_matadd_coeff():
    """O04: str printer for 2*A - B (non-unit positive coefficient with negative term)"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = 2*A - B
    return str(expr)


def probe_18_str_matadd_leading_neg():
    """O04: str printer for -A - B (all terms negative, leading minus)"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = -A - B
    return str(expr)


def probe_19_str_hadamard():
    """PRESERVE: str printer for HadamardProduct(A, B) must remain unchanged"""
    from sympy import MatrixSymbol
    from sympy.matrices.expressions.hadamard import HadamardProduct
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = HadamardProduct(A, B)
    return str(expr)


def probe_20_str_adjoint():
    """PRESERVE: str printer for Adjoint(A) must remain unchanged"""
    from sympy import MatrixSymbol
    from sympy.matrices.expressions.adjoint import Adjoint
    A = MatrixSymbol('A', 2, 2)
    expr = Adjoint(A)
    return str(expr)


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
