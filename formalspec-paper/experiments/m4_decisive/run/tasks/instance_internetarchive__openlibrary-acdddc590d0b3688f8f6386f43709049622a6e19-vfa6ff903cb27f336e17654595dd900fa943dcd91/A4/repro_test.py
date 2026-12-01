import pytest
from unittest import mock

from openlibrary.solr.data_provider import DataProvider, LegacyDataProvider, BetterDataProvider, get_data_provider


class MockSite:
    """Mock site object that tracks call counts for get_many calls."""
    def __init__(self):
        self.call_count = 0
        self.docs_by_key = {}

    def get_many(self, keys):
        self.call_count += 1
        docs = []
        for key in keys:
            if key in self.docs_by_key:
                docs.append(mock.Mock(key=key, dict=lambda: self.docs_by_key[key]))
            else:
                # Return a minimal doc for unknown keys
                docs.append(mock.Mock(key=key, dict=lambda: {"key": key, "type": {"key": "/type/delete"}}))
        return docs

    def get(self, key):
        self.call_count += 1
        if key in self.docs_by_key:
            return mock.Mock(key=key, dict=lambda: self.docs_by_key[key])
        return mock.Mock(key=key, dict=lambda: {"key": key, "type": {"key": "/type/delete"}})


class TestObligateM4:
    """Tests for the obligations in the change request."""

    def test_O01_constructor_parameters(self):
        """O01: The data provider should accept optional `site`, `db`, and `ia_db` parameters in its constructor."""
        # Test that BetterDataProvider accepts these parameters
        site = MockSite()
        db = mock.Mock()
        ia_db = mock.Mock()
        
        # This should not raise TypeError
        provider = BetterDataProvider(site=site, db=db, ia_db=ia_db)
        
        # Verify they are stored (we can check attributes since we need to verify they're set)
        assert hasattr(provider, 'site')
        assert hasattr(provider, 'db')
        assert hasattr(provider, 'ia_db')
        
        # Also test LegacyDataProvider accepts them (though it may not use them)
        legacy_provider = LegacyDataProvider(site=site, db=db, ia_db=ia_db)
        assert hasattr(legacy_provider, 'site') or True  # Legacy may not store, but shouldn't fail

    def test_O02_caching_get_document(self):
        """O02: The data provider should implement an internal caching mechanism such that repeated calls to `get_document(key)` with the same string key return a cached result."""
        site = MockSite()
        # Add a doc to the mock site
        site.docs_by_key["/books/OL1M"] = {"key": "/books/OL1M", "title": "Test Book"}
        
        provider = BetterDataProvider()
        # Monkey patch the site to use our mock
        provider.site = site
        
        # First call should hit the site
        doc1 = provider.get_document("/books/OL1M")
        assert doc1["key"] == "/books/OL1M"
        assert site.call_count == 1
        
        # Second call with same key should use cache
        doc2 = provider.get_document("/books/OL1M")
        assert doc2["key"] == "/books/OL1M"
        assert site.call_count == 1  # Should not increase

    def test_O03_clear_cache_resets_cache(self):
        """O03: The data provider must expose a `clear_cache()` method that resets all internal caches."""
        site = MockSite()
        site.docs_by_key["/books/OL1M"] = {"key": "/books/OL1M", "title": "Test Book"}
        
        provider = BetterDataProvider()
        provider.site = site
        
        # First call populates cache
        doc1 = provider.get_document("/books/OL1M")
        assert site.call_count == 1
        
        # Second call uses cache
        doc2 = provider.get_document("/books/OL1M")
        assert site.call_count == 1
        
        # Clear cache
        provider.clear_cache()
        
        # Third call should hit site again
        doc3 = provider.get_document("/books/OL1M")
        assert site.call_count == 2

    def test_O04_cache_observability_via_call_count(self):
        """O04: The caching behavior must be observable through changes in call counts to the backing site object."""
        site = MockSite()
        site.docs_by_key["/books/OL1M"] = {"key": "/books/OL1M", "title": "Test Book"}
        
        provider = BetterDataProvider()
        provider.site = site
        
        # Initial state: no calls
        assert site.call_count == 0
        
        # First call: should increment
        provider.get_document("/books/OL1M")
        assert site.call_count == 1
        
        # Second call with same key: should NOT increment
        provider.get_document("/books/OL1M")
        assert site.call_count == 1
        
        # After clear_cache: should increment on next call
        provider.clear_cache()
        provider.get_document("/books/OL1M")
        assert site.call_count == 2

    def test_O03_clear_cache_works_on_LegacyDataProvider(self):
        """O03: LegacyDataProvider must also implement clear_cache method."""
        provider = LegacyDataProvider()
        
        # Should not raise AttributeError
        assert hasattr(provider, 'clear_cache')
        
        # Should be callable
        provider.clear_cache()
        
        # Should not raise NotImplementedError (should be concrete implementation)
        try:
            provider.clear_cache()
        except NotImplementedError:
            pytest.fail("LegacyDataProvider.clear_cache should be concrete, not abstract")

    def test_O03_clear_cache_works_on_BetterDataProvider(self):
        """O03: BetterDataProvider must implement clear_cache method."""
        provider = BetterDataProvider()
        
        # Should not raise AttributeError
        assert hasattr(provider, 'clear_cache')
        
        # Should be callable
        provider.clear_cache()
        
        # Should not raise NotImplementedError
        try:
            provider.clear_cache()
        except NotImplementedError:
            pytest.fail("BetterDataProvider.clear_cache should be concrete, not abstract")

    def test_O01_constructor_with_site_parameter(self):
        """O01: BetterDataProvider should accept site parameter and use it instead of web.ctx.site."""
        site = MockSite()
        site.docs_by_key["/books/OL1M"] = {"key": "/books/OL1M", "title": "Test Book"}
        
        # Create provider with explicit site
        provider = BetterDataProvider(site=site)
        
        # Verify site is set
        assert provider.site == site
        
        # First call should use the provided site
        doc = provider.get_document("/books/OL1M")
        assert doc["key"] == "/books/OL1M"
        assert site.call_count == 1

    def test_O02_caching_works_across_multiple_keys(self):
        """O02: Caching should work for multiple different keys independently."""
        site = MockSite()
        site.docs_by_key["/books/OL1M"] = {"key": "/books/OL1M", "title": "Book 1"}
        site.docs_by_key["/works/OL2W"] = {"key": "/works/OL2W", "title": "Work 2"}
        
        provider = BetterDataProvider()
        provider.site = site
        
        # Get first document
        doc1 = provider.get_document("/books/OL1M")
        assert site.call_count == 1
        
        # Get second document
        doc2 = provider.get_document("/works/OL2W")
        assert site.call_count == 2
        
        # Get first document again - should not increment count
        doc3 = provider.get_document("/books/OL1M")
        assert site.call_count == 2
        
        # Get second document again - should not increment count
        doc4 = provider.get_document("/works/OL2W")
        assert site.call_count == 2
