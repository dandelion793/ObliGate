import json
from openlibrary.plugins.upstream.table_of_contents import TocEntry, TableOfContents


class TestLeakfreeRepro:
    def test_to_markdown_joins_base_fields_with_exactly_space_pipe_space(self):
        """`TocEntry.to_markdown()` must join its three base fields (the level-and-label segment, the title, and the page number) with exactly `" | "` (space, pipe, space). An empty title or page number must still occupy its column."""
        entry = TocEntry(level=1, label="ch1", title="Chapter 1", pagenum="1")
        result = entry.to_markdown()
        # Should have exactly " | " separators, not " |" or "| " or "  |  "
        assert " | " in result
        assert " |" not in result or result.count(" | ") == 2
        # Verify the exact pattern appears twice
        assert result.count(" | ") == 2

    def test_to_markdown_level_and_label_segment_format(self):
        """The level-and-label segment is that many `*` characters for the entry level, plus the label only when a label is present. When there is no label, no extra space is inserted between the asterisks and the first `" | "` separator."""
        # Level 2, no label
        entry = TocEntry(level=2, title="Chapter 1", pagenum="1")
        result = entry.to_markdown()
        assert result.startswith("** | ")
        
        # Level 1 with label
        entry = TocEntry(level=1, label="ch1", title="Chapter 1", pagenum="1")
        result = entry.to_markdown()
        assert result.startswith("* ch1 | ")
        
        # Level 0 with label
        entry = TocEntry(level=0, label="preface", title="Preface", pagenum="i")
        result = entry.to_markdown()
        assert result.startswith(" | preface | ")

    def test_to_markdown_level_0_no_label_leading_space(self):
        """For a level-0 entry with no label, the level-and-label segment is empty, so the serialized line begins with exactly one space before the first `|`. The line must not begin with two spaces."""
        entry = TocEntry(level=0, title="Chapter 1", pagenum="1")
        result = entry.to_markdown()
        assert result.startswith(" | ")
        assert not result.startswith("  | ")
        assert result[0] == " "
        assert result[1] == "|"

    def test_to_markdown_includes_fourth_json_column_for_optional_metadata(self):
        """When an entry has optional metadata (`authors`, `subtitle`, or `description` whose value is not `None`), `to_markdown()` must append a fourth column that is a JSON object of those fields, encoded with compact standard-library JSON (a space after each colon and each comma). Entries with no optional metadata must have only the three base columns."""
        # Entry with authors
        entry = TocEntry(level=0, title="Chapter 1", pagenum="1", authors=[{"name": "Author 1"}])
        result = entry.to_markdown()
        assert result.count(" | ") == 3  # Four columns means three separators
        assert '{"authors": [{"name": "Author 1"}]}' in result
        
        # Entry without optional metadata
        entry = TocEntry(level=0, title="Chapter 1", pagenum="1")
        result = entry.to_markdown()
        assert result.count(" | ") == 2  # Three columns means two separators
        assert "{" not in result or '"authors"' not in result

    def test_from_markdown_parses_fourth_json_column_and_restores_metadata(self):
        """`TocEntry.from_markdown()` must parse that same pipe layout, including an optional fourth JSON column, and restore the base fields plus any extra metadata keys from that JSON."""
        # Parse entry with authors
        line = ' | Just title |  | {"authors": [{"name": "Author 1"}]}'
        entry = TocEntry.from_markdown(line)
        assert entry.level == 0
        assert entry.title == "Just title"
        assert entry.pagenum == ""
        assert entry.authors == [{"name": "Author 1"}]
        assert entry.subtitle is None
        assert entry.description is None

    def test_from_markdown_handles_line_without_pipes_as_plain_title(self):
        """A line that contains no `|` must be treated as a plain title at level 0, with no label, page number, or extra metadata."""
        line = "Chapter missing pipe"
        entry = TocEntry.from_markdown(line)
        assert entry.level == 0
        assert entry.title == "Chapter missing pipe"
        assert entry.label is None
        assert entry.pagenum is None
        assert entry.authors is None
        assert entry.subtitle is None
        assert entry.description is None

    def test_to_markdown_level_0_title_only_returns_exactly_one_leading_space(self):
        """`TocEntry(level=0, title="Just title").to_markdown()` must return `" | Just title | "`."""
        entry = TocEntry(level=0, title="Just title")
        result = entry.to_markdown()
        assert result == " | Just title | "

    def test_to_markdown_level_0_empty_title_returns_exactly_one_leading_space(self):
        """`TocEntry(level=0, title="", authors=[{"name": "Author 1"}]).to_markdown()` must return `' |  |  | {"authors": [{"name": "Author 1"}]}'`."""
        entry = TocEntry(level=0, title="", authors=[{"name": "Author 1"}])
        result = entry.to_markdown()
        expected = ' |  |  | {"authors": [{"name": "Author 1"}]}'
        assert result == expected

    def test_round_trip_preserves_metadata(self):
        """Round trip from TocEntry to markdown and back preserves all metadata."""
        original = TocEntry(
            level=1,
            label="ch1",
            title="Chapter 1",
            pagenum="1",
            authors=[{"name": "Author 1"}],
            subtitle="Important Chapter",
            description="This chapter covers key concepts"
        )
        markdown = original.to_markdown()
        reconstructed = TocEntry.from_markdown(markdown)
        
        assert reconstructed.level == original.level
        assert reconstructed.label == original.label
        assert reconstructed.title == original.title
        assert reconstructed.pagenum == original.pagenum
        assert reconstructed.authors == original.authors
        assert reconstructed.subtitle == original.subtitle
        assert reconstructed.description == original.description

    def test_to_markdown_examples_match_exact_specification(self):
        """The exact output strings in the examples above are the authoritative specification for the serialization format."""
        # Example 1
        entry1 = TocEntry(level=0, title="Chapter 1", pagenum="1")
        assert entry1.to_markdown() == " | Chapter 1 | 1"
        
        # Example 2
        entry2 = TocEntry(level=2, title="Chapter 1", pagenum="1")
        assert entry2.to_markdown() == "** | Chapter 1 | 1"
        
        # Example 3
        entry3 = TocEntry(level=0, title="Just title")
        assert entry3.to_markdown() == " | Just title | "
        
        # Example 4 - verify no double space at start
        entry4 = TocEntry(level=0, title="Chapter 1", pagenum="1")
        result4 = entry4.to_markdown()
        assert result4.startswith(" | ")
        assert not result4.startswith("  | ")
        
        # Example 5
        entry5 = TocEntry(level=0, title="", authors=[{"name": "Author 1"}])
        assert entry5.to_markdown() == ' |  |  | {"authors": [{"name": "Author 1"}]}'
