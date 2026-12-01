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

    def test_parse_duration_plain_integer(self):
        """O01: The function must accept a plain integer string, interpret it as seconds, and return the corresponding duration in milliseconds."""
        # Import the function inside the test to avoid import errors if it doesn't exist yet
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("59") == 59000
        assert parse_duration("60") == 60000
        assert parse_duration("0") == 0

    def test_parse_duration_seconds_unit(self):
        """O02, O05, O06: The function must accept duration strings with unit suffixes `h`, `m`, and `s`, where each unit is a non-negative integer, and return the total duration in milliseconds. The input `"0s"` must return `0`. The input `"59s"` must return `59000`."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("0s") == 0
        assert parse_duration("59s") == 59000
        assert parse_duration("60s") == 60000

    def test_parse_duration_minutes_unit(self):
        """O02, O08: The function must accept duration strings with unit suffixes `h`, `m`, and `s`, where each unit is a non-negative integer, and return the total duration in milliseconds. The input `"1m"` must return `60000`."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("1m") == 60000
        assert parse_duration("2m") == 120000

    def test_parse_duration_hours_unit(self):
        """O02, O10: The function must accept duration strings with unit suffixes `h`, `m`, and `s`, where each unit is a non-negative integer, and return the total duration in milliseconds. The input `"1h"` must return `3600000`."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("1h") == 3600000
        assert parse_duration("2h") == 7200000

    def test_parse_duration_combinations_order_independent(self):
        """O03, O09, O11, O12, O13, O14, O15: The order of units must not matter; for example, `1h1s` and `1s1h` must produce the same result. The input `"1m1s"` must return `61000`. The input `"1h1s"` must return `3601000`. The input `"1h1m"` must return `3660000`. The input `"1h1m1s"` must return `3661000`. The input `"1h1m10s"` must return `3670000`. The input `"10h1m10s"` must return `36070000`."""
        from qutebrowser.utils.utils import parse_duration
        # Test order independence
        assert parse_duration("1m1s") == parse_duration("1s1m") == 61000
        assert parse_duration("1h1s") == parse_duration("1s1h") == 3601000
        assert parse_duration("1h1m") == parse_duration("1m1h") == 3660000
        assert parse_duration("1h1m1s") == parse_duration("1s1m1h") == 3661000
        assert parse_duration("1h1m10s") == 3670000
        assert parse_duration("10h1m10s") == 36070000

    def test_parse_duration_invalid_negative_values(self):
        """O16: The function must return `-1` for negative values such as `"-1s"` or `"-1"`."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("-1s") == -1
        assert parse_duration("-1") == -1
        assert parse_duration("-60s") == -1

    def test_parse_duration_invalid_duplicate_units(self):
        """O17: The function must return `-1` for duplicate units such as `"34ss"`."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("34ss") == -1
        assert parse_duration("1mm") == -1
        assert parse_duration("1hh") == -1

    def test_parse_duration_invalid_fractional_values(self):
        """O18: The function must return `-1` for fractional values such as `"60.4s"`."""
        from qutebrowser.utils.utils import parse_duration
        assert parse_duration("60.4s") == -1
        assert parse_duration("1.5m") == -1
        assert parse_duration("0.1s") == -1
