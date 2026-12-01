import tempfile
import os
from sympy import Symbol, Pow, Mul, Add
from sympy.physics.quantum import TensorProduct as tp
from sympy.physics.quantum import tensor_product_simp as tps
from sympy.physics.paulialgebra import Pauli


def probe_01_tensor_power_simplification():
    """O01: tensor_product_simp should convert Pow(TensorProduct(a,b), n) to TensorProduct(Pow(a,n), Pow(b,n)) when n is an integer"""
    a = Symbol('a', commutative=False)
    t1 = tp(1, 1) * tp(1, 1)  # This creates Pow(TensorProduct(1,1), 2)
    return tps(t1)


def probe_02_tensor_power_simplification_pauli():
    """O01: tensor_product_simp should convert Pow(TensorProduct(a,b), n) to TensorProduct(Pow(a,n), Pow(b,n)) when n is an integer (Pauli case)"""
    t2 = tp(1, Pauli(3)) * tp(1, Pauli(3))  # This creates Pow(TensorProduct(1,Pauli(3)), 2)
    return tps(t2)


def probe_03_expand_tensorproduct_preservation():
    """O04: TensorProduct._eval_expand_tensorproduct should preserve existing behavior for distributing TensorProduct across addition"""
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    tp_expr = tp(a + b, 1)
    return tp_expr._eval_expand_tensorproduct()


def probe_04_tensor_product_simp_mul_preservation():
    """O03: tensor_product_simp_Mul should preserve existing behavior for Mul expressions containing TensorProducts"""
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    e = tp(a, b) * tp(c, d)
    return tps(e)


def probe_05_tensor_product_simp_add_preservation():
    """O02: tensor_product_simp should preserve existing behavior for Add expressions"""
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    expr = tp(a, b) + tp(c, 1)
    return tps(expr)


def probe_06_tensor_product_simp_pow_preservation():
    """O02: tensor_product_simp should preserve existing behavior for Pow expressions (non-tensor base)"""
    a = Symbol('a', commutative=False)
    expr = Pow(a, 2)
    return tps(expr)


def probe_07_tensor_product_simp_commutator_preservation():
    """O02: tensor_product_simp should preserve existing behavior for Commutator expressions"""
    from sympy.physics.quantum.commutator import Commutator
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Commutator(tp(a, 1), tp(1, b))
    return tps(expr)


def probe_08_tensor_product_simp_anticommutator_preservation():
    """O02: tensor_product_simp should preserve existing behavior for AntiCommutator expressions"""
    from sympy.physics.quantum.anticommutator import AntiCommutator
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = AntiCommutator(tp(a, 1), tp(1, b))
    return tps(expr)


def probe_09_tensor_power_expansion():
    """O01: tensor_product_simp should handle tensor power simplification and match expected result from substitution pattern"""
    a = Symbol('a', commutative=False)
    t1 = tp(1, 1) * tp(1, 1)
    # The expected behavior is that tps(tp(1,1)*tp(1,a)).subs(a, 1) gives 1x1
    # So we test the simplified form directly
    return tps(t1)


def probe_10_tensor_power_pauli_expansion():
    """O01: tensor_product_simp should handle tensor power simplification for Pauli matrices and match expected result"""
    t2 = tp(1, Pauli(3)) * tp(1, Pauli(3))
    return tps(t2)


def probe_11_expand_tensorproduct_method():
    """PRESERVE: t1.expand(tensorproduct=True) should preserve existing behavior (distribution across addition)"""
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    tp_expr = tp(a + b, 1)
    return tp_expr.expand(tensorproduct=True)


def probe_12_tensor_product_simp_mul_direct():
    """PRESERVE: tensor_product_simp_Mul should work on direct Mul of TensorProducts as shown in examples"""
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    e = tp(a, b) * tp(c, d)
    from sympy.physics.quantum.tensorproduct import tensor_product_simp_Mul
    return tensor_product_simp_Mul(e)


def probe_13_tensor_power_substitution_pattern():
    """O01: Verify the substitution pattern works as described in the change request (t1 case)"""
    a = Symbol('a', commutative=False)
    # This is the pattern from [5]: tps(tp(1,1)*tp(1,a)).subs(a, 1)
    expr = tp(1, 1) * tp(1, a)
    simplified = tps(expr)
    return simplified.subs(a, 1)


def probe_14_tensor_power_pauli_substitution_pattern():
    """O01: Verify the substitution pattern works as described in the change request (t2 case)"""
    a = Symbol('a', commutative=False)
    # This is the pattern from [9]: tps(tp(1,Pauli(3))*tp(1,a)).subs(a, Pauli(3))
    expr = tp(1, Pauli(3)) * tp(1, a)
    simplified = tps(expr)
    return simplified.subs(a, Pauli(3))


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
