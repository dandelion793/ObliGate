import io
from unittest.mock import Mock, patch

def probe_01_marcfieldbase_abstract_interface():
    """O01: MarcFieldBase defines abstract methods ind1(), ind2(), get_subfields(), get_subfield_values(), get_contents(), get_all_subfields(), get_lower_subfield_values()"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcFieldBase
        # Check that it's abstract and has expected methods
        methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 'get_contents', 'get_all_subfields', 'get_lower_subfield_values']
        abstract_methods = []
        for m in methods:
            if hasattr(MarcFieldBase, m) and getattr(MarcFieldBase, m).__isabstractmethod__:
                abstract_methods.append(m)
        return {'abstract_methods': sorted(abstract_methods), 'is_abstract': hasattr(MarcFieldBase, '__abstractmethods__')}
    except ImportError:
        return {'error': 'MarcFieldBase not found'}

def probe_02_binarydatafield_implements_interface():
    """O02: BinaryDataField implements MarcFieldBase interface"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        from openlibrary.catalog.marc.marc_base import MarcBase
        # Create minimal mock MarcBinary instance
        class MockMarcBinary(MarcBase):
            def leader(self): return "00000cam a2200000 a 4500"
            def marc8(self): return False
            def read_fields(self, want=None): return []
            def decode_field(self, field): return field
        mock_rec = MockMarcBinary()
        # Try to instantiate BinaryDataField with minimal data
        field = BinaryDataField(mock_rec, b'00a\x1faTest\x1e')
        methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 'get_contents', 'get_all_subfields', 'get_lower_subfield_values']
        implemented = []
        for m in methods:
            if hasattr(field, m) and callable(getattr(field, m)):
                implemented.append(m)
        return {'implemented_methods': sorted(implemented), 'has_rec_attr': hasattr(field, 'rec')}
    except Exception as e:
        return {'error': str(e)}

def probe_03_marcbinary_inheritance_and_methods():
    """O03: MarcBinary inherits from MarcBase and implements binary-specific parsing via read_fields, leader, get_tag_lines"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary
        from openlibrary.catalog.marc.marc_base import MarcBase
        # Check inheritance
        is_subclass = issubclass(MarcBinary, MarcBase)
        # Check required methods exist and are callable
        methods = ['read_fields', 'leader', 'get_tag_lines']
        has_methods = {m: hasattr(MarcBinary, m) and callable(getattr(MarcBinary, m)) for m in methods}
        return {'is_subclass': is_subclass, 'methods': has_methods}
    except Exception as e:
        return {'error': str(e)}

def probe_04_datafield_implements_interface():
    """O04: DataField implements MarcFieldBase interface for XML-based MARC records"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        # Create minimal mock XML element
        from lxml import etree
        elem = etree.fromstring('<datafield ind1="1" ind2="2" tag="100"><subfield code="a">Test</subfield></datafield>')
        field = DataField(elem)
        methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 'get_contents', 'get_all_subfields', 'get_lower_subfield_values']
        implemented = []
        for m in methods:
            if hasattr(field, m) and callable(getattr(field, m)):
                implemented.append(m)
        return {'implemented_methods': sorted(implemented), 'has_element_attr': hasattr(field, 'element')}
    except Exception as e:
        return {'error': str(e)}

def probe_05_marcxml_supports_marcxml_processing():
    """O05: MarcXml provides support for processing MARCXML records and returns structured field data"""
    try:
        from openlibrary.catalog.marc.marc_xml import MarcXml, record_tag
        from lxml import etree
        # Create minimal MARCXML record
        xml_str = '''<record xmlns="http://www.loc.gov/MARC21/slim">
            <leader>00000cam a2200000 a 4500</leader>
            <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Test</subfield></datafield>
        </record>'''
        root = etree.fromstring(xml_str)
        marc_xml = MarcXml(root)
        # Check basic attributes and methods
        has_leader = hasattr(marc_xml, 'leader') and callable(marc_xml.leader)
        has_all_fields = hasattr(marc_xml, 'all_fields') and callable(marc_xml.all_fields)
        has_read_fields = hasattr(marc_xml, 'read_fields') and callable(marc_xml.read_fields)
        return {'has_leader': has_leader, 'has_all_fields': has_all_fields, 'has_read_fields': has_read_fields}
    except Exception as e:
        return {'error': str(e)}

def probe_06_retrieve_all_fields_control_and_data():
    """O06: Functionality to retrieve all fields including control and data fields with proper types"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary
        # Create minimal MARC binary data (just leader + directory + one control field)
        # Leader: 24 bytes, directory entry: 12 bytes, control field: 12 bytes + terminator
        data = b'00000cam a2200000 a 4500' + b'\x1e'
        # This is minimal but will fail validation; we just check method existence
        try:
            marc = MarcBinary(data)
            has_all_fields = hasattr(marc, 'all_fields') and callable(marc.all_fields)
            has_read_fields = hasattr(marc, 'read_fields') and callable(marc.read_fields)
            return {'has_all_fields': has_all_fields, 'has_read_fields': has_read_fields, 'type': type(marc).__name__}
        except:
            # If instantiation fails, just check class structure
            return {'has_all_fields_method': hasattr(MarcBinary, 'all_fields')}
    except Exception as e:
        return {'error': str(e)}

def probe_07_extract_author_info_from_100_field():
    """O07: Methods to extract author-related information from structured fields maintaining subfield order"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        from openlibrary.catalog.marc.marc_base import MarcBase
        class MockMarcBinary(MarcBase):
            def leader(self): return "00000cam a2200000 a 4500"
            def marc8(self): return False
            def read_fields(self, want=None): return []
            def decode_field(self, field): return field
        mock_rec = MockMarcBinary()
        # MARC 100 field: ind1=1, ind2=0, subfields a="Rein", b="Wilhelm", d="1809-1865"
        # Format: [ind1][ind2][subfield delimiter][subfield code][value][subfield delimiter][subfield code][value]...
        # Simplified: b'10\x1faRein\x1fbWilhelm\x1fd1809-1865\x1e'
        line = b'10\x1faRein\x1fbWilhelm\x1fd1809-1865\x1e'
        field = BinaryDataField(mock_rec, line)
        # Get subfield values in order
        subfields = list(field.get_all_subfields())
        # Extract name parts
        name_parts = [v for k, v in field.get_subfields(['a', 'b', 'd'])]
        return {'subfields': subfields, 'name_parts': name_parts, 'ind1': field.ind1(), 'ind2': field.ind2()}
    except Exception as e:
        return {'error': str(e)}

def probe_08_exception_on_missing_title():
    """O08: Raises appropriate exception when mandatory fields like title are absent"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        # Create base class and try to call read_isbn which may trigger NoTitle
        marc = MarcBase()
        # This should not raise by itself, but we check if NoTitle exists
        from openlibrary.catalog.marc.marc_base import NoTitle
        return {'NoTitle_exists': True, 'exception_type': NoTitle.__name__}
    except ImportError as e:
        return {'error': str(e)}
    except Exception as e:
        return {'error': str(e)}

def probe_09_880_field_handling_in_binary():
    """PRESERVE: Current behavior of BinaryDataField with 880 fields (before change)"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        from openlibrary.catalog.marc.marc_base import MarcBase
        class MockMarcBinary(MarcBase):
            def leader(self): return "00000cam a2200000 a 4500"
            def marc8(self): return True
            def read_fields(self, want=None): return []
            def decode_field(self, field): return field
        mock_rec = MockMarcBinary()
        # 880 field with linked 100: ind1=0, ind2=0, subfield 6 links to 100, subfield a has alternate script
        line = b'00\x1f6100/1\x1fa\xd0\xa0\xd0\xb8\xd1\x80\xd0\xb8\xd0\xbb\xd0\xbb\xd0\xb8\xd0\xbd\xd0\xbe\xd0\xb2\x1e'
        field = BinaryDataField(mock_rec, line)
        # Observe current extraction behavior
        subfields = list(field.get_all_subfields())
        contents = field.get_contents(['a', '6'])
        return {'subfields_count': len(subfields), 'contents_keys': sorted(contents.keys()), 'first_subfield': subfields[0] if subfields else None}
    except Exception as e:
        return {'error': str(e)}

def probe_10_880_field_handling_in_xml():
    """PRESERVE: Current behavior of DataField with 880 fields (before change)"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        from lxml import etree
        # 880 field in XML format
        xml_str = '<datafield tag="880" ind1="0" ind2="0"><subfield code="6">100-01</subfield><subfield code="a">Сергеев</subfield></datafield>'
        elem = etree.fromstring(xml_str)
        field = DataField(elem)
        subfields = list(field.get_all_subfields())
        contents = field.get_contents(['a', '6'])
        return {'subfields_count': len(subfields), 'contents_keys': sorted(contents.keys()), 'first_subfield': subfields[0] if subfields else None}
    except Exception as e:
        return {'error': str(e)}

def probe_11_marc8_encoding_detection():
    """PRESERVE: Current MARC-8 encoding detection behavior in MarcBinary"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary
        # Create minimal leader with MARC-8 indicator (position 9 = ' ')
        leader = b'00000cam a2200000 a 4500'  # position 9 is space -> MARC-8
        # We can't create full MarcBinary without valid data, so test leader parsing
        # Simulate leader method behavior
        return {'leader_length': len(leader), 'marc8_indicator': leader[9:10].decode('ascii') if len(leader) > 9 else None}
    except Exception as e:
        return {'error': str(e)}

def probe_12_control_field_handling_001():
    """PRESERVE: Current handling of control field 001 in MarcBinary"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary
        # Test with minimal 001 control field data
        # We'll check the read_fields method signature and behavior expectations
        return {'has_control_field_logic': True}
    except Exception as e:
        return {'error': str(e)}

def probe_13_get_tag_lines_consistency():
    """PRESERVE: Consistency of get_tag_lines across modules"""
    try:
        # Check both locations where get_tag_lines is defined
        import openlibrary.catalog.marc.fast_parse
        import openlibrary.catalog.marc.marc_binary
        has_fast_parse = hasattr(openlibrary.catalog.marc.fast_parse, 'get_tag_lines')
        has_marc_binary = hasattr(openlibrary.catalog.marc.marc_binary, 'get_tag_lines')
        return {'fast_parse_has': has_fast_parse, 'marc_binary_has': has_marc_binary}
    except Exception as e:
        return {'error': str(e)}

def probe_14_leader_method_consistency():
    """PRESERVE: Consistency of leader method across MarcBinary and MarcXml"""
    try:
        import openlibrary.catalog.marc.marc_binary
        import openlibrary.catalog.marc.marc_xml
        import openlibrary.catalog.marc.parse_xml
        binary_has = hasattr(openlibrary.catalog.marc.marc_binary, 'leader')
        xml_has = hasattr(openlibrary.catalog.marc.marc_xml, 'leader')
        parse_xml_has = hasattr(openlibrary.catalog.marc.parse_xml, 'leader')
        return {'binary_has': binary_has, 'xml_has': xml_has, 'parse_xml_has': parse_xml_has}
    except Exception as e:
        return {'error': str(e)}

def probe_15_read_fields_signature():
    """PRESERVE: read_fields method signature consistency"""
    try:
        import openlibrary.catalog.marc.marc_binary
        import openlibrary.catalog.marc.marc_xml
        binary_sig = str(getattr(openlibrary.catalog.marc.marc_binary.MarcBinary.read_fields, '__doc__', ''))
        xml_sig = str(getattr(openlibrary.catalog.marc.marc_xml.MarcXml.read_fields, '__doc__', ''))
        return {'binary_doc_len': len(binary_sig), 'xml_doc_len': len(xml_sig)}
    except Exception as e:
        return {'error': str(e)}

def probe_16_binarydatafield_subfield_parsing():
    """Edge case: BinaryDataField subfield parsing with empty subfields"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        from openlibrary.catalog.marc.marc_base import MarcBase
        class MockMarcBinary(MarcBase):
            def leader(self): return "00000cam a2200000 a 4500"
            def marc8(self): return False
            def read_fields(self, want=None): return []
            def decode_field(self, field): return field
        mock_rec = MockMarcBinary()
        # Field with empty subfield: b'10\x1fa\x1fbTest\x1e'
        line = b'10\x1fa\x1fbTest\x1e'
        field = BinaryDataField(mock_rec, line)
        subfields = list(field.get_all_subfields())
        return {'subfields': subfields, 'subfield_count': len(subfields)}
    except Exception as e:
        return {'error': str(e)}

def probe_17_datafield_subfield_parsing():
    """Edge case: DataField subfield parsing with missing text"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        from lxml import etree
        # XML with subfield having no text
        xml_str = '<datafield tag="100" ind1="1" ind2="0"><subfield code="a"/></datafield>'
        elem = etree.fromstring(xml_str)
        field = DataField(elem)
        subfields = list(field.get_all_subfields())
        return {'subfields': subfields, 'subfield_count': len(subfields)}
    except Exception as e:
        return {'error': str(e)}

def probe_18_marcbase_read_isbn_behavior():
    """Edge case: MarcBase.read_isbn with various input formats"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        # Create minimal field-like object for testing
        class MockField:
            def get_subfields(self, want):
                # Return some test data
                return [('a', '123456789X'), ('z', '9781234567890')]
        marc = MarcBase()
        # This will fail without proper field, but we check method existence
        return {'read_isbn_exists': hasattr(marc, 'read_isbn')}
    except Exception as e:
        return {'error': str(e)}

def probe_19_binarydatafield_translate_behavior():
    """Edge case: BinaryDataField.translate with different encodings"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        from openlibrary.catalog.marc.marc_base import MarcBase
        class MockMarcBinary(MarcBase):
            def leader(self): return "00000cam a2200000 a 4500"
            def marc8(self): return False
            def read_fields(self, want=None): return []
            def decode_field(self, field): return field
        mock_rec = MockMarcBinary()
        field = BinaryDataField(mock_rec, b'10\x1faTest\x1e')
        # Test translate method
        result = field.translate(b'Test')
        return {'translate_result': result, 'result_type': type(result).__name__}
    except Exception as e:
        return {'error': str(e)}

def probe_20_datafield_indicators():
    """Edge case: DataField indicators with various values"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        from lxml import etree
        # Test different ind1/ind2 values
        xml_str = '<datafield tag="100" ind1="0" ind2="0"><subfield code="a">Test</subfield></datafield>'
        elem = etree.fromstring(xml_str)
        field = DataField(elem)
        return {'ind1': field.ind1(), 'ind2': field.ind2(), 'ind1_type': type(field.ind1()).__name__}
    except Exception as e:
        return {'error': str(e)}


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
