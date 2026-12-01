"""
Behaviour probes for the Blend Range change request.

These probes observe differences between candidate patches by exercising the public API
as a user would, without asserting anything. Each probe returns observable state or values.
"""

def probe_01_blend_range_module_exists():
    """PRESERVE: The blend_range module must be importable after the change."""
    try:
        import psd_tools.api.blend_range
        return True
    except ImportError:
        return False


def probe_02_layer_has_blend_ranges_attr():
    """PRESERVE: Layer instances must have a blend_ranges property."""
    from psd_tools.api.layers import Layer
    # Create minimal mock layer (we can't instantiate real Layer without PSD)
    # But we can check if the attribute exists in the class definition
    return hasattr(Layer, 'blend_ranges')


def probe_03_blend_range_channel_default():
    """O03: BlendRangeChannel.default() must return a channel with full range."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        channel = BlendRangeChannel.default()
        return {
            'this_layer_black': getattr(channel, 'this_layer_black', None),
            'this_layer_white': getattr(channel, 'this_layer_white', None),
            'underlying_black': getattr(channel, 'underlying_black', None),
            'underlying_white': getattr(channel, 'underlying_white', None),
        }
    except ImportError:
        return None


def probe_04_blend_range_channel_from_raw():
    """O04: BlendRangeChannel.from_raw() must parse uint16 pairs correctly."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        # Test with raw pairs: [(0x0000, 0xFFFF), (0x0000, 0xFFFF)] -> (0,0) and (255,255)
        # This is the standard full range encoding
        channel = BlendRangeChannel.from_raw([(0, 65535), (0, 65535)])
        return {
            'this_layer_black': getattr(channel, 'this_layer_black', None),
            'this_layer_white': getattr(channel, 'this_layer_white', None),
        }
    except (ImportError, AttributeError, ValueError):
        return None


def probe_05_blend_range_channel_to_raw():
    """O05: BlendRangeChannel.to_raw() must encode handles back to uint16."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        channel = BlendRangeChannel(
            this_layer_black=(10, 20),
            this_layer_white=(240, 250)
        )
        raw = channel.to_raw()
        return raw
    except (ImportError, AttributeError):
        return None


def probe_06_blend_range_channel_is_default():
    """O06: BlendRangeChannel.is_default must return bool for default state."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        default_channel = BlendRangeChannel.default()
        non_default = BlendRangeChannel(this_layer_black=(10, 10))
        return {
            'default_is_default': getattr(default_channel, 'is_default', None),
            'non_default_is_default': getattr(non_default, 'is_default', None),
        }
    except (ImportError, AttributeError):
        return None


def probe_07_blend_ranges_from_raw():
    """O07: BlendRanges.from_raw() must handle null ranges correctly."""
    try:
        from psd_tools.api.blend_range import BlendRanges
        # Test with None or empty structure as raw input
        # This tests how patches handle missing blend ranges
        try:
            br = BlendRanges.from_raw(None)
            return {'channels_count': len(br), 'composite_default': getattr(br.composite, 'is_default', None)}
        except (TypeError, ValueError):
            # Try empty list
            br = BlendRanges.from_raw([])
            return {'channels_count': len(br), 'composite_default': getattr(br.composite, 'is_default', None)}
    except (ImportError, AttributeError):
        return None


def probe_08_blend_ranges_len_and_iterate():
    """O08: BlendRanges must support len() and iteration over channels only."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default(), BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        return {
            'len': len(br),
            'iter_count': len(list(br)),
            'first_channel_black': list(br)[0].this_layer_black if list(br) else None,
        }
    except (ImportError, AttributeError):
        return None


def probe_09_blend_ranges_indexing():
    """O09: BlendRanges must support indexing including negative indices."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default(), BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        return {
            'first': br[0].this_layer_black if hasattr(br[0], 'this_layer_black') else None,
            'last': br[-1].this_layer_black if hasattr(br[-1], 'this_layer_black') else None,
        }
    except (ImportError, AttributeError, IndexError):
        return None


def probe_10_blend_ranges_is_default():
    """O10: BlendRanges.is_default must check all channels and composite."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        return {'is_default': getattr(br, 'is_default', None)}
    except (ImportError, AttributeError):
        return None


def probe_11_blend_ranges_describe():
    """O11: BlendRanges.describe() must return non-empty string."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        desc = getattr(br, 'describe', lambda: '')()
        return {'describe_length': len(desc), 'describe_nonempty': bool(desc)}
    except (ImportError, AttributeError):
        return None


def probe_12_blend_ranges_compute_visibility():
    """O12: BlendRanges.compute_visibility must accept float arrays and return weight array."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        import numpy as np
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        # Create minimal test arrays
        source_color = np.array([[[0.5, 0.5, 0.5]]], dtype=np.float32)
        backdrop_color = np.array([[[0.3, 0.3, 0.3]]], dtype=np.float32)
        weight = br.compute_visibility(source_color, backdrop_color)
        return {
            'weight_shape': getattr(weight, 'shape', None),
            'weight_dtype': getattr(weight, 'dtype', None),
            'weight_min_max': (float(weight.min()), float(weight.max())) if hasattr(weight, 'min') else None,
        }
    except (ImportError, AttributeError, ValueError, ImportError):
        return None


def probe_13_blend_ranges_to_pil_mask():
    """O13: BlendRanges.to_pil_mask must convert to PIL 'L' mode."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        import numpy as np
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        source_color = np.array([[[0.5, 0.5, 0.5]]], dtype=np.float32)
        backdrop_color = np.array([[[0.3, 0.3, 0.3]]], dtype=np.float32)
        mask = br.to_pil_mask(source_color, backdrop_color)
        return {
            'mask_mode': getattr(mask, 'mode', None),
            'mask_size': getattr(mask, 'size', None),
        }
    except (ImportError, AttributeError, ValueError):
        return None


def probe_14_blend_range_channel_split_properties():
    """O14: BlendRangeChannel must have boolean split properties."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        channel = BlendRangeChannel(
            this_layer_black=(10, 20),
            this_layer_white=(240, 250),
            underlying_black=(0, 0),
            underlying_white=(255, 255)
        )
        return {
            'this_layer_black_split': getattr(channel, 'this_layer_black_split', None),
            'this_layer_white_split': getattr(channel, 'this_layer_white_split', None),
            'underlying_black_split': getattr(channel, 'underlying_black_split', None),
            'underlying_white_split': getattr(channel, 'underlying_white_split', None),
        }
    except (ImportError, AttributeError):
        return None


def probe_15_blend_range_channel_from_values():
    """O15: BlendRangeChannel.from_values() must create non-split channels."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        channel = BlendRangeChannel.from_values(
            this_layer_black=50,
            this_layer_white=200,
            underlying_black=30,
            underlying_white=220
        )
        return {
            'this_layer_black': getattr(channel, 'this_layer_black', None),
            'this_layer_white': getattr(channel, 'this_layer_white', None),
        }
    except (ImportError, AttributeError):
        return None


def probe_16_blend_ranges_apply_to_raw():
    """O16: BlendRanges.apply_to_raw() must write back to raw format."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        raw = br.apply_to_raw(None)  # Should handle None or create new raw structure
        return {'raw_type': type(raw).__name__ if raw is not None else 'None'}
    except (ImportError, AttributeError, ValueError):
        return None


def probe_17_layer_blend_ranges_persistence():
    """PRESERVE: Layer.blend_ranges must persist through save operations."""
    # We can't test actual save without a PSD file, but we can check if the property is writable
    try:
        from psd_tools.api.layers import Layer
        # Check if blend_ranges has setter
        return hasattr(type(Layer), 'blend_ranges') and hasattr(type(Layer).blend_ranges, 'fset')
    except ImportError:
        return False


def probe_18_blend_ranges_validation_error():
    """O18: Writing invalid LayerBlendingRanges must raise ValueError."""
    # This tests the validation requirement - we need to see if error is raised
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        # Try to create invalid ranges that should trigger validation
        # Composite with wrong number of pairs
        composite = BlendRangeChannel.default()
        # This should fail validation: composite_ranges needs exactly 2 pairs
        # But we can't directly test write without actual PSD, so test the validation logic
        # Instead, test if BlendRanges constructor validates properly
        try:
            # Some patches may validate in constructor
            br = BlendRanges.from_channels(composite, [])
            return {'validation_error_raised': False}
        except ValueError:
            return {'validation_error_raised': True}
    except (ImportError, AttributeError):
        return None


def probe_19_blend_range_channel_describe():
    """O19: BlendRangeChannel.describe() must return non-empty string."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        channel = BlendRangeChannel.default()
        desc = getattr(channel, 'describe', lambda: '')()
        return {'describe_length': len(desc), 'describe_nonempty': bool(desc)}
    except (ImportError, AttributeError):
        return None


def probe_20_blend_ranges_channel_count():
    """O20: BlendRanges.channel_count property must return correct count."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        composite = BlendRangeChannel.default()
        channels = [BlendRangeChannel.default(), BlendRangeChannel.default(), BlendRangeChannel.default()]
        br = BlendRanges.from_channels(composite, channels)
        return {'channel_count': getattr(br, 'channel_count', None)}
    except (ImportError, AttributeError):
        return None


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
