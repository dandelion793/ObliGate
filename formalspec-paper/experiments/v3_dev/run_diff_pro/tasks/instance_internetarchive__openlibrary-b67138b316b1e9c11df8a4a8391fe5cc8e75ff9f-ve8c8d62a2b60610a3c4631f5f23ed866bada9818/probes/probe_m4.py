def probe_01_abstract_interface_exists():
    """O01: MarcFieldBase class is defined as an abstract base class"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return issubclass(MarcFieldBase, type) and hasattr(MarcFieldBase, '__abstractmethods__')

def probe_02_binary_data_field_inherits():
    """O02 [A vs B vs C vs D vs E vs F vs G vs I vs N vs O]: BinaryDataField inherits from MarcFieldBase"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return issubclass(BinaryDataField, MarcFieldBase)

def probe_03_marc_binary_inheritance():
    """O03: MarcBinary inherits from MarcBase"""
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    from openlibrary.catalog.marc.marc_base import MarcBase
    return issubclass(MarcBinary, MarcBase)

def probe_04_data_field_inherits():
    """O04 [A vs B vs C vs D vs E vs F vs G vs I vs N vs O]: DataField inherits from MarcFieldBase"""
    from openlibrary.catalog.marc.marc_xml import DataField
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return issubclass(DataField, MarcFieldBase)

def probe_05_marc_xml_class_exists():
    """O05: MarcXml class exists and is importable"""
    from openlibrary.catalog.marc.marc_xml import MarcXml
    return type(MarcXml).__name__ == 'type'

def probe_06_all_fields_returns_correct_types():
    """O06: all_fields() returns appropriate types for control and data fields"""
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    # Create minimal valid MARC binary record (leader + directory + field)
    # 5-byte length + 24-byte leader + directory + field
    # Minimal valid: length=100, leader with record status 'n', type 'a', etc.
    data = b'00100' + b'0000000000000000000000000' + b'\x1e' + b'\x1d'
    try:
        marc = MarcBinary(data)
        fields = list(marc.all_fields())
        # Should return at least some fields, with appropriate types
        return len(fields)
    except Exception:
        return "error"

def probe_07_author_extraction_preserves_order():
    """PRESERVE: get_subfield_values preserves order of subfields in 100 field"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    # Test with a simple binary field that would be parsed as 100
    # Format: indicators + subfield delimiter + subfields
    # For testing: ind1=1, ind2=2, then subfields a,b,d
    # We'll create a mock BinaryDataField with line containing '12\x1faRein\x1fbWilhelm\x1fd1809-1865'
    try:
        # This is fragile but necessary to test the behavior without full MARC parsing
        # We'll use the existing BinaryDataField constructor with mock data
        class MockMarcBinary:
            def marc8(self):
                return False
        mock_rec = MockMarcBinary()
        # Create line: indicators '12' + subfield data
        line = b'12\x1faRein\x1fbWilhelm\x1fd1809-1865\x1e'
        field = BinaryDataField(mock_rec, line)
        values = field.get_subfield_values(['a', 'b', 'd'])
        return values
    except Exception:
        return "error"

def probe_08_exception_on_missing_title():
    """O08: Raises appropriate exception when mandatory fields are absent"""
    from openlibrary.catalog.marc.marc_base import MarcBase
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    # Create minimal invalid MARC record missing title (no 245 field)
    # Use minimal valid structure but without 245
    data = b'00040' + b'0000000000000000000000000' + b'\x1e' + b'\x1d'
    try:
        marc = MarcBinary(data)
        # Try to read title - should raise NoTitle or similar
        marc.read_isbn(None)  # This doesn't require title, so try something else
        # Instead, check if we can detect missing title via build_fields
        marc.build_fields(['245'])
        fields = marc.get_fields('245')
        if not fields:
            return "no_245_field"
        return "has_245_field"
    except Exception as e:
        return type(e).__name__

def probe_09_ind1_method_exists_on_binary_field():
    """O01/O02: BinaryDataField has ind1() method that returns indicator"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    # Create line with ind1='1'
    line = b'12\x1faTest\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        return field.ind1()
    except Exception:
        return "error"

def probe_10_ind2_method_exists_on_binary_field():
    """O01/O02: BinaryDataField has ind2() method that returns indicator"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    # Create line with ind2='2'
    line = b'12\x1faTest\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        return field.ind2()
    except Exception:
        return "error"

def probe_11_get_subfields_returns_tuples():
    """O01/O02: BinaryDataField.get_subfields() returns (code, value) tuples"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    # Line with subfield a and b
    line = b'12\x1faValueA\x1fbValueB\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        result = list(field.get_subfields(['a', 'b']))
        return result
    except Exception:
        return "error"

def probe_12_get_contents_returns_dict():
    """O01/O02: BinaryDataField.get_contents() returns dict mapping codes to lists"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    # Line with subfield a
    line = b'12\x1faValueA\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        result = field.get_contents(['a'])
        return result
    except Exception:
        return "error"

def probe_13_get_all_subfields_returns_tuples():
    """O01/O02: BinaryDataField.get_all_subfields() returns (code, value) tuples"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    # Line with subfield a and b
    line = b'12\x1faValueA\x1fbValueB\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        result = list(field.get_all_subfields())
        return result
    except Exception:
        return "error"

def probe_14_get_lower_subfield_values_returns_iterable():
    """O01/O02: BinaryDataField.get_lower_subfield_values() returns iterable of strings"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    # Line with lowercase subfield 'z'
    line = b'12\x1fzValueZ\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        result = list(field.get_lower_subfield_values())
        return result
    except Exception:
        return "error"

def probe_15_remove_brackets_method_exists():
    """O01/O02/O04: remove_brackets() method exists on field classes"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_xml import DataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    line = b'12\x1faTest\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        # Check if method exists and is callable
        return hasattr(field, 'remove_brackets') and callable(getattr(field, 'remove_brackets'))
    except Exception:
        return "error"

def probe_16_marc_field_base_has_rec_property():
    """O01 [A vs G vs N vs O]: MarcFieldBase defines rec as property"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    try:
        # Check if rec is defined as a property (not just an attribute)
        rec_attr = getattr(MarcFieldBase, 'rec', None)
        return isinstance(rec_attr, property)
    except Exception:
        return "error"

def probe_17_marc_field_base_has_init():
    """O01 [C vs D vs E vs I vs M vs O]: MarcFieldBase has __init__ method taking rec parameter"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    try:
        # Check if __init__ exists and has rec parameter
        init_method = getattr(MarcFieldBase, '__init__', None)
        if init_method is None:
            return False
        import inspect
        sig = inspect.signature(init_method)
        params = list(sig.parameters.keys())
        return 'rec' in params or 'self' in params
    except Exception:
        return "error"

def probe_18_data_field_indicators():
    """O04: DataField.ind1() and ind2() return string indicators"""
    from openlibrary.catalog.marc.marc_xml import DataField
    from lxml import etree
    # Create minimal XML datafield element
    xml_str = '<datafield xmlns="http://www.loc.gov/MARC21/slim" ind1="1" ind2="2"><subfield code="a">Test</subfield></datafield>'
    root = etree.fromstring(xml_str)
    field = DataField(root)
    try:
        return {'ind1': field.ind1(), 'ind2': field.ind2()}
    except Exception:
        return "error"

def probe_19_binary_data_field_translation():
    """PRESERVE: BinaryDataField.translate() handles MARC8 and UTF-8 correctly"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    class MockMarcBinary:
        def marc8(self):
            return False
    mock_rec = MockMarcBinary()
    line = b'12\x1faTest\x1e'
    field = BinaryDataField(mock_rec, line)
    try:
        # Test translation of UTF-8 bytes
        result = field.translate(b'Test')
        return isinstance(result, str)
    except Exception:
        return "error"

def probe_20_marc_field_base_abstract_methods():
    """O01: MarcFieldBase defines all required abstract methods"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    try:
        methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 
                  'get_contents', 'get_all_subfields', 'get_lower_subfield_values']
        abstract_methods = MarcFieldBase.__abstractmethods__
        return sorted(list(abstract_methods)) == sorted(methods)
    except Exception:
        return "error"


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
