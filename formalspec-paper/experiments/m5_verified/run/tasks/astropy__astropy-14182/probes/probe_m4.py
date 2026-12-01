import sys
from io import StringIO

def probe_01_rst_header_rows_unsupported():
    """O01: RST writer rejects unknown header_rows parameter with TypeError"""
    from astropy.io.ascii.rst import RST
    try:
        RST(header_rows=["name", "unit"])
        return False
    except TypeError as e:
        return str(e)

def probe_02_rst_init_signature():
    """O01: RST.__init__ accepts no arguments beyond self"""
    from astropy.io.ascii.rst import RST
    import inspect
    sig = inspect.signature(RST.__init__)
    return list(sig.parameters.keys())

def probe_03_rst_write_basic_table():
    """PRESERVE: Basic RST write without header_rows works and produces expected format"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Capture output
    out = StringIO()
    tbl.write(out, format="ascii.rst")
    return out.getvalue().strip()

def probe_04_fixed_width_header_rows_supported():
    """PRESERVE: fixed_width format already supports header_rows parameter"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # This should work without error
    out = StringIO()
    tbl.write(out, format="ascii.fixed_width", header_rows=["name", "unit"])
    return out.getvalue().strip()[:100]  # First 100 chars to avoid large output

def probe_05_rst_class_hierarchy():
    """PRESERVE: RST inherits from FixedWidth and has expected attributes"""
    from astropy.io.ascii.rst import RST
    return {
        'bases': [b.__name__ for b in RST.__mro__[:3]],
        'header_class': RST.header_class.__name__,
        'data_class': RST.data_class.__name__,
        'format_name': RST._format_name
    }

def probe_06_simple_rst_header_params():
    """PRESERVE: SimpleRSTHeader has expected fixedwidth parameters"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    header = SimpleRSTHeader()
    return {
        'position_line': header.position_line,
        'start_line': header.start_line,
        'position_char': header.position_char
    }

def probe_07_rst_writer_instantiation_via_core():
    """O01: _get_writer fails when passing header_rows to RST constructor"""
    from astropy.io.ascii.core import _get_writer
    from astropy.io.ascii.rst import RST
    
    try:
        _get_writer(RST, header_rows=["name", "unit"])
        return "success"
    except TypeError as e:
        return f"TypeError: {str(e)}"

def probe_08_rst_write_with_header_rows_direct():
    """O01: Direct RST writer instantiation with header_rows fails"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST()
        # Try to simulate what would happen if header_rows were passed
        # We check if the writer has any header_rows handling capability
        attrs = [attr for attr in dir(writer) if 'header' in attr.lower() or 'rows' in attr.lower()]
        return sorted(attrs)
    except Exception as e:
        return f"init_error: {type(e).__name__}"

def probe_09_rst_header_class_attributes():
    """O01: SimpleRSTHeader does not have header_rows handling logic"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    header = SimpleRSTHeader()
    methods = [m for m in dir(header) if not m.startswith('_') and callable(getattr(header, m))]
    return sorted(methods)

def probe_10_rst_write_method_signature():
    """O01: RST.write method signature does not accept header_rows"""
    from astropy.io.ascii.rst import RST
    import inspect
    sig = inspect.signature(RST.write)
    return list(sig.parameters.keys())

def probe_11_rst_get_fixedwidth_params():
    """PRESERVE: SimpleRSTHeader.get_fixedwidth_params works as expected"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    header = SimpleRSTHeader()
    # Test with a simple line
    try:
        result = header.get_fixedwidth_params("==== ======")
        return {
            'has_vals': len(result[0]) > 0 if len(result) > 0 else False,
            'ends_last_none': result[2][-1] is None if len(result) > 2 and result[2] else False
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_rst_format_registration():
    """PRESERVE: RST format is registered in FORMAT_CLASSES"""
    from astropy.io.ascii import core
    from astropy.io.ascii.rst import RST
    return {
        'rst_in_formats': 'rst' in core.FORMAT_CLASSES,
        'rst_class_registered': core.FORMAT_CLASSES.get('rst') == RST
    }

def probe_13_rst_write_output_structure():
    """PRESERVE: RST write produces correct structure (header, separator, data, footer)"""
    from astropy.table import QTable
    import astropy.units as u
    from io import StringIO
    
    tbl = QTable({'a': [1, 2], 'b': [3, 4]})
    
    out = StringIO()
    tbl.write(out, format="ascii.rst")
    lines = out.getvalue().strip().split('\n')
    
    return {
        'line_count': len(lines),
        'first_line_equals': lines[0].startswith('='),
        'second_line_names': 'a' in lines[1] and 'b' in lines[1],
        'third_line_equals': lines[2].startswith('='),
        'last_line_equals': lines[-1].startswith('=')
    }

def probe_14_rst_header_rows_parameter_propagation():
    """O01: header_rows parameter is not filtered/ignored before RST instantiation"""
    from astropy.io.ascii.ui import get_writer
    from astropy.io.ascii.rst import RST
    
    # Check if header_rows would be passed through to RST.__init__
    # We examine the flow by checking what parameters are accepted by core._get_writer
    from astropy.io.ascii.core import _get_writer
    import inspect
    sig = inspect.signature(_get_writer)
    return list(sig.parameters.keys())

def probe_15_rst_writer_inheritance_chain():
    """O01: RST inherits from FixedWidth which may need header_rows support"""
    from astropy.io.ascii.rst import RST
    from astropy.io.ascii.fixedwidth import FixedWidth
    return {
        'is_subclass_of_FixedWidth': issubclass(RST, FixedWidth),
        'FixedWidth_init_sig': list(inspect.signature(FixedWidth.__init__).parameters.keys())
    }

def probe_16_rst_data_class_write_method():
    """PRESERVE: SimpleRSTData.write method exists and is callable"""
    from astropy.io.ascii.rst import SimpleRSTData
    data = SimpleRSTData()
    return callable(getattr(data, 'write', None))

def probe_17_rst_header_class_write_method():
    """PRESERVE: SimpleRSTHeader.write method exists and is callable"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    header = SimpleRSTHeader()
    return callable(getattr(header, 'write', None))

def probe_18_rst_format_description():
    """PRESERVE: RST._description contains expected reStructuredText reference"""
    from astropy.io.ascii.rst import RST
    return RST._description[:50] if RST._description else ""

def probe_19_rst_delimiter_pad_setting():
    """PRESERVE: RST constructor sets delimiter_pad=None and bookend=False"""
    from astropy.io.ascii.rst import RST
    writer = RST()
    return {
        'delimiter_pad': getattr(writer, 'delimiter_pad', 'not_found'),
        'bookend': getattr(writer, 'bookend', 'not_found')
    }

def probe_20_rst_write_method_modifies_lines():
    """PRESERVE: RST.write adds header and footer lines"""
    from astropy.table import QTable
    from io import StringIO
    
    tbl = QTable({'x': [1]})
    
    out = StringIO()
    tbl.write(out, format="ascii.rst")
    lines = out.getvalue().strip().split('\n')
    
    # Original RST writes: [separator, header, separator, data..., separator]
    # Then adds [header_line] + original + [header_line] in write()
    return {
        'original_line_count': len(lines),
        'first_two_equal': lines[0] == lines[1] if len(lines) > 1 else False,
        'last_two_equal': lines[-1] == lines[-2] if len(lines) > 1 else False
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
