import pytest

from openlibrary.catalog.marc.parse import read_author_person
from openlibrary.catalog.marc.marc_binary import MarcBinary
from openlibrary.catalog.marc.marc_xml import DataField, MarcXml
from lxml import etree
import os
import json
from collections.abc import Iterable


def make_marc_record(fields):
    """Create a minimal MARC record with given fields for testing."""
    # Create a simple MARC XML structure
    root = etree.Element("record", xmlns="http://www.loc.gov/MARC21/slim")
    for field in fields:
        datafield = etree.SubElement(root, "datafield", tag=field['tag'], ind1=field.get('ind1', ' '), ind2=field.get('ind2', ' '))
        for subfield in field.get('subfields', []):
            sf = etree.SubElement(datafield, "subfield", code=subfield['code'])
            sf.text = subfield['value']
    return MarcXml(root)


def make_marc_binary_record(fields):
    """Create a minimal MARC binary record with given fields for testing."""
    # For simplicity, use XML-based tests since binary parsing is complex
    # We'll focus on the XML interface which is what the tests use
    pass


class TestObligateNogrM4:
    """Tests for alternate-script author name parsing (O01)."""

    def test_100_field_with_880_linkage(self):
        """O01: 100 field with subfield 6 linkage to 880 should include alternate_names array."""
        # Create MARC record with 100 field linked to 880
        fields = [
            {
                'tag': '100',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Smith, John, '},
                    {'code': 'd', 'value': '1950-2020.'},
                    {'code': '6', 'value': '100-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '100-01'},
                    {'code': 'a', 'value': 'スミス，ジョン'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        # Get the 100 field
        f100 = record.get_fields('100')[0]
        
        # Read author person - this should now handle the 880 linkage
        author = read_author_person(f100)
        
        # Check primary fields
        assert author['name'] == 'Smith, John'
        assert author['personal_name'] == 'Smith, John'
        assert author['birth_date'] == '1950'
        assert author['death_date'] == '2020'
        assert author['entity_type'] == 'person'
        
        # Check alternate_names is present and contains the 880 name
        assert 'alternate_names' in author
        assert isinstance(author['alternate_names'], list)
        assert len(author['alternate_names']) == 1
        assert author['alternate_names'][0] == 'スミス，ジョン'

    def test_700_field_with_880_linkage(self):
        """O01: 700 field with subfield 6 linkage to 880 should include alternate_names array."""
        fields = [
            {
                'tag': '700',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Doe, Jane'},
                    {'code': '6', 'value': '700-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '700-01'},
                    {'code': 'a', 'value': 'ドウ，ジェイン'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f700 = record.get_fields('700')[0]
        author = read_author_person(f700)
        
        assert author['name'] == 'Doe, Jane'
        assert author['personal_name'] == 'Doe, Jane'
        assert author['entity_type'] == 'person'
        assert 'alternate_names' in author
        assert author['alternate_names'] == ['ドウ，ジェイン']

    def test_720_field_with_880_linkage(self):
        """O01: 720 field with subfield 6 linkage to 880 should include alternate_names array."""
        fields = [
            {
                'tag': '720',
                'ind1': ' ',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Anonymous'},
                    {'code': '6', 'value': '720-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': ' ',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '720-01'},
                    {'code': 'a', 'value': '匿名'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f720 = record.get_fields('720')[0]
        author = read_author_person(f720)
        
        assert author['name'] == 'Anonymous'
        assert author['personal_name'] == 'Anonymous'
        assert author['entity_type'] == 'person'
        assert 'alternate_names' in author
        assert author['alternate_names'] == ['匿名']

    def test_multiple_880_linkages_for_same_field(self):
        """O01: Multiple 880 fields linked to same field should all appear in alternate_names without duplicates."""
        fields = [
            {
                'tag': '100',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Lee, Robert'},
                    {'code': '6', 'value': '100-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '100-01'},
                    {'code': 'a', 'value': 'リー，ロバート'}
                ]
            },
            {
                'tag': '880',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '100-01'},
                    {'code': 'a', 'value': '리, 로버트'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f100 = record.get_fields('100')[0]
        author = read_author_person(f100)
        
        assert author['name'] == 'Lee, Robert'
        assert 'alternate_names' in author
        assert len(author['alternate_names']) == 2
        assert 'リー，ロバート' in author['alternate_names']
        assert '리, 로버트' in author['alternate_names']

    def test_880_with_multiple_subfields(self):
        """O01: 880 field with multiple subfields (a,b,c) should be normalized like primary fields."""
        fields = [
            {
                'tag': '100',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Chen, Wei'},
                    {'code': 'b', 'value': 'III'},
                    {'code': '6', 'value': '100-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '100-01'},
                    {'code': 'a', 'value': '陳，偉'},
                    {'code': 'b', 'value': '三世'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f100 = record.get_fields('100')[0]
        author = read_author_person(f100)
        
        assert author['name'] == 'Chen, Wei III'
        assert 'alternate_names' in author
        assert author['alternate_names'] == ['陳，偉 三世']

    def test_880_with_separators_and_whitespace(self):
        """O01: 880 field with separators and whitespace should be normalized (strip /,;:[] and trim)."""
        fields = [
            {
                'tag': '100',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Brown, Thomas'},
                    {'code': '6', 'value': '100-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '100-01'},
                    {'code': 'a', 'value': '[布朗，托马斯]'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f100 = record.get_fields('100')[0]
        author = read_author_person(f100)
        
        assert author['name'] == 'Brown, Thomas'
        assert 'alternate_names' in author
        assert author['alternate_names'] == ['布朗，托马斯']

    def test_no_880_linkage_should_not_create_alternate_names(self):
        """O01: Field without subfield 6 should not have alternate_names array."""
        fields = [
            {
                'tag': '100',
                'ind1': '1',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'Wilson, James'},
                    {'code': 'd', 'value': '1945-'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f100 = record.get_fields('100')[0]
        author = read_author_person(f100)
        
        assert author['name'] == 'Wilson, James'
        assert author['birth_date'] == '1945'
        assert 'alternate_names' not in author

    def test_110_field_unaffected_by_880_logic(self):
        """O01: 110 field (organization) should not be affected by 880 logic and should not have alternate_names."""
        # Note: read_author_person is not used for 110 fields in the current code,
        # but we test that calling it on a 110 field doesn't break and doesn't add alternate_names
        fields = [
            {
                'tag': '110',
                'ind1': '2',
                'ind2': ' ',
                'subfields': [
                    {'code': 'a', 'value': 'United Nations'},
                    {'code': '6', 'value': '110-01'}
                ]
            },
            {
                'tag': '880',
                'ind1': '2',
                'ind2': ' ',
                'subfields': [
                    {'code': '6', 'value': '110-01'},
                    {'code': 'a', 'value': '国連'}
                ]
            }
        ]
        record = make_marc_record(fields)
        
        f110 = record.get_fields('110')[0]
        # The current read_author_person function doesn't handle 110 specially,
        # but the requirement states organizations are unaffected
        author = read_author_person(f110)
        
        # It should still produce a person-type author (since read_author_person doesn't check tag),
        # but the key point is that the 880 linkage shouldn't be processed for non-person fields
        # However, the requirement says "parsing of organizations (110) and events (111) is unaffected"
        # So we expect no alternate_names to be added even if called on 110
        assert author['name'] == 'United Nations'
        assert 'alternate_names' not in author
