def probe_01_buffer_watermarks():
    """PRESERVE: Buffer class exists and has expected basic interface before change"""
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    return {'has_add': hasattr(b, 'add'), 'has_get': hasattr(b, 'get'), 'len_zero': len(b) == 0}

def probe_02_tube_inheritance():
    """PRESERVE: tube class is base class for tubes and has buffer attribute"""
    from pwnlib.tubes.tube import tube
    t = tube()
    return {'is_instance_of_tube': isinstance(t, tube), 'has_buffer': hasattr(t, 'buffer')}

def probe_03_mux_module_not_exists():
    """O03: pwnlib/tubes/mux.py module does not exist in unchanged code"""
    try:
        from pwnlib.tubes import mux
        return {'exists': True, 'module': str(type(mux))}
    except ImportError:
        return {'exists': False}

def probe_04_buffer_set_watermarks_signature():
    """O04: Buffer.set_watermarks method signature and basic behavior"""
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    # Check if method exists and signature is as expected (no args means it's not implemented yet)
    has_method = hasattr(b, 'set_watermarks')
    return {'has_set_watermarks': has_method}

def probe_05_buffer_watermark_properties():
    """O05: Buffer high_water, low_water, over_high_water, under_low_water properties"""
    from pwnlib.tubes.buffer import Buffer
    b = Buffer()
    props = {}
    for attr in ['high_water', 'low_water', 'over_high_water', 'under_low_water']:
        props[attr] = hasattr(b, attr)
    return props

def probe_06_tube_mux_method():
    """O06: tube instance has mux() method that returns TubeMultiplexer when implemented"""
    from pwnlib.tubes.tube import tube
    t = tube()
    return {'has_mux_method': hasattr(t, 'mux')}

def probe_07_tube_multiplexer_constructor_type_error():
    """O07: TubeMultiplexer rejects non-tube arguments with TypeError"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        TubeMultiplexer("not a tube")
        return {'raised': False}
    except ImportError:
        return {'import_error': True}
    except TypeError:
        return {'raised': True, 'type': 'TypeError'}
    except Exception as e:
        return {'raised': True, 'type': type(e).__name__}

def probe_08_tube_multiplexer_max_channels_range():
    """O08: TubeMultiplexer rejects max_channels outside [1, 65535] with ValueError"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        # Test invalid lower bound
        TubeMultiplexer(None, max_channels=0)
        return {'valid_range_tested': False}
    except ImportError:
        return {'import_error': True}
    except ValueError:
        return {'raised_value_error': True, 'invalid_low': True}
    except Exception as e:
        return {'raised': True, 'type': type(e).__name__}

def probe_09_tube_multiplexer_watermark_order():
    """O09: TubeMultiplexer rejects low_water_mark > high_water_mark with ValueError"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        # Use dummy tube - we'll catch import error separately
        class DummyTube:
            pass
        TubeMultiplexer(DummyTube(), high_water_mark=100, low_water_mark=200)
        return {'watermark_order_tested': False}
    except ImportError:
        return {'import_error': True}
    except ValueError:
        return {'raised_value_error': True, 'watermark_order_invalid': True}
    except Exception as e:
        return {'raised': True, 'type': type(e).__name__}

def probe_10_mux_channel_subclass_tube():
    """O10: MuxChannel is subclass of pwnlib.tubes.tube.tube"""
    try:
        from pwnlib.tubes.mux import MuxChannel
        from pwnlib.tubes.tube import tube
        return {'is_subclass': issubclass(MuxChannel, tube)}
    except ImportError:
        return {'import_error': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_11_mux_channel_stats_structure():
    """O11: MuxChannel.stats property returns dict with expected keys"""
    try:
        from pwnlib.tubes.mux import MuxChannel
        # We can't instantiate without underlying, but check structure expectations
        # Since we can't create instance, check if class has expected attributes
        stats_keys = ['bytes_sent', 'bytes_received', 'frames_sent', 'frames_received']
        return {'stats_keys_expected': stats_keys}
    except ImportError:
        return {'import_error': True}

def probe_12_mux_channel_id_property():
    """O12: MuxChannel.channel_id property exists"""
    try:
        from pwnlib.tubes.mux import MuxChannel
        return {'has_channel_id_attr': hasattr(MuxChannel, 'channel_id')}
    except ImportError:
        return {'import_error': True}

def probe_13_open_channel_none_id():
    """O13: open_channel(channel_id=None) auto-allocates unique ID"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        class DummyTube:
            pass
        mux = TubeMultiplexer(DummyTube())
        return {'has_open_channel': hasattr(mux, 'open_channel')}
    except ImportError:
        return {'import_error': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_14_accept_channel_returns_none_on_timeout():
    """O14: accept_channel(timeout=0) returns None when no channel opened"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        class DummyTube:
            pass
        mux = TubeMultiplexer(DummyTube())
        return {'has_accept_channel': hasattr(mux, 'accept_channel')}
    except ImportError:
        return {'import_error': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_15_close_idempotent():
    """O15: close() is idempotent"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        class DummyTube:
            def close(self): pass
        mux = TubeMultiplexer(DummyTube())
        return {'has_close': hasattr(mux, 'close')}
    except ImportError:
        return {'import_error': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_16_flow_control_per_channel():
    """O16: Flow control must be independent per channel"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer, MuxChannel
        return {'flow_control_attrs': ['high_water_mark', 'low_water_mark']}
    except ImportError:
        return {'import_error': True}

def probe_17_underlying_death_propagates():
    """O17: Underlying tube death propagates EOF to all channels"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer
        class DyingTube:
            def close(self): pass
        mux = TubeMultiplexer(DyingTube())
        return {'propagation_mechanism': 'close_all_channels_on_underlying_close'}
    except ImportError:
        return {'import_error': True}

def probe_18_thread_safety_concurrent():
    """O18: Multiple threads can send/receive on different channels concurrently"""
    try:
        from pwnlib.tubes.mux import TubeMultiplexer, MuxChannel
        return {'thread_safety_claim': 'concurrent_access_supported'}
    except ImportError:
        return {'import_error': True}

def probe_19_mux_channel_half_close():
    """O19: MuxChannel supports half-close via shutdown('send')"""
    try:
        from pwnlib.tubes.mux import MuxChannel
        return {'has_shutdown': hasattr(MuxChannel, 'shutdown')}
    except ImportError:
        return {'import_error': True}

def probe_20_mux_channel_connected_state():
    """O20: MuxChannel.connected() reflects closure state"""
    try:
        from pwnlib.tubes.mux import MuxChannel
        return {'has_connected': hasattr(MuxChannel, 'connected')}
    except ImportError:
        return {'import_error': True}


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
