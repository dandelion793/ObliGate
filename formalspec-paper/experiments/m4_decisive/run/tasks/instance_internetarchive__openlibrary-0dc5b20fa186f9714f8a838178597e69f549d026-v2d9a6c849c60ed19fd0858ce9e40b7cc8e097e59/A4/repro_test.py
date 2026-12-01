import pytest

from openlibrary.catalog.marc.parse import read_author_person
from openlibrary.catalog.marc.marc_binary import MarcBinary
from openlibrary.catalog.marc.marc_xml import DataField, MarcXml
from lxml import etree
import os
import json
from collections.abc import Iterable


def make_marc_record(fields):
    """Create a minimal MARC binary record with given fields"""
    # Build a simple MARC record with leader and directory
    # This is a simplified version for testing purposes
    leader = b'00000nam a2200000 a 4500'
    directory = b''
    data = b''
    
    for tag, indicators, subfields in fields:
        # Build field data: indicators + subfield delimiters
        field_data = indicators.encode('ascii')
        for code, value in subfields:
            field_data += b'\x1f' + code.encode('ascii') + value.encode('utf-8')
        field_data += b'\x1e'
        
        # Directory entry: tag(3) + length(4) + start(5)
        length = len(field_data)
        directory += f'{tag:03d}{length:04d}{len(data):05d}'.encode('ascii')
        data += field_data
    
    # Complete record: leader + directory + field data + record separator
    record = leader + directory + b'\x1e' + data + b'\x1e'
    return record


def test_obligate_m4_100_with_880_linkage():
    """O01: Author data must be parsed from MARC fields `100` (Main Entry – Personal Name, non-repeatable), `700` (Added Entry – Personal Name, repeatable), and `720` (Added Entry – Uncontrolled Name, repeatable). When subfield `6` is present, it must be used to resolve a linkage to the corresponding `880` field. The linked `880` field must be read using the same name construction rules, and the resulting string(s) must be added to an `alternate_names` array on the author entry."""
    # Create MARC record with 100 field linked to 880 field
    # 100: Smith, John, 1950-
    # 880: ǂ6100-01ǂaسميث، جون،ǂd1950-
    marc_bytes = make_marc_record([
        ('100', '1 ', [('a', 'Smith, John,'), ('d', '1950-')]),
        ('880', '00', [('6', '100-01'), ('a', 'سميث، جون،'), ('d', '1950-')]),
    ])
    
    record = MarcBinary(marc_bytes)
    # Get the 100 field
    fields = record.get_fields('100')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    # Should have primary name and alternate_names array
    assert author is not None
    assert 'name' in author
    assert author['name'] == 'Smith, John'
    assert 'personal_name' in author
    assert author['personal_name'] == 'Smith, John'
    assert 'birth_date' in author
    assert author['birth_date'] == '1950'
    assert 'entity_type' in author
    assert author['entity_type'] == 'person'
    assert 'alternate_names' in author
    assert isinstance(author['alternate_names'], list)
    assert len(author['alternate_names']) == 1
    assert author['alternate_names'][0] == 'سميث، جون'


def test_obligate_m4_700_with_880_linkage():
    """O01: Author data must be parsed from MARC fields `100`, `700`, and `720`. When subfield `6` is present, it must be used to resolve a linkage to the corresponding `880` field. The linked `880` field must be read using the same name construction rules, and the resulting string(s) must be added to an `alternate_names` array on the author entry."""
    # Create MARC record with 700 field linked to 880 field
    # 700: Doe, Jane, 1965-
    # 880: ǂ6700-01ǂaدو، جين،ǂd1965-
    marc_bytes = make_marc_record([
        ('700', '1 ', [('a', 'Doe, Jane,'), ('d', '1965-')]),
        ('880', '00', [('6', '700-01'), ('a', 'دو، جين،'), ('d', '1965-')]),
    ])
    
    record = MarcBinary(marc_bytes)
    # Get the 700 field
    fields = record.get_fields('700')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    # Should have primary name and alternate_names array
    assert author is not None
    assert 'name' in author
    assert author['name'] == 'Doe, Jane'
    assert 'personal_name' in author
    assert author['personal_name'] == 'Doe, Jane'
    assert 'birth_date' in author
    assert author['birth_date'] == '1965'
    assert 'entity_type' in author
    assert author['entity_type'] == 'person'
    assert 'alternate_names' in author
    assert isinstance(author['alternate_names'], list)
    assert len(author['alternate_names']) == 1
    assert author['alternate_names'][0] == 'دو، جين'


def test_obligate_m4_720_with_880_linkage():
    """O01: Author data must be parsed from MARC fields `100`, `700`, and `720`. When subfield `6` is present, it must be used to resolve a linkage to the corresponding `880` field. The linked `880` field must be read using the same name construction rules, and the resulting string(s) must be added to an `alternate_names` array on the author entry."""
    # Create MARC record with 720 field linked to 880 field
    # 720: Anonymous Author
    # 880: ǂ6720-01ǂaمؤلف مجهول
    marc_bytes = make_marc_record([
        ('720', '  ', [('a', 'Anonymous Author')]),
        ('880', '00', [('6', '720-01'), ('a', 'مؤلف مجهول')]),
    ])
    
    record = MarcBinary(marc_bytes)
    # Get the 720 field
    fields = record.get_fields('720')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    # Should have primary name and alternate_names array
    assert author is not None
    assert 'name' in author
    assert author['name'] == 'Anonymous Author'
    assert 'personal_name' in author
    assert author['personal_name'] == 'Anonymous Author'
    assert 'entity_type' in author
    assert author['entity_type'] == 'person'
    assert 'alternate_names' in author
    assert isinstance(author['alternate_names'], list)
    assert len(author['alternate_names']) == 1
    assert author['alternate_names'][0] == 'مؤلف مجهول'


def test_obligate_m4_multiple_880_linkages():
    """O01: If multiple alternate-script names are provided by linked `880` fields, all must be included in the `alternate_names` array without duplicates."""
    # Create MARC record with 100 field linked to two 880 fields
    # 100: Lee, Robert, 1940-
    # 880: ǂ6100-01ǂaلي، روبرت،ǂd1940-
    # 880: ǂ6100-02ǂaリー，ロバート，ǂd1940-
    marc_bytes = make_marc_record([
        ('100', '1 ', [('a', 'Lee, Robert,'), ('d', '1940-')]),
        ('880', '00', [('6', '100-01'), ('a', 'لي، روبرت،'), ('d', '1940-')]),
        ('880', '00', [('6', '100-02'), ('a', 'リー，ロバート，'), ('d', '1940-')]),
    ])
    
    record = MarcBinary(marc_bytes)
    # Get the 100 field
    fields = record.get_fields('100')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    # Should have both alternate names
    assert author is not None
    assert 'alternate_names' in author
    assert isinstance(author['alternate_names'], list)
    assert len(author['alternate_names']) == 2
    assert 'لي، روبرت' in author['alternate_names']
    assert 'リー，ロバート' in author['alternate_names']


def test_obligate_m4_name_normalization_in_880():
    """O01: Each author entry must include a `name` value constructed from the available subfields `a`, `b`, and `c`. Subfield values should be concatenated in order after trimming leading/trailing whitespace and removing separator characters (`/`, `,`, `;`, `:`, `[` and `]`). A `personal_name` value must be recorded when subfield `a` is present. This value must also be normalized using the same trimming and stripping rules."""
    # Test that 880 field names are normalized the same way as primary fields
    # 100: Smith, John, Jr.
    # 880: ǂ6100-01ǂa[Smith, John, Jr.],ǂb[III]
    marc_bytes = make_marc_record([
        ('100', '1 ', [('a', 'Smith, John, Jr.'), ('b', 'III')]),
        ('880', '00', [('6', '100-01'), ('a', '[Smith, John, Jr.]'), ('b', '[III]')]),
    ])
    
    record = MarcBinary(marc_bytes)
    fields = record.get_fields('100')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    assert author is not None
    assert 'name' in author
    assert author['name'] == 'Smith, John, Jr. III'
    assert 'personal_name' in author
    assert author['personal_name'] == 'Smith, John, Jr.'
    assert 'alternate_names' in author
    assert len(author['alternate_names']) == 1
    # Normalized: brackets and commas removed, spaces trimmed
    assert author['alternate_names'][0] == 'Smith John Jr. III'


def test_obligate_m4_birth_death_parsing_in_880():
    """O01: Subfield `d`, when present, must be parsed for birth and/or death years. These values must be assigned to `birth_date` and `death_date`. Any trailing period at the end of a date value should be removed."""
    # Test that 880 field d subfield parsing works correctly
    # 100: Smith, John
    # 880: ǂ6100-01ǂaسميث، جون،ǂd1950-2000.
    marc_bytes = make_marc_record([
        ('100', '1 ', [('a', 'Smith, John')]),
        ('880', '00', [('6', '100-01'), ('a', 'سميث، جون،'), ('d', '1950-2000.')]),
    ])
    
    record = MarcBinary(marc_bytes)
    fields = record.get_fields('100')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    assert author is not None
    assert 'birth_date' in author
    assert author['birth_date'] == '1950'
    assert 'death_date' in author
    assert author['death_date'] == '2000'
    assert 'alternate_names' in author
    assert len(author['alternate_names']) == 1
    assert author['alternate_names'][0] == 'سميث، جون'


def test_obligate_m4_no_duplicate_alternate_names():
    """O01: If multiple alternate-script names are provided by linked `880` fields, all must be included in the `alternate_names` array without duplicates."""
    # Create MARC record with duplicate 880 fields
    # 100: Smith, John
    # 880: ǂ6100-01ǂaسميث، جون
    # 880: ǂ6100-02ǂaسميث، جون
    marc_bytes = make_marc_record([
        ('100', '1 ', [('a', 'Smith, John')]),
        ('880', '00', [('6', '100-01'), ('a', 'سميث، جون')]),
        ('880', '00', [('6', '100-02'), ('a', 'سميث، جون')]),
    ])
    
    record = MarcBinary(marc_bytes)
    fields = record.get_fields('100')
    assert len(fields) == 1
    author = read_author_person(fields[0])
    
    assert author is not None
    assert 'alternate_names' in author
    assert len(author['alternate_names']) == 1
    assert author['alternate_names'][0] == 'سميث، جون'


def test_obligate_m4_110_and_111_unaffected():
    """O01: Parsing of organizations (`110`) and events (`111`) is unaffected, and they must continue to use their existing logic without modification."""
    # Test that 110 field doesn't get alternate_names processing
    # 110: United Nations
    # 880: ǂ6110-01ǂaالأمم المتحدة
    marc_bytes = make_marc_record([
        ('110', '2 ', [('a', 'United Nations')]),
        ('880', '00', [('6', '110-01'), ('a', 'الأمم المتحدة')]),
    ])
    
    record = MarcBinary(marc_bytes)
    fields = record.get_fields('110')
    assert len(fields) == 1
    
    # Since read_author_person is only for person fields, we need to check that
    # it doesn't process 110 fields with 880 linkages - but the requirement says
    # organizations are unaffected, so we verify that calling read_author_person
    # on a 110 field returns None (as it should for non-person fields)
    author = read_author_person(fields[0])
    assert author is None
