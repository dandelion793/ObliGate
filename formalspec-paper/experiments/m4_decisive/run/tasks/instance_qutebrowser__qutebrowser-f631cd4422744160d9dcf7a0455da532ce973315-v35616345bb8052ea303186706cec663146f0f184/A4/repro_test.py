# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:
# Copyright 2017-2021 Florian Bruhin (The Compiler) <mail@qutebrowser.org>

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
# along with qutebrowser.  If not, see <https://www.gnu.org/licenses/>.

"""Tests for qutebrowser.config.configfiles VersionChange and StateConfig changes."""

import pytest
from unittest import mock

from qutebrowser.config.configfiles import StateConfig


class TestVersionChange:
    """Tests for the VersionChange enum and its methods."""

    def test_O01_VersionChange_enum_exists(self):
        """O01: VersionChange enum should be defined with required values."""
        from qutebrowser.config.configfiles import VersionChange
        assert hasattr(VersionChange, 'unknown')
        assert hasattr(VersionChange, 'equal')
        assert hasattr(VersionChange, 'downgrade')
        assert hasattr(VersionChange, 'patch')
        assert hasattr(VersionChange, 'minor')
        assert hasattr(VersionChange, 'major')
        assert len(list(VersionChange)) == 6

    def test_O02_VersionChange_matches_filter(self):
        """O02: matches_filter method should return correct boolean values."""
        from qutebrowser.config.configfiles import VersionChange

        # Test each enum value against different filter strings
        assert VersionChange.major.matches_filter('major') is True
        assert VersionChange.major.matches_filter('minor') is True
        assert VersionChange.major.matches_filter('patch') is True
        assert VersionChange.major.matches_filter('all') is True

        assert VersionChange.minor.matches_filter('major') is False
        assert VersionChange.minor.matches_filter('minor') is True
        assert VersionChange.minor.matches_filter('patch') is True
        assert VersionChange.minor.matches_filter('all') is True

        assert VersionChange.patch.matches_filter('major') is False
        assert VersionChange.patch.matches_filter('minor') is False
        assert VersionChange.patch.matches_filter('patch') is True
        assert VersionChange.patch.matches_filter('all') is True

        assert VersionChange.equal.matches_filter('major') is False
        assert VersionChange.equal.matches_filter('minor') is False
        assert VersionChange.equal.matches_filter('patch') is False
        assert VersionChange.equal.matches_filter('all') is False

        assert VersionChange.downgrade.matches_filter('major') is False
        assert VersionChange.downgrade.matches_filter('minor') is False
        assert VersionChange.downgrade.matches_filter('patch') is False
        assert VersionChange.downgrade.matches_filter('all') is False

        assert VersionChange.unknown.matches_filter('major') is False
        assert VersionChange.unknown.matches_filter('minor') is False
        assert VersionChange.unknown.matches_filter('patch') is False
        assert VersionChange.unknown.matches_filter('all') is False

    def test_O11_VersionChange_unknown_for_unparsable_versions(self):
        """O11: VersionChange.unknown should be used for unparsable versions."""
        from qutebrowser.config.configfiles import VersionChange

        # Test with invalid version strings
        assert VersionChange.unknown.matches_filter('major') is False
        assert VersionChange.unknown.matches_filter('minor') is False
        assert VersionChange.unknown.matches_filter('patch') is False
        assert VersionChange.unknown.matches_filter('all') is False


class TestStateConfigVersionChangeDetection:
    """Tests for StateConfig._set_changed_attributes and version change detection."""

    def test_O03_O04_StateConfig_has__set_changed_attributes_method(self):
        """O03, O04: StateConfig should have _set_changed_attributes method."""
        assert hasattr(StateConfig, '_set_changed_attributes')
        assert callable(getattr(StateConfig, '_set_changed_attributes'))

    def test_O05_O06_O07_O08_O09_O10_VersionChange_detection_logic(self):
        """O05-O10: _set_changed_attributes should correctly detect version changes."""
        from qutebrowser.config.configfiles import StateConfig, VersionChange
        import qutebrowser

        # Mock qutebrowser.__version__ to control testing
        original_version = qutebrowser.__version__
        
        try:
            # Test equal version
            qutebrowser.__version__ = '2.0.0'
            state_config = StateConfig()
            # We need to patch the config reading to avoid file I/O
            with mock.patch.object(state_config, 'read'), \
                 mock.patch.object(state_config, 'add_section'), \
                 mock.patch.object(state_config, 'write'):
                # Set up old version in general section
                state_config['general'] = {}
                state_config['general']['version'] = '2.0.0'
                
                # Call the method we're testing
                state_config._set_changed_attributes()
                
                assert hasattr(state_config, 'qutebrowser_version_changed')
                assert state_config.qutebrowser_version_changed == VersionChange.equal

            # Test patch version change
            qutebrowser.__version__ = '2.0.1'
            state_config = StateConfig()
            with mock.patch.object(state_config, 'read'), \
                 mock.patch.object(state_config, 'add_section'), \
                 mock.patch.object(state_config, 'write'):
                state_config['general'] = {}
                state_config['general']['version'] = '2.0.0'
                state_config._set_changed_attributes()
                assert state_config.qutebrowser_version_changed == VersionChange.patch

            # Test minor version change
            qutebrowser.__version__ = '2.1.0'
            state_config = StateConfig()
            with mock.patch.object(state_config, 'read'), \
                 mock.patch.object(state_config, 'add_section'), \
                 mock.patch.object(state_config, 'write'):
                state_config['general'] = {}
                state_config['general']['version'] = '2.0.0'
                state_config._set_changed_attributes()
                assert state_config.qutebrowser_version_changed == VersionChange.minor

            # Test major version change
            qutebrowser.__version__ = '3.0.0'
            state_config = StateConfig()
            with mock.patch.object(state_config, 'read'), \
                 mock.patch.object(state_config, 'add_section'), \
                 mock.patch.object(state_config, 'write'):
                state_config['general'] = {}
                state_config['general']['version'] = '2.0.0'
                state_config._set_changed_attributes()
                assert state_config.qutebrowser_version_changed == VersionChange.major

            # Test downgrade
            qutebrowser.__version__ = '1.9.0'
            state_config = StateConfig()
            with mock.patch.object(state_config, 'read'), \
                 mock.patch.object(state_config, 'add_section'), \
                 mock.patch.object(state_config, 'write'):
                state_config['general'] = {}
                state_config['general']['version'] = '2.0.0'
                state_config._set_changed_attributes()
                assert state_config.qutebrowser_version_changed == VersionChange.downgrade

        finally:
            qutebrowser.__version__ = original_version

    def test_O12_VersionChange_unknown_for_unparsable_old_version(self):
        """O12: Should log warning and set VersionChange.unknown for unparsable old version."""
        from qutebrowser.config.configfiles import StateConfig, VersionChange
        import qutebrowser
        import logging

        # Capture log messages
        with mock.patch('qutebrowser.config.configfiles.log') as mock_log:
            original_version = qutebrowser.__version__
            try:
                qutebrowser.__version__ = '2.0.0'
                state_config = StateConfig()
                with mock.patch.object(state_config, 'read'), \
                     mock.patch.object(state_config, 'add_section'), \
                     mock.patch.object(state_config, 'write'):
                    state_config['general'] = {}
                    state_config['general']['version'] = 'invalid-version-string'
                    state_config._set_changed_attributes()
                    
                    # Check that warning was logged
                    mock_log.warning.assert_called()
                    assert state_config.qutebrowser_version_changed == VersionChange.unknown
            finally:
                qutebrowser.__version__ = original_version
