"""Behaviour probes for the BytesWarning fix in _show_fixture_action."""

_SENTINEL = object()


def _make_fixturedef_and_tw(cached_param=_SENTINEL, argname="data",
                            scope="function", scopenum=0, argnames=("data",)):
    """Create a mock fixturedef and a capturing terminal writer."""

    class MockTW:
        def __init__(self):
            self.output = ""

        def line(self):
            self.output += "\n"

        def write(self, s):
            self.output += s

        def flush(self):
            pass

    class MockPM:
        def getplugin(self, name):
            return None

    tw = MockTW()

    class MockConfig:
        pluginmanager = MockPM()

        def get_terminal_writer(self_):
            return tw

    class MockFM:
        config = MockConfig()

    class FD:
        pass

    fd = FD()
    fd._fixturemanager = MockFM()
    fd.scopenum = scopenum
    fd.scope = scope
    fd.argname = argname
    fd.argnames = argnames

    if cached_param is not _SENTINEL:
        fd.cached_param = cached_param

    return fd, tw


# ---------------------------------------------------------------------------
# O01 probes – saferepr usage for bytes
# ---------------------------------------------------------------------------

def probe_01_saferepr_bytes_hello():
    """O01: saferepr on bytes b'Hello World' returns repr form with b prefix"""
    from _pytest._io.saferepr import saferepr
    return saferepr(b'Hello World')


def probe_02_saferepr_empty_bytes():
    """O01: saferepr on empty bytes returns b'' repr"""
    from _pytest._io.saferepr import saferepr
    return saferepr(b'')


def probe_03_saferepr_bytes_nonprintable():
    """O01: saferepr on bytes with non-printable content uses escape sequences"""
    from _pytest._io.saferepr import saferepr
    return saferepr(b'\xff\x00\x80')


def probe_07_saferepr_long_bytes():
    """O01: saferepr truncates very long bytes at default maxsize 240"""
    from _pytest._io.saferepr import saferepr
    return saferepr(b'x' * 300)


def probe_08_format_bytes_direct():
    """O01: Old code path – format bytes directly uses implicit str()"""
    return "[{}]".format(b'Hello World')


def probe_09_format_bytes_saferepr():
    """O01: New code path – format saferepr(bytes) avoids implicit str()"""
    from _pytest._io.saferepr import saferepr
    return "[{}]".format(saferepr(b'Hello World'))


def probe_16_cached_param_line_uses_saferepr():
    """O01: The line that formats cached_param in _show_fixture_action uses saferepr"""
    import inspect
    from _pytest.setuponly import _show_fixture_action
    source = inspect.getsource(_show_fixture_action)
    for line in source.split("\n"):
        stripped = line.strip()
        if "cached_param" in stripped and ("format" in stripped or "write" in stripped):
            return "saferepr" in stripped
    return False


# ---------------------------------------------------------------------------
# O02 probes – bytes output shows repr
# ---------------------------------------------------------------------------

def probe_12_show_fixture_bytes():
    """O02: _show_fixture_action output with bytes cached_param shows repr form"""
    from _pytest.setuponly import _show_fixture_action
    fd, tw = _make_fixturedef_and_tw(cached_param=b'Hello World')
    _show_fixture_action(fd, "SETUP")
    return tw.output


# ---------------------------------------------------------------------------
# O03 probes – string and other non-bytes parameters preserved
# ---------------------------------------------------------------------------

def probe_04_saferepr_string():
    """O03: saferepr on string 'foo' returns quoted repr"""
    from _pytest._io.saferepr import saferepr
    return saferepr('foo')


def probe_05_saferepr_int():
    """O03: saferepr on int 42 returns '42'"""
    from _pytest._io.saferepr import saferepr
    return saferepr(42)


def probe_06_saferepr_none():
    """O03: saferepr on None returns 'None'"""
    from _pytest._io.saferepr import saferepr
    return saferepr(None)


def probe_10_format_string_direct():
    """O03: Old code path – format string directly produces unquoted output"""
    return "[{}]".format('foo')


def probe_11_format_string_saferepr():
    """O03: New code path – format saferepr(string) produces quoted output"""
    from _pytest._io.saferepr import saferepr
    return "[{}]".format(saferepr('foo'))


def probe_13_show_fixture_string():
    """O03: _show_fixture_action output with string cached_param 'foo'"""
    from _pytest.setuponly import _show_fixture_action
    fd, tw = _make_fixturedef_and_tw(cached_param='foo')
    _show_fixture_action(fd, "SETUP")
    return tw.output


# ---------------------------------------------------------------------------
# O04 probes – cached_param assignment logic unchanged
# ---------------------------------------------------------------------------

def probe_18_cached_param_logic_unchanged():
    """O04: pytest_fixture_setup cached_param assignment branches are present"""
    import inspect
    from _pytest.setuponly import pytest_fixture_setup
    source = inspect.getsource(pytest_fixture_setup)
    return {
        "has_ids_check": "fixturedef.ids" in source,
        "has_callable_check": "callable(fixturedef.ids)" in source,
        "has_param_index": "request.param_index" in source,
        "has_request_param": "request.param" in source,
        "has_cached_param": "cached_param" in source,
    }


# ---------------------------------------------------------------------------
# PRESERVE probes – existing behaviour next to the change
# ---------------------------------------------------------------------------

def probe_14_show_fixture_no_param():
    """PRESERVE: _show_fixture_action without cached_param omits bracket suffix"""
    from _pytest.setuponly import _show_fixture_action
    fd, tw = _make_fixturedef_and_tw()
    _show_fixture_action(fd, "SETUP")
    return tw.output


def probe_15_show_fixture_teardown():
    """PRESERVE: _show_fixture_action TEARDOWN message includes scope and fixture name"""
    from _pytest.setuponly import _show_fixture_action
    fd, tw = _make_fixturedef_and_tw(cached_param=b'Hello World')
    _show_fixture_action(fd, "TEARDOWN")
    return tw.output


def probe_17_show_fixture_int_param():
    """PRESERVE: _show_fixture_action output with int cached_param 42"""
    from _pytest.setuponly import _show_fixture_action
    fd, tw = _make_fixturedef_and_tw(cached_param=42)
    _show_fixture_action(fd, "SETUP")
    return tw.output


def probe_19_show_fixture_with_deps():
    """PRESERVE: _show_fixture_action SETUP shows fixture dependencies"""
    from _pytest.setuponly import _show_fixture_action
    fd, tw = _make_fixturedef_and_tw(
        cached_param='val',
        argname='my_fix',
        argnames=('dep_a', 'dep_b', 'request'),
    )
    _show_fixture_action(fd, "SETUP")
    return tw.output


def probe_20_post_finalizer_structure():
    """PRESERVE: pytest_fixture_post_finalizer still checks cached_result, setupshow, and deletes cached_param"""
    import inspect
    from _pytest.setuponly import pytest_fixture_post_finalizer
    source = inspect.getsource(pytest_fixture_post_finalizer)
    return {
        "checks_cached_result": "cached_result" in source,
        "checks_setupshow": "setupshow" in source,
        "calls_show_fixture": "_show_fixture_action" in source,
        "deletes_cached_param": "del " in source and "cached_param" in source,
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
