import json
from collections.abc import Iterable
from pathlib import Path

from openlibrary.catalog.marc.marc_binary import MarcBinary
from openlibrary.catalog.marc.marc_xml import DataField, MarcXml
from openlibrary.catalog.marc.parse import read_edition, read_author_person


def probe_01_no_contributions_key_in_output():
    """
    O01: read_authors must never emit the legacy contributions key anywhere in the output JSON.
    """
    # Use a minimal MARC record with no author fields to ensure empty authors list
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    return {
        'has_contributions': 'contributions' in result,
        'authors_type': type(result.get('authors', None)),
        'authors_length': len(result.get('authors', [])) if isinstance(result.get('authors'), Iterable) else None,
    }


def probe_02_authors_array_contains_all_creator_tags():
    """
    O01: read_authors must collect creators from MARC tags 100, 110, 111, 700, 710, 711 and set entity_type accordingly.
    """
    # Record with 100 (person), 110 (org), 700 (person), 710 (org)
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Smith, John</subfield></datafield>
        <datafield tag="110" ind1="2" ind2="0"><subfield code="a">University Press</subfield></datafield>
        <datafield tag="700" ind1="1" ind2="0"><subfield code="a">Doe, Jane</subfield></datafield>
        <datafield tag="710" ind1="2" ind2="0"><subfield code="a">Academic Society</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'entity_types': [a.get('entity_type') for a in authors],
        'names': [a.get('name') for a in authors],
    }


def probe_03_100_and_7xx_both_in_authors():
    """
    O01: When both 100 and 7xx are present, the 100 entity must be included as the primary author and each 7xx entity must also be included in authors.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Primary, Author</subfield></datafield>
        <datafield tag="700" ind1="1" ind2="0"><subfield code="a">Secondary, Contributor</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'names': [a.get('name') for a in authors],
        'has_primary': any('Primary, Author' in str(a.get('name')) for a in authors),
        'has_secondary': any('Secondary, Contributor' in str(a.get('name')) for a in authors),
    }


def probe_04_only_7xx_in_authors():
    """
    O01: When no 100 is present and the record has 7xx entries, all 7xx entities must be included as authors.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="700" ind1="1" ind2="0"><subfield code="a">Only, Author</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'names': [a.get('name') for a in authors],
        'has_only_author': any('Only, Author' in str(a.get('name')) for a in authors),
    }


def probe_05_role_preserves_trailing_period():
    """
    O01: Role values sourced from subfield e must preserve the trailing period exactly as in source data.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Author, Name</subfield><subfield code="e">Editor.</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    role = None
    for a in authors:
        if a.get('role'):
            role = a['role']
            break
    return {
        'role': role,
        'has_trailing_period': role.endswith('.') if isinstance(role, str) else False,
    }


def probe_06_personal_name_omitted_when_equal_to_name():
    """
    O01: Author objects must omit personal_name when its value equals name.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Author, Name</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    if authors:
        author = authors[0]
        return {
            'name': author.get('name'),
            'personal_name': author.get('personal_name'),
            'has_personal_name': 'personal_name' in author,
        }
    return {'author_count': 0}


def probe_07_personal_name_included_when_different_from_name():
    """
    O01: If personal_name differs from name, it may be included.
    """
    # Simulate case where personal_name differs (e.g., via 880 linkage or other logic)
    # We'll use a test that exercises read_author_person directly since full MARC linkage is complex
    xml_author = """<datafield xmlns="http://www.loc.gov/MARC21/slim" tag="100" ind1="1" ind2="0">
        <subfield code="a">Author, Name</subfield>
        <subfield code="q">Jr.</subfield>
      </datafield>"""
    test_field = DataField(
        None,
        xml_author
    )
    result = read_author_person(test_field)
    return {
        'name': result.get('name'),
        'personal_name': result.get('personal_name'),
        'has_personal_name': 'personal_name' in result,
    }


def probe_08_880_linkage_attaches_to_corresponding_entity():
    """
    O01: Alternate script names linked via field 880 through subfield 6 must be attached to the corresponding entity from 1xx, 7xx, 11x, or 71x.
    """
    # Use existing test file known to have 880 linkage
    test_data_dir = Path(__file__).parent.parent.parent / 'test_data'
    bin_input_dir = test_data_dir / 'bin_input'
    marc_file = bin_input_dir / '880_alternate_script.mrc'
    if marc_file.exists():
        rec = MarcBinary(marc_file.read_bytes())
        result = read_edition(rec)
        authors = result.get('authors', [])
        # Check if any author has alternate_names or name derived from 880
        observed = []
        for a in authors:
            observed.append({
                'name': a.get('name'),
                'alternate_names': a.get('alternate_names'),
                'entity_type': a.get('entity_type'),
            })
        return {'authors_with_880': observed}
    return {'error': '880_alternate_script.mrc not found'}


def probe_09_name_from_list_accepts_strip_trailing_dot_param():
    """
    O01: name_from_list must accept a boolean parameter that controls trailing dot stripping and it must be called with False when building role.
    """
    # Since we can't introspect function signature directly without importing,
    # we probe by attempting to call with the expected parameter and see if it accepts it
    try:
        from openlibrary.catalog.marc.parse import name_from_list
        # Try calling with strip_trailing_dot=False - if it exists and accepts it, no exception
        # We'll use dummy input to avoid side effects
        result = name_from_list(['Test.'], strip_trailing_dot=False)
        return {'name_from_list_accepts_param': True, 'result': result}
    except TypeError as e:
        if 'strip_trailing_dot' in str(e):
            return {'name_from_list_accepts_param': False, 'error': str(e)}
        else:
            raise
    except Exception as e:
        return {'name_from_list_accepts_param': False, 'error': str(e)}


def probe_10_empty_authors_list_when_no_creators():
    """
    O01: If a record has no creators, authors must be an empty list and contributions must not appear under any condition.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'authors': authors,
        'is_authors_list': isinstance(authors, list),
        'authors_length': len(authors),
        'has_contributions': 'contributions' in result,
    }


def probe_11_authors_key_always_present_json():
    """
    O01: The JSON produced for both XML and binary MARC inputs used by the tests must contain the authors key and must not contain the contributions key.
    """
    # Test with minimal XML record
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    return {
        'has_authors': 'authors' in result,
        'has_contributions': 'contributions' in result,
        'authors_type': type(result.get('authors')),
    }


def probe_12_role_from_subfield_e_preserved_in_7xx():
    """
    O01: When both 100 and 7xx are present, if subfield e is present, its value maps to role.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Primary, Author</subfield></datafield>
        <datafield tag="700" ind1="1" ind2="0"><subfield code="a">Secondary, Contributor</subfield><subfield code="e">Translator.</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    roles = [a.get('role') for a in authors if a.get('role')]
    return {
        'roles': roles,
        'translator_role_has_period': any(r == 'Translator.' for r in roles),
    }


def probe_13_preset_100_field_with_no_7xx():
    """
    PRESERVE: Existing behavior for single 100 field remains unchanged (baseline for comparison).
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Author, Name</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'first_author_name': authors[0].get('name') if authors else None,
        'has_contributions': 'contributions' in result,
    }


def probe_14_preset_700_only_field():
    """
    PRESERVE: Existing behavior for 700-only records remains unchanged (baseline for comparison).
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="700" ind1="1" ind2="0"><subfield code="a">Contributor, Name</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'first_author_name': authors[0].get('name') if authors else None,
        'has_contributions': 'contributions' in result,
    }


def probe_15_preset_no_author_fields():
    """
    PRESERVE: Existing behavior for records with no author fields remains unchanged (baseline for comparison).
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    return {
        'has_authors': 'authors' in result,
        'authors_value': result.get('authors'),
        'has_contributions': 'contributions' in result,
    }


def probe_16_preset_role_without_period():
    """
    PRESERVE: Existing behavior for role without trailing period remains unchanged (baseline for comparison).
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="100" ind1="1" ind2="0"><subfield code="a">Author, Name</subfield><subfield code="e">Editor</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    role = None
    for a in authors:
        if a.get('role'):
            role = a['role']
            break
    return {
        'role': role,
        'role_ends_with_period': role.endswith('.') if isinstance(role, str) else False,
    }


def probe_17_preset_880_unlinked():
    """
    PRESERVE: Existing behavior for unlinked 880 fields remains unchanged (baseline for comparison).
    """
    # Use existing test file known to have unlinked 880
    test_data_dir = Path(__file__).parent.parent.parent / 'test_data'
    bin_input_dir = test_data_dir / 'bin_input'
    marc_file = bin_input_dir / '880_publisher_unlinked.mrc'
    if marc_file.exists():
        rec = MarcBinary(marc_file.read_bytes())
        result = read_edition(rec)
        return {
            'has_authors': 'authors' in result,
            'authors_count': len(result.get('authors', [])),
        }
    return {'error': '880_publisher_unlinked.mrc not found'}


def probe_18_110_organization_entity_type():
    """
    O01: read_authors must collect creators from MARC tags 110 and set entity_type to org.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="110" ind1="2" ind2="0"><subfield code="a">Organization Name</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'entity_types': [a.get('entity_type') for a in authors],
        'names': [a.get('name') for a in authors],
    }


def probe_19_711_event_entity_type():
    """
    O01: read_authors must collect creators from MARC tags 711 and set entity_type to event.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="711" ind1="2" ind2="0"><subfield code="a">Event Name</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'entity_types': [a.get('entity_type') for a in authors],
        'names': [a.get('name') for a in authors],
    }


def probe_20_111_event_entity_type():
    """
    O01: read_authors must collect creators from MARC tags 111 and set entity_type to event.
    """
    xml = """<record xmlns="http://www.loc.gov/MARC21/slim">
        <datafield tag="001" ind1=" " ind2=" "><subfield code="a">12345</subfield></datafield>
        <datafield tag="111" ind1="2" ind2="0"><subfield code="a">Conference Name</subfield></datafield>
        <datafield tag="245" ind1="1" ind2="0"><subfield code="a">Test Title</subfield></datafield>
    </record>"""
    rec = MarcXml(
        DataField(None, xml)
    )
    result = read_edition(rec)
    authors = result.get('authors', [])
    return {
        'author_count': len(authors),
        'entity_types': [a.get('entity_type') for a in authors],
        'names': [a.get('name') for a in authors],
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
