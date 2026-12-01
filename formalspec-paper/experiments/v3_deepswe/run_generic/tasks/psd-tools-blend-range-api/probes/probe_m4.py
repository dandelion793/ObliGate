"""
PROBES for PSD blend range change request.

Each probe observes behavior without asserting. Probes are run on unchanged code and each patch.
They return plain data (no exceptions caught) to distinguish behavioral differences.
"""

def probe_01_blend_range_channel_import():
    """PRESERVE: BlendRangeChannel class is importable when module exists."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        return type(BlendRangeChannel).__name__
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_blend_ranges_import():
    """PRESERVE: BlendRanges class is importable when module exists."""
    try:
        from psd_tools.api.blend_range import BlendRanges
        return type(BlendRanges).__name__
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_layer_has_blend_ranges_attr():
    """PRESERVE: Layer class has blend_ranges property (even if unimplemented)."""
    try:
        from psd_tools.api.layers import Layer
        # Check if attribute exists (not whether it works)
        has_attr = hasattr(Layer, 'blend_ranges')
        return has_attr
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_blend_range_channel_default():
    """O03: BlendRangeChannel.default() returns full range channel."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        ch = BlendRangeChannel.default()
        return {
            'this_layer_black': ch.this_layer_black,
            'this_layer_white': ch.this_layer_white,
            'underlying_black': ch.underlying_black,
            'underlying_white': ch.underlying_white,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_blend_range_channel_from_raw():
    """O03: BlendRangeChannel.from_raw parses uint16 pairs correctly."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        # [black_uint16, white_uint16] where low byte = left, high byte = right
        # e.g., 0x00FF = (255, 0), 0x8080 = (128, 128)
        raw = [0x00FF, 0x8080]  # black: (255,0), white: (128,128)
        ch = BlendRangeChannel.from_raw(raw)
        return {
            'this_layer_black': ch.this_layer_black,
            'this_layer_white': ch.this_layer_white,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_blend_range_channel_to_raw():
    """O03: BlendRangeChannel.to_raw() converts back to uint16 pairs."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        ch = BlendRangeChannel(
            this_layer_black=(100, 200),
            this_layer_white=(50, 150),
            underlying_black=(0, 255),
            underlying_white=(0, 255)
        )
        raw = ch.to_raw()
        return raw
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_blend_range_channel_split_properties():
    """O03: Split boolean properties reflect handle separation."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        # Non-split: both handles equal -> False
        ch1 = BlendRangeChannel(
            this_layer_black=(128, 128),
            this_layer_white=(128, 128),
            underlying_black=(0, 0),
            underlying_white=(255, 255)
        )
        # Split: handles differ -> True
        ch2 = BlendRangeChannel(
            this_layer_black=(100, 200),
            this_layer_white=(50, 150),
            underlying_black=(0, 255),
            underlying_white=(0, 255)
        )
        return {
            'ch1_this_layer_black_split': ch1.this_layer_black_split,
            'ch1_this_layer_white_split': ch1.this_layer_white_split,
            'ch2_this_layer_black_split': ch2.this_layer_black_split,
            'ch2_this_layer_white_split': ch2.this_layer_white_split,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_blend_range_channel_describe():
    """O03: describe() returns non-empty string."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        ch = BlendRangeChannel.default()
        desc = ch.describe()
        return {'describe_len': len(desc), 'describe_nonempty': bool(desc)}
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_blend_ranges_from_raw():
    """O03: BlendRanges.from_raw creates from LayerBlendingRanges structure."""
    try:
        from psd_tools.api.blend_range import BlendRanges
        # Simulate raw structure: [composite_pairs, [channel0_pairs, channel1_pairs, ...]]
        # composite must be 2 pairs, each channel must be 2 pairs
        raw = [
            [0x00FF, 0x8080],  # composite: black=0x00FF->(255,0), white=0x8080->(128,128)
            [[0x0000, 0xFFFF], [0x00FF, 0xFF00]]  # two channels, each with 2 pairs
        ]
        br = BlendRanges.from_raw(raw)
        return {
            'channel_count': br.channel_count,
            'len_channels': len(br),
            'composite_is_default': br.composite.is_default(),
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_blend_ranges_from_channels():
    """O03: BlendRanges.from_channels creates from explicit objects."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        composite = BlendRangeChannel.default()
        ch1 = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        ch2 = BlendRangeChannel.from_raw([0xFF00, 0x00FF])
        br = BlendRanges.from_channels(composite, [ch1, ch2])
        return {
            'channel_count': br.channel_count,
            'len_channels': len(br),
            'first_channel_black': br[0].this_layer_black,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_blend_ranges_apply_to_raw():
    """O03: apply_to_raw() writes back valid structure."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        composite = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        ch1 = BlendRangeChannel.from_raw([0xFF00, 0x00FF])
        br = BlendRanges.from_channels(composite, [ch1])
        raw = br.apply_to_raw()
        return {
            'raw_length': len(raw),
            'composite_length': len(raw[0]) if raw else 0,
            'channels_length': len(raw[1]) if len(raw) > 1 else 0,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_blend_ranges_is_default():
    """O03: is_default() checks all channels and composite."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        composite = BlendRangeChannel.default()
        ch1 = BlendRangeChannel.default()
        ch2 = BlendRangeChannel.from_raw([0x00FF, 0x8080])  # not default
        br1 = BlendRanges.from_channels(composite, [ch1])
        br2 = BlendRanges.from_channels(composite, [ch1, ch2])
        return {
            'br1_is_default': br1.is_default(),
            'br2_is_default': br2.is_default(),
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_blend_ranges_describe():
    """O03: describe() returns non-empty string."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        composite = BlendRangeChannel.default()
        ch1 = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        br = BlendRanges.from_channels(composite, [ch1])
        desc = br.describe()
        return {'describe_len': len(desc), 'describe_nonempty': bool(desc)}
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_blend_ranges_compute_visibility():
    """O03: compute_visibility returns weight array of shape (H,W,1)."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        import numpy as np
        composite = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        ch1 = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        br = BlendRanges.from_channels(composite, [ch1])
        # Small test arrays
        source = np.full((2, 3, 3), 0.5, dtype=np.float32)  # (H,W,C)
        backdrop = np.full((2, 3, 3), 0.5, dtype=np.float32)
        weight = br.compute_visibility(source, backdrop)
        return {
            'weight_shape': weight.shape,
            'weight_dtype': str(weight.dtype),
            'weight_min_max': (float(weight.min()), float(weight.max())),
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_blend_ranges_to_pil_mask():
    """O03: to_pil_mask returns PIL Image in 'L' mode."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        import numpy as np
        composite = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        ch1 = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        br = BlendRanges.from_channels(composite, [ch1])
        source = np.full((2, 3, 3), 0.5, dtype=np.float32)
        backdrop = np.full((2, 3, 3), 0.5, dtype=np.float32)
        pil_mask = br.to_pil_mask(source, backdrop)
        return {
            'pil_mode': getattr(pil_mask, 'mode', None),
            'pil_size': getattr(pil_mask, 'size', None),
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_layer_blend_ranges_property():
    """O03: Layer.blend_ranges property persists through save (basic access)."""
    try:
        from psd_tools.api.layers import Layer
        # Check if property exists and is accessible (without requiring real PSD)
        # We can't instantiate Layer without record/channels, but we can check descriptor
        if hasattr(Layer, 'blend_ranges'):
            # Try to get the property object itself
            prop = getattr(Layer, 'blend_ranges')
            return {'has_property': True, 'property_type': type(prop).__name__}
        return {'has_property': False}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_blend_ranges_validation_error():
    """O03: Writing LayerBlendingRanges validates composite and channel pair counts."""
    try:
        from psd_tools.api.blend_range import BlendRanges, BlendRangeChannel
        # Try to create invalid structure: composite with 1 pair (should require 2)
        composite = BlendRangeChannel.from_raw([0x00FF])  # only one pair
        ch1 = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        # This should raise ValueError when applying to raw or during validation
        # Since we can't trigger write without full context, test construction guard
        try:
            # Attempt construction that would fail validation
            br = BlendRanges.from_channels(composite, [ch1])
            # If no error, check if apply_to_raw fails
            raw = br.apply_to_raw()
            return {'validation_error_raised': False}
        except ValueError as ve:
            return {'validation_error_raised': True, 'error_type': 'ValueError'}
        except Exception as e:
            return {'validation_error_raised': False, 'other_error': type(e).__name__}
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_blend_range_channel_from_values():
    """O03: from_values creates non-split channels with defaults."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        # from_values(this_layer_black, this_layer_white, underlying_black, underlying_white)
        ch = BlendRangeChannel.from_values(
            this_layer_black=(100, 100),
            this_layer_white=(200, 200),
            underlying_black=(50, 50),
            underlying_white=(250, 250)
        )
        return {
            'this_layer_black': ch.this_layer_black,
            'this_layer_white': ch.this_layer_white,
            'underlying_black': ch.underlying_black,
            'underlying_white': ch.underlying_white,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_blend_range_channel_is_default():
    """O03: is_default() checks default positions correctly."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel
        # Default: (0,255) for all
        default_ch = BlendRangeChannel(
            this_layer_black=(0, 255),
            this_layer_white=(0, 255),
            underlying_black=(0, 255),
            underlying_white=(0, 255)
        )
        # Non-default
        non_default_ch = BlendRangeChannel(
            this_layer_black=(10, 255),
            this_layer_white=(0, 255),
            underlying_black=(0, 255),
            underlying_white=(0, 255)
        )
        return {
            'default_is_default': default_ch.is_default(),
            'non_default_is_default': non_default_ch.is_default(),
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_blend_ranges_iteration():
    """O03: BlendRanges supports indexing (including negative) and iteration on channels only."""
    try:
        from psd_tools.api.blend_range import BlendRangeChannel, BlendRanges
        composite = BlendRangeChannel.default()
        ch1 = BlendRangeChannel.from_raw([0x00FF, 0x8080])
        ch2 = BlendRangeChannel.from_raw([0xFF00, 0x00FF])
        br = BlendRanges.from_channels(composite, [ch1, ch2])
        # Test iteration
        channels_list = list(br)
        # Test indexing
        first = br[0]
        last = br[-1]
        return {
            'len': len(br),
            'iter_len': len(channels_list),
            'first_black': first.this_layer_black,
            'last_black': last.this_layer_black,
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
