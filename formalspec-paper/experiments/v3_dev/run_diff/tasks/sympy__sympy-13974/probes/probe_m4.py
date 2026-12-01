def probe_01_tensor_power_simp_integer():
    """O01: tensor_product_simp should convert Pow(TensorProduct(a,b), n) to TensorProduct(Pow(a,n), Pow(b,n)) when n is integer"""
    from sympy import Symbol, Pow, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(t, 2))
    
    # Observe the structure: should be TensorProduct(a**2, b**2) not tp(a,b)**2
    if hasattr(result, 'func') and result.func == tp:
        return {'type': 'TensorProduct', 'args_count': len(result.args), 'args_types': [type(arg).__name__ for arg in result.args]}
    elif hasattr(result, '__pow__') and hasattr(result, 'base') and hasattr(result, 'exp'):
        return {'type': 'Pow', 'base_type': type(result.base).__name__}
    else:
        return {'type': type(result).__name__, 'str': str(result)}


def probe_02_tensor_power_simp_negative_integer():
    """O01: tensor_product_simp should handle negative integer exponents correctly"""
    from sympy import Symbol, Pow, S
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(t, -1))
    
    return {'type': type(result).__name__, 'str': str(result), 'is_pow': isinstance(result, Pow)}


def probe_03_tensor_power_simp_noninteger():
    """O01: tensor_product_simp should preserve behavior for non-integer exponents"""
    from sympy import Symbol, Pow, S
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(t, S.Half))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_04_tensor_power_simp_symbolic_exp():
    """O01: tensor_product_simp should preserve behavior for symbolic exponents"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    n = Symbol('n')
    t = tp(a, b)
    result = tps(Pow(t, n))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_05_tensor_power_simp_mixed_scalars():
    """O01: tensor_product_simp should handle TensorProduct with scalars and non-scalars"""
    from sympy import Symbol, Integer, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    t = tp(Integer(2), a)
    result = tps(Pow(t, 3))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_06_tensor_power_simp_pauli_example():
    """O01 [A vs B vs C vs D]: Reproduce the Pauli example from the change request"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.paulialgebra import Pauli
    
    p3 = Pauli(3)
    t = tp(1, p3)
    result = tps(Pow(t, 2))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_07_tensor_power_simp_nested_pow():
    """O01 [A vs B vs C vs D]: Nested powers like Pow(Pow(TensorProduct(a,b), 2), 3)"""
    from sympy import Symbol, Pow, Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(Pow(t, 2), 3))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_08_tensor_power_simp_add_context():
    """O02: tensor_product_simp should preserve existing behavior for Add expressions"""
    from sympy import Symbol, Add, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t1 = tp(a, 1)
    t2 = tp(1, b)
    expr = Add(Pow(t1, 2), Pow(t2, 2))
    result = tps(expr)
    
    return {'type': type(result).__name__, 'args_count': len(result.args) if hasattr(result, 'args') else 0, 'str': str(result)}


def probe_09_tensor_power_simp_mul_context():
    """O02: tensor_product_simp should preserve existing behavior for Mul expressions"""
    from sympy import Symbol, Mul, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t1 = tp(a, 1)
    t2 = tp(1, b)
    expr = Mul(Pow(t1, 2), Pow(t2, 2))
    result = tps(expr)
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_10_tensor_power_simp_commutator_context():
    """O02: tensor_product_simp should preserve existing behavior for Commutator expressions"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.quantum.commutator import Commutator
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t1 = tp(a, 1)
    t2 = tp(1, b)
    expr = Commutator(Pow(t1, 2), Pow(t2, 2))
    result = tps(expr)
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_11_tensor_product_simp_mul_preserve():
    """PRESERVE: tensor_product_simp_Mul should preserve existing behavior for Mul expressions containing TensorProducts"""
    from sympy import Symbol, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum.tensorproduct import tensor_product_simp_Mul
    
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    D = Symbol('D', commutative=False)
    e = Mul(tp(A, B), tp(C, D))
    result = tensor_product_simp_Mul(e)
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_12_tensor_expand_preserve():
    """PRESERVE: TensorProduct._eval_expand_tensorproduct should preserve existing behavior for distributing across addition"""
    from sympy import Symbol, Add
    from sympy.physics.quantum import TensorProduct as tp
    
    A = Symbol('A', commutative=False)
    B = Symbol('B', commutative=False)
    C = Symbol('C', commutative=False)
    t = tp(Add(A, B), C)
    result = t._eval_expand_tensorproduct()
    
    return {'type': type(result).__name__, 'str': str(result), 'is_add': isinstance(result, Add)}


def probe_13_tensor_power_simp_zero_exponent():
    """O01 [A vs B vs C vs D]: tensor_product_simp with exponent 0"""
    from sympy import Symbol, Pow, Integer, S
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(t, 0))
    
    return {'type': type(result).__name__, 'str': str(result), 'is_one': result == S.One}


def probe_14_tensor_power_simp_one_exponent():
    """O01 [A vs B vs C vs D]: tensor_product_simp with exponent 1"""
    from sympy import Symbol, Pow, Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(t, 1))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_15_tensor_power_simp_large_integer():
    """O01 [A vs B vs C vs D]: tensor_product_simp with large integer exponent (boundary test)"""
    from sympy import Symbol, Pow, Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    t = tp(a, b)
    result = tps(Pow(t, 5))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_16_tensor_power_simp_complex_base():
    """O01 [A vs B vs C vs D]: tensor_product_simp with complex base (non-TensorProduct)"""
    from sympy import Symbol, Pow, I, Integer
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    result = tps(Pow(I * a, 2))
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_17_tensor_power_simp_mixed_context():
    """O01 [A vs B vs C vs D]: Mixed context with both TensorProduct powers and other operations"""
    from sympy import Symbol, Pow, Add, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    t1 = tp(a, b)
    t2 = tp(c, 1)
    expr = Add(Mul(Pow(t1, 2), t2), Pow(t2, 3))
    result = tps(expr)
    
    return {'type': type(result).__name__, 'str': str(result)}


def probe_18_tensor_power_simp_error_handling():
    """O01 [A vs B vs C vs D]: Error handling for invalid inputs"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import tensor_product_simp as tps
    
    # Try with something that's not a valid expression
    try:
        result = tps(Pow(Symbol('x'), Symbol('y')))
        return {'type': type(result).__name__, 'str': str(result), 'error': False}
    except Exception as e:
        return {'type': 'Exception', 'name': type(e).__name__, 'error': True}


def probe_19_tensor_power_simp_pauli_substitution():
    """O01 [A vs B vs C vs D]: The exact substitution pattern from the change request [5] and [9]"""
    from sympy import Symbol, Pow, Mul, S
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    from sympy.physics.paulialgebra import Pauli
    
    # Replicate [5]: tps(tp(1,Pauli(3))*tp(1,a)).subs(a, Pauli(3))
    a = Symbol('a', commutative=False)
    p3 = Pauli(3)
    t_expr = Mul(tp(1, p3), tp(1, a))
    simplified = tps(t_expr)
    substituted = simplified.subs(a, p3)
    
    return {'type': type(substituted).__name__, 'str': str(substituted)}


def probe_20_tensor_power_simp_scalar_only():
    """O01 [A vs B vs C vs D]: TensorProduct with only scalars"""
    from sympy import Integer, Pow, S
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    t = tp(Integer(2), Integer(3))
    result = tps(Pow(t, 2))
    
    return {'type': type(result).__name__, 'str': str(result)}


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
