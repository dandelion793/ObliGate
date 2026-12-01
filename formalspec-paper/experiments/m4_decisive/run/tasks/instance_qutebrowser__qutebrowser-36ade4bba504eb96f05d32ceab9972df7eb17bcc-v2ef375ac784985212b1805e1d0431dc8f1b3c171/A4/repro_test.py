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

"""End-to-end tests for QtWebEngine feature flag handling."""

import pytest
import argparse
from unittest import mock

# Import from the modules where these are defined as specified in the requirements
from qutebrowser.config import config, configinit, qtargs
from qutebrowser.browser.webengine import webenginesettings
from qutebrowser.utils import qtutils


@pytest.fixture(autouse=True)
def reset_config():
    """Reset config to default state before each test."""
    config.instance = None
    config.init()
    yield
    config.instance = None


def test_disable_features_command_line():
    """O01: QtWebEngine argument building must simultaneously accept enabled and disabled feature flags."""
    # Mock the qtargs module to capture what arguments would be passed
    with mock.patch('qutebrowser.config.qtargs._get_webengine_args') as mock_get_args:
        # Simulate command line args with --disable-features
        args = argparse.Namespace(
            disable_features=['SomeFeature'],
            enable_features=[],
            backend='webengine',
            basedir=None,
            config_py=None,
            temp_basedir=False,
            version=False,
            override_restore=False,
            nowindow=False,
            command=[],
            target='window',
            session=None,
            desktop_file_name='qutebrowser.desktop'
        )
        
        # Initialize config with these args
        configinit.early_init(args)
        
        # Get webengine args - this should include the disable features flag
        webengine_args = qtargs._get_webengine_args()
        
        # Check that disable-features is present in the args
        disable_flags = [arg for arg in webengine_args if arg.startswith('--disable-features=')]
        assert len(disable_flags) == 1
        assert 'SomeFeature' in disable_flags[0]


def test_enable_and_disable_features_together():
    """O01: QtWebEngine argument building must simultaneously accept enabled and disabled feature flags."""
    with mock.patch('qutebrowser.config.qtargs._get_webengine_args') as mock_get_args:
        args = argparse.Namespace(
            disable_features=['SomeFeature'],
            enable_features=['OtherFeature'],
            backend='webengine',
            basedir=None,
            config_py=None,
            temp_basedir=False,
            version=False,
            override_restore=False,
            nowindow=False,
            command=[],
            target='window',
            session=None,
            desktop_file_name='qutebrowser.desktop'
        )
        
        configinit.early_init(args)
        webengine_args = qtargs._get_webengine_args()
        
        # Should have both enable and disable flags
        enable_flags = [arg for arg in webengine_args if arg.startswith('--enable-features=')]
        disable_flags = [arg for arg in webengine_args if arg.startswith('--disable-features=')]
        
        assert len(enable_flags) == 1
        assert len(disable_flags) == 1
        assert 'OtherFeature' in enable_flags[0]
        assert 'SomeFeature' in disable_flags[0]


def test_single_enable_features_entry():
    """O02: The final arguments must include exactly one '--enable-features=' entry when there are features to enable."""
    with mock.patch('qutebrowser.config.qtargs._get_webengine_args') as mock_get_args:
        args = argparse.Namespace(
            disable_features=[],
            enable_features=['Feature1', 'Feature2'],
            backend='webengine',
            basedir=None,
            config_py=None,
            temp_basedir=False,
            version=False,
            override_restore=False,
            nowindow=False,
            command=[],
            target='window',
            session=None,
            desktop_file_name='qutebrowser.desktop'
        )
        
        configinit.early_init(args)
        webengine_args = qtargs._get_webengine_args()
        
        enable_flags = [arg for arg in webengine_args if arg.startswith('--enable-features=')]
        assert len(enable_flags) == 1
        # Should contain both features comma-separated
        assert 'Feature1' in enable_flags[0]
        assert 'Feature2' in enable_flags[0]
        assert enable_flags[0].count(',') == 1  # Two features means one comma


def test_disable_features_propagated_unmodified():
    """O03: Any '--disable-features=' flag provided via command line or configuration must be propagated unmodified."""
    with mock.patch('qutebrowser.config.qtargs._get_webengine_args') as mock_get_args:
        args = argparse.Namespace(
            disable_features=['FeatureA', 'FeatureB'],
            enable_features=[],
            backend='webengine',
            basedir=None,
            config_py=None,
            temp_basedir=False,
            version=False,
            override_restore=False,
            nowindow=False,
            command=[],
            target='window',
            session=None,
            desktop_file_name='qutebrowser.desktop'
        )
        
        configinit.early_init(args)
        webengine_args = qtargs._get_webengine_args()
        
        disable_flags = [arg for arg in webengine_args if arg.startswith('--disable-features=')]
        assert len(disable_flags) == 1
        # Should contain both features comma-separated and unmodified
        assert 'FeatureA' in disable_flags[0]
        assert 'FeatureB' in disable_flags[0]
        assert disable_flags[0].count(',') == 1  # Two features means one comma


def test_equivalent_behavior_command_line_vs_config():
    """O04: Detection and merging of flags must behave equivalently whether the source is command line or configuration."""
    # Test command line first
    with mock.patch('qutebrowser.config.qtargs._get_webengine_args') as mock_get_args:
        args_cli = argparse.Namespace(
            disable_features=['ConfigFeature'],
            enable_features=[],
            backend='webengine',
            basedir=None,
            config_py=None,
            temp_basedir=False,
            version=False,
            override_restore=False,
            nowindow=False,
            command=[],
            target='window',
            session=None,
            desktop_file_name='qutebrowser.desktop'
        )
        
        configinit.early_init(args_cli)
        webengine_args_cli = qtargs._get_webengine_args()
        
        # Reset config and test config-based approach
        config.instance = None
        config.init()
        
        # Set config value for disable-features
        config.val.content.qt_args = ['--disable-features=ConfigFeature']
        
        # Now get webengine args again
        webengine_args_config = qtargs._get_webengine_args()
        
        # Both should have the same disable-features flag
        disable_cli = [arg for arg in webengine_args_cli if arg.startswith('--disable-features=')]
        disable_config = [arg for arg in webengine_args_config if arg.startswith('--disable-features=')]
        
        assert len(disable_cli) == 1
        assert len(disable_config) == 1
        assert disable_cli[0] == disable_config[0]


def test_feature_flag_prefix_constants():
    """O05: The module must expose prefix constants for both feature flags."""
    # Check that the constants exist and have the exact required values
    assert hasattr(webenginesettings, '_ENABLE_FEATURES_PREFIX')
    assert hasattr(webenginesettings, '_DISABLE_FEATURES_PREFIX')
    
    assert webenginesettings._ENABLE_FEATURES_PREFIX == '--enable-features='
    assert webenginesettings._DISABLE_FEATURES_PREFIX == '--disable-features='


def test_comma_separated_lists_handling():
    """O01: Recognizing both '--enable-features' and '--disable-features' and allowing comma-separated lists."""
    with mock.patch('qutebrowser.config.qtargs._get_webengine_args') as mock_get_args:
        args = argparse.Namespace(
            disable_features=['Feature1,Feature2'],
            enable_features=['Feature3,Feature4'],
            backend='webengine',
            basedir=None,
            config_py=None,
            temp_basedir=False,
            version=False,
            override_restore=False,
            nowindow=False,
            command=[],
            target='window',
            session=None,
            desktop_file_name='qutebrowser.desktop'
        )
        
        configinit.early_init(args)
        webengine_args = qtargs._get_webengine_args()
        
        enable_flags = [arg for arg in webengine_args if arg.startswith('--enable-features=')]
        disable_flags = [arg for arg in webengine_args if arg.startswith('--disable-features=')]
        
        assert len(enable_flags) == 1
        assert len(disable_flags) == 1
        # Should handle comma-separated input correctly
        assert 'Feature3' in enable_flags[0]
        assert 'Feature4' in enable_flags[0]
        assert 'Feature1' in disable_flags[0]
        assert 'Feature2' in disable_flags[0]
