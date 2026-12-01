import pytest
from openlibrary.catalog.marc.parse import read_edition
from openlibrary.catalog.marc.marc_binary import MarcBinary
from openlibrary.catalog.marc.marc_xml import MarcXml
from lxml import etree
import os
import json
from collections.abc import Iterable


test_data = "%s/test_data" % os.path.dirname(__file__)


class TestObligateM4:
    """Tests for retaining [s.n.] publisher abbreviation in MARC records."""

    def test_s_n_in_260_field(self):
        """O01: When the MARC record's publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list."""
        # Create a minimal MARC XML record with 260 field containing s.n.
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
  <record>
    <datafield tag="260" ind1=" " ind2=" ">
      <subfield code="b">s.n.</subfield>
      <subfield code="c">1999</subfield>
    </datafield>
    <datafield tag="245" ind1="0" ind2="0">
      <subfield code="a">Test Title</subfield>
    </datafield>
  </record>
</collection>'''
        
        root = etree.fromstring(xml_content)
        rec = MarcXml(root[0])  # Get the first record
        edition = read_edition(rec)
        
        # Check that publishers contains exactly "[s.n.]"
        assert 'publishers' in edition
        assert isinstance(edition['publishers'], list)
        assert '[s.n.]' in edition['publishers']
        # Ensure no other variant like "s.n." without brackets exists
        assert 's.n.' not in edition['publishers']

    def test_s_n_in_264_field(self):
        """O01: When the MARC record's publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list."""
        # Create a minimal MARC XML record with 264 field containing s.n.
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
  <record>
    <datafield tag="264" ind1=" " ind2="1">
      <subfield code="b">s.n.</subfield>
      <subfield code="c">2010</subfield>
    </datafield>
    <datafield tag="245" ind1="0" ind2="0">
      <subfield code="a">Test Title</subfield>
    </datafield>
  </record>
</collection>'''
        
        root = etree.fromstring(xml_content)
        rec = MarcXml(root[0])  # Get the first record
        edition = read_edition(rec)
        
        # Check that publishers contains exactly "[s.n.]"
        assert 'publishers' in edition
        assert isinstance(edition['publishers'], list)
        assert '[s.n.]' in edition['publishers']
        # Ensure no other variant like "s.n." without brackets exists
        assert 's.n.' not in edition['publishers']

    def test_already_bracketed_s_n_in_260(self):
        """O01: When the MARC record's publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list."""
        # Test case where input already has brackets - should not be duplicated or modified
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
  <record>
    <datafield tag="260" ind1=" " ind2=" ">
      <subfield code="b">[s.n.]</subfield>
      <subfield code="c">1999</subfield>
    </datafield>
    <datafield tag="245" ind1="0" ind2="0">
      <subfield code="a">Test Title</subfield>
    </datafield>
  </record>
</collection>'''
        
        root = etree.fromstring(xml_content)
        rec = MarcXml(root[0])  # Get the first record
        edition = read_edition(rec)
        
        # Check that publishers contains exactly "[s.n.]" (not "[[s.n.]]" or "s.n.")
        assert 'publishers' in edition
        assert isinstance(edition['publishers'], list)
        assert '[s.n.]' in edition['publishers']
        # Ensure no duplication or removal
        assert len([p for p in edition['publishers'] if p == '[s.n.]']) == 1

    def test_already_bracketed_s_n_in_264(self):
        """O01: When the MARC record's publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list."""
        # Test case where input already has brackets in 264 field
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
  <record>
    <datafield tag="264" ind1=" " ind2="1">
      <subfield code="b">[s.n.]</subfield>
      <subfield code="c">2010</subfield>
    </datafield>
    <datafield tag="245" ind1="0" ind2="0">
      <subfield code="a">Test Title</subfield>
    </datafield>
  </record>
</collection>'''
        
        root = etree.fromstring(xml_content)
        rec = MarcXml(root[0])  # Get the first record
        edition = read_edition(rec)
        
        # Check that publishers contains exactly "[s.n.]" (not "[[s.n.]]" or "s.n.")
        assert 'publishers' in edition
        assert isinstance(edition['publishers'], list)
        assert '[s.n.]' in edition['publishers']
        # Ensure no duplication or removal
        assert len([p for p in edition['publishers'] if p == '[s.n.]']) == 1

    def test_mixed_publishers_with_s_n(self):
        """O01: When the MARC record's publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list."""
        # Test case with multiple publishers including s.n.
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
  <record>
    <datafield tag="260" ind1=" " ind2=" ">
      <subfield code="b">University Press</subfield>
      <subfield code="c">2005</subfield>
    </datafield>
    <datafield tag="264" ind1=" " ind2="1">
      <subfield code="b">s.n.</subfield>
      <subfield code="c">2005</subfield>
    </datafield>
    <datafield tag="245" ind1="0" ind2="0">
      <subfield code="a">Test Title</subfield>
    </datafield>
  </record>
</collection>'''
        
        root = etree.fromstring(xml_content)
        rec = MarcXml(root[0])  # Get the first record
        edition = read_edition(rec)
        
        # Check that both publishers are present and s.n. is bracketed
        assert 'publishers' in edition
        assert isinstance(edition['publishers'], list)
        assert 'University Press' in edition['publishers']
        assert '[s.n.]' in edition['publishers']
        assert 's.n.' not in edition['publishers']

    def test_s_n_with_other_subfields(self):
        """O01: When the MARC record's publisher is "s.n.", the output must include exactly "[s.n.]" inside the "publishers" list."""
        # Test case with s.n. in b subfield along with other subfields
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<collection xmlns="http://www.loc.gov/MARC21/slim">
  <record>
    <datafield tag="260" ind1=" " ind2=" ">
      <subfield code="a">New York :</subfield>
      <subfield code="b">s.n.</subfield>
      <subfield code="c">1999</subfield>
    </datafield>
    <datafield tag="245" ind1="0" ind2="0">
      <subfield code="a">Test Title</subfield>
    </datafield>
  </record>
</collection>'''
        
        root = etree.fromstring(xml_content)
        rec = MarcXml(root[0])  # Get the first record
        edition = read_edition(rec)
        
        # Check that publishers contains exactly "[s.n.]" (not "New York : s.n." or similar)
        assert 'publishers' in edition
        assert isinstance(edition['publishers'], list)
        assert '[s.n.]' in edition['publishers']
        # Should not contain the full string with location prefix
        assert 'New York :' not in edition['publishers']
        assert 's.n.' not in edition['publishers']
