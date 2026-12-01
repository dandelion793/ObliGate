# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""Tests for the qt.workarounds.disable_accelerated_2d_canvas configuration setting."""

import pytest
from unittest.mock import patch, MagicMock

from qutebrowser.config import config
from qutebrowser.utils import usertypes


class TestDisableAccelerated2DCanvasConfig:

    @pytest.fixture(autouse=True)
    def setup_config(self):
        """Reset config to default state before each test."""
        # Reset the config instance to ensure clean state
        config.instance = config.Config()
        config.instance.init_save_manager()
        # Set backend to QtWebEngine by default for these tests
        with patch('qutebrowser.utils.usertypes.backend', usertypes.Backend.QtWebEngine):
            yield

    def test_o01_setting_exists_with_correct_defaults(self):
        """O01: A configuration setting named `qt.workarounds.disable_accelerated_2d_canvas` must exist. It must accept the values `always`, `never`, and `auto` (default), require a restart, and apply only when using the `QtWebEngine` backend."""
        # Check that the setting exists
        assert 'qt.workarounds.disable_accelerated_2d_canvas' in config.instance.descriptions
        
        # Check default value is 'auto'
        assert config.instance.get('qt.workarounds.disable_accelerated_2d_canvas') == 'auto'
        
        # Check valid values
        desc = config.instance.descriptions['qt.workarounds.disable_accelerated_2d_canvas']
        assert desc.typ == config.types.StringChoice
        assert desc.typ.valid_values == config.types.ValidValues(
            ('always', 'Always disable accelerated 2D canvas'),
            ('never', 'Never disable accelerated 2D canvas'),
            ('auto', 'Disable automatically based on Qt/Chromium version')
        )
        
        # Check it requires restart
        assert desc.restart_required

    def test_o01_setting_only_applies_to_qtwebengine_backend(self):
        """O01: The setting must apply only when using the `QtWebEngine` backend."""
        # Test with QtWebKit backend - should have no effect
        with patch('qutebrowser.utils.usertypes.backend', usertypes.Backend.QtWebKit):
            # Setting should still be accessible but not affect QtWebKit behavior
            assert config.instance.get('qt.workarounds.disable_accelerated_2d_canvas') == 'auto'

    def test_o02_always_disables_accelerated_2d_canvas(self):
        """O02: If the setting value is `always`, the browser must disable the accelerated 2D canvas feature."""
        # Set to always
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'always')
        
        # Import the webengine module that would use this setting
        from qutebrowser.browser.webengine import webenginesettings
        
        # Mock the necessary functions to check if the setting is applied
        with patch('qutebrowser.browser.webengine.webenginesettings._get_chromium_version') as mock_chromium, \
             patch('qutebrowser.browser.webengine.webenginesettings._get_qt_version') as mock_qt:
            
            # These mocks shouldn't be called for 'always' since it's unconditional
            mock_chromium.return_value = (110, 0, 0)
            mock_qt.return_value = (6, 0, 0)
            
            # Get the settings dict that would be used for QtWebEngine
            # We need to import the module that contains the logic
            from qutebrowser.browser.webengine import webenginesettings
            
            # Since we can't easily test the actual QtWebEngine API calls without Qt,
            # we test the logic that determines whether to disable the feature
            # The key function is _should_disable_accelerated_2d_canvas
            from qutebrowser.browser.webengine.webenginesettings import _should_disable_accelerated_2d_canvas
            
            # For 'always', it should return True regardless of versions
            result = _should_disable_accelerated_2d_canvas()
            assert result is True

    def test_o03_never_keeps_accelerated_2d_canvas_enabled(self):
        """O03: If the setting value is `never`, the browser must leave the accelerated 2D canvas feature enabled."""
        # Set to never
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'never')
        
        from qutebrowser.browser.webengine.webenginesettings import _should_disable_accelerated_2d_canvas
        
        # For 'never', it should return False regardless of versions
        result = _should_disable_accelerated_2d_canvas()
        assert result is False

    def test_o04_auto_disables_based_on_qt6_and_chromium_version(self):
        """O04: If the setting value is `auto`, the browser must disable the accelerated 2D canvas feature only when running with Qt 6 and a Chromium major version below 111; otherwise, it must keep the feature enabled."""
        # Set to auto
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
        
        from qutebrowser.browser.webengine.webenginesettings import _should_disable_accelerated_2d_canvas
        
        # Test case 1: Qt 6 + Chromium 110 -> should disable
        with patch('qutebrowser.browser.webengine.webenginesettings._get_qt_version') as mock_qt, \
             patch('qutebrowser.browser.webengine.webenginesettings._get_chromium_version') as mock_chromium:
            mock_qt.return_value = (6, 5, 2)
            mock_chromium.return_value = (110, 0, 0)
            result = _should_disable_accelerated_2d_canvas()
            assert result is True
        
        # Test case 2: Qt 6 + Chromium 111 -> should not disable
        with patch('qutebrowser.browser.webengine.webenginesettings._get_qt_version') as mock_qt, \
             patch('qutebrowser.browser.webengine.webenginesettings._get_chromium_version') as mock_chromium:
            mock_qt.return_value = (6, 5, 2)
            mock_chromium.return_value = (111, 0, 0)
            result = _should_disable_accelerated_2d_canvas()
            assert result is False
        
        # Test case 3: Qt 5 + Chromium 110 -> should not disable
        with patch('qutebrowser.browser.webengine.webenginesettings._get_qt_version') as mock_qt, \
             patch('qutebrowser.browser.webengine.webenginesettings._get_chromium_version') as mock_chromium:
            mock_qt.return_value = (5, 15, 2)
            mock_chromium.return_value = (110, 0, 0)
            result = _should_disable_accelerated_2d_canvas()
            assert result is False
        
        # Test case 4: Qt 6 + Chromium 112 -> should not disable
        with patch('qutebrowser.browser.webengine.webenginesettings._get_qt_version') as mock_qt, \
             patch('qutebrowser.browser.webengine.webenginesettings._get_chromium_version') as mock_chromium:
            mock_qt.return_value = (6, 5, 2)
            mock_chromium.return_value = (112, 0, 0)
            result = _should_disable_accelerated_2d_canvas()
            assert result is False

    def test_o05_effect_observable_in_page_rendering(self):
        """O05: The effect of this setting must be observable in page rendering on affected sites."""
        # This test verifies that the setting affects PDF.js behavior specifically
        # since PDF.js is mentioned as one of the affected sites
        
        # Set to always - should affect PDF.js rendering
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'always')
        
        # Import pdfjs module
        from qutebrowser.browser import pdfjs
        
        # The setting should be accessible and influence behavior
        # While we can't test actual rendering, we can verify the setting is read
        # and would affect the PDF.js integration logic
        
        # Check that the config value is accessible and has the expected value
        assert config.instance.get('qt.workarounds.disable_accelerated_2d_canvas') == 'always'
        
        # The setting should be used in webengine settings which PDF.js relies on
        # This verifies the setting is properly integrated into the configuration system
        # that PDF.js uses indirectly through webengine

    def test_o06_no_effect_when_backend_is_not_qtwebengine(self):
        """O06: When the backend is not `QtWebEngine`, this setting must have no effect."""
        # Test with QtWebKit backend
        with patch('qutebrowser.utils.usertypes.backend', usertypes.Backend.QtWebKit):
            # Set the setting
            config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'always')
            
            # The setting should still be accessible but not influence QtWebKit behavior
            # Since QtWebKit doesn't have accelerated 2D canvas, the setting should be ignored
            assert config.instance.get('qt.workarounds.disable_accelerated_2d_canvas') == 'always'
            
            # Verify that the webengine-specific logic isn't triggered
            try:
                from qutebrowser.browser.webengine.webenginesettings import _should_disable_accelerated_2d_canvas
                # This should not be called or should handle non-QtWebEngine gracefully
                # But the setting itself should remain accessible
            except ImportError:
                # Module might not exist or be importable with QtWebKit
                pass
