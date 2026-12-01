# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2015-2020 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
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

import pytest

from qutebrowser.utils import utils


class TestParseDuration:
    """Tests for parse_duration function according to the change request."""

    @pytest.mark.parametrize('input_str,expected_ms', [
        # O01: Plain integer strings should be interpreted as milliseconds
        ("0", 0),
        ("123", 123),
        ("999999", 999999),
    ])
    def test_plain_integers(self, input_str, expected_ms):
        """O01: If the input string consists only of digits, parse_duration should interpret it directly as a number of milliseconds and return it as an integer."""
        result = utils.parse_duration(input_str)
        assert result == expected_ms

    def test_fractional_seconds(self):
        """O05: Should handle fractional values correctly (e.g., "0.5s" -> 500ms)."""
        result = utils.parse_duration("0.5s")
        assert result == 500

    def test_negative_value(self):
        """O03, O08: Should raise ValueError for negative duration strings."""
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("-1s")

    def test_whitespace_between_components(self):
        """O06: Should allow and ignore whitespace between components."""
        result = utils.parse_duration("1h 1s")
        assert result == 3601000  # 1 hour + 1 second = 3600000 + 1000 ms

    def test_missing_components_defaults_to_zero(self):
        """O04: Should default to "0" for missing hours, minutes, or seconds."""
        # Only seconds specified
        result = utils.parse_duration("30s")
        assert result == 30000
        
        # Only minutes specified
        result = utils.parse_duration("5m")
        assert result == 300000
        
        # Only hours specified
        result = utils.parse_duration("1h")
        assert result == 3600000
        
        # Hours and seconds (no minutes)
        result = utils.parse_duration("1h 30s")
        assert result == 3600000 + 30000

    def test_malformed_input_raises_value_error(self):
        """O03: Should raise ValueError for malformed inputs."""
        # Invalid unit
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("1x")
        
        # Mixed invalid format
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("1h2m3x")
        
        # Empty string
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("")
        
        # Whitespace only
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("   ")
        
        # Non-numeric with units
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("abc s")

    def test_combined_units_with_fractions(self):
        """O05: Should handle fractional values in combined units."""
        # 1.5 hours = 5400 seconds = 5,400,000 ms
        result = utils.parse_duration("1.5h")
        assert result == 5400000
        
        # 2.5 minutes = 150 seconds = 150,000 ms
        result = utils.parse_duration("2.5m")
        assert result == 150000
        
        # Combined: 1h 30.5s = 3600000 + 30500 = 3630500 ms
        result = utils.parse_duration("1h 30.5s")
        assert result == 3630500

    def test_invalid_format_with_digits_and_units(self):
        """O03: Should raise ValueError for invalid formats that contain digits and units but are malformed."""
        # Missing unit after number
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("123 ")
        
        # Number with invalid suffix
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("123z")
        
        # Multiple numbers without units
        with pytest.raises(ValueError, match="Invalid duration"):
            utils.parse_duration("123 456")
