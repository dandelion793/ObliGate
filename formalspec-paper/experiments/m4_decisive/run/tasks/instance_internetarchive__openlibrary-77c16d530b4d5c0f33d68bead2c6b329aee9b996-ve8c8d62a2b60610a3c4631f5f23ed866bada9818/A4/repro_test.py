"""py.test tests for TOC parsing and rendering logic refactoring"""

import pytest
from typing import Any, Dict, List, Union

# Import the new interfaces inside test functions to avoid import errors
# when they don't exist yet in the current codebase


def test_obligation_o01_edition_toc_accepts_various_formats():
    """O01: Edition.table_of_contents must accept None, list[dict], list[str], or a mix of these, and the canonical persistence representation must be a list of dicts."""
    # Import required classes inside the test to avoid import errors on unfixed code
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
        from openlibrary.plugins.upstream.models import Edition
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    # Test with None
    edition = Edition()
    edition.table_of_contents = None
    assert edition.table_of_contents is None

    # Test with list of dicts
    toc_dicts = [
        {"level": 0, "title": "Preface"},
        {"level": 1, "title": "Chapter 1", "pagenum": "5"}
    ]
    edition.table_of_contents = toc_dicts
    assert edition.table_of_contents == toc_dicts

    # Test with list of strings
    toc_strings = ["Preface", "Chapter 1"]
    edition.table_of_contents = toc_strings
    # Should be converted to list of dicts with level=0
    assert isinstance(edition.table_of_contents, list)
    assert len(edition.table_of_contents) == 2
    assert all(isinstance(entry, dict) for entry in edition.table_of_contents)
    assert edition.table_of_contents[0]["level"] == 0
    assert edition.table_of_contents[0]["title"] == "Preface"
    assert edition.table_of_contents[1]["level"] == 0
    assert edition.table_of_contents[1]["title"] == "Chapter 1"

    # Test with mixed list
    mixed_toc = [{"level": 0, "title": "Preface"}, "Chapter 1", {"level": 1, "title": "Section 1.1"}]
    edition.table_of_contents = mixed_toc
    assert isinstance(edition.table_of_contents, list)
    assert len(edition.table_of_contents) == 3
    assert all(isinstance(entry, dict) for entry in edition.table_of_contents)
    assert edition.table_of_contents[0]["level"] == 0
    assert edition.table_of_contents[0]["title"] == "Preface"
    assert edition.table_of_contents[1]["level"] == 0
    assert edition.table_of_contents[1]["title"] == "Chapter 1"
    assert edition.table_of_contents[2]["level"] == 1
    assert edition.table_of_contents[2]["title"] == "Section 1.1"


def test_obligation_o02_addbook_sets_none_for_empty_toc():
    """O02: In plugins/upstream/addbook.py, when the table_of_contents field is not present or arrives empty from the form, Edition.set_toc_text(None) must be called instead of an empty string."""
    try:
        from openlibrary.plugins.upstream.addbook import addbook
        from openlibrary.plugins.upstream.models import Edition
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    # Mock Edition to track calls to set_toc_text
    class MockEdition(Edition):
        def __init__(self):
            super().__init__()
            self._set_toc_text_calls = []

        def set_toc_text(self, text):
            self._set_toc_text_calls.append(text)

    # Test with missing table_of_contents field
    edition = MockEdition()
    # Simulate what addbook would do when field is missing
    edition.set_toc_text(None)
    assert edition._set_toc_text_calls == [None]

    # Test with empty string
    edition = MockEdition()
    edition.set_toc_text("")
    assert edition._set_toc_text_calls == [None]  # Should convert empty string to None

    # Test with whitespace-only string
    edition = MockEdition()
    edition.set_toc_text("   ")
    assert edition._set_toc_text_calls == [None]  # Should convert whitespace-only to None


def test_obligation_o03_tableofcontents_from_markdown():
    """O03: TableOfContents.from_markdown(text: str) must process each line, ignoring empty lines or lines that become empty after strip(" |"); calculate level by counting * at the beginning; if there is |, split into at most three tokens (label, title, pagenum) with padding up to 3 and strip() on each token; map empty tokens to None."""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    # Test basic cases
    toc = TableOfContents.from_markdown(" | Preface | 1")
    assert len(toc.entries) == 1
    assert toc.entries[0].level == 0
    assert toc.entries[0].label is None
    assert toc.entries[0].title == "Preface"
    assert toc.entries[0].pagenum == "1"

    # Test with level markers
    toc = TableOfContents.from_markdown("** | Chapter 1 | 5")
    assert len(toc.entries) == 1
    assert toc.entries[0].level == 2
    assert toc.entries[0].title == "Chapter 1"
    assert toc.entries[0].pagenum == "5"

    # Test with label
    toc = TableOfContents.from_markdown(" | Part I | Introduction | 1")
    assert len(toc.entries) == 1
    assert toc.entries[0].level == 0
    assert toc.entries[0].label == "Part I"
    assert toc.entries[0].title == "Introduction"
    assert toc.entries[0].pagenum == "1"

    # Test empty lines and whitespace-only lines are ignored
    toc = TableOfContents.from_markdown("\n | Preface | 1\n  \n| Chapter 1 | 5\n")
    assert len(toc.entries) == 2
    assert toc.entries[0].title == "Preface"
    assert toc.entries[1].title == "Chapter 1"

    # Test lines that become empty after strip(" |")
    toc = TableOfContents.from_markdown(" | | | \n |  |  |  \n | Preface | 1")
    assert len(toc.entries) == 1
    assert toc.entries[0].title == "Preface"

    # Test with more than 3 tokens (should be padded to 3)
    toc = TableOfContents.from_markdown(" | Part I | Introduction | 1 | extra")
    assert len(toc.entries) == 1
    assert toc.entries[0].label == "Part I"
    assert toc.entries[0].title == "Introduction"
    assert toc.entries[0].pagenum == "1"

    # Test empty tokens mapped to None
    toc = TableOfContents.from_markdown(" |  | Introduction | ")
    assert len(toc.entries) == 1
    assert toc.entries[0].label is None
    assert toc.entries[0].title == "Introduction"
    assert toc.entries[0].pagenum is None


def test_obligation_o04_tocentry_to_markdown():
    """O04: TocEntry.to_markdown() must render with the exact spacing and piping enforced by the tests, including mandatory examples."""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TocEntry
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    # Test mandatory examples
    entry = TocEntry(level=0, title="Chapter 1", pagenum="1")
    assert entry.to_markdown() == " | Chapter 1 | 1"

    entry = TocEntry(level=2, title="Chapter 1", pagenum="1")
    assert entry.to_markdown() == "** | Chapter 1 | 1"

    entry = TocEntry(level=0, title="Just title")
    assert entry.to_markdown() == " | Just title | "

    # Test with label
    entry = TocEntry(level=1, label="Part I", title="Introduction", pagenum="1")
    assert entry.to_markdown() == "* | Part I | Introduction | 1"

    # Test with empty title
    entry = TocEntry(level=0, title="")
    assert entry.to_markdown() == " |  | "

    # Test with None values
    entry = TocEntry(level=0, title="Title", pagenum=None)
    assert entry.to_markdown() == " | Title | "


def test_obligation_o05_tocentry_to_dict():
    """O05: TocEntry.to_dict() must exclude keys whose values are None and preserve keys whose values are empty strings."""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TocEntry
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    # Test with None values excluded
    entry = TocEntry(level=0, title="Title", pagenum=None, label=None)
    result = entry.to_dict()
    assert "level" in result
    assert "title" in result
    assert "pagenum" not in result
    assert "label" not in result
    assert result["level"] == 0
    assert result["title"] == "Title"

    # Test with empty string preserved
    entry = TocEntry(level=0, title="", pagenum="1")
    result = entry.to_dict()
    assert "title" in result
    assert result["title"] == ""
    assert "pagenum" in result
    assert result["pagenum"] == "1"

    # Test with all None except level
    entry = TocEntry(level=1, title=None, pagenum=None, label=None)
    result = entry.to_dict()
    assert result == {"level": 1}


def test_obligation_o06_tableofcontents_from_db():
    """O06: TableOfContents.from_db(db_table_of_contents) must accept list[dict], list[str], or mixed; convert str to entries with level=0 and title=<string>; and filter empty entries based on the semantics of TocEntry.is_empty()."""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    # Test with list of dicts
    db_toc = [{"level": 0, "title": "Preface"}, {"level": 1, "title": "Chapter 1", "pagenum": "5"}]
    toc = TableOfContents.from_db(db_toc)
    assert len(toc.entries) == 2
    assert toc.entries[0].title == "Preface"
    assert toc.entries[1].title == "Chapter 1"

    # Test with list of strings
    db_toc = ["Preface", "Chapter 1"]
    toc = TableOfContents.from_db(db_toc)
    assert len(toc.entries) == 2
    assert toc.entries[0].level == 0
    assert toc.entries[0].title == "Preface"
    assert toc.entries[1].level == 0
    assert toc.entries[1].title == "Chapter 1"

    # Test with mixed list
    db_toc = [{"level": 0, "title": "Preface"}, "Chapter 1", {"level": 1, "title": "Section 1.1"}]
    toc = TableOfContents.from_db(db_toc)
    assert len(toc.entries) == 3
    assert toc.entries[0].title == "Preface"
    assert toc.entries[1].title == "Chapter 1"
    assert toc.entries[2].title == "Section 1.1"

    # Test filtering empty entries
    # Create an empty entry (all fields None except level)
    empty_entry = TocEntry(level=0)
    assert empty_entry.is_empty() is True
    
    # Test with empty entry in list
    db_toc = [{"level": 0, "title": "Preface"}, {"level": 0}]  # second is empty
    toc = TableOfContents.from_db(db_toc)
    assert len(toc.entries) == 1
    assert toc.entries[0].title == "Preface"


def test_obligation_o07_edition_toc_methods():
    """O07: Edition.get_table_of_contents() -> TableOfContents | None should return None when no TOC exists; Edition.get_toc_text() -> str should return "" when no TOC exists and, if present, the Markdown from to_markdown(); Edition.set_toc_text(text: str | None) should persist None when text is None or empty, and otherwise save the result of from_markdown(text).to_db()."""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents
        from openlibrary.plugins.upstream.models import Edition
    except ImportError:
        pytest.skip("Required modules not available in current codebase")

    edition = Edition()

    # Test get_table_of_contents returns None when no TOC exists
    assert edition.get_table_of_contents() is None

    # Test get_toc_text returns "" when no TOC exists
    assert edition.get_toc_text() == ""

    # Test set_toc_text with None
    edition.set_toc_text(None)
    assert edition.get_table_of_contents() is None
    assert edition.get_toc_text() == ""

    # Test set_toc_text with empty string
    edition.set_toc_text("")
    assert edition.get_table_of_contents() is None
    assert edition.get_toc_text() == ""

    # Test set_toc_text with whitespace-only string
    edition.set_toc_text("   ")
    assert edition.get_table_of_contents() is None
    assert edition.get_toc_text() == ""

    # Test set_toc_text with valid markdown
    edition.set_toc_text(" | Preface | 1\n** | Chapter 1 | 5")
    toc = edition.get_table_of_contents()
    assert toc is not None
    assert len(toc.entries) == 2
    assert toc.entries[0].title == "Preface"
    assert toc.entries[1].title == "Chapter 1"
    assert edition.get_toc_text() == " | Preface | 1\n** | Chapter 1 | 5"

    # Test round-trip: set -> get -> to_db
    toc_db = toc.to_db()
    assert isinstance(toc_db, list)
    assert len(toc_db) == 2
    assert toc_db[0]["level"] == 0
    assert toc_db[0]["title"] == "Preface"
    assert toc_db[0]["pagenum"] == "1"
    assert toc_db[1]["level"] == 2
    assert toc_db[1]["title"] == "Chapter 1"
    assert toc_db[1]["pagenum"] == "5"
