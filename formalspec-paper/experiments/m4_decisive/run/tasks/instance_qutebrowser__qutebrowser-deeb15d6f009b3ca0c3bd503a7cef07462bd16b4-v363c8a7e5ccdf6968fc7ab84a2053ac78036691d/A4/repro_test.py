# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2014-2019 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# This file is part of qutebrowser.
#
# qutebrowser is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# qutebrowser is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with qutebrowser.  If not, see <http://www.gnu.org/licenses/>.

"""Tests for qutebrowser.utils.urlutils.incdec_number."""

import pytest
from PyQt5.QtCore import QUrl

from qutebrowser.utils.urlutils import incdec_number, IncDecError


class TestIncDecNumber:
    """Test incdec_number utility function."""

    def test_o01_percent_encoded_ignored_in_path(self):
        """O01: Numbers inside URL-encoded sequences must be excluded from increment/decrement."""
        # %3A is ':', so %3A5 should not modify the '5' as it's part of encoded data
        url = QUrl('http://localhost/%3A5')
        with pytest.raises(IncDecError):
            incdec_number(url, 'increment')

    def test_o01_percent_encoded_ignored_in_anchor(self):
        """O01: Numbers inside URL-encoded sequences must be excluded from increment/decrement in anchor."""
        # %3A10 in anchor should not be modified
        url = QUrl('http://localhost/#%3A10')
        with pytest.raises(IncDecError):
            incdec_number(url, 'increment')

    def test_o01_percent_encoded_ignored_in_query(self):
        """O01: Numbers inside URL-encoded sequences must be excluded from increment/decrement in query."""
        # %3A25 in query should not be modified
        url = QUrl('http://localhost/?key=%3A25')
        with pytest.raises(IncDecError):
            incdec_number(url, 'increment')

    def test_o01_percent_encoded_ignored_in_host(self):
        """O01: Numbers inside URL-encoded sequences must be excluded from increment/decrement in host."""
        # %3A30 in host should not be modified
        url = QUrl('http://%3A30.example.com/')
        with pytest.raises(IncDecError):
            incdec_number(url, 'increment')

    def test_o01_decrement_below_zero_raises_error(self):
        """O01: Decrement operations must raise IncDecError when count > value."""
        url = QUrl('http://example.com/page_1.html')
        with pytest.raises(IncDecError):
            incdec_number(url, 'decrement', count=2)

    def test_o01_invalid_operation_raises_valueerror(self):
        """O01: Invalid operation other than 'increment' or 'decrement' must raise ValueError."""
        url = QUrl('http://example.com/page_1.html')
        with pytest.raises(ValueError):
            incdec_number(url, 'multiply')

    def test_o01_no_numeric_sequence_raises_incdecerror(self):
        """O01: When no numeric sequence exists, must raise IncDecError."""
        url = QUrl('http://example.com/no_numbers_here.html')
        with pytest.raises(IncDecError):
            incdec_number(url, 'increment')

    def test_o01_count_must_be_positive_integer(self):
        """O01: Count parameter must be positive integer, otherwise raise ValueError."""
        url = QUrl('http://example.com/page_1.html')
        with pytest.raises(ValueError):
            incdec_number(url, 'increment', count=0)
        with pytest.raises(ValueError):
            incdec_number(url, 'increment', count=-1)
        with pytest.raises(ValueError):
            incdec_number(url, 'increment', count=1.5)

    def test_o01_default_segments_is_path_only(self):
        """O01: Function must default to operating on 'path' segment only."""
        url = QUrl('http://example.com/path_123?query_456#anchor_789')
        result = incdec_number(url, 'increment')
        # Should increment the '123' in path, not '456' in query or '789' in anchor
        assert result.toString() == 'http://example.com/path_124?query_456#anchor_789'

    def test_o01_port_numbers_never_modified(self):
        """O01: Port numbers must never be modified."""
        url = QUrl('http://example.com:8080/path_123')
        result = incdec_number(url, 'increment')
        # Port 8080 should remain unchanged, only path_123 becomes path_124
        assert result.toString() == 'http://example.com:8080/path_124'

    def test_o01_preserve_encoding_in_modified_segment(self):
        """O01: Percent-encoded data must remain encoded exactly as in input."""
        # Path contains %2F (encoded '/') and a number - only the number should change
        url = QUrl('http://example.com/path%2F123')
        result = incdec_number(url, 'increment')
        # Should become path%2F124, preserving the %2F encoding
        assert result.toString() == 'http://example.com/path%2F124'

    def test_o01_leading_zero_handling(self):
        """O01: Preserve leading zero width when possible."""
        # '009' -> '010' (widens), '010' -> '009' (keeps padding), '10' -> '9' (no padding)
        url1 = QUrl('http://example.com/file_009.html')
        result1 = incdec_number(url1, 'increment')
        assert result1.toString() == 'http://example.com/file_010.html'
        
        url2 = QUrl('http://example.com/file_010.html')
        result2 = incdec_number(url2, 'decrement')
        assert result2.toString() == 'http://example.com/file_009.html'
        
        url3 = QUrl('http://example.com/file_10.html')
        result3 = incdec_number(url3, 'decrement')
        assert result3.toString() == 'http://example.com/file_9.html'

    def test_o01_multiple_numeric_sequences_first_applicable_segment(self):
        """O01: Only first match within first applicable segment (path, query, anchor, host) is modified."""
        # path has '123', query has '456', anchor has '789' - only '123' should be modified
        url = QUrl('http://example.com/path_123?query_456#anchor_789')
        result = incdec_number(url, 'increment')
        assert result.toString() == 'http://example.com/path_124?query_456#anchor_789'

    def test_o01_percent_encoded_triplet_ignored(self):
        """O01: Numbers that are part of percent-encoded triplets must be ignored."""
        # %25 is '%', so %253A would be '%:'. The '3' and 'A' should not be treated as numbers
        url = QUrl('http://example.com/%253A123')  # %253A123 decodes to %:123
        with pytest.raises(IncDecError):
            incdec_number(url, 'increment')

    def test_o01_default_count_is_one(self):
        """O01: Count parameter must default to 1."""
        url = QUrl('http://example.com/page_5.html')
        result = incdec_number(url, 'increment')
        assert result.toString() == 'http://example.com/page_6.html'
        
        result2 = incdec_number(url, 'decrement')
        assert result2.toString() == 'http://example.com/page_4.html'
