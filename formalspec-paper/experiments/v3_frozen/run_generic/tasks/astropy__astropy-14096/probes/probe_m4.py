def probe_01_subclass_property_access():
    """O01: __getattr__ should allow access to properties defined on subclasses when properly defined"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return 42
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_02_subclass_property_missing_attr():
    """O02: __getattr__ should raise AttributeError with actual missing attribute name, not property name"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.random_attr
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        return c.prop
    except AttributeError as e:
        return str(e)


def probe_03_frame_transformation_preserved():
    """PRESERVE: Existing behavior for frame transformations (accessing frame names as attributes) must be preserved"""
    import astropy.coordinates as coord
    
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    # Accessing 'galactic' should transform to galactic frame
    galactic_frame = c.galactic
    return galactic_frame.frame.name


def probe_04_frame_attribute_preserved():
    """PRESERVE: Existing behavior for frame attributes (e.g., accessing 'equinox') must be preserved"""
    import astropy.coordinates as coord
    
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='fk5')
    # FK5 has equinox attribute
    return c.equinox


def probe_05_representation_component_preserved():
    """PRESERVE: Existing behavior for representation components must be preserved"""
    import astropy.coordinates as coord
    
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    # ICRS has ra and dec components
    return (c.ra.value, c.dec.value)


def probe_06_subclass_with_valid_property():
    """O01: Subclass with valid property that accesses existing attribute"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def ra_plus_dec(self):
            return self.ra + self.dec
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    result = c.ra_plus_dec
    return (result.ra.value, result.dec.value)


def probe_07_subclass_property_raises_correct_attr_error():
    """O02: When property accesses non-existent attribute, error message contains that attribute name"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.nonexistent_attribute
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
    except AttributeError as e:
        return str(e)


def probe_08_subclass_property_with_multiple_levels():
    """O02: Property accessing attribute of an attribute that doesn't exist"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.frame.nonexistent_attr
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
    except AttributeError as e:
        return str(e)


def probe_09_subclass_property_with_method_call():
    """O01: Property that calls a method instead of accessing attribute"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.separation(self).arcsec
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_10_subclass_property_with_frame_attr():
    """O01: Property that accesses frame attributes"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def frame_name(self):
            return self.frame.name
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='galactic')
    return c.frame_name


def probe_11_subclass_property_with_info_attr():
    """O01: Property that accesses info attributes"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def info_unit(self):
            return self.info.unit
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.info_unit


def probe_12_subclass_property_error_message_format():
    """O04: Error message format should maintain "'{class}' object has no attribute '{attr}'" pattern"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.missing_attr
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
    except AttributeError as e:
        msg = str(e)
        # Check if it follows the expected pattern
        return {
            'message': msg,
            'has_class_name': "'custom_coord'" in msg,
            'has_attr_name': "'missing_attr'" in msg or "missing_attr" in msg,
            'pattern_match': msg.startswith("'custom_coord' object has no attribute") and "missing_attr" in msg
        }


def probe_13_subclass_property_with_nested_missing():
    """O02: Property accessing nested non-existent attribute"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.frame.data.nonexistent
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
    except AttributeError as e:
        return str(e)


def probe_14_subclass_property_with_valid_and_invalid():
    """O01/O02: Property that works when attribute exists, fails with correct message when it doesn't"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def valid_prop(self):
            return self.ra
        
        @property
        def invalid_prop(self):
            return self.nonexistent_attr
    
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    valid_result = c.valid_prop.value
    try:
        c.invalid_prop
        return {'valid': valid_result, 'invalid_error': None}
    except AttributeError as e:
        return {'valid': valid_result, 'invalid_error': str(e)}


def probe_15_subclass_property_with_different_frames():
    """O03: Frame transformation behavior preserved across different frames"""
    import astropy.coordinates as coord
    
    c_icrs = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    c_fk5 = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='fk5')
    
    # Both should support frame transformations
    return {
        'icrs_to_galactic': c_icrs.galactic.frame.name,
        'fk5_to_icrs': c_fk5.icrs.frame.name
    }


def probe_16_subclass_property_with_equinox_preserved():
    """PRESERVE: Equinox access behavior preserved for frames that have it"""
    import astropy.coordinates as coord
    
    c_fk5 = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='fk5')
    c_fk4 = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='fk4')
    
    return {
        'fk5_equinox': c_fk5.equinox,
        'fk4_equinox': c_fk4.equinox
    }


def probe_17_subclass_property_with_distance():
    """O01: Property accessing distance attribute"""
    import astropy.coordinates as coord
    
    class custom_coord(coord.SkyCoord):
        @property
        def distance_in_pc(self):
            return self.distance.pc if hasattr(self, 'distance') else None
    
    # Create with distance
    c = custom_coord('00h42m30s', '+41d12m00s', distance=10*u.pc, frame='icrs')
    return c.distance_in_pc


def probe_18_subclass_property_error_message_consistency():
    """O04: Error message consistency - same format for direct vs property access"""
    import astropy.coordinates as coord
    
    # Direct access error
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.nonexistent_direct
        direct_error = None
    except AttributeError as e:
        direct_error = str(e)
    
    # Property access error
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.nonexistent_in_prop
    
    c_custom = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c_custom.prop
        prop_error = None
    except AttributeError as e:
        prop_error = str(e)
    
    return {
        'direct_error': direct_error,
        'prop_error': prop_error,
        'both_have_class': (direct_error and "'SkyCoord'" in direct_error) and (prop_error and "'custom_coord'" in prop_error),
        'both_have_attr': (direct_error and "nonexistent_direct" in direct_error) and (prop_error and "nonexistent_in_prop" in prop_error)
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
