def probe_01_buffer_watermark_attrs():
    """PRESERVE: Buffer has high_water and low_water properties after initialization.
    The change request requires Buffer to gain watermarks, but unchanged code must still work.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    return {
        'has_high_water': hasattr(b, 'high_water'),
        'has_low_water': hasattr(b, 'low_water'),
        'high_water': getattr(b, 'high_water', None),
        'low_water': getattr(b, 'low_water', None),
    }

def probe_02_buffer_set_watermarks_signature():
    """O03: Buffer.set_watermarks accepts high=None, low=None and raises ValueError when low > high.
    All patches must implement this signature and validation.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    try:
        b.set_watermarks(high=100, low=50)
        b.set_watermarks(high=100, low=200)  # should raise
        return "no_error"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_03_buffer_watermark_properties():
    """O03: Buffer has over_high_water and under_low_water properties that reflect buffer state.
    These must be boolean properties returning False when watermarks are unset.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.add(b'hello')
    return {
        'over_high_water': getattr(b, 'over_high_water', None),
        'under_low_water': getattr(b, 'under_low_water', None),
        'size': len(b),
    }

def probe_04_buffer_watermark_unset_behavior():
    """O03 [A vs E vs R vs U]: Behavior when only one watermark is set.
    Some patches use _high_water/_low_water attributes, others use high_water/low_water directly.
    This probes whether setting only 'high' leaves 'low' as None or 0 or something else.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=100)
    return {
        'high_water': b.high_water,
        'low_water': b.low_water,
        'over_high_water': b.over_high_water,
        'under_low_water': b.under_low_water,
    }

def probe_05_buffer_watermark_none_handling():
    """O03 [F vs I vs T]: How None arguments are handled in set_watermarks.
    Patch F preserves existing values when None is passed; Patch I reassigns all attributes unconditionally;
    Patch T always assigns self._high_water = high (even if None).
    This probes the effect of calling set_watermarks(high=None, low=10) twice.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=100, low=50)
    b.set_watermarks(high=None, low=10)  # preserve high, set low=10
    return {
        'high_water': b.high_water,
        'low_water': b.low_water,
    }

def probe_06_buffer_watermark_validation_message():
    """O03 [B vs D vs N vs V]: Exact ValueError message format when low > high.
    Different patches produce different error messages — some include values, some don't, some have typos.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    try:
        b.set_watermarks(high=10, low=20)
        return "no_error"
    except ValueError as e:
        return str(e)

def probe_07_tube_mux_method_exists():
    """PRESERVE: tube instances must have a mux() method after the change.
    This probes whether the method exists on a basic tube instance (before any multiplexer module is loaded).
    """
    from pwnlib.tubes.tube import tube
    t = tube()
    return hasattr(t, 'mux')

def probe_08_tube_multiplexer_importable():
    """O01: TubeMultiplexer and MuxChannel classes must be importable from pwnlib.tubes.mux.
    Some patches import them in toplevel.py, some don't — this checks direct importability.
    """
    try:
        from pwnlib.tubes.mux import TubeMultiplexer, MuxChannel
        return {'TubeMultiplexer': True, 'MuxChannel': True}
    except ImportError as e:
        return str(e)

def probe_09_tube_multiplexer_constructor_validation():
    """O02: TubeMultiplexer rejects non-tube underlying, invalid max_channels, and low>high water marks.
    This probes constructor behavior with invalid inputs — patches differ in validation order and error types.
    """
    from pwnlib.tubes.tube import tube
    # We can't construct TubeMultiplexer without the module, but we can check if it *would* validate
    # Instead, probe whether the class exists and what its __init__ signature suggests
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        sig = TubeMultiplexer.__init__.__code__.co_varnames[:TubeMultiplexer.__init__.__code__.co_argcount]
        return list(sig)
    except ImportError:
        return "not_importable"

def probe_10_buffer_init_signature():
    """O03 [I vs L]: Buffer.__init__ signature change.
    Patch I adds high_water=None, low_water=None to __init__; others don't.
    This probes whether Buffer() accepts those kwargs.
    """
    from pwnlib.tubes.buffer import Buffer
    try:
        b = Buffer(high_water=100, low_water=50)
        return {'high_water': b.high_water, 'low_water': b.low_water}
    except TypeError:
        return "no_kwargs"

def probe_11_buffer_watermark_assignment_style():
    """O03 [H vs N vs S vs U]: Whether watermarks are stored as public attrs (high_water) or private (_high_water).
    This affects whether hasattr(b, 'high_water') is True vs hasattr(b, '_high_water').
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=100)
    return {
        'has_high_water': hasattr(b, 'high_water'),
        'has__high_water': hasattr(b, '_high_water'),
        'high_water_value': getattr(b, 'high_water', None),
        'private_high_water_value': getattr(b, '_high_water', None),
    }

def probe_12_buffer_watermark_getter_behavior():
    """O03 [E vs H vs R vs U]: Behavior of high_water/low_water property getters.
    Patch E uses @property with _high_water backing; Patch H uses public attrs with @property; Patch R uses @property with _high_water.
    This probes whether getting high_water returns the same as _high_water.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=200)
    return {
        'high_water': b.high_water,
        '_high_water': getattr(b, '_high_water', None),
        'type_high_water': type(b.high_water).__name__,
    }

def probe_13_buffer_watermark_none_comparison():
    """O03 [T vs U]: How None comparisons are done in validation.
    Patch T does `if high is not None and low is not None and low > high`; Patch U does same but with explicit \ line.
    This probes edge case: set_watermarks(high=None, low=None) — should not raise.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    try:
        b.set_watermarks(high=None, low=None)
        return "success"
    except Exception as e:
        return f"failed: {type(e).__name__}"

def probe_14_buffer_watermark_under_low_water_logic():
    """O03: under_low_water must be True when size <= low_water, False if unset.
    This probes boundary behavior: size == low_water should return True.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=100, low=50)
    b.add(b'x' * 50)  # size == low
    return {
        'size': len(b),
        'low_water': b.low_water,
        'under_low_water': b.under_low_water,
    }

def probe_15_buffer_watermark_over_high_water_logic():
    """O03: over_high_water must be True when size >= high_water, False if unset.
    This probes boundary behavior: size == high_water should return True.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=100, low=50)
    b.add(b'x' * 100)  # size == high
    return {
        'size': len(b),
        'high_water': b.high_water,
        'over_high_water': b.over_high_water,
    }

def probe_16_tubes_init_all_contains_mux():
    """O01: pwnlib.tubes.__all__ must contain 'mux'.
    Patches differ in whether they add 'mux' to __all__ and where (alphabetical order vs not).
    """
    from pwnlib.tubes import __all__
    return 'mux' in __all__

def probe_17_buffer_watermark_set_none_preserves():
    """O03 [F vs K vs O]: When set_watermarks(high=None, low=10) is called on a buffer with existing high=100,
    does high remain 100? Or does it become None? This tests preservation logic.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    b.set_watermarks(high=100, low=50)
    b.set_watermarks(high=None, low=10)
    return {
        'high_water_after': b.high_water,
        'low_water_after': b.low_water,
    }

def probe_18_buffer_watermark_validation_strictness():
    """O03 [B vs E vs V]: Whether validation occurs when only one watermark is set.
    Some patches only validate when both are set; others validate even when one is None.
    This calls set_watermarks(high=10, low=None) — should never raise.
    """
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    try:
        b.set_watermarks(high=10, low=None)
        return "no_error"
    except ValueError as e:
        return f"value_error: {str(e)}"
    except Exception as e:
        return f"other: {type(e).__name__}"

def probe_19_buffer_watermark_docstring_examples():
    """O03 [T vs U vs V]: Whether docstring examples for set_watermarks are syntactically valid.
    Some patches have truncated docstrings (e.g., 'r' instead of 'raise ValueError').
    This doesn't execute examples, but checks if the method has a docstring containing 'Example:'.
    """
    from pwnlib.tubes.buffer import Buffer
    doc = getattr(Buffer.set_watermarks, '__doc__', '')
    return 'Example:' in doc

def probe_20_tube_multiplexer_module_exists():
    """PRESERVE: pwnlib.tubes.mux module must exist and be importable.
    This is foundational — if the module doesn't exist, nothing else works.
    """
    try:
        import pwnlib.tubes.mux
        return True
    except ImportError:
        return False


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
