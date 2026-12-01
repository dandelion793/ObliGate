# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:
# Copyright 2014-2019 Florian Bruhin (The Compiler) <mail@qutebrowser.org>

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

"""Tests for qutebrowser.config.configtypes QtColor parsing fixes."""

import pytest
from PyQt5.QtGui import QColor

from qutebrowser.config import configtypes, configexc
from qutebrowser.config.configtypes import QtColor
from qutebrowser.config.configexc import ValidationError


class TestQtColorHuePercentageParsing:
    """Tests for QtColor hue percentage parsing fix."""

    def test_hsv_hue_100_percent(self):
        """O01: Hue percentages in HSV should scale to 0-359 range."""
        # hsv(100%, 100%, 100%) should give hue=359, saturation=255, value=255
        color = QtColor().to_py("hsv(100%, 100%, 100%)")
        assert isinstance(color, QColor)
        assert color.hsvHue() == 359
        assert color.hsvSaturation() == 255
        assert color.value() == 255

    def test_hsv_hue_50_percent(self):
        """O01: Hue percentages in HSV should scale correctly (50% -> 179.5 -> 179)."""
        # 50% of 359 is 179.5, which should be truncated to 179
        color = QtColor().to_py("hsv(50%, 100%, 100%)")
        assert isinstance(color, QColor)
        # Since QColor stores hue as int, 179.5 becomes 179
        assert 178 <= color.hsvHue() <= 180
        assert color.hsvSaturation() == 255
        assert color.value() == 255

    def test_hsv_hue_0_percent(self):
        """O01: Hue 0% should map to 0."""
        color = QtColor().to_py("hsv(0%, 100%, 100%)")
        assert isinstance(color, QColor)
        assert color.hsvHue() == 0
        assert color.hsvSaturation() == 255
        assert color.value() == 255

    def test_hsva_hue_100_percent(self):
        """O01: Hue percentages in HSVA should scale to 0-359 range."""
        # hsva(100%, 100%, 100%, 100%) should give hue=359, saturation=255, value=255, alpha=255
        color = QtColor().to_py("hsva(100%, 100%, 100%, 100%)")
        assert isinstance(color, QColor)
        assert color.hsvHue() == 359
        assert color.hsvSaturation() == 255
        assert color.value() == 255
        assert color.alpha() == 255

    def test_hsv_hue_numeric_vs_percentage(self):
        """O01: Numeric hue values should remain unchanged while percentages are scaled."""
        # hsv(180, 100%, 100%) - hue is numeric (180), saturation/value are percentages
        color = QtColor().to_py("hsv(180, 100%, 100%)")
        assert isinstance(color, QColor)
        assert color.hsvHue() == 180  # numeric hue stays as-is
        assert color.hsvSaturation() == 255  # percentage saturation scales to 255
        assert color.value() == 255  # percentage value scales to 255

    def test_invalid_color_function_name(self):
        """O01: Invalid color function names should raise ValidationError."""
        with pytest.raises(ValidationError):
            QtColor().to_py("invalid(100%, 100%, 100%)")

    def test_invalid_component_count_hsv(self):
        """O01: Incorrect number of components for hsv should raise ValidationError."""
        with pytest.raises(ValidationError):
            QtColor().to_py("hsv(100%, 100%)")  # missing value component
        with pytest.raises(ValidationError):
            QtColor().to_py("hsv(100%, 100%, 100%, 100%)")  # too many components

    def test_invalid_component_count_hsva(self):
        """O01: Incorrect number of components for hsva should raise ValidationError."""
        with pytest.raises(ValidationError):
            QtColor().to_py("hsva(100%, 100%, 100%)")  # missing alpha component
        with pytest.raises(ValidationError):
            QtColor().to_py("hsva(100%, 100%, 100%, 100%, 100%)")  # too many components

    def test_rgb_rgba_behavior_unchanged(self):
        """O01: RGB/RGBA behavior should remain unchanged (no hue scaling applied)."""
        # RGB colors don't have hue, so they should work as before
        color = QtColor().to_py("rgb(255, 128, 64)")
        assert isinstance(color, QColor)
        assert color.red() == 255
        assert color.green() == 128
        assert color.blue() == 64
        
        color = QtColor().to_py("rgba(255, 128, 64, 128)")
        assert isinstance(color, QColor)
        assert color.red() == 255
        assert color.green() == 128
        assert color.blue() == 64
        assert color.alpha() == 128
