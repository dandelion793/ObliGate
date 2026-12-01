import pytest
import web

from infogami.infobase import client, common
from openlibrary.plugins.upstream.addbook import make_work
from openlibrary.plugins.upstream.models import Author
from openlibrary.utils import dicthash


def setup_module(mod):
    # Set up web.config for db_parameters to avoid errors
    web.config.db_parameters = dict(dbn="sqlite", db=":memory:")
    
    # Mock web.ctx.site for the tests
    class MockSite(client.Site):
        class Seq:
            def next_value(self, name):
                return 1

        def __init__(self):
            self.seq = self.Seq()
            self.store = {}
            self.docs = {}
            self.query_results = {}

        def get(self, key):
            doc = self.docs.get(key)
            if not doc:
                return None
            data = self._process_dict(common.parse_query(doc))
            return client.create_thing(self, key, data)

        def things(self, query):
            return self.query_results.get(dicthash(query), [])

        def add_query(self, query, result):
            self.query_results[dicthash(query)] = result

        def get_dict(self, key):
            return self.get(key).dict() if self.get(key) else {}

        def get_many(self, keys):
            return [self.get(k) for k in keys]

        def _get_backreferences(self, thing):
            return {}

        def save_many(self, docs, comment=None, data=None, action=None):
            data = data or {}
            self.add(docs)
            return [{'key': d['key'], 'revision': 1} for d in docs]

        def add(self, docs):
            self.docs.update((doc['key'], doc) for doc in docs)

        def new(self, key, data):
            # Return a simple mock object that has the required attributes
            class MockThing:
                def __init__(self, key, data):
                    self.key = key
                    self.data = data
                    # Make it behave like a web.Storage object
                    for k, v in data.items():
                        setattr(self, k, v)
                
                def dict(self):
                    return self.data
            
            return MockThing(key, data)
    
    # Set up the mock site
    web.ctx.site = MockSite()


def test_make_work_with_no_author_fields_O06_O05():
    """O06: make_work should set the "authors" field to an empty list when the input document does not provide matching author keys and names.
    O05: make_work should populate the "authors" field by iterating over the author keys and author names provided in the input document, creating each author using make_author."""
    # Test with document that has no author_key or author_name
    doc = {
        "title": "Test Book",
        "key": "/works/OL1W"
    }
    
    # This should not raise KeyError and should return a work with empty authors list
    work = make_work(doc)
    
    # Check that authors is an empty list
    assert work.authors == []
    
    # Check that other required fields are set
    assert work.cover_url == "/images/icons/avatar_book-sm.png"
    assert work.ia == []
    assert work.first_publish_year is None


def test_make_work_with_missing_author_key_O06():
    """O06: make_work should set the "authors" field to an empty list when the input document does not provide matching author keys and names."""
    # Test with document that has author_name but no author_key
    doc = {
        "title": "Test Book",
        "author_name": ["John Doe"],
        "key": "/works/OL1W"
    }
    
    # This should not raise KeyError and should return a work with empty authors list
    work = make_work(doc)
    
    assert work.authors == []


def test_make_work_with_missing_author_name_O06():
    """O06: make_work should set the "authors" field to an empty list when the input document does not provide matching author keys and names."""
    # Test with document that has author_key but no author_name
    doc = {
        "title": "Test Book",
        "author_key": ["/authors/OL1A"],
        "key": "/works/OL1W"
    }
    
    # This should not raise KeyError and should return a work with empty authors list
    work = make_work(doc)
    
    assert work.authors == []


def test_make_work_with_author_fields_O05():
    """O05: make_work should populate the "authors" field by iterating over the author keys and author names provided in the input document, creating each author using make_author."""
    # Test with document that has both author_key and author_name
    doc = {
        "title": "Test Book",
        "author_key": ["/authors/OL1A", "/authors/OL2A"],
        "author_name": ["John Doe", "Jane Smith"],
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    # Should have 2 authors
    assert len(work.authors) == 2
    # Check that authors were created (they should be objects with key and name attributes)
    assert hasattr(work.authors[0], 'key')
    assert hasattr(work.authors[0], 'name')
    assert work.authors[0].name == "John Doe"
    assert work.authors[1].name == "Jane Smith"


def test_make_work_cover_url_default_O07():
    """O07: make_work should ensure the field "cover_url" is set to "/images/icons/avatar_book-sm.png" when it is not present in the input document."""
    doc = {
        "title": "Test Book",
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    assert work.cover_url == "/images/icons/avatar_book-sm.png"


def test_make_work_cover_url_preserved_O07():
    """O07: make_work should ensure the field "cover_url" is set to "/images/icons/avatar_book-sm.png" when it is not present in the input document."""
    doc = {
        "title": "Test Book",
        "cover_url": "/custom/cover.jpg",
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    assert work.cover_url == "/custom/cover.jpg"


def test_make_work_ia_default_O08():
    """O08: make_work should ensure the fields "ia" and "first_publish_year" are included in the result, defaulting to an empty list and None when not provided in the input document."""
    doc = {
        "title": "Test Book",
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    assert work.ia == []
    assert work.first_publish_year is None


def test_make_work_first_publish_year_default_O08():
    """O08: make_work should ensure the fields "ia" and "first_publish_year" are included in the result, defaulting to an empty list and None when not provided in the input document."""
    doc = {
        "title": "Test Book",
        "ia": ["test-ia-id"],
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    assert work.ia == ["test-ia-id"]
    assert work.first_publish_year is None


def test_make_work_preserves_other_fields_O09():
    """O09: make_work should return the fully constructed web.Storage object containing the preserved document fields together with the required defaults and the processed "authors"."""
    doc = {
        "title": "Test Book",
        "subtitle": "A Great Book",
        "description": "This is a test book",
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    # Check that original fields are preserved
    assert work.title == "Test Book"
    assert work.subtitle == "A Great Book"
    assert work.description == "This is a test book"
    assert work.key == "/works/OL1W"
    
    # Check that required defaults are applied
    assert work.authors == []
    assert work.cover_url == "/images/icons/avatar_book-sm.png"
    assert work.ia == []
    assert work.first_publish_year is None


def test_make_work_with_partial_author_lists_O06():
    """O06: make_work should set the "authors" field to an empty list when the input document does not provide matching author keys and names."""
    # Test with mismatched lengths - should still result in empty authors list
    doc = {
        "title": "Test Book",
        "author_key": ["/authors/OL1A", "/authors/OL2A"],
        "author_name": ["John Doe"],  # Only one name for two keys
        "key": "/works/OL1W"
    }
    
    work = make_work(doc)
    
    assert work.authors == []
