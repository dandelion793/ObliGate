# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2014-2020 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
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

"""Tests for qutebrowser.utils.utils.parse_duration."""

import pytest

from qutebrowser.utils import utils


class TestParseDuration:

    """Test parse_duration function."""

    def test_O01_O02_basic_unit_parsing(self):
        """O01: Accept duration strings with units. O02: Compute total milliseconds."""
        # Import parse_duration inside the test to avoid ImportError if not implemented
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("5s") == 5000
        assert parse_duration("2m15s") == 135000
        assert parse_duration("1.5h") == 5400000
        assert parse_duration("0.25m") == 15000

    def test_O01_O02_whitespace_between_units(self):
        """O01: Accept duration strings with units. O02: Whitespace between units is allowed."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("2m 15s") == 135000
        assert parse_duration("1h 30m") == 5400000
        assert parse_duration("1.5 h") == 5400000
        assert parse_duration("0.25 m") == 15000

    def test_O03_numeric_only_backward_compatibility(self):
        """O03: Accept strings composed only of digits as milliseconds."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("5000") == 5000
        assert parse_duration("0") == 0
        assert parse_duration("123") == 123

    def test_O04_empty_string_raises_value_error(self):
        """O04: Raise ValueError for empty string."""
        from qutebrowser.utils.utils import parse_duration
        with pytest.raises(ValueError):
            parse_duration("")

    def test_O04_whitespace_only_raises_value_error(self):
        """O04: Raise ValueError for whitespace-only string."""
        from qutebrowser.utils.utils import parse_duration
        with pytest.raises(ValueError):
            parse_duration("   ")
        with pytest.raises(ValueError):
            parse_duration("\t\n")

    def test_O04_negative_input_raises_value_error(self):
        """O04: Raise ValueError for negative input."""
        from qutebrowser.utils.utils import parse_duration
        with pytest.raises(ValueError):
            parse_duration("-5s")
        with pytest.raises(ValueError):
            parse_duration("-1000")
        with pytest.raises(ValueError):
            parse_duration("-2m")

    def test_O04_no_valid_components_raises_value_error(self):
        """O04: Raise ValueError when lacking any valid time components."""
        from qutebrowser.utils.utils import parse_duration
        with pytest.raises(ValueError):
            parse_duration("abc")
        with pytest.raises(ValueError):
            parse_duration("5x")
        with pytest.raises(ValueError):
            parse_duration("1h2x3s")

    def test_O01_O02_multiple_units_combined(self):
        """O01: Accept duration strings with multiple units. O02: Sum all unit components."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("1h2m3s") == 3723000
        assert parse_duration("1.5h30m45.5s") == 7245500
        assert parse_duration("2h 30m 15s") == 9015000

    def test_O01_O02_decimal_values_with_units(self):
        """O01: Accept decimal values with units. O02: Handle decimal values correctly."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("1.5s") == 1500
        assert parse_duration("0.1m") == 6000
        assert parse_duration("2.5h") == 9000000

    def test_O06_numeric_only_consistent_with_previous_behavior(self):
        """O06: Treat numeric-only input as milliseconds, consistent with previous behavior."""
        from qutebrowser.utils.utils import parse_duration
        # This ensures backward compatibility - same as before the change
        assert parse_duration("90") == 90
