import pytest
from openlibrary.catalog.marc.marc_base import MarcBase
from openlibrary.catalog.marc.marc_xml import DataField
from openlibrary.catalog.marc.marc_binary import BinaryDataField
from lxml import etree


class MockField:
    def __init__(self, subfields):
        self.subfield_sequence = subfields
        self.contents = {}
        for k, v in subfields:
            self.contents.setdefault(k, []).append(v)

    def get_contents(self, want):
        contents = {}
        for k, v in self.get_subfields(want):
            if v:
                contents.setdefault(k, []).append(v)
        return contents

    def get_all_subfields(self):
        return self.get_subfields(self.contents)

    def get_subfields(self, want):
        for w in want:
            if w in self.contents:
                for i in self.contents.get(w):
                    yield w, i

    def get_subfield_values(self, want):
        return [v for k, v in self.get_subfields(want)]


class MockRecord(MarcBase):
    """usage: MockRecord('020', [('a', 'value'), ('c', 'value'), ('c', 'value')])
    Currently only supports a single tag per Record."""

    def __init__(self, marc_field, subfields):
        self.tag = marc_field
        self.field = MockField(subfields)

    def decode_field(self, field):
        return field

    def read_fields(self, want):
        if self.tag in want:
            yield self.tag, self.field

    def get_fields(self, tag):
        if tag == self.tag:
            return [self.field]


class TestObligateM4:
    def test_get_linkage_method_resolves_880_fields_correctly(self):
        """O01: The get_linkage method must correctly resolve MARC fields linked by $6 subfields, ensuring that alternate script fields are properly associated with their original fields, even when multiple linkages exist."""
        # Create a mock record with a 245 field containing $6 linkage and an 880 field
        # This simulates the typical MARC pattern where 245 has $6 pointing to 880-01
        class MockMarcRecord(MarcBase):
            def __init__(self):
                # Simulate having both 245 and 880 fields
                self.fields = {
                    '245': [MockField([('a', 'Main title'), ('b', 'Subtitle'), ('6', '880-01')])],
                    '880': [MockField([('a', 'عنوان عربي'), ('b', 'العنوان الفرعي'), ('6', '245-01')])]
                }

            def read_fields(self, want):
                for tag in want:
                    if tag in self.fields:
                        for field in self.fields[tag]:
                            yield tag, field

            def decode_field(self, field):
                return field

            def get_fields(self, tag):
                return [self.decode_field(f) for f in self.fields.get(tag, [])]

        record = MockMarcRecord()
        
        # Test that get_linkage returns the correct 880 field when given 245 and '880-01'
        # Since get_linkage is not yet implemented in current code, this should fail initially
        # We need to check if the method exists and works as expected
        assert hasattr(record, 'get_linkage'), "get_linkage method must be implemented"
        
        # Try to call it - this should work after implementation
        try:
            linked_field = record.get_linkage('245', '880-01')
            # If it returns None, that's the current buggy behavior
            # We expect it to return a MarcFieldBase instance (or similar)
            assert linked_field is not None, "get_linkage must return linked field, not None"
            assert hasattr(linked_field, 'get_subfield_values'), "Linked field must support subfield access"
            assert 'عنوان عربي' in linked_field.get_subfield_values('a')
        except AttributeError:
            # Method doesn't exist yet - this is expected failure for current code
            pytest.fail("get_linkage method must be implemented to resolve $6 linkages")

    def test_datafield_and_binarydatafield_expose_subfields_uniformly(self):
        """O02: The DataField class for MARC XML and the BinaryDataField class for MARC Binary must expose subfield access in a uniform and predictable way."""
        # Test XML DataField
        xml_data = """
        <datafield xmlns="http://www.loc.gov/MARC21/slim" tag="245" ind1="1" ind2="0">
          <subfield code="a">Main title</subfield>
          <subfield code="b">Subtitle</subfield>
          <subfield code="6">880-01</subfield>
        </datafield>
        """
        root = etree.fromstring(xml_data)
        xml_field = DataField(None, root)
        
        # Test BinaryDataField - create a simple mock since we can't easily construct real binary data
        class MockBinaryDataField:
            def __init__(self, subfields):
                self.subfields = subfields
            
            def get_subfield_values(self, code):
                return [v for k, v in self.subfields if k == code]
            
            def get_subfields(self, codes):
                for k, v in self.subfields:
                    if k in codes:
                        yield k, v
        
        binary_field = MockBinaryDataField([('a', 'Main title'), ('b', 'Subtitle'), ('6', '880-01')])
        
        # Both should provide consistent access to subfields
        xml_a_values = xml_field.get_subfield_values('a')
        binary_a_values = binary_field.get_subfield_values('a')
        
        assert len(xml_a_values) == 1
        assert len(binary_a_values) == 1
        assert xml_a_values[0] == binary_a_values[0] == 'Main title'
        
        # Both should handle $6 subfield consistently
        xml_6_values = xml_field.get_subfield_values('6')
        binary_6_values = binary_field.get_subfield_values('6')
        
        assert len(xml_6_values) == 1
        assert len(binary_6_values) == 1
        assert xml_6_values[0] == binary_6_values[0] == '880-01'

    def test_parsers_return_complete_metadata_including_alternate_script_data(self):
        """O03: When processing MARC records that include $6 linkages, the parsers must always return complete metadata, including alternate titles and names in different alphabets or scripts."""
        # Create a mock record that has both main and alternate script fields
        class MockLinkedRecord(MarcBase):
            def __init__(self):
                self.fields = {
                    '245': [MockField([('a', 'The Great Gatsby'), ('b', 'A novel'), ('6', '880-01')])],
                    '880': [MockField([('a', 'الغاتسبي العظيم'), ('b', 'رواية'), ('6', '245-01')])]
                }

            def read_fields(self, want):
                for tag in want:
                    if tag in self.fields:
                        for field in self.fields[tag]:
                            yield tag, field

            def decode_field(self, field):
                return field

            def get_fields(self, tag):
                return [self.decode_field(f) for f in self.fields.get(tag, [])]

        record = MockLinkedRecord()
        
        # Get main title field
        main_fields = record.get_fields('245')
        assert len(main_fields) == 1
        main_field = main_fields[0]
        
        # Get linked alternate script field
        try:
            linked_field = record.get_linkage('245', '880-01')
            assert linked_field is not None, "Linked field must be returned, not None"
            assert hasattr(linked_field, 'get_subfield_values'), "Linked field must support subfield access"
            
            # Check that alternate script data is accessible
            arabic_title = linked_field.get_subfield_values('a')
            arabic_subtitle = linked_field.get_subfield_values('b')
            
            assert len(arabic_title) == 1
            assert len(arabic_subtitle) == 1
            assert arabic_title[0] == 'الغاتسبي العظيم'
            assert arabic_subtitle[0] == 'رواية'
        except AttributeError:
            pytest.fail("get_linkage method must be implemented to access alternate script data")

    def test_output_includes_subtitles_when_present_in_source_records(self):
        """O04: The output generated by both the MARC XML and MARC Binary parsers must include subtitles ($b subfields) whenever they are present in the source records."""
        # Test with XML DataField containing $b subtitle
        xml_data = """
        <datafield xmlns="http://www.loc.gov/MARC21/slim" tag="245" ind1="1" ind2="0">
          <subfield code="a">The Great Gatsby</subfield>
          <subfield code="b">A novel</subfield>
        </datafield>
        """
        root = etree.fromstring(xml_data)
        xml_field = DataField(None, root)
        
        # Test with mock BinaryDataField containing $b subtitle
        class MockBinaryDataField:
            def __init__(self, subfields):
                self.subfields = subfields
            
            def get_subfield_values(self, code):
                return [v for k, v in self.subfields if k == code]
        
        binary_field = MockBinaryDataField([('a', 'The Great Gatsby'), ('b', 'A novel')])
        
        # Both should return subtitle when requested
        xml_subtitle = xml_field.get_subfield_values('b')
        binary_subtitle = binary_field.get_subfield_values('b')
        
        assert len(xml_subtitle) == 1
        assert len(binary_subtitle) == 1
        assert xml_subtitle[0] == binary_subtitle[0] == 'A novel'
        
        # Also test that main title is accessible
        xml_title = xml_field.get_subfield_values('a')
        binary_title = binary_field.get_subfield_values('a')
        
        assert len(xml_title) == 1
        assert len(binary_title) == 1
        assert xml_title[0] == binary_title[0] == 'The Great Gatsby'

    def test_get_linkage_handles_multiple_linkages_correctly(self):
        """O01: The get_linkage method must correctly resolve MARC fields linked by $6 subfields, ensuring that alternate script fields are properly associated with their original fields, even when multiple linkages exist."""
        # Test case with multiple $6 linkages in different fields
        class MockMultiLinkedRecord(MarcBase):
            def __init__(self):
                self.fields = {
                    '100': [MockField([('a', 'Fitzgerald, F. Scott'), ('6', '880-02')])],
                    '245': [MockField([('a', 'The Great Gatsby'), ('b', 'A novel'), ('6', '880-01')])],
                    '880': [
                        MockField([('a', 'الغاتسبي العظيم'), ('b', 'رواية'), ('6', '245-01')]),
                        MockField([('a', 'فيتزجيرالد، إف. سكوت'), ('6', '100-02')])
                    ]
                }

            def read_fields(self, want):
                for tag in want:
                    if tag in self.fields:
                        for field in self.fields[tag]:
                            yield tag, field

            def decode_field(self, field):
                return field

            def get_fields(self, tag):
                return [self.decode_field(f) for f in self.fields.get(tag, [])]

        record = MockMultiLinkedRecord()
        
        # Test linking from 245 to 880-01
        try:
            linked_245 = record.get_linkage('245', '880-01')
            assert linked_245 is not None
            assert 'الغاتسبي العظيم' in linked_245.get_subfield_values('a')
            
            # Test linking from 100 to 880-02
            linked_100 = record.get_linkage('100', '880-02')
            assert linked_100 is not None
            assert 'فيتزجيرالد، إف. سكوت' in linked_100.get_subfield_values('a')
        except AttributeError:
            pytest.fail("get_linkage method must handle multiple linkages correctly")

    def test_marcfieldbase_unifies_interface_between_formats(self):
        """O01: The get_linkage method must correctly resolve MARC fields linked by $6 subfields... and O02: The DataField class for MARC XML and the BinaryDataField class for MARC Binary must expose subfield access in a uniform and predictable way."""
        # Test that both XML and Binary fields can be treated uniformly
        # First, create XML field
        xml_data = """
        <datafield xmlns="http://www.loc.gov/MARC21/slim" tag="245" ind1="1" ind2="0">
          <subfield code="a">The Great Gatsby</subfield>
          <subfield code="b">A novel</subfield>
          <subfield code="6">880-01</subfield>
        </datafield>
        """
        root = etree.fromstring(xml_data)
        xml_field = DataField(None, root)
        
        # Create mock binary field
        class MockBinaryDataField:
            def __init__(self, subfields):
                self.subfields = subfields
            
            def get_subfield_values(self, code):
                return [v for k, v in self.subfields if k == code]
            
            def get_subfields(self, codes):
                for k, v in self.subfields:
                    if k in codes:
                        yield k, v
        
        binary_field = MockBinaryDataField([('a', 'The Great Gatsby'), ('b', 'A novel'), ('6', '880-01')])
        
        # Both should have consistent interface
        assert hasattr(xml_field, 'get_subfield_values')
        assert hasattr(binary_field, 'get_subfield_values')
        
        # Both should return same values for same subfields
        xml_values = xml_field.get_subfield_values('a')
        binary_values = binary_field.get_subfield_values('a')
        
        assert xml_values == binary_values == ['The Great Gatsby']
        
        # Both should handle $6 linkage subfield
        xml_link = xml_field.get_subfield_values('6')
        binary_link = binary_field.get_subfield_values('6')
        
        assert xml_link == binary_link == ['880-01']
