import pytest

def test_process_cover_url_missing_cover():
    """O07: If `cover` is missing, return `None` and leave the edition unchanged."""
    # Import inside function to avoid import error before the function exists
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {"title": "Test Book", "authors": []}
    allowed_hosts = ["archive.org", "covers.openlibrary.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url is None
    assert updated_edition == edition
    assert "cover" not in updated_edition


def test_process_cover_url_supported_host_http():
    """O01, O02, O04: Process cover URL with supported host (HTTP, case-insensitive)."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": "http://archive.org/cover.jpg"
    }
    allowed_hosts = ["archive.org", "covers.openlibrary.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url == "http://archive.org/cover.jpg"
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition


def test_process_cover_url_supported_host_https():
    """O02, O04: Process cover URL with supported host (HTTPS, case-insensitive)."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": "https://COVERS.OPENLIBRARY.ORG/cover.jpg"
    }
    allowed_hosts = ["archive.org", "covers.openlibrary.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url == "https://COVERS.OPENLIBRARY.ORG/cover.jpg"
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition


def test_process_cover_url_unsupported_host():
    """O01, O03: Ignore cover URL with unsupported host and remove the key."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": "https://example.com/cover.jpg"
    }
    allowed_hosts = ["archive.org", "covers.openlibrary.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url is None
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition


def test_process_cover_url_case_insensitive_host_matching():
    """O02: Hostname comparison must be case-insensitive."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": "https://ARCHIVE.ORG/cover.jpg"
    }
    allowed_hosts = ["archive.org", "covers.openlibrary.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url == "https://ARCHIVE.ORG/cover.jpg"
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition


def test_process_cover_url_empty_allowed_hosts():
    """O07: With empty allowed hosts list, no cover should be processed."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": "https://archive.org/cover.jpg"
    }
    allowed_hosts = []
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url is None
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition


def test_process_cover_url_none_cover_value():
    """O07: Handle edge case where cover value is None."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": None
    }
    allowed_hosts = ["archive.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url is None
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition


def test_process_cover_url_non_string_cover_value():
    """O07: Handle edge case where cover value is not a string."""
    from openlibrary.catalog.add_book import process_cover_url
    
    edition = {
        "title": "Test Book",
        "cover": 123
    }
    allowed_hosts = ["archive.org"]
    
    cover_url, updated_edition = process_cover_url(edition, allowed_hosts)
    
    assert cover_url is None
    assert updated_edition == {"title": "Test Book"}
    assert "cover" not in updated_edition
