import json
from collections.abc import Iterable
from pathlib import Path

import lxml.etree
import pytest
from lxml import etree

from openlibrary.catalog.marc.marc_binary import MarcBinary
from openlibrary.catalog.marc.marc_xml import DataField, MarcXml
from openlibrary.catalog.marc.parse import (
    read_author_person,
    read_edition,
    read_authors,
)


class TestObligateM4:
    def test_O01_no_contributions_key_when_100_and_700_present(self):
        """O01: read_authors must produce a single structured authors array and must never emit the legacy contributions key anywhere in the output JSON."""
        # MARC XML with both 100 and 700 fields
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="100" ind1="1" ind2="0">
                <subfield code="a">Smith, John,</subfield>
                <subfield code="d">1900-1950.</subfield>
            </datafield>
            <datafield tag="700" ind1="1" ind2="0">
                <subfield code="a">Jones, Mary,</subfield>
                <subfield code="e">editor.</subfield>
            </datafield>
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array with both entities
        assert 'authors' in edition
        assert isinstance(edition['authors'], list)
        assert len(edition['authors']) == 2
        
        # Should NOT have contributions key
        assert 'contributions' not in edition
        
        # Verify both authors are present
        author_names = [a['name'] for a in edition['authors']]
        assert 'Smith, John' in author_names
        assert 'Jones, Mary' in author_names

    def test_O01_no_contributions_key_when_only_700_present(self):
        """O01: When no 100 is present and the record has 7xx entries, all 7xx entities must be included as authors."""
        # MARC XML with only 700 fields
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="700" ind1="1" ind2="0">
                <subfield code="a">Jones, Mary,</subfield>
                <subfield code="e">editor.</subfield>
            </datafield>
            <datafield tag="700" ind1="1" ind2="0">
                <subfield code="a">Brown, Robert,</subfield>
                <subfield code="e">translator.</subfield>
            </datafield>
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array with both entities
        assert 'authors' in edition
        assert isinstance(edition['authors'], list)
        assert len(edition['authors']) == 2
        
        # Should NOT have contributions key
        assert 'contributions' not in edition
        
        # Verify both authors are present
        author_names = [a['name'] for a in edition['authors']]
        assert 'Jones, Mary' in author_names
        assert 'Brown, Robert' in author_names

    def test_O01_no_contributions_key_when_no_creators(self):
        """O01: If a record has no creators, authors must be an empty list and contributions must not appear under any condition."""
        # MARC XML with no author fields
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array as empty list
        assert 'authors' in edition
        assert isinstance(edition['authors'], list)
        assert len(edition['authors']) == 0
        
        # Should NOT have contributions key
        assert 'contributions' not in edition

    def test_O01_role_preserves_trailing_period(self):
        """O01: Role values sourced from subfield e must preserve the trailing period exactly as in source data."""
        # MARC XML with role containing trailing period
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="100" ind1="1" ind2="0">
                <subfield code="a">Smith, John,</subfield>
                <subfield code="e">author.</subfield>
            </datafield>
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array with role preserving trailing period
        assert 'authors' in edition
        assert len(edition['authors']) == 1
        assert 'role' in edition['authors'][0]
        assert edition['authors'][0]['role'] == 'author.'

    def test_O01_alternate_script_names_via_880(self):
        """O01: Alternate script names linked via field 880 through subfield 6 must be attached to the corresponding entity."""
        # MARC XML with 100 and linked 880 field
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="100" ind1="1" ind2="0">
                <subfield code="a">Smith, John,</subfield>
                <subfield code="6">100-01</subfield>
            </datafield>
            <datafield tag="880" ind1="1" ind2="0">
                <subfield code="6">100-01</subfield>
                <subfield code="a">スミス, ジョン</subfield>
            </datafield>
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array with alternate_names
        assert 'authors' in edition
        assert len(edition['authors']) == 1
        author = edition['authors'][0]
        
        # Name should be the 880 value (original script)
        assert author['name'] == 'スミス, ジョン'
        
        # Original 100 value should be in alternate_names
        assert 'alternate_names' in author
        assert isinstance(author['alternate_names'], list)
        assert 'Smith, John' in author['alternate_names']

    def test_O01_personal_name_omitted_when_equals_name(self):
        """O01: Author objects must omit personal_name when its value equals name."""
        # MARC XML with 100 field where personal_name would equal name
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="100" ind1="1" ind2="0">
                <subfield code="a">Smith, John,</subfield>
                <subfield code="d">1900-1950.</subfield>
            </datafield>
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array with no personal_name field when it equals name
        assert 'authors' in edition
        assert len(edition['authors']) == 1
        author = edition['authors'][0]
        
        # Should have name
        assert 'name' in author
        assert author['name'] == 'Smith, John'
        
        # Should NOT have personal_name (since it would equal name)
        assert 'personal_name' not in author

    def test_O01_entity_type_set_correctly_for_different_tags(self):
        """O01: read_authors must collect creators from MARC tags 100, 110, 111, 700, 710, 711 and set entity_type to person, org, or event accordingly."""
        # MARC XML with various author tags
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="100" ind1="1" ind2="0">
                <subfield code="a">Smith, John,</subfield>
            </datafield>
            <datafield tag="110" ind1="2" ind2="0">
                <subfield code="a">United Nations,</subfield>
            </datafield>
            <datafield tag="111" ind1="2" ind2="0">
                <subfield code="a">International Conference on Climate Change,</subfield>
            </datafield>
            <datafield tag="700" ind1="1" ind2="0">
                <subfield code="a">Jones, Mary,</subfield>
            </datafield>
            <datafield tag="710" ind1="2" ind2="0">
                <subfield code="a">World Health Organization,</subfield>
            </datafield>
            <datafield tag="711" ind1="2" ind2="0">
                <subfield code="a">Conference on Sustainable Development,</subfield>
            </datafield>
            <datafield tag="245" ind1="1" ind2="0">
                <subfield code="a">Test title</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        edition = read_edition(rec)
        
        # Should have authors array with 6 entities
        assert 'authors' in edition
        assert len(edition['authors']) == 6
        
        # Check entity types
        entity_types = [a['entity_type'] for a in edition['authors']]
        expected_types = ['person', 'org', 'event', 'person', 'org', 'event']
        assert sorted(entity_types) == sorted(expected_types)
        
        # Verify no contributions key
        assert 'contributions' not in edition

    def test_O01_read_authors_function_directly(self):
        """O01: Direct test of read_authors function behavior."""
        # MARC XML with 100 and 700 fields
        xml_record = """
        <record xmlns="http://www.loc.gov/MARC21/slim">
            <datafield tag="100" ind1="1" ind2="0">
                <subfield code="a">Smith, John,</subfield>
                <subfield code="e">author.</subfield>
            </datafield>
            <datafield tag="700" ind1="1" ind2="0">
                <subfield code="a">Jones, Mary,</subfield>
                <subfield code="e">editor.</subfield>
            </datafield>
        </record>
        """
        element = etree.fromstring(xml_record)
        rec = MarcXml(element)
        
        # Call read_authors directly
        authors = read_authors(rec)
        
        # Should return list of authors, not contributions
        assert isinstance(authors, list)
        assert len(authors) == 2
        
        # Both should have entity_type and role with trailing period
        for author in authors:
            assert 'entity_type' in author
            assert 'role' in author
            assert author['role'].endswith('.')
        
        # Should not return contributions dict
        # This is implicit since we're testing the function returns authors list
