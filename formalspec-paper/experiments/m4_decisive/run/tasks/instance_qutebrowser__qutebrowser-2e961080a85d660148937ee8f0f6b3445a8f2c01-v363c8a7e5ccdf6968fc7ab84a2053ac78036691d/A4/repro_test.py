# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""Reproduction tests for the qt.workarounds.disable_accelerated_2d_canvas change request."""

import argparse
import pytest
from unittest import mock

from qutebrowser.config.qtargs import _qtwebengine_args, _qtwebengine_settings_args
from qutebrowser.config import config
from qutebrowser.utils import version, utils


class TestObligateM4:

    @pytest.fixture(autouse=True)
    def setup_config(self):
        """Reset config before each test."""
        config.instance = config.Config()
        config.val = config.ConfigValues()
        # Reset the _WEBENGINE_SETTINGS mapping to avoid interference from previous tests
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        # We'll patch this in tests as needed

    def test_O01_qtwebengine_args_delegates_to_settings_args(self):
        """O01: _qtwebengine_args should delegate to _qtwebengine_settings_args with versions, namespace, and special_flags."""
        # Mock the version check and _qtwebengine_settings_args
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5),
            chromium=utils.VersionNumber(110, 0, 0),
            chromium_major=110
        )
        
        namespace = argparse.Namespace()
        namespace.debug_flags = []
        namespace.qt_flag = None
        namespace.qt_arg = None
        
        special_flags = []
        
        # Mock _qtwebengine_settings_args to capture calls
        with mock.patch('qutebrowser.config.qtargs._qtwebengine_settings_args') as mock_settings_args:
            mock_settings_args.return_value = []
            
            # Call _qtwebengine_args
            list(_qtwebengine_args(versions, namespace, special_flags))
            
            # Verify it was called with the correct arguments
            mock_settings_args.assert_called_once_with(versions, namespace, special_flags)

    def test_O02_O03_O04_O05_webengine_settings_supports_always_never_auto(self):
        """O02: _WEBENGINE_SETTINGS entry supports 'always', 'never', 'auto'; O03/O04/O05: values behave correctly."""
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        
        # Check that the setting exists and has the expected keys
        setting_entry = _WEBENGINE_SETTINGS.get('qt.workarounds.disable_accelerated_2d_canvas')
        assert setting_entry is not None
        
        # O03: "always" should yield the flag
        assert setting_entry.get('always') == '--disable-accelerated-2d-canvas'
        
        # O04: "never" should yield None
        assert setting_entry.get('never') is None
        
        # O05: "auto" should be a callable
        auto_value = setting_entry.get('auto')
        assert callable(auto_value)
        
        # Test the callable behavior with mock versions
        versions_qt6_chromium_110 = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5),
            chromium=utils.VersionNumber(110, 0, 0),
            chromium_major=110
        )
        versions_qt6_chromium_112 = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5),
            chromium=utils.VersionNumber(112, 0, 0),
            chromium_major=112
        )
        versions_qt5 = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 2),
            chromium=utils.VersionNumber(89, 0, 0),
            chromium_major=89
        )
        
        # For Qt 6 with Chromium < 111, should return "always"
        assert auto_value(versions_qt6_chromium_110, argparse.Namespace(), []) == 'always'
        
        # For Qt 6 with Chromium >= 111, should return "never"
        assert auto_value(versions_qt6_chromium_112, argparse.Namespace(), []) == 'never'
        
        # For Qt 5, should return "never"
        assert auto_value(versions_qt5, argparse.Namespace(), []) == 'never'

    def test_O06_O07_O08_qtwebengine_settings_args_signature_and_behavior(self):
        """O06: signature accepts versions/namespace/special_flags; O07/O08: callable resolution and direct yielding."""
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        
        # Test signature - should accept the three parameters
        # We'll test by calling it with the required args
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5),
            chromium=utils.VersionNumber(110, 0, 0),
            chromium_major=110
        )
        namespace = argparse.Namespace()
        special_flags = []
        
        # Mock config to control the setting value
        with mock.patch('qutebrowser.config.qtargs.config') as mock_config:
            # Test O08: non-callable, non-None value yields directly
            mock_config.instance.get.return_value = 'always'
            result = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            assert result == ['--disable-accelerated-2d-canvas']
            
            # Test O07: callable value is called and result used as key
            mock_config.instance.get.return_value = 'auto'
            
            # Create a simple callable for testing
            def mock_auto_callable(versions, namespace, special_flags):
                return 'always' if (hasattr(versions, 'webengine') and 
                                   versions.webengine >= utils.VersionNumber(6, 0) and 
                                   versions.chromium_major < 111) else 'never'
            
            # Replace the auto entry in _WEBENGINE_SETTINGS temporarily
            from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
            original_auto = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']['auto']
            try:
                _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']['auto'] = mock_auto_callable
                
                result = list(_qtwebengine_settings_args(versions, namespace, special_flags))
                assert result == ['--disable-accelerated-2d-canvas']
                
                # Test with Chromium >= 111
                versions_112 = version.WebEngineVersions(
                    webengine=utils.VersionNumber(6, 5),
                    chromium=utils.VersionNumber(112, 0, 0),
                    chromium_major=112
                )
                result = list(_qtwebengine_settings_args(versions_112, namespace, special_flags))
                assert result == []
                
            finally:
                _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']['auto'] = original_auto

    def test_O05_auto_callable_returns_always_on_qt6_chromium_less_than_111(self):
        """O05: auto callable returns 'always' on Qt 6 when Chromium major < 111."""
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting_entry = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']
        auto_callable = setting_entry['auto']
        
        # Qt 6, Chromium 110 -> should return 'always'
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5),
            chromium=utils.VersionNumber(110, 0, 0),
            chromium_major=110
        )
        namespace = argparse.Namespace()
        special_flags = []
        
        result = auto_callable(versions, namespace, special_flags)
        assert result == 'always'

    def test_O07_callable_resolution_in_settings_args(self):
        """O07: If resolved value is callable, _qtwebengine_settings_args should call it and use returned value as key."""
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        
        # Set up a mock callable that returns 'always'
        def mock_callable(versions, namespace, special_flags):
            return 'always'
        
        # Patch the _WEBENGINE_SETTINGS to use our mock callable
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        original_entry = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']
        try:
            # Create a new entry with our mock callable
            new_entry = {
                'always': '--disable-accelerated-2d-canvas',
                'never': None,
                'auto': mock_callable
            }
            _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas'] = new_entry
            
            versions = version.WebEngineVersions(
                webengine=utils.VersionNumber(6, 5),
                chromium=utils.VersionNumber(110, 0, 0),
                chromium_major=110
            )
            namespace = argparse.Namespace()
            special_flags = []
            
            # Configure config to return 'auto'
            with mock.patch('qutebrowser.config.qtargs.config') as mock_config:
                mock_config.instance.get.return_value = 'auto'
                
                result = list(_qtwebengine_settings_args(versions, namespace, special_flags))
                assert result == ['--disable-accelerated-2d-canvas']
                
        finally:
            _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas'] = original_entry

    def test_O08_non_callable_non_none_values_yield_directly(self):
        """O08: If resolved value is not callable and not None, _qtwebengine_settings_args should yield it directly."""
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        
        # Patch config to return 'always'
        with mock.patch('qutebrowser.config.qtargs.config') as mock_config:
            mock_config.instance.get.return_value = 'always'
            
            versions = version.WebEngineVersions(
                webengine=utils.VersionNumber(6, 5),
                chromium=utils.VersionNumber(110, 0, 0),
                chromium_major=110
            )
            namespace = argparse.Namespace()
            special_flags = []
            
            result = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            assert result == ['--disable-accelerated-2d-canvas']
            
            # Test with 'never' which should yield nothing
            mock_config.instance.get.return_value = 'never'
            result = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            assert result == []
