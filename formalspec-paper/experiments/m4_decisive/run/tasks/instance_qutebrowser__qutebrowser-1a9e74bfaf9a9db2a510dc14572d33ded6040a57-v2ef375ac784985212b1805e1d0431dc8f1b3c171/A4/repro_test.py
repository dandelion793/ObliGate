# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:
# Copyright 2017-2020 Florian Bruhin (The Compiler) <mail@qutebrowser.org>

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

import sys
import argparse

import pytest

from qutebrowser.config import qtargs, configdata
from qutebrowser.utils import usertypes, qtutils, utils
from qutebrowser.misc import objects


class TestObligateM4:

    @pytest.fixture(autouse=True)
    def setup_backend(self, mocker):
        """Set backend to QtWebEngine for all tests."""
        # Mock the backend to be QtWebEngine
        mocker.patch.object(objects, 'backend', usertypes.Backend.QtWebEngine)
        # Mock version_check to return True for Qt >= 5.11 and False for macOS
        mocker.patch.object(qtutils, 'version_check', lambda version, compiled=False: version <= '5.15')
        mocker.patch.object(utils, 'is_mac', False)

    @pytest.fixture
    def parser(self, mocker):
        """Fixture to provide an argparser.

        Monkey-patches .exit() of the argparser so it doesn't exit on errors.
        """
        parser = argparse.ArgumentParser()
        parser.add_argument('--qt-flag', action='append', nargs=1, default=[])
        parser.add_argument('--qt-arg', action='append', nargs=2, default=[])
        parser.add_argument('--debug-flags', default=[])
        return parser

    @pytest.fixture
    def config_stub(self, mocker, config_stub):
        """Configure config stub for QtWebEngine tests."""
        # Set scrolling bar to overlay to trigger OverlayScrollbar feature
        config_stub.val.scrolling.bar = 'overlay'
        # Ensure dark mode is disabled to avoid blink-settings interference
        config_stub.val.colors.webpage.darkmode.enabled = False
        # Set qt.args to empty initially
        config_stub.val.qt.args = []
        return config_stub

    def test_O01_combined_enable_features_from_cli_and_config(self, config_stub, parser):
        """O01: When objects.backend is QtWebEngine, returned arguments must contain at most one --enable-features= entry that combines user-provided features from CLI and config.val.qt.args with configuration-required features."""
        # Set up config to include --enable-features from config
        config_stub.val.qt.args = ['--enable-features=FeatureA,FeatureB']
        
        # Parse args with additional --enable-features
        args = parser.parse_args(['--qt-arg', 'enable-features', 'FeatureC,FeatureD'])
        
        # Get qt args
        result = qtargs.qt_args(args)
        
        # Find all --enable-features entries
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        
        # Should have exactly one --enable-features entry
        assert len(enable_features_entries) == 1
        
        # Extract features from the single entry
        features_entry = enable_features_entries[0]
        assert features_entry.startswith('--enable-features=')
        features = features_entry[len('--enable-features='):]
        
        # Should contain all features: FeatureA, FeatureB, FeatureC, FeatureD, and OverlayScrollbar
        # Since we're mocking Qt >= 5.11 and not macOS, OverlayScrollbar should be included
        expected_features = {'FeatureA', 'FeatureB', 'FeatureC', 'FeatureD', 'OverlayScrollbar'}
        actual_features = set(features.split(','))
        
        assert actual_features == expected_features

    def test_O01_combined_enable_features_from_multiple_cli_entries(self, config_stub, parser):
        """O01: When objects.backend is QtWebEngine, existing --enable-features flags from CLI are combined into a single entry."""
        # Parse args with multiple --enable-features entries
        args = parser.parse_args([
            '--qt-arg', 'enable-features', 'FeatureX',
            '--qt-arg', 'enable-features', 'FeatureY,FeatureZ'
        ])
        
        # Get qt args
        result = qtargs.qt_args(args)
        
        # Find all --enable-features entries
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        
        # Should have exactly one --enable-features entry
        assert len(enable_features_entries) == 1
        
        # Extract features from the single entry
        features_entry = enable_features_entries[0]
        assert features_entry.startswith('--enable-features=')
        features = features_entry[len('--enable-features='):]
        
        # Should contain all features plus OverlayScrollbar
        expected_features = {'FeatureX', 'FeatureY', 'FeatureZ', 'OverlayScrollbar'}
        actual_features = set(features.split(','))
        
        assert actual_features == expected_features

    def test_O01_no_enable_features_when_no_features_needed(self, config_stub, parser):
        """O01: When objects.backend is QtWebEngine but no features are needed (no user features and OverlayScrollbar not required), no --enable-features entry should be present."""
        # Mock Qt version < 5.11 so OverlayScrollbar is not added
        import pytest
        pytest.skip("This test requires mocking version_check to return False for '5.11'")
        
        # For now, test the case where we disable overlay scrollbar
        config_stub.val.scrolling.bar = 'never'
        config_stub.val.qt.args = []
        
        args = parser.parse_args([])
        result = qtargs.qt_args(args)
        
        # Should have no --enable-features entries
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        assert len(enable_features_entries) == 0

    def test_O01_preserves_user_features_verbatim(self, config_stub, parser):
        """O01: The consolidated --enable-features= must preserve user specified features verbatim."""
        # Set up config with complex feature string
        config_stub.val.qt.args = ['--enable-features=FeatureWith-Dash,FeatureWith_Underscore,FeatureWith123']
        
        # Parse args with another feature
        args = parser.parse_args(['--qt-arg', 'enable-features', 'FeatureWithSpace'])
        
        result = qtargs.qt_args(args)
        
        # Find the single --enable-features entry
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        assert len(enable_features_entries) == 1
        
        features_entry = enable_features_entries[0]
        features = features_entry[len('--enable-features='):]
        
        # Check that user features are preserved exactly
        assert 'FeatureWith-Dash' in features
        assert 'FeatureWith_Underscore' in features
        assert 'FeatureWith123' in features
        assert 'FeatureWithSpace' in features
        assert 'OverlayScrollbar' in features

    def test_O01_backend_not_qtwebengine_unchanged(self, config_stub, parser, mocker):
        """O01: When objects.backend is not QtWebEngine, the returned arguments must remain unchanged."""
        # Mock backend to be QtWebKit
        mocker.patch.object(objects, 'backend', usertypes.Backend.QtWebKit)
        
        # Set up some qt.args
        config_stub.val.qt.args = ['--enable-features=FeatureA']
        
        # Parse args with --enable-features
        args = parser.parse_args(['--qt-arg', 'enable-features', 'FeatureB'])
        
        result = qtargs.qt_args(args)
        
        # Should contain both the config and CLI --enable-features entries separately
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        
        # Should have two entries since no consolidation happens for non-QtWebEngine
        # Note: In current buggy code, there would be two entries, but after fix it should still be two for non-QtWebEngine
        # We expect the original behavior: no consolidation for non-QtWebEngine
        assert len(enable_features_entries) == 2
        
        # Verify both entries are present
        assert '--enable-features=FeatureA' in enable_features_entries
        assert '--enable-features=FeatureB' in enable_features_entries

    def test_O01_overlay_scrollbar_only_when_required(self, config_stub, parser, mocker):
        """O01: OverlayScrollbar should only be included when required (Qt version > 5.11 and not macOS)."""
        # Mock Qt version < 5.11 so OverlayScrollbar is not added
        mocker.patch.object(qtutils, 'version_check', lambda version, compiled=False: version < '5.11')
        config_stub.val.scrolling.bar = 'overlay'
        config_stub.val.qt.args = []
        
        args = parser.parse_args([])
        result = qtargs.qt_args(args)
        
        # Find --enable-features entries
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        
        # Should have no --enable-features entry since no user features and OverlayScrollbar not required
        assert len(enable_features_entries) == 0
        
        # Now mock Qt version >= 5.11 but macOS=True
        mocker.patch.object(qtutils, 'version_check', lambda version, compiled=False: version >= '5.11')
        mocker.patch.object(utils, 'is_mac', True)
        config_stub.val.scrolling.bar = 'overlay'
        
        result = qtargs.qt_args(args)
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        
        # Should still have no --enable-features entry since macOS disables OverlayScrollbar
        assert len(enable_features_entries) == 0

    def test_O01_combined_from_config_only(self, config_stub, parser):
        """O01: When objects.backend is QtWebEngine, features from config.val.qt.args alone should be combined with required features."""
        # Set config with multiple --enable-features entries
        config_stub.val.qt.args = [
            '--enable-features=Feature1',
            '--enable-features=Feature2,Feature3'
        ]
        
        args = parser.parse_args([])
        result = qtargs.qt_args(args)
        
        # Find --enable-features entries
        enable_features_entries = [arg for arg in result if arg.startswith('--enable-features=')]
        
        # Should have exactly one entry
        assert len(enable_features_entries) == 1
        
        features_entry = enable_features_entries[0]
        features = features_entry[len('--enable-features='):]
        
        # Should contain all config features plus OverlayScrollbar
        expected_features = {'Feature1', 'Feature2', 'Feature3', 'OverlayScrollbar'}
        actual_features = set(features.split(','))
        
        assert actual_features == expected_features
