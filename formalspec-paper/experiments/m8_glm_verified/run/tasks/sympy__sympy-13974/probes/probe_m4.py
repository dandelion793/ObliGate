def probe_01_tps_pow_symbols():
    """O01: tensor_product_simp(TensorProduct(a, b)**n) should return TensorProduct(a**n, b**n)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    n = Symbol('n', integer=True, positive=True)
    expr = TensorProduct(a, b)**n
    result = tensor_product_simp(expr)
    return str(result)

def probe_02_expand_pow_symbols():
    """O02: TensorProduct(a, b)**n.expand(tensorproduct=True) should return TensorProduct(a**n, b**n)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    n = Symbol('n', integer=True, positive=True)
    expr = TensorProduct(a, b)**n
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_03_tps_pow_ones():
    """O03: tensor_product_simp(TensorProduct(1, 1)**2) should return TensorProduct(1, 1)"""
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    expr = TensorProduct(1, 1)**2
    result = tensor_product_simp(expr)
    return str(result)

def probe_04_tps_pow_pauli():
    """O04: tensor_product_simp(TensorProduct(1, Pauli(3))**2) should return TensorProduct(1, 1)"""
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    from sympy.physics.paulialgebra import Pauli
    expr = TensorProduct(1, Pauli(3))**2
    result = tensor_product_simp(expr)
    return str(result)

def probe_05_expand_pow_ones():
    """O05: TensorProduct(1, 1)**2.expand(tensorproduct=True) should return TensorProduct(1, 1)"""
    from sympy.physics.quantum import TensorProduct
    expr = TensorProduct(1, 1)**2
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_06_expand_pow_pauli():
    """O06: TensorProduct(1, Pauli(3))**2.expand(tensorproduct=True) should return TensorProduct(1, Pauli(3)**2)"""
    from sympy.physics.quantum import TensorProduct
    from sympy.physics.paulialgebra import Pauli
    expr = TensorProduct(1, Pauli(3))**2
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_07_preserve_tps_mul():
    """PRESERVE: tensor_product_simp on Mul of TensorProduct instances"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    expr = TensorProduct(A, B) * TensorProduct(C, D)
    result = tensor_product_simp(expr)
    return str(result)

def probe_08_preserve_expand_add():
    """PRESERVE: _eval_expand_tensorproduct distributing across Add"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    expr = TensorProduct(A + B, C + D)
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_09_preserve_tps_add():
    """PRESERVE: tensor_product_simp on Add"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    expr = TensorProduct(A, B) + TensorProduct(C, D)
    result = tensor_product_simp(expr)
    return str(result)

def probe_10_preserve_tps_commutator():
    """PRESERVE: tensor_product_simp on Commutator"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp, Commutator
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    expr = Commutator(TensorProduct(A, B), TensorProduct(C, D))
    result = tensor_product_simp(expr)
    return str(result)

def probe_11_preserve_tps_anticommutator():
    """PRESERVE: tensor_product_simp on AntiCommutator"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp, AntiCommutator
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    expr = AntiCommutator(TensorProduct(A, B), TensorProduct(C, D))
    result = tensor_product_simp(expr)
    return str(result)

def probe_12_tps_pow_three_args():
    """O01: tensor_product_simp(TensorProduct(a, b, c)**n) should return TensorProduct(a**n, b**n, c**n)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    n = Symbol('n', integer=True, positive=True)
    expr = TensorProduct(a, b, c)**n
    result = tensor_product_simp(expr)
    return str(result)

def probe_13_expand_pow_three_args():
    """O02: TensorProduct(a, b, c)**n.expand(tensorproduct=True) should return TensorProduct(a**n, b**n, c**n)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    n = Symbol('n', integer=True, positive=True)
    expr = TensorProduct(a, b, c)**n
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_14_tps_pow_mul_tp():
    """O01: tensor_product_simp((TensorProduct(A,B)*TensorProduct(C,D))**2) should return TensorProduct((A*C)**2, (B*D)**2)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    expr = (TensorProduct(A, B) * TensorProduct(C, D))**2
    result = tensor_product_simp(expr)
    return str(result)

def probe_15_expand_pow_int():
    """O02: TensorProduct(A, B)**2.expand(tensorproduct=True) should return TensorProduct(A**2, B**2)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    expr = TensorProduct(A, B)**2
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_16_tps_pow_int():
    """O01: tensor_product_simp(TensorProduct(A, B)**2) should return TensorProduct(A**2, B**2)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    expr = TensorProduct(A, B)**2
    result = tensor_product_simp(expr)
    return str(result)

def probe_17_tps_pow_neg():
    """O01: tensor_product_simp(TensorProduct(A, B)**-1) should return TensorProduct(A**-1, B**-1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    expr = TensorProduct(A, B)**-1
    result = tensor_product_simp(expr)
    return str(result)

def probe_18_expand_pow_neg():
    """O02: TensorProduct(A, B)**-1.expand(tensorproduct=True) should return TensorProduct(A**-1, B**-1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    expr = TensorProduct(A, B)**-1
    result = expr.expand(tensorproduct=True)
    return str(result)

def probe_19_tps_pow_zero():
    """O01: tensor_product_simp(TensorProduct(A, B)**0) should return 1"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct, tensor_product_simp
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    expr = TensorProduct(A, B)**0
    result = tensor_product_simp(expr)
    return str(result)

def probe_20_expand_pow_one():
    """O02: TensorProduct(A, B)**1.expand(tensorproduct=True) should return TensorProduct(A, B)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    expr = TensorProduct(A, B)**1
    result = expr.expand(tensorproduct=True)
    return str(result)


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
