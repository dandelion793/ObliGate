import astropy.coordinates as coord


def probe_01_property_access_works():
    """O01: Subclass property should be accessible and execute normally when defined properly."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return 42

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_02_missing_attr_in_property():
    """O02: When property accesses missing attr, error message should name the missing attr, not the property."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.random_attr

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
        return "no_error"
    except AttributeError as e:
        return str(e)


def probe_03_frame_transform_still_works():
    """PRESERVE: Frame transformation access (e.g., 'galactic') must still work."""
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    gal = c.galactic
    return gal.frame.name


def probe_04_frame_attribute_still_works():
    """PRESERVE: Frame attributes like 'equinox' must still work."""
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='fk5')
    return hasattr(c, 'equinox')


def probe_05_private_attr_access_fails_gracefully():
    """PRESERVE: Access to private attributes (starting with _) should still raise standard error."""
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        _ = c._private_attr
        return "no_error"
    except AttributeError as e:
        return str(e)


def probe_06_property_with_internal_exception():
    """O02 [A vs B vs C vs D]: Property that raises AttributeError internally should show real attr name."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            raise AttributeError("custom message")

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
        return "no_error"
    except AttributeError as e:
        return str(e)


def probe_07_non_property_descriptor():
    """O01 [B vs C vs D]: Non-property descriptor (e.g., classmethod) should not be invoked by __getattr__."""
    class custom_coord(coord.SkyCoord):
        @classmethod
        def cls_method(cls):
            return "cls"

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        return c.cls_method
    except AttributeError as e:
        return str(e)


def probe_08_property_on_base_class():
    """O01 [A vs B vs C vs D]: Property defined on base class (not subclass) should still work."""
    class custom_coord(coord.SkyCoord):
        pass

    # Add property to base class dynamically for test (but we can't modify SkyCoord)
    # Instead, test that accessing a known SkyCoord property works
    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    # SkyCoord has 'ra' and 'dec' as properties in some frames
    # Use frame that has ra/dec to avoid transform path
    try:
        ra_val = c.ra
        return type(ra_val).__name__
    except AttributeError:
        return "ra_missing"


def probe_09_double_underscore_attr():
    """PRESERVE: Double-underscore attrs (like __len__) should not trigger custom logic."""
    c = coord.SkyCoord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        _ = c.__nonexistent__
        return "no_error"
    except AttributeError as e:
        return str(e)


def probe_10_property_returns_none():
    """O01 [A vs B vs C vs D]: Property that returns None should not cause issues."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return None

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_11_property_raises_other_exception():
    """O02 [A vs B vs C vs D]: Property that raises non-AttributeError should propagate correctly."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            raise ValueError("intentional")

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
        return "no_error"
    except ValueError as e:
        return f"ValueError: {str(e)}"
    except AttributeError as e:
        return f"AttributeError: {str(e)}"


def probe_12_property_with_valid_attr_access():
    """O01 [A vs B vs C vs D]: Property that accesses valid attribute should work."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.frame.name

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_13_missing_attr_in_nested_property():
    """O02 [A vs B vs C vs D]: Deeply nested missing attr should still report correct name."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.some_obj.random_attr

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
        return "no_error"
    except AttributeError as e:
        return str(e)


def probe_14_property_on_mro_but_not_instance():
    """O01 [B vs C vs D]: Property exists in MRO but not on instance — should still invoke."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return "from_class"

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_15_underscore_prefixed_property():
    """O01 [D]: Underscore-prefixed property should be handled if patch D's condition applies."""
    class custom_coord(coord.SkyCoord):
        @property
        def _prop(self):
            return self.random_attr

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        return c._prop
    except AttributeError as e:
        return str(e)


def probe_16_property_with_fset():
    """O01 [A vs B vs C vs D]: Property with setter only (no getter) should not break."""
    class custom_coord(coord.SkyCoord):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._value = None

        @property
        def prop(self):
            return self._value

        @prop.setter
        def prop(self, value):
            self._value = value

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return c.prop


def probe_17_frame_name_collision():
    """O03 [A vs B vs C vs D]: Property name that matches a frame name should not interfere with transforms."""
    class custom_coord(coord.SkyCoord):
        @property
        def icrs(self):
            return "custom_icrs"

    c = custom_coord('00h42m30s', '+41d12m00s', frame='fk5')
    # This should NOT trigger transform_to('icrs') but access property
    # But per requirement O03, frame transforms must be preserved, so property access should win here
    # or at least not break transform logic
    try:
        result = c.icrs
        return type(result).__name__ if hasattr(result, '__class__') else str(result)
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_18_property_access_via_getattr():
    """O01 [A vs B vs C vs D]: getattr should behave consistently with dot access."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return 123

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    return getattr(c, 'prop', 'missing')


def probe_19_property_with_complex_expression():
    """O02 [A vs B vs C vs D]: Property with complex expression containing multiple attr accesses."""
    class custom_coord(coord.SkyCoord):
        @property
        def prop(self):
            return self.frame.data.lon.random_attr

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        c.prop
        return "no_error"
    except AttributeError as e:
        return str(e)


def probe_20_subclass_without_property():
    """PRESERVE: Normal subclass without custom properties should behave identically."""
    class custom_coord(coord.SkyCoord):
        pass

    c = custom_coord('00h42m30s', '+41d12m00s', frame='icrs')
    try:
        # Try accessing something that doesn't exist
        _ = c.nonexistent_attr
        return "no_error"
    except AttributeError as e:
        return str(e)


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
