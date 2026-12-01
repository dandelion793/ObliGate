"""PROBES for TensorProduct power simplification change request."""

def probe_01_pow_tensorproduct_integer_simplifies():
    """O01: tensor_product_simp converts Pow(TensorProduct(a,b), n) to TensorProduct(Pow(a,n), Pow(b,n)) when n is integer"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Pow(tp(a, b), 2)
    result = tps(expr)
    
    # Observe structure: should be TensorProduct of powers, not original Pow
    if hasattr(result, 'func') and hasattr(result, 'args'):
        if result.func == tp and len(result.args) == 2:
            # Check if args are Pow objects with same base and exponent 2
            arg0_is_pow = hasattr(result.args[0], 'func') and result.args[0].func == Pow and result.args[0].exp == 2
            arg1_is_pow = hasattr(result.args[1], 'func') and result.args[1].func == Pow and result.args[1].exp == 2
            if arg0_is_pow and arg1_is_pow:
                return {
                    'type': 'TensorProduct',
                    'arg0_base': str(result.args[0].base),
                    'arg0_exp': int(result.args[0].exp),
                    'arg1_base': str(result.args[1].base),
                    'arg1_exp': int(result.args[1].exp)
                }
    return {'type': str(type(result)), 'expr': str(result)}


def probe_02_pow_tensorproduct_noninteger_preserved():
    """O01: tensor_product_simp preserves Pow(TensorProduct(a,b), n) when n is not integer"""
    from sympy import Symbol, Pow, S
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Pow(tp(a, b), S.Half)  # non-integer exponent
    result = tps(expr)
    
    # Should remain as Pow of TensorProduct
    return {
        'type': str(type(result)),
        'is_pow': hasattr(result, 'func') and result.func == Pow,
        'base_type': str(type(result.base)) if hasattr(result, 'base') else None,
        'exp': str(result.exp) if hasattr(result, 'exp') else None
    }


def probe_03_pow_tensorproduct_symbolic_exponent_preserved():
    """O01: tensor_product_simp preserves Pow(TensorProduct(a,b), n) when n is symbolic"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    n = Symbol('n')
    expr = Pow(tp(a, b), n)
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_pow': hasattr(result, 'func') and result.func == Pow,
        'exp_type': str(type(result.exp)) if hasattr(result, 'exp') else None
    }


def probe_04_pow_tensorproduct_nested_simplifies():
    """O01: tensor_product_simp handles nested TensorProduct in power"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    expr = Pow(tp(tp(a, b), tp(c, d)), 2)
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'str': str(result),
        'has_tensorproduct': hasattr(result, 'func') and result.func == tp
    }


def probe_05_add_preserved_after_tensor_product_simp():
    """O02: tensor_product_simp preserves existing behavior for Add expressions"""
    from sympy import Symbol, Add
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    expr = Add(tp(a, b), tp(c, d))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_add': isinstance(result, Add),
        'n_args': len(result.args) if isinstance(result, Add) else 0,
        'arg_types': [str(type(arg)) for arg in result.args] if isinstance(result, Add) else []
    }


def probe_06_mul_preserved_after_tensor_product_simp():
    """O02: tensor_product_simp preserves existing behavior for Mul expressions"""
    from sympy import Symbol, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    expr = Mul(tp(a, b), c, d)
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_mul': isinstance(result, Mul),
        'n_args': len(result.args) if isinstance(result, Mul) else 0,
        'arg_types': [str(type(arg)) for arg in result.args] if isinstance(result, Mul) else []
    }


def probe_07_commutator_preserved_after_tensor_product_simp():
    """O02: tensor_product_simp preserves existing behavior for Commutator expressions"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import Commutator
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    expr = Commutator(tp(a, b), tp(c, d))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_commutator': hasattr(result, '__class__') and 'Commutator' in str(type(result)),
        'arg_types': [str(type(arg)) for arg in result.args] if hasattr(result, 'args') else []
    }


def probe_08_anticommutator_preserved_after_tensor_product_simp():
    """O02: tensor_product_simp preserves existing behavior for AntiCommutator expressions"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import AntiCommutator
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    expr = AntiCommutator(tp(a, b), tp(c, d))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_anticommutator': hasattr(result, '__class__') and 'AntiCommutator' in str(type(result)),
        'arg_types': [str(type(arg)) for arg in result.args] if hasattr(result, 'args') else []
    }


def probe_09_tensor_product_simp_mul_preserves_mul_behavior():
    """O03: tensor_product_simp_Mul preserves existing behavior for Mul expressions containing TensorProduct"""
    from sympy import Symbol, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum.tensorproduct import tensor_product_simp_Mul
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    expr = Mul(tp(a, b), tp(c, d))
    result = tensor_product_simp_Mul(expr)
    
    return {
        'type': str(type(result)),
        'is_tensorproduct': hasattr(result, 'func') and result.func == tp,
        'n_args': len(result.args) if hasattr(result, 'args') else 0,
        'str': str(result)
    }


def probe_10_tensor_product_simp_mul_with_scalar_preserved():
    """O03: tensor_product_simp_Mul preserves behavior with scalars mixed with TensorProduct"""
    from sympy import Symbol, Mul, Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum.tensorproduct import tensor_product_simp_Mul
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Mul(Integer(2), tp(a, b), Integer(3))
    result = tensor_product_simp_Mul(expr)
    
    return {
        'type': str(type(result)),
        'is_mul': isinstance(result, Mul),
        'coeff': result.as_coeff_mul()[0] if hasattr(result, 'as_coeff_mul') else None,
        'n_args': len(result.args) if isinstance(result, Mul) else 0
    }


def probe_11_expand_tensorproduct_preserves_add_distribution():
    """O04: TensorProduct._eval_expand_tensorproduct preserves existing behavior for distributing across addition"""
    from sympy import Symbol, Add
    from sympy.physics.quantum import TensorProduct as tp
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    expr = tp(Add(a, b), c)
    result = expr._eval_expand_tensorproduct()
    
    return {
        'type': str(type(result)),
        'is_add': isinstance(result, Add),
        'n_args': len(result.args) if isinstance(result, Add) else 0,
        'arg_types': [str(type(arg)) for arg in result.args] if isinstance(result, Add) else []
    }


def probe_12_expand_tensorproduct_preserves_single_arg():
    """O04: TensorProduct._eval_expand_tensorproduct preserves behavior for single argument"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = tp(a, b)
    result = expr._eval_expand_tensorproduct()
    
    return {
        'type': str(type(result)),
        'is_tensorproduct': hasattr(result, 'func') and result.func == tp,
        'n_args': len(result.args) if hasattr(result, 'args') else 0,
        'str': str(result)
    }


def probe_13_pow_tensorproduct_zero_exponent():
    """O01: tensor_product_simp handles Pow(TensorProduct(a,b), 0) -> TensorProduct(1, 1)"""
    from sympy import Symbol, Pow, Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Pow(tp(a, b), Integer(0))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'str': str(result),
        'is_tensorproduct': hasattr(result, 'func') and result.func == tp
    }


def probe_14_pow_tensorproduct_negative_integer():
    """O01: tensor_product_simp handles negative integer exponents"""
    from sympy import Symbol, Pow, Integer
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Pow(tp(a, b), Integer(-1))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'str': str(result),
        'is_pow': hasattr(result, 'func') and result.func == Pow,
        'is_tensorproduct': hasattr(result, 'func') and result.func == tp
    }


def probe_15_tensor_product_simp_on_simple_tensorproduct():
    """PRESERVE: tensor_product_simp preserves simple TensorProduct unchanged"""
    from sympy import Symbol
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = tp(a, b)
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_tensorproduct': hasattr(result, 'func') and result.func == tp,
        'str': str(result)
    }


def probe_16_tensor_product_simp_on_scalar_multiplication():
    """PRESERVE: tensor_product_simp preserves scalar multiplication behavior"""
    from sympy import Symbol, Integer, Mul
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    expr = Mul(Integer(5), tp(a, b))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_mul': isinstance(result, Mul),
        'coeff': result.as_coeff_mul()[0] if hasattr(result, 'as_coeff_mul') else None,
        'str': str(result)
    }


def probe_17_tensor_product_simp_on_pow_of_non_tensorproduct():
    """PRESERVE: tensor_product_simp preserves Pow of non-TensorProduct unchanged"""
    from sympy import Symbol, Pow
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    expr = Pow(a, 2)
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'is_pow': hasattr(result, 'func') and result.func == Pow,
        'str': str(result)
    }


def probe_18_tensor_product_simp_on_complex_nested_expression():
    """PRESERVE: tensor_product_simp preserves complex nested expression structure"""
    from sympy import Symbol, Add, Mul, Pow
    from sympy.physics.quantum import TensorProduct as tp
    from sympy.physics.quantum import tensor_product_simp as tps
    
    a = Symbol('a', commutative=False)
    b = Symbol('b', commutative=False)
    c = Symbol('c', commutative=False)
    d = Symbol('d', commutative=False)
    # (tp(a,b) + tp(c,d)) * tp(e,f)**2
    expr = Mul(Add(tp(a, b), tp(c, d)), Pow(tp(c, d), 2))
    result = tps(expr)
    
    return {
        'type': str(type(result)),
        'str': str(result),
        'has_add': isinstance(result, Add) or (hasattr(result, 'args') and any(isinstance(arg, Add) for arg in result.args)),
        'has_mul': isinstance(result, Mul) or (hasattr(result, 'args') and any(isinstance(arg, Mul) for arg in result.args))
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
