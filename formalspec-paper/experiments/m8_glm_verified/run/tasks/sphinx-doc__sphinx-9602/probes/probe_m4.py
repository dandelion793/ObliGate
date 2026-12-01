import typing


def probe_01_restify_literal_true():
    """O01: restify should not wrap Literal[True] value in :class: or :obj: cross-ref role."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal[True])
    return result


def probe_02_restify_literal_false():
    """O01: restify should not wrap Literal[False] value in :class: or :obj: cross-ref role."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal[False])
    return result


def probe_03_restify_literal_string():
    """O01: restify should not wrap Literal['foo'] string value in cross-ref role."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal['foo'])
    return result


def probe_04_restify_literal_int():
    """O01: restify should not wrap Literal[1] numeric value in cross-ref role."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal[1])
    return result


def probe_05_restify_literal_multiple():
    """O01: restify should not wrap multiple Literal values in cross-ref roles."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal[True, False, 1])
    return result


def probe_06_restify_literal_zero():
    """O01: restify should not wrap Literal[0] boundary value in cross-ref role."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal[0])
    return result


def probe_07_stringify_literal_true():
    """O03: stringify should render Literal[True] as 'Literal[True]'."""
    from sphinx.util.typing import stringify
    result = stringify(typing.Literal[True])
    return result


def probe_08_stringify_literal_false():
    """O03: stringify should render Literal[False] as 'Literal[False]'."""
    from sphinx.util.typing import stringify
    result = stringify(typing.Literal[False])
    return result


def probe_09_stringify_literal_string():
    """O03: stringify should render Literal['foo'] using repr()."""
    from sphinx.util.typing import stringify
    result = stringify(typing.Literal['foo'])
    return result


def probe_10_restify_literal_type_ref():
    """O04: restify should render Literal type itself as :class:`~typing.Literal`."""
    from sphinx.util.typing import restify
    result = restify(typing.Literal[True])
    has_class_literal = ':class:`~typing.Literal`' in result
    has_obj_literal = ':obj:`~typing.Literal`' in result
    return {'result': result, 'has_class_literal': has_class_literal, 'has_obj_literal': has_obj_literal}


def probe_11_type_to_xref_true():
    """O05: type_to_xref creates a pending_xref for 'True' with reftype indicating class."""
    from sphinx.domains.python import type_to_xref
    node = type_to_xref('True')
    return {'reftype': node.get('reftype', ''), 'reftarget': node.get('reftarget', '')}


def probe_12_type_to_xref_none():
    """O07: type_to_xref creates a pending_xref for 'None' with reftype='obj'."""
    from sphinx.domains.python import type_to_xref
    node = type_to_xref('None')
    return {'reftype': node.get('reftype', ''), 'reftarget': node.get('reftarget', '')}


def probe_13_builtin_resolver_source():
    """O02: Check builtin_resolver source for handling of True, False, None constants."""
    import inspect
    from sphinx.domains.python import PythonDomain

    resolver = getattr(PythonDomain, 'builtin_resolver', None)
    if resolver is None:
        return {'found': False}

    try:
        source = inspect.getsource(resolver)
    except (TypeError, OSError):
        return {'found': True, 'source_available': False}

    mentions_true = "'True'" in source or '"True"' in source
    mentions_false = "'False'" in source or '"False"' in source
    mentions_none = "'None'" in source or '"None"' in source

    return {
        'found': True,
        'source_available': True,
        'mentions_true': mentions_true,
        'mentions_false': mentions_false,
        'mentions_none': mentions_none,
    }


def probe_14_builtin_resolver_call_true():
    """O02: Call builtin_resolver with True as target to observe if it returns contnode."""
    from sphinx.domains.python import PythonDomain

    class _MockEnv:
        ref_context = {}
        version = {}
        config = None

    class _MockConfig:
        python_use_unqualified_type_names = False

    class _MockBuilder:
        pass

    class _MockApp:
        env = _MockEnv()
        config = _MockConfig()
        builder = _MockBuilder()

    app = _MockApp()
    domain = PythonDomain(app)

    class _MockNode:
        def get(self, key, default=None):
            return {'reftarget': 'True', 'reftype': 'class', 'refdomain': 'py'}.get(key, default)

    class _MockContnode:
        pass

    env = app.env
    node = _MockNode()
    contnode = _MockContnode()

    result = domain.builtin_resolver(env, 'index', app.builder, 'class', 'True', node, contnode)
    return {
        'result_is_none': result is None,
        'result_is_contnode': result is contnode,
        'result_type': type(result).__name__,
    }


def probe_15_builtin_resolver_call_false():
    """O02: Call builtin_resolver with False as target to observe if it returns contnode."""
    from sphinx.domains.python import PythonDomain

    class _MockEnv:
        ref_context = {}
        version = {}
        config = None

    class _MockConfig:
        python_use_unqualified_type_names = False

    class _MockBuilder:
        pass

    class _MockApp:
        env = _MockEnv()
        config = _MockConfig()
        builder = _MockBuilder()

    app = _MockApp()
    domain = PythonDomain(app)

    class _MockNode:
        def get(self, key, default=None):
            return {'reftarget': 'False', 'reftype': 'class', 'refdomain': 'py'}.get(key, default)

    class _MockContnode:
        pass

    env = app.env
    node = _MockNode()
    contnode = _MockContnode()

    result = domain.builtin_resolver(env, 'index', app.builder, 'class', 'False', node, contnode)
    return {
        'result_is_none': result is None,
        'result_is_contnode': result is contnode,
        'result_type': type(result).__name__,
    }


def probe_16_builtin_resolver_call_none():
    """O07: Call builtin_resolver with None as target to check existing behavior preserved."""
    from sphinx.domains.python import PythonDomain

    class _MockEnv:
        ref_context = {}
        version = {}
        config = None

    class _MockConfig:
        python_use_unqualified_type_names = False

    class _MockBuilder:
        pass

    class _MockApp:
        env = _MockEnv()
        config = _MockConfig()
        builder = _MockBuilder()

    app = _MockApp()
    domain = PythonDomain(app)

    class _MockNode:
        def get(self, key, default=None):
            return {'reftarget': 'None', 'reftype': 'obj', 'refdomain': 'py'}.get(key, default)

    class _MockContnode:
        pass

    env = app.env
    node = _MockNode()
    contnode = _MockContnode()

    result = domain.builtin_resolver(env, 'index', app.builder, 'obj', 'None', node, contnode)
    return {
        'result_is_none': result is None,
        'result_is_contnode': result is contnode,
        'result_type': type(result).__name__,
    }


def probe_17_restify_int():
    """PRESERVE: restify should still produce :class:`int` for int type."""
    from sphinx.util.typing import restify
    result = restify(int)
    return result


def probe_18_restify_none():
    """PRESERVE: restify should still produce :obj:`None` for None."""
    from sphinx.util.typing import restify
    result = restify(None)
    return result


def probe_19_restify_ellipsis():
    """PRESERVE: restify should still produce '...' for Ellipsis."""
    from sphinx.util.typing import restify
    result = restify(Ellipsis)
    return result


def probe_20_stringify_none_type():
    """PRESERVE: stringify should still render NoneType as 'None'."""
    from sphinx.util.typing import stringify, NoneType
    result = stringify(NoneType)
    return result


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
