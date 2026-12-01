"""
Behaviour probes for ConditionSet/ImageSet substitution fix.
Each probe observes behaviour; it never asserts.
"""


def probe_01_cs_imageset_subs_rational():
    """O02: ConditionSet(x, Contains(y, Interval(-1,1)), imageset(Lambda(n,2*n*pi+asin(y)),S.Integers)).subs(y, Rational(1,3))"""
    from sympy import Symbol, S, ConditionSet, Rational, asin, pi
    from sympy.sets.fancysets import ImageSet
    from sympy.sets.contains import Contains
    from sympy.sets.sets import Interval
    from sympy.core.function import Lambda

    x = Symbol('x')
    y = Symbol('y')
    n = Symbol('n')

    img = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cs = ConditionSet(x, Contains(y, Interval(-1, 1)), img)
    result = cs.subs(y, Rational(1, 3))

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_02_cs_imageset_subs_rational_sym():
    """O02: After subs y->1/3, result must not have 1/3 as the ConditionSet dummy symbol"""
    from sympy import Symbol, S, ConditionSet, Rational, asin, pi
    from sympy.sets.fancysets import ImageSet
    from sympy.sets.contains import Contains
    from sympy.sets.sets import Interval
    from sympy.core.function import Lambda

    x = Symbol('x')
    y = Symbol('y')
    n = Symbol('n')

    img = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cs = ConditionSet(x, Contains(y, Interval(-1, 1)), img)
    result = cs.subs(y, Rational(1, 3))

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'sym_type': type(result.sym).__name__,
                'base_set_type': type(result.base_set).__name__}
    elif isinstance(result, ImageSet):
        return {'result_type': 'ImageSet',
                'lamda_expr': str(result.lamda.expr),
                'base_set': str(result.base_set)}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


def probe_03_cs_imageset_subs_symbol():
    """O03: ConditionSet(x, Contains(y, Interval(-1,1)), imageset(...)).subs(y, z) preserves dummy symbol x"""
    from sympy import Symbol, S, ConditionSet, asin, pi
    from sympy.sets.fancysets import ImageSet
    from sympy.sets.contains import Contains
    from sympy.sets.sets import Interval
    from sympy.core.function import Lambda

    x = Symbol('x')
    y = Symbol('y')
    z = Symbol('z')
    n = Symbol('n')

    img = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cs = ConditionSet(x, Contains(y, Interval(-1, 1)), img)
    result = cs.subs(y, z)

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'condition': str(result.condition),
                'base_set_type': type(result.base_set).__name__}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


def probe_04_cs_subs_dummy_symbol():
    """O04: ConditionSet(x, x<2, FiniteSet(z,y)).subs(x, w) replaces dummy and updates condition"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import FiniteSet

    x = Symbol('x')
    y = Symbol('y')
    z = Symbol('z')
    w = Symbol('w')

    cs = ConditionSet(x, x < 2, FiniteSet(z, y))
    result = cs.subs(x, w)

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'condition': str(result.condition),
                'base_set': str(result.base_set)}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


def probe_05_cs_subs_free_nontrivial():
    """O05: ConditionSet(x, x<y, FiniteSet(z,y)).subs(y, w) substitutes into condition and base"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import FiniteSet

    x = Symbol('x')
    y = Symbol('y')
    z = Symbol('z')
    w = Symbol('w')

    cs = ConditionSet(x, x < y, FiniteSet(z, y))
    result = cs.subs(y, w)

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'condition': str(result.condition),
                'base_set': str(result.base_set)}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


def probe_06_cs_subs_true_interval_pos():
    """O06: ConditionSet(n, n<x, Interval(0,oo)).subs(x, p) where n<0, p>0 returns Interval(0,oo)"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    n = Symbol('n', negative=True)
    x = Symbol('x')
    p = Symbol('p', positive=True)

    cs = ConditionSet(n, n < x, Interval(0, S.Infinity))
    result = cs.subs(x, p)

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_07_cs_subs_true_interval_neg():
    """O07: ConditionSet(n, n<x, Interval(-oo,0)).subs(x, p) where n<0, p>0 returns Interval(-oo,0)"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    n = Symbol('n', negative=True)
    x = Symbol('x')
    p = Symbol('p', positive=True)

    cs = ConditionSet(n, n < x, Interval(S.NegativeInfinity, 0))
    result = cs.subs(x, p)

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_08_imageset_subs_rational():
    """O08: imageset(Lambda(n, 2*n*pi+asin(y)), S.Integers).subs(y, Rational(1,3)) preserves ImageSet behaviour"""
    from sympy import Symbol, S, Rational, asin, pi
    from sympy.sets.fancysets import ImageSet
    from sympy.core.function import Lambda

    y = Symbol('y')
    n = Symbol('n')

    img = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    result = img.subs(y, Rational(1, 3))

    return {'result_type': type(result).__name__,
            'lamda_expr': str(result.lamda.expr),
            'base_set': str(result.base_set)}


def probe_09_cs_finiteset_subs_true():
    """O01: ConditionSet with FiniteSet base, subs makes Contains condition true returns base FiniteSet"""
    from sympy import Symbol, S, ConditionSet, Rational
    from sympy.sets.contains import Contains
    from sympy.sets.sets import Interval, FiniteSet

    x = Symbol('x')
    y = Symbol('y')

    cs = ConditionSet(x, Contains(y, Interval(0, S.Infinity)), FiniteSet(-y, y))
    result = cs.subs(y, Rational(1, 3))

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_10_preserve_cs_true_init():
    """PRESERVE: ConditionSet(x, S.true, Interval(0,1)) returns Interval(0,1) directly"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    x = Symbol('x')
    result = ConditionSet(x, S.true, Interval(0, 1))

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_11_preserve_cs_false_init():
    """PRESERVE: ConditionSet(x, S.false, Interval(0,1)) returns EmptySet"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    x = Symbol('x')
    result = ConditionSet(x, S.false, Interval(0, 1))

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_12_preserve_cs_free_symbols():
    """PRESERVE: ConditionSet free_symbols excludes the dummy symbol"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    x = Symbol('x')
    y = Symbol('y')
    z = Symbol('z')

    cs = ConditionSet(x, x < y, Interval(0, z))
    fs = cs.free_symbols

    return sorted([str(s) for s in fs])


def probe_13_preserve_cs_contains():
    """PRESERVE: ConditionSet._contains checks both base_set membership and condition"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    x = Symbol('x')
    cs = ConditionSet(x, x > 0, Interval(-1, 1))

    result_half = cs._contains(S.Half)
    result_neg_half = cs._contains(-S.Half)

    return {'half': str(result_half), 'neg_half': str(result_neg_half)}


def probe_14_preserve_cs_subs_absent():
    """PRESERVE: Substituting a symbol not present in ConditionSet returns unchanged ConditionSet"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import Interval

    x = Symbol('x')
    y = Symbol('y')
    z = Symbol('z')

    cs = ConditionSet(x, x < y, Interval(0, 1))
    result = cs.subs(z, S(2))

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'condition': str(result.condition),
                'base_set': str(result.base_set)}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


def probe_15_cs_imageset_subs_outside():
    """Edge: ConditionSet with ImageSet, subs y->2 (outside interval) makes condition false -> EmptySet"""
    from sympy import Symbol, S, ConditionSet, asin, pi
    from sympy.sets.fancysets import ImageSet
    from sympy.sets.contains import Contains
    from sympy.sets.sets import Interval
    from sympy.core.function import Lambda

    x = Symbol('x')
    y = Symbol('y')
    n = Symbol('n')

    img = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cs = ConditionSet(x, Contains(y, Interval(-1, 1)), img)
    result = cs.subs(y, S(2))

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_16_preserve_cs_subs_dummy_in_base():
    """PRESERVE: When dummy symbol is in base_set, first subs only changes base, not dummy"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.sets import FiniteSet

    x = Symbol('x')
    y = Symbol('y')
    z = Symbol('z')

    cs = ConditionSet(x, x < 1, FiniteSet(x, z))
    result = cs.subs(x, y)

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'condition': str(result.condition),
                'base_set': str(result.base_set)}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


def probe_17_cs_imageset_subs_positive_symbol():
    """O01: ConditionSet with ImageSet base, subs y->p(positive) makes y>0 true -> should return ImageSet"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.fancysets import ImageSet
    from sympy.core.function import Lambda

    x = Symbol('x')
    y = Symbol('y')
    n = Symbol('n')
    p = Symbol('p', positive=True)

    img = ImageSet(Lambda(n, n + y), S.Integers)
    cs = ConditionSet(x, y > 0, img)
    result = cs.subs(y, p)

    return {'result_type': type(result).__name__, 'str': str(result)}


def probe_18_cs_imageset_subs_one_makes_true():
    """O01: ConditionSet with ImageSet base, subs y->1 makes y>0 true -> should return ImageSet not ConditionSet(1,...)"""
    from sympy import Symbol, S, ConditionSet
    from sympy.sets.fancysets import ImageSet
    from sympy.core.function import Lambda

    x = Symbol('x')
    y = Symbol('y')
    n = Symbol('n')

    img = ImageSet(Lambda(n, n + y), S.Integers)
    cs = ConditionSet(x, y > 0, img)
    result = cs.subs(y, S.One)

    if isinstance(result, ConditionSet):
        return {'result_type': 'ConditionSet',
                'sym': str(result.sym),
                'sym_type': type(result.sym).__name__,
                'base_set_type': type(result.base_set).__name__}
    elif isinstance(result, ImageSet):
        return {'result_type': 'ImageSet',
                'lamda_expr': str(result.lamda.expr),
                'base_set': str(result.base_set)}
    else:
        return {'result_type': type(result).__name__, 'str': str(result)}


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
