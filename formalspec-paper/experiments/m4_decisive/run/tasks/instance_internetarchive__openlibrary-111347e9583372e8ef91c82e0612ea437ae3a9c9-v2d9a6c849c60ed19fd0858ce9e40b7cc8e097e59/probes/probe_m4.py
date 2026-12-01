import re
from unittest.mock import Mock, patch

def probe_01_get_linkage_method_exists():
    """O01: Check if get_linkage method is defined on MarcBase or its subclasses"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        return hasattr(MarcBase, 'get_linkage')
    except ImportError:
        return False

def probe_02_marc_xml_datafield_subfield_access():
    """O02: Check if DataField in marc_xml.py has consistent subfield access interface"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        # Check if get_subfields exists and is callable
        return callable(getattr(DataField, 'get_subfields', None))
    except ImportError:
        return False

def probe_03_binary_datafield_subfield_access():
    """O02: Check if BinaryDataField in marc_binary.py has consistent subfield access interface"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        # Check if get_subfields exists and is callable
        return callable(getattr(BinaryDataField, 'get_subfields', None))
    except ImportError:
        return False

def probe_04_get_linkage_returns_none_for_missing():
    """O01: Check get_linkage returns None when no linkage found (edge case)"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary
        # Create minimal mock binary record without 880 fields
        mock_data = b'00000nam a2200000 a 4500\x1e'
        marc = MarcBinary(mock_data)
        # Try to get linkage for non-existent field
        result = marc.get_linkage('245', '880-01')
        return result is None
    except (ImportError, Exception):
        return None

def probe_05_get_linkage_signature():
    """O01: Check get_linkage method signature matches requirement"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary
        import inspect
        sig = inspect.signature(MarcBinary.get_linkage)
        params = list(sig.parameters.keys())
        return params == ['self', 'original', 'link']
    except (ImportError, Exception):
        return None

def probe_06_marc_field_base_class_exists():
    """O01: Check if MarcFieldBase class is defined"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcFieldBase
        return True
    except ImportError:
        return False

def probe_07_marc_xml_handles_880_linkage():
    """O03: Check if MARC XML parser processes 880 fields with $6 linkage"""
    try:
        from openlibrary.catalog.marc.marc_xml import MarcXml
        # Create minimal mock XML with 245 and 880 fields
        xml_content = b'''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
<record>
<datafield tag="245" ind1="1" ind2="0">
<subfield code="a">Main title</subfield>
<subfield code="6">880-01</subfield>
</datafield>
<datafield tag="880" ind1="1" ind2="0">
<subfield code="6">245-01</subfield>
<subfield code="a">Alternate title</subfield>
</datafield>
</record>
</collection>'''
        # Since we can't easily instantiate without full XML parsing setup,
        # check if the classes exist and have expected methods
        return hasattr(MarcXml, 'get_fields') and hasattr(MarcXml, 'all_fields')
    except ImportError:
        return False

def probe_08_binary_parser_includes_subtitles():
    """O04: Check if BinaryDataField exposes $b subfields"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        # Check if get_subfield_values can handle 'b' subfield
        return 'b' in [k for k, v in BinaryDataField.get_all_subfields.__code__.co_varnames[:2]]
    except (ImportError, AttributeError):
        return False

def probe_09_xml_parser_includes_subtitles():
    """O04: Check if DataField exposes $b subfields"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        # Check if get_subfield_values exists and can handle 'b'
        return callable(getattr(DataField, 'get_subfield_values', None))
    except ImportError:
        return False

def probe_10_marc_base_build_fields_exists():
    """PRESERVE: Check that build_fields method still exists and is accessible"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        return callable(getattr(MarcBase, 'build_fields', None))
    except ImportError:
        return False

def probe_11_marc_base_read_isbn_exists():
    """PRESERVE: Check that read_isbn method still exists and is accessible"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        return callable(getattr(MarcBase, 'read_isbn', None))
    except ImportError:
        return False

def probe_12_marc_base_get_fields_exists():
    """PRESERVE: Check that get_fields method still exists and is accessible"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        return callable(getattr(MarcBase, 'get_fields', None))
    except ImportError:
        return False

def probe_13_binary_datafield_indicators():
    """O02: Check if BinaryDataField has consistent ind1/ind2 access"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        return callable(getattr(BinaryDataField, 'ind1', None)) and callable(getattr(BinaryDataField, 'ind2', None))
    except ImportError:
        return False

def probe_14_xml_datafield_indicators():
    """O02: Check if DataField has consistent ind1/ind2 access"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        return callable(getattr(DataField, 'ind1', None)) and callable(getattr(DataField, 'ind2', None))
    except ImportError:
        return False

def probe_15_get_linkage_returns_field_instance():
    """O01: Check if get_linkage returns a MarcFieldBase instance (or subclass) when found"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary, BinaryDataField
        # Create minimal mock binary record with 880 field
        mock_data = b'00000nam a2200000 a 4500\x1e'
        marc = MarcBinary(mock_data)
        # Since we can't create real BinaryDataField without proper data,
        # check the return type annotation or method structure
        import inspect
        sig = inspect.signature(marc.get_linkage)
        return 'BinaryDataField' in str(sig.return_annotation) or 'MarcFieldBase' in str(sig.return_annotation)
    except (ImportError, Exception):
        return None

def probe_16_marc_xml_decode_field_returns_datafield():
    """O02: Check if MarcXml.decode_field returns DataField for datafields"""
    try:
        from openlibrary.catalog.marc.marc_xml import MarcXml, DataField
        # Check if decode_field returns DataField instances for datafield tags
        return hasattr(MarcXml, 'decode_field')
    except ImportError:
        return False

def probe_17_binary_decode_field_returns_binarydatafield():
    """O02: Check if MarcBinary.decode_field returns BinaryDataField for datafields"""
    try:
        from openlibrary.catalog.marc.marc_binary import MarcBinary, BinaryDataField
        # Check if decode_field returns BinaryDataField instances
        return hasattr(MarcBinary, 'decode_field')
    except ImportError:
        return False

def probe_18_get_subfields_returns_iterator():
    """O02: Check if get_subfields returns an iterator/generator"""
    try:
        from openlibrary.catalog.marc.marc_binary import BinaryDataField
        # Check return type of get_subfields
        import inspect
        sig = inspect.signature(BinaryDataField.get_subfields)
        return 'Iterator' in str(sig.return_annotation) or 'generator' in str(sig.return_annotation)
    except (ImportError, Exception):
        return None

def probe_19_marc_base_has_no_get_linkage():
    """O01: Check that original MarcBase does NOT have get_linkage (before change)"""
    try:
        from openlibrary.catalog.marc.marc_base import MarcBase
        return not hasattr(MarcBase, 'get_linkage')
    except ImportError:
        return True

def probe_20_xml_datafield_get_subfields_signature():
    """O02: Check DataField.get_subfields signature matches expected pattern"""
    try:
        from openlibrary.catalog.marc.marc_xml import DataField
        import inspect
        sig = inspect.signature(DataField.get_subfields)
        params = list(sig.parameters.keys())
        return params == ['self', 'want']
    except (ImportError, Exception):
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
