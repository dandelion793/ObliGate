import os
import json
from lxml import etree

# We'll use the test data paths and MARC parsing functions as they exist in the unchanged code
# All probes will use only public interfaces that exist in the current codebase


def probe_01_s_n_dot_bracketed():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing [s.n.] in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with [s.n.] in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">[s.n.]</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_02_s_n_dot_unbracketed():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n. (without brackets) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n. in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">s.n.</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_03_s_n_dot_with_comma():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n., (with trailing comma) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n., in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">s.n.,</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_04_s_n_dot_with_brackets_and_comma():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing [s.n.,] (bracketed with trailing comma) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with [s.n.,] in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">[s.n.,]</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_05_s_n_dot_mixed_case():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing S.N. (uppercase) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with S.N. in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">S.N.</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_06_s_n_dot_with_spaces():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing " s.n. " (with surrounding spaces) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with " s.n. " in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b"> s.n. </subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_07_s_n_dot_in_264_field():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n. in 264$b field (newer MARC standard).
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n. in 264$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2=" ">
            <subfield code="b">s.n.</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_08_s_n_dot_multiple_publishers():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing multiple publishers including s.n. in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with multiple publishers including s.n.
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">Oxford University Press</subfield>
            <subfield code="b">s.n.</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_09_s_n_dot_already_bracketed():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing [s.n.] already in 260$b field to ensure no duplication.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with [s.n.] in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">[s.n.]</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_10_s_n_dot_with_trailing_period():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n.. (double period) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n.. in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">s.n..</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_11_s_n_dot_in_middle_of_string():
    """PRESERVE: Ensure non-s.n. publishers are not affected by the change.
    Test with XML input containing "s.n." as part of a larger publisher name.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with "s.n." as part of larger name
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">Smith & s.n. Publishing Co.</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_12_s_n_dot_with_other_punctuation():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n.; (semicolon) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n.; in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">s.n.;</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_13_s_n_dot_with_brackets_and_space():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing [ s.n. ] (bracketed with spaces) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with [ s.n. ] in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">[ s.n. ]</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_14_s_n_dot_empty_publisher():
    """PRESERVE: Ensure empty publisher fields are handled correctly.
    Test with XML input containing empty 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with empty 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b"></subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_15_s_n_dot_no_publisher_field():
    """PRESERVE: Ensure records without publisher fields are handled correctly.
    Test with XML input containing no 260 or 264 fields.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with no publisher fields
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="245" ind1=" " ind2=" ">
            <subfield code="a">Test Title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_16_s_n_dot_260_and_264_both_present():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n. in both 260$b and 264$b fields.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n. in both 260$b and 264$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">s.n.</subfield>
        </datafield>
        <datafield tag="264" ind1=" " ind2=" ">
            <subfield code="b">Oxford University Press</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_17_s_n_dot_with_bracketed_place():
    """PRESERVE: Ensure publication places with brackets are not affected.
    Test with XML input containing [England] in 260$a field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with [England] in 260$a
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">Oxford [England]</subfield>
            <subfield code="b">s.n.</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return {
        'publishers': edition.get('publishers', []),
        'publish_places': edition.get('publish_places', [])
    }


def probe_18_s_n_dot_case_variations():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with various case variations: S.N., s.n., S.n., s.N.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Test different case variations
    cases = ['S.N.', 's.n.', 'S.n.', 's.N.']
    results = []
    
    for case in cases:
        xml_content = f'''<record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="260" ind1=" " ind2=" ">
                <subfield code="b">{case}</subfield>
            </datafield>
        </record>'''
        root = etree.fromstring(xml_content)
        rec = MarcXml(root)
        edition = read_edition(rec)
        results.append(edition.get('publishers', []))
    
    return results


def probe_19_s_n_dot_with_extra_dots():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing s.n... (triple dot) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with s.n... in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">s.n...</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_20_s_n_dot_with_brackets_and_comma_no_period():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with XML input containing [s.n.,] (bracketed with comma but no period) in 260$b field.
    """
    from openlibrary.catalog.marc.parse import read_edition
    from openlibrary.catalog.marc.marc_xml import MarcXml
    
    # Create minimal MARC XML with [s.n.,] in 260$b
    xml_content = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="b">[s.n.,]</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml_content)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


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
