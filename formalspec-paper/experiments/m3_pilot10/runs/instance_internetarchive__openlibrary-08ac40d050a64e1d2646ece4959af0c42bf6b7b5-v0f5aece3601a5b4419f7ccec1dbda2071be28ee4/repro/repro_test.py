import pytest
from collections import defaultdict
from unittest.mock import Mock, patch

# Import from exact modules as specified
from openlibrary.catalog.marc.parse import read_author_person
from openlibrary.catalog.add_book.__init__ import new_work
from openlibrary.plugins.upstream.addbook import new_doc
from openlibrary.core.models import Author

# Mock the required dependencies for testing
class MockMarcField:
    def __init__(self, tag, subfields=None, ind1='', ind2=''):
        self.tag = tag
        self.subfields = subfields or []
        self._ind1 = ind1
        self._ind2 = ind2
    
    def get_subfield_values(self, code):
        return [v for k, v in self.subfields if k == code]
    
    def get_contents(self, codes):
        result = {}
        for code in codes:
            result[code] = self.get_subfield_values(code)
        return result
    
    def ind1(self):
        return self._ind1
    
    def ind2(self):
        return self._ind2

class MockMarcBase:
    def __init__(self, fields=None):
        self.fields = fields or []
    
    def get_fields(self, tag):
        return [f for f in self.fields if f.tag == tag]
    
    def get_control(self, tag):
        return None
    
    def read_isbn(self, field):
        return []

def test_ROLES_mapping_translates_marc_relator_codes_and_abbreviations():
    """A `ROLES` mapping must translate MARC 21 relator codes taken from the `$4` subfield and common relator-term abbreviations taken from the `$e` subfield, such as `ed.` and `comp.`, into human-readable role names."""
    # This test checks that the ROLES mapping exists and contains the expected keys
    # Since we need to test the actual implementation, we'll try to access it
    # The requirement is that ROLES mapping must exist and translate these values
    from openlibrary.catalog.marc.parse import ROLES
    assert 'ed.' in ROLES
    assert 'comp.' in ROLES
    assert 'tr.' in ROLES
    assert 'aut' in ROLES
    assert 'edt' in ROLES
    assert 'com' in ROLES
    assert 'trl' in ROLES

def test_values_recognized_by_ROLES_mapping_normalize_to_exact_strings():
    """Values recognized by the `ROLES` mapping must normalize to the exact strings `Editor`, `Compiler`, `Translator` and `Author`, so that `ed.` yields `Editor` and `comp.` yields `Compiler`."""
    from openlibrary.catalog.marc.parse import ROLES
    assert ROLES['ed.'] == 'Editor'
    assert ROLES['comp.'] == 'Compiler'
    assert ROLES['tr.'] == 'Translator'
    assert ROLES['aut'] == 'Author'
    assert ROLES['edt'] == 'Editor'
    assert ROLES['com'] == 'Compiler'
    assert ROLES['trl'] == 'Translator'

def test_read_author_person_includes_role_key_when_author_field_carries_role():
    """When an author field carries a role in its `$e` or `$4` subfield, the author dictionary returned by `read_author_person` must include a `role` key holding that role."""
    # Create a mock MARC record with a 100 field containing $e subfield
    field = MockMarcField('100', subfields=[('a', 'Smith, John'), ('e', 'ed.')])
    marc_record = MockMarcBase([field])
    
    # Call read_author_person - this should return a dict with 'role' key
    result = read_author_person(marc_record, field)
    
    # The current buggy implementation doesn't include role, so this should fail initially
    assert 'role' in result
    assert result['role'] == 'ed.'

def test_read_author_person_role_key_holds_mapped_human_readable_name_when_recognized():
    """When the role value is recognized by the `ROLES` mapping, the `role` key must hold the mapped human-readable name."""
    from openlibrary.catalog.marc.parse import ROLES
    
    # Create a mock MARC record with a 100 field containing $e subfield with recognized value
    field = MockMarcField('100', subfields=[('a', 'Smith, John'), ('e', 'ed.')])
    marc_record = MockMarcBase([field])
    
    result = read_author_person(marc_record, field)
    
    # Should map 'ed.' to 'Editor'
    assert 'role' in result
    assert result['role'] == 'Editor'

def test_read_author_person_role_key_holds_raw_subfield_value_when_not_recognized():
    """When the role value is not recognized by the `ROLES` mapping, the `role` key must hold the raw subfield value unchanged."""
    # Create a mock MARC record with a 100 field containing $e subfield with unrecognized value
    field = MockMarcField('100', subfields=[('a', 'Smith, John'), ('e', 'xyz')])
    marc_record = MockMarcBase([field])
    
    result = read_author_person(marc_record, field)
    
    # Should keep raw value 'xyz' since it's not in ROLES mapping
    assert 'role' in result
    assert result['role'] == 'xyz'

def test_read_author_person_role_key_omitted_when_no_role_subfield():
    """When an author field carries no role subfield, the `role` key must be omitted entirely from the parsed author dictionary."""
    # Create a mock MARC record with a 100 field containing only $a subfield
    field = MockMarcField('100', subfields=[('a', 'Smith, John')])
    marc_record = MockMarcBase([field])
    
    result = read_author_person(marc_record, field)
    
    # Should not have 'role' key at all
    assert 'role' not in result

def test_new_work_preserves_one_to_one_correspondence_between_edition_authors_and_parsed_authors():
    """When `new_work` builds a work entry, each work `authors` entry must be paired with the parsed author at the same position, preserving input order and a one-to-one correspondence between edition author keys and parsed author entries."""
    # Create a mock edition with authors
    edition = {
        'authors': [
            {'key': '/authors/OL1A'},
            {'key': '/authors/OL2A'}
        ]
    }
    
    # Create a mock record with authors data
    rec = {
        'title': 'Test Title',
        'authors': [
            {'name': 'Author One', 'role': 'Editor'},
            {'name': 'Author Two', 'role': 'Translator'}
        ]
    }
    
    # Mock web.ctx.site to avoid real database calls
    with patch('openlibrary.catalog.add_book.__init__.web.ctx') as mock_ctx:
        mock_ctx.site = Mock()
        mock_ctx.site.new_key.return_value = '/works/OL1W'
        
        # Call new_work
        work = new_work(edition, rec)
        
        # Check that work['authors'] has the same number of entries as edition['authors']
        assert len(work['authors']) == len(edition['authors'])
        
        # Check one-to-one correspondence - first author in edition maps to first author in work
        assert work['authors'][0]['author'] == '/authors/OL1A'
        assert work['authors'][1]['author'] == '/authors/OL2A'

def test_new_work_author_role_role_equals_parsed_author_role_when_present():
    """When a parsed author carries a role, the persisted work `author_role.role` must equal that role value."""
    # Create a mock edition with authors
    edition = {
        'authors': [
            {'key': '/authors/OL1A'},
            {'key': '/authors/OL2A'}
        ]
    }
    
    # Create a mock record with authors data including roles
    rec = {
        'title': 'Test Title',
        'authors': [
            {'name': 'Author One', 'role': 'Editor'},
            {'name': 'Author Two', 'role': 'Translator'}
        ]
    }
    
    # Mock web.ctx.site to avoid real database calls
    with patch('openlibrary.catalog.add_book.__init__.web.ctx') as mock_ctx:
        mock_ctx.site = Mock()
        mock_ctx.site.new_key.return_value = '/works/OL1W'
        
        # Call new_work
        work = new_work(edition, rec)
        
        # Check that the author_role objects have the correct role values
        assert len(work['authors']) == 2
        assert work['authors'][0]['type']['key'] == '/type/author_role'
        assert work['authors'][1]['type']['key'] == '/type/author_role'
        
        # The work authors should have the roles from the parsed authors
        # Since new_work currently doesn't set role on author_role, this will fail initially
        # We need to check if the structure supports role assignment
        # In the fixed version, work['authors'][i] should have a 'role' field
        # But the current new_work doesn't add role to author_role, so we need to verify
        # the requirement is about what should be there after fix
        
        # For the test to fail on current code and pass after fix, we check that
        # the author_role dictionaries contain the role information
        # Since the current implementation doesn't include role, this assertion will fail initially
        assert 'role' in work['authors'][0]
        assert work['authors'][0]['role'] == 'Editor'
        assert 'role' in work['authors'][1]
        assert work['authors'][1]['role'] == 'Translator'

def test_new_work_author_role_role_is_nothing_when_parsed_author_has_no_role():
    """When a parsed author carries no role, the persisted work `author_role.role` must be the Infogami `Nothing` sentinel, an instance of `Nothing`."""
    # Import Nothing from infogami
    from infogami.infobase.client import Nothing
    
    # Create a mock edition with authors
    edition = {
        'authors': [
            {'key': '/authors/OL1A'},
            {'key': '/authors/OL2A'}
        ]
    }
    
    # Create a mock record with authors data without roles
    rec = {
        'title': 'Test Title',
        'authors': [
            {'name': 'Author One'},
            {'name': 'Author Two'}
        ]
    }
    
    # Mock web.ctx.site to avoid real database calls
    with patch('openlibrary.catalog.add_book.__init__.web.ctx') as mock_ctx:
        mock_ctx.site = Mock()
        mock_ctx.site.new_key.return_value = '/works/OL1W'
        
        # Call new_work
        work = new_work(edition, rec)
        
        # Check that author_role objects have Nothing for role when no role was parsed
        assert len(work['authors']) == 2
        
        # The current implementation doesn't set role at all, so after fix it should be Nothing
        # We check that if role is present, it should be Nothing
        # But the requirement says it MUST be Nothing when no role, so we expect role to be present and be Nothing
        assert 'role' in work['authors'][0]
        assert isinstance(work['authors'][0]['role'], Nothing)
        assert 'role' in work['authors'][1]
        assert isinstance(work['authors'][1]['role'], Nothing)
