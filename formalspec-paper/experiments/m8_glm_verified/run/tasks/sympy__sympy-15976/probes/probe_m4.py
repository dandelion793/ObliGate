"""
Behaviour probes for MathML numeric subscript/superscript rendering change.
Each probe observes; it never asserts.
"""


def probe_01_presentation_x2():
    """O05: Presentation MathML for Symbol('x2') - trailing digit becomes subscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x2'), printer='presentation')


def probe_02_content_x2():
    """O06: Content MathML for Symbol('x2') - trailing digit becomes subscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x2'), printer='content')


def probe_03_presentation_x_1():
    """O08: Presentation MathML for Symbol('x_1') - explicit numeric underscore subscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x_1'), printer='presentation')


def probe_04_content_x_1():
    """O08: Content MathML for Symbol('x_1') - explicit numeric underscore subscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x_1'), printer='content')


def probe_05_presentation_x_a():
    """O07: Presentation MathML for Symbol('x_a') - non-numeric subscript must stay mi"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x_a'), printer='presentation')


def probe_06_content_x_a():
    """O07: Content MathML for Symbol('x_a') - non-numeric subscript must stay mml:mi"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x_a'), printer='content')


def probe_07_presentation_plain_x():
    """PRESERVE: Presentation MathML for plain Symbol('x') - no sub/superscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x'), printer='presentation')


def probe_08_content_plain_x():
    """PRESERVE: Content MathML for plain Symbol('x') - no sub/superscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x'), printer='content')


def probe_09_split_x2():
    """O09: split_super_sub('x2') should split trailing digits into subscript"""
    from sympy.printing.conventions import split_super_sub
    return split_super_sub('x2')


def probe_10_split_x_1():
    """O09: split_super_sub('x_1') should handle explicit numeric subscript"""
    from sympy.printing.conventions import split_super_sub
    return split_super_sub('x_1')


def probe_11_presentation_x123():
    """O01/O03: Presentation MathML for Symbol('x123') - multi-digit trailing subscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x123'), printer='presentation')


def probe_12_content_x123():
    """O02/O04: Content MathML for Symbol('x123') - multi-digit trailing subscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x123'), printer='content')


def probe_13_presentation_alpha():
    """PRESERVE: Presentation MathML for Symbol('alpha') - Greek letter, no digits"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('alpha'), printer='presentation')


def probe_14_presentation_x_super2():
    """O01/O03: Presentation MathML for Symbol('x^2') - numeric superscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x^2'), printer='presentation')


def probe_15_content_x_super2():
    """O02/O04: Content MathML for Symbol('x^2') - numeric superscript"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x^2'), printer='content')


def probe_16_presentation_x_1_a():
    """O03: Presentation MathML for Symbol('x_1_a') - mixed numeric and non-numeric subscripts"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x_1_a'), printer='presentation')


def probe_17_content_x_1_a():
    """O04: Content MathML for Symbol('x_1_a') - mixed numeric and non-numeric subscripts"""
    import sympy
    from sympy.printing.mathml import mathml
    return mathml(sympy.Symbol('x_1_a'), printer='content')


def probe_18_split_alpha():
    """PRESERVE: split_super_sub('alpha') - no digits, no sub/superscripts"""
    from sympy.printing.conventions import split_super_sub
    return split_super_sub('alpha')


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
