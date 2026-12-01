"""
Behaviour probes for the String argument invariance change request.
Each probe observes; it never asserts.
"""


def probe_01_string_arg_invariance():
    """O01: String('foo').func(*String('foo').args) == String('foo')"""
    from sympy.codegen.ast import String
    expr = String('foo')
    reconstructed = expr.func(*expr.args)
    return expr == reconstructed


def probe_02_string_args_content():
    """O02: String('foo').args should contain the text value"""
    from sympy.codegen.ast import String
    expr = String('foo')
    args = expr.args
    return (len(args), [(type(a).__name__, str(a)) for a in args])


def probe_03_string_text_property():
    """O03: String('foo').text should return 'foo'"""
    from sympy.codegen.ast import String
    return String('foo').text


def probe_04_string_construction():
    """O04: String('foo') should construct a String instance with text 'foo'"""
    from sympy.codegen.ast import String
    expr = String('foo')
    return (type(expr).__name__, expr.text)


def probe_05_string_sympystr():
    """O05: str(String('foo')) should return 'foo'"""
    from sympy.codegen.ast import String
    return str(String('foo'))


def probe_06_string_repr():
    """O06: repr(String('foo')) should return "String('foo')" """
    from sympy.codegen.ast import String
    return repr(String('foo'))


def probe_07_quoted_string_invariance():
    """O07: QuotedString('foo').func(*QuotedString('foo').args) == QuotedString('foo')"""
    from sympy.codegen.ast import QuotedString
    expr = QuotedString('foo')
    reconstructed = expr.func(*expr.args)
    return expr == reconstructed


def probe_08_comment_invariance():
    """O07: Comment('bar').func(*Comment('bar').args) == Comment('bar')"""
    from sympy.codegen.ast import Comment
    expr = Comment('bar')
    reconstructed = expr.func(*expr.args)
    return expr == reconstructed


def probe_09_not_in_args_text():
    """O08: String.not_in_args should no longer list 'text'"""
    from sympy.codegen.ast import String
    return ('text' in String.not_in_args, list(String.not_in_args))


def probe_10_quoted_string_args():
    """O07: QuotedString('foo').args should contain the text value"""
    from sympy.codegen.ast import QuotedString
    expr = QuotedString('foo')
    return (len(expr.args), [(type(a).__name__, str(a)) for a in expr.args])


def probe_11_comment_args():
    """O07: Comment('bar').args should contain the text value"""
    from sympy.codegen.ast import Comment
    expr = Comment('bar')
    return (len(expr.args), [(type(a).__name__, str(a)) for a in expr.args])


def probe_12_quoted_not_in_args():
    """O08: QuotedString.not_in_args should not list 'text'"""
    from sympy.codegen.ast import QuotedString
    return ('text' in QuotedString.not_in_args, list(QuotedString.not_in_args))


def probe_13_comment_not_in_args():
    """O08: Comment.not_in_args should not list 'text'"""
    from sympy.codegen.ast import Comment
    return ('text' in Comment.not_in_args, list(Comment.not_in_args))


def probe_14_preserve_equality():
    """PRESERVE: Two String instances with same text should be equal"""
    from sympy.codegen.ast import String
    return String('baz') == String('baz')


def probe_15_preserve_quoted_text():
    """PRESERVE: QuotedString('hello').text should return 'hello'"""
    from sympy.codegen.ast import QuotedString
    return QuotedString('hello').text


def probe_16_preserve_comment_text():
    """PRESERVE: Comment('note').text should return 'note'"""
    from sympy.codegen.ast import Comment
    return Comment('note').text


def probe_17_preserve_kwargs_invariance():
    """PRESERVE: String('foo').func(**String('foo').kwargs()) == String('foo')"""
    from sympy.codegen.ast import String
    expr = String('foo')
    reconstructed = expr.func(**expr.kwargs())
    return expr == reconstructed


def probe_18_preserve_hash():
    """PRESERVE: String instances with same text should have same hash"""
    from sympy.codegen.ast import String
    return hash(String('test')) == hash(String('test'))


def probe_19_string_copy():
    """O01: String('foo').copy() uses func(*args) internally and should return equal object"""
    from sympy.codegen.ast import String
    expr = String('foo')
    copied = expr.copy()
    return (expr == copied, type(copied).__name__, copied.text)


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
