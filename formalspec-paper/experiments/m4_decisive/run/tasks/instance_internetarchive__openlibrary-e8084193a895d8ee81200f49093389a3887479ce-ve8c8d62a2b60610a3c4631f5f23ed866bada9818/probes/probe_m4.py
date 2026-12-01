import json
import os
from lxml import etree

from openlibrary.catalog.marc.parse import read_edition
from openlibrary.catalog.marc.marc_binary import MarcBinary
from openlibrary.catalog.marc.marc_xml import MarcXml


def probe_01_s_n_in_260_a():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 260 field containing s.n. in subfield a."""
    # MARC XML with 260 $a = s.n.
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">s.n.</subfield>
            <subfield code="c">1980</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_02_s_n_in_264_b():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 264 field containing s.n. in subfield b."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="b">s.n.</subfield>
            <subfield code="c">2010</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_03_s_n_already_bracketed_in_260_a():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 260 $a already containing [s.n.]."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">[s.n.]</subfield>
            <subfield code="c">1995</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_04_s_n_already_bracketed_in_264_b():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 264 $b already containing [s.n.]."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="b">[s.n.]</subfield>
            <subfield code="c">2020</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_05_s_n_with_extra_whitespace_in_260_a():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 260 $a containing s.n. with surrounding whitespace."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">  s.n.  </subfield>
            <subfield code="c">2005</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_06_s_n_with_extra_whitespace_in_264_b():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 264 $b containing s.n. with surrounding whitespace."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="b">  s.n.  </subfield>
            <subfield code="c">2015</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_07_s_n_mixed_case_in_260_a():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 260 $a containing mixed-case variant (S.N., s.N., etc.)."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">S.N.</subfield>
            <subfield code="c">1975</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_08_s_n_mixed_case_in_264_b():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 264 $b containing mixed-case variant (S.N., s.N., etc.)."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="b">s.N.</subfield>
            <subfield code="c">1985</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_09_s_n_in_both_260_and_264():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with both 260 and 264 containing s.n. — should produce only one [s.n.] or handle duplicates?"""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">s.n.</subfield>
            <subfield code="c">1990</subfield>
        </datafield>
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="b">s.n.</subfield>
            <subfield code="c">2000</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_10_s_n_with_trailing_dot_variation():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with s.n (no trailing dot) — should it be normalized?"""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">s.n</subfield>
            <subfield code="c">2001</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_11_s_n_in_260_a_with_other_publisher():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 260 $a containing s.n. alongside other publishers (e.g., "s.n. ; Other Pub")."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">s.n. ; Other Publisher</subfield>
            <subfield code="c">2012</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_12_s_n_in_264_b_with_other_publisher():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 264 $b containing s.n. alongside other publishers (e.g., "s.n. ; Other Pub")."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="b">s.n. ; Another Publisher</subfield>
            <subfield code="c">2018</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_13_no_publisher_field():
    """PRESERVE: Behavior when no 260 or 264 publisher subfield is present — should not crash or inject [s.n.]."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_14_publisher_not_s_n():
    """PRESERVE: Behavior when publisher is non-s.n. value — should remain unchanged (no bracketing)."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">Oxford University Press</subfield>
            <subfield code="c">2022</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_15_empty_publisher_subfield():
    """PRESERVE: Behavior when publisher subfield is empty — should not result in [s.n.]."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a"></subfield>
            <subfield code="c">2021</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_16_s_n_in_260_c_only():
    """PRESERVE: Behavior when s.n. appears only in publication date ($c), not publisher ($a/$b) — should not be bracketed."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="c">s.n.</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_17_s_n_in_264_c_only():
    """PRESERVE: Behavior when s.n. appears only in publication date ($c), not publisher ($b) — should not be bracketed."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="264" ind1=" " ind2="1">
            <subfield code="c">s.n.</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
    rec = MarcXml(root)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_18_binary_marc_s_n_in_260_a():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with binary MARC (not XML) containing 260 $a = s.n."""
    # Construct minimal binary MARC record manually (LE format, 24-byte leader + directory + fields)
    # Leader: 00000nam a2200000 a 4500 (24 bytes)
    # Directory entry for 260: positions 24-34 → "260" + "L" + "00000" + "00010" (10 bytes)
    # Directory entry for 245: "245" + "L" + "00010" + "00015" (10 bytes)
    # Then field data: 260 field (00010 bytes): '00010' + '260' + '  ' + '\x1fa' + 's.n.' + '\x1fc' + '1999' + '\x1e'
    # Then 245 field (00015 bytes): '00015' + '245' + '00' + '\x1fa' + 'Test title' + '\x1e'
    # Total length = 24 + 20 + 20 + 10 + 15 = 89 → encode as 5-digit string
    leader = b'00000nam a2200000 a 4500'
    # Directory: 260 at offset 44 (24+20), 245 at offset 54 (24+20+10)
    directory = b'260L0000000044245L0001000054'
    # 260 field: indicator "  ", subfields a="s.n.", c="1999"
    field_260 = b'\x1f\x61s.n.\x1f\x631999\x1e'
    # 245 field: indicator "00", subfield a="Test title"
    field_245 = b'\x1f\x61Test title\x1e'
    # Assemble full record
    record_bytes = leader + directory + field_260 + field_245
    # Prepend length (5 digits)
    length_str = f"{len(record_bytes):05d}".encode('ascii')
    full_record = length_str + record_bytes
    
    rec = MarcBinary(full_record)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_19_binary_marc_s_n_in_264_b():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with binary MARC containing 264 $b = s.n."""
    # Same structure but with 264 field instead
    leader = b'00000nam a2200000 a 4500'
    # Directory: 264 at offset 44, 245 at offset 54
    directory = b'264L0000000044245L0001000054'
    # 264 field: indicator " 1", subfield b="s.n.", c="2005"
    field_264 = b'\x1f\x62s.n.\x1f\x632005\x1e'
    field_245 = b'\x1f\x61Test title\x1e'
    record_bytes = leader + directory + field_264 + field_245
    length_str = f"{len(record_bytes):05d}".encode('ascii')
    full_record = length_str + record_bytes
    
    rec = MarcBinary(full_record)
    edition = read_edition(rec)
    return edition.get('publishers', [])


def probe_20_s_n_in_260_a_with_brackets_and_extra_spaces():
    """O01: When the MARC record’s publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list.
    Test with 260 $a containing "[ s.n. ]" — should normalize to "[s.n.]" (no extra spaces inside brackets)."""
    xml = '''<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="260" ind1=" " ind2=" ">
            <subfield code="a">[ s.n. ]</subfield>
            <subfield code="c">2003</subfield>
        </datafield>
        <datafield tag="245" ind1="0" ind2="0">
            <subfield code="a">Test title</subfield>
        </datafield>
    </record>'''
    root = etree.fromstring(xml)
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
