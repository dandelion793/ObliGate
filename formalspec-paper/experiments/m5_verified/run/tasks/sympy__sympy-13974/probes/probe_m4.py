def probe_01_tensorproduct_power_simplification():
    """O03: tensor_product_simp should simplify tp(1,1)*tp(1,1) to tp(1,1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    a = Symbol('a', commutative=False)
    t1 = tp(1,1)*tp(1,1)
    result = tps(t1)
    # Return string representation to observe structure
    return str(result)

def probe_02_expand_tensorproduct_power():
    """O03: expand(tensorproduct=True) should simplify tp(1,1)*tp(1,1) to tp(1,1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    a = Symbol('a', commutative=False)
    t1 = tp(1,1)*tp(1,1)
    result = t1.expand(tensorproduct=True)
    return str(result)

def probe_03_pauli_power_simplification():
    """O03: tensor_product_simp should simplify tp(1,Pauli(3))*tp(1,Pauli(3)) to tp(1,1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.paulialgebra import Pauli
    t2 = tp(1,Pauli(3))*tp(1,Pauli(3))
    result = tps(t2)
    return str(result)

def probe_04_expand_pauli_power():
    """O03: expand(tensorproduct=True) should simplify tp(1,Pauli(3))*tp(1,Pauli(3)) to tp(1,1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.paulialgebra import Pauli
    t2 = tp(1,Pauli(3))*tp(1,Pauli(3))
    result = t2.expand(tensorproduct=True)
    return str(result)

def probe_05_scalar_substitution_workaround():
    """O03: Substitution workaround tp(1,1)*tp(1,a).subs(a,1) should yield tp(1,1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    a = Symbol('a', commutative=False)
    expr = tp(1,1)*tp(1,a)
    result = expr.subs(a, 1)
    return str(result)

def probe_06_pauli_substitution_workaround():
    """O03: Substitution workaround tp(1,Pauli(3))*tp(1,a).subs(a,Pauli(3)) should yield tp(1,1)"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.paulialgebra import Pauli
    a = Symbol('a', commutative=False)
    expr = tp(1,Pauli(3))*tp(1,a)
    result = expr.subs(a, Pauli(3))
    return str(result)

def probe_07_tensorproduct_pow_base():
    """O03: Direct power expression tp(1,1)**2 should be handled by tensor_product_simp"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    t1 = tp(1,1)**2
    result = tps(t1)
    return str(result)

def probe_08_tensorproduct_pow_pauli():
    """O03: Direct power expression tp(1,Pauli(3))**2 should be handled by tensor_product_simp"""
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.paulialgebra import Pauli
    t2 = tp(1,Pauli(3))**2
    result = tps(t2)
    return str(result)

def probe_09_nested_tensorproduct_simp():
    """O03: Nested expressions like tps(tp(1,1)*tp(1,1)) should simplify correctly"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    a = Symbol('a', commutative=False)
    t1 = tp(1,1)*tp(1,1)
    # Apply tps twice to test nested behavior
    result = tps(tps(t1))
    return str(result)

def probe_10_mixed_commutative_noncommutative():
    """O03: Mixed commutative/noncommutative case tp(2,Pauli(3))*tp(3,Pauli(3)) should simplify to tp(6,1)"""
    from sympy import Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.paulialgebra import Pauli
    t = tp(Integer(2),Pauli(3))*tp(Integer(3),Pauli(3))
    result = tps(t)
    return str(result)

def probe_11_tensorproduct_pow_with_scalars():
    """O03: Power with scalar coefficient: (2*tp(1,Pauli(3)))**2 should simplify appropriately"""
    from sympy import Integer, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.paulialgebra import Pauli
    expr = (Integer(2)*tp(1,Pauli(3)))**2
    result = tps(expr)
    return str(result)

def probe_12_zero_power_case():
    """O03: Edge case - tp(1,1)**0 should simplify to 1 (scalar)"""
    from sympy import Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    t = tp(1,1)**0
    result = tps(t)
    return str(result)

def probe_13_identity_tensorproduct():
    """PRESERVE: tp(1,1) should remain tp(1,1) when no operation is applied"""
    from sympy.physics.quantum import TensorProduct as tp
    t = tp(1,1)
    return str(t)

def probe_14_pauli_identity():
    """PRESERVE: Pauli(3) should remain Pauli(3) when not in tensor product context"""
    from sympy.physics.paulialgebra import Pauli
    p = Pauli(3)
    return str(p)

def probe_15_tensorproduct_expansion_addition():
    """PRESERVE: expand(tensorproduct=True) should still distribute over addition as before"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a+b, 1)
    result = t.expand(tensorproduct=True)
    return str(result)

def probe_16_tensorproduct_dagger():
    """PRESERVE: Dagger should still work on tensor products as before"""
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import Dagger
    from sympy.physics.paulialgebra import Pauli
    t = tp(1, Pauli(3))
    result = Dagger(t)
    return str(result)

def probe_17_tensorproduct_doit():
    """PRESERVE: doit() should still work on tensor products as before"""
    from sympy.physics.quantum import TensorProduct as tp
    t = tp(1, 1)
    result = t.doit()
    return str(result)

def probe_18_tensorproduct_flatten():
    """PRESERVE: TensorProduct flattening of scalars should still work"""
    from sympy import Integer
    from sympy.physics.quantum import TensorProduct as tp
    t = tp(Integer(2), Integer(3))
    return str(t)

def probe_19_tensorproduct_multiple_args():
    """PRESERVE: TensorProduct with more than 2 arguments should still work"""
    from sympy.physics.quantum import TensorProduct as tp
    t = tp(1, 1, 1)
    return str(t)

def probe_20_tensorproduct_pow_structure():
    """PRESERVE: tp(1,1)**2 should remain a Pow object with tp(1,1) base before fix"""
    from sympy import Pow
    from sympy.physics.quantum import TensorProduct as tp
    t = tp(1,1)**2
    return type(t).__name__ + "_" + str(isinstance(t, Pow))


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
