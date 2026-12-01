# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later


import pytest
from unittest import mock
from typing import List, Tuple, Any

from qutebrowser.config import configdata
from qutebrowser.utils import usertypes, version, utils
from qutebrowser.browser.webengine import darkmode
from qutebrowser.browser.webengine.webenginesettings import WebEngineSettings
from qutebrowser.browser.webengine.darkmode import _Definition, Variant


@pytest.fixture(autouse=True)
def patch_backend(monkeypatch):
    monkeypatch.setattr(usertypes, 'Backend', usertypes.Backend.QtWebEngine)


def test_variant_detection_qt67_plus():
    """O04: _variant() should return Variant.qt_67 when QtWebEngine >= 6.7 and ForceDarkMode attribute exists."""
    # Mock versions to be 6.7+
    versions = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 7, 0),
        chromium='95.0.4638.69',
        source='test'
    )
    
    # Mock QWebEngineSettings.WebAttribute to have ForceDarkMode
    with mock.patch('qutebrowser.browser.webengine.darkmode.QWebEngineSettings') as mock_webengine:
        mock_webengine.WebAttribute.ForceDarkMode = mock.Mock()
        
        result = darkmode._variant(versions)
        assert result == Variant.qt_67


def test_variant_detection_qt66_fallback():
    """O04: _variant() should return Variant.qt_66 for Qt 6.6 (no ForceDarkMode)."""
    versions = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 6, 0),
        chromium='94.0.4606.81',
        source='test'
    )
    
    # Mock QWebEngineSettings.WebAttribute without ForceDarkMode
    with mock.patch('qutebrowser.browser.webengine.darkmode.QWebEngineSettings') as mock_webengine:
        # Don't set ForceDarkMode attribute to simulate older Qt
        delattr(mock_webengine.WebAttribute, 'ForceDarkMode')
        
        result = darkmode._variant(versions)
        assert result == Variant.qt_66


def test_qt67_variant_definition_exists():
    """O01: Variant.qt_67 should be present in the Variant enum."""
    assert hasattr(Variant, 'qt_67')
    assert Variant.qt_67 in Variant.__members__.values()


def test_qt67_definition_derived_from_qt66():
    """O02: _DEFINITIONS[Variant.qt_67] should be derived from qt_66 by removing 'enabled' setting."""
    # Check that qt_67 variant exists in DEFINITIONS
    assert Variant.qt_67 in darkmode._DEFINITIONS
    
    # Get the qt_67 definition
    qt67_def = darkmode._DEFINITIONS[Variant.qt_67]
    
    # Get qt_66 definition for comparison
    qt66_def = darkmode._DEFINITIONS[Variant.qt_66]
    
    # Check that 'enabled' setting is not present in qt67_def
    enabled_settings = [s for s in qt67_def._settings if s.option == 'enabled']
    assert len(enabled_settings) == 0
    
    # Check that all other settings from qt66 are present in qt67
    qt66_non_enabled = [s for s in qt66_def._settings if s.option != 'enabled']
    qt67_settings = list(qt67_def._settings)
    
    # Should have same number of settings minus the 'enabled' one
    assert len(qt67_settings) == len(qt66_non_enabled)


def test_copy_remove_setting_method():
    """O03: _Definition.copy_remove_setting(name) should create modified instance excluding specified setting."""
    # Create a simple definition with 'enabled' and 'algorithm' settings
    original_def = _Definition(
        _Setting('enabled', 'Enabled', {'true': 'true', 'false': 'false'}),
        _Setting('algorithm', 'Algorithm', {'brightness-rgb': '1'}),
        mandatory={'enabled', 'algorithm'},
        prefix='forceDarkMode',
    )
    
    # Remove 'enabled' setting
    new_def = original_def.copy_remove_setting('enabled')
    
    # Verify 'enabled' is not in the new definition
    enabled_settings = [s for s in new_def._settings if s.option == 'enabled']
    assert len(enabled_settings) == 0
    
    # Verify 'algorithm' is still there
    algorithm_settings = [s for s in new_def._settings if s.option == 'algorithm']
    assert len(algorithm_settings) == 1
    
    # Verify mandatory set was updated
    assert 'enabled' not in new_def.mandatory
    assert 'algorithm' in new_def.mandatory
    
    # Test ValueError when removing non-existent setting
    with pytest.raises(ValueError, match="Setting nonexistent not found"):
        original_def.copy_remove_setting('nonexistent')


def test_webenginesettings_registers_forcedarkmode():
    """O05, O06: WebEngineSettings should register colors.webpage.darkmode.enabled using ForceDarkMode when available."""
    # Mock QWebEngineSettings.WebAttribute to have ForceDarkMode
    with mock.patch('qutebrowser.browser.webengine.webenginesettings.QWebEngineSettings') as mock_webengine:
        mock_webengine.WebAttribute.ForceDarkMode = mock.Mock()
        
        # Create WebEngineSettings instance
        settings = WebEngineSettings()
        
        # Check that the attribute is registered in _ATTRIBUTES
        assert 'colors.webpage.darkmode.enabled' in settings._ATTRIBUTES
        
        # Verify it uses ForceDarkMode attribute
        attr_info = settings._ATTRIBUTES['colors.webpage.darkmode.enabled']
        assert attr_info.attribute == mock_webengine.WebAttribute.ForceDarkMode


def test_webenginesettings_no_forcedarkmode_fallback():
    """O05, O06: WebEngineSettings should not crash when ForceDarkMode is not available."""
    # Mock QWebEngineSettings.WebAttribute without ForceDarkMode
    with mock.patch('qutebrowser.browser.webengine.webenginesettings.QWebEngineSettings') as mock_webengine:
        # Don't set ForceDarkMode attribute
        if hasattr(mock_webengine.WebAttribute, 'ForceDarkMode'):
            delattr(mock_webengine.WebAttribute, 'ForceDarkMode')
        
        # Create WebEngineSettings instance - should not raise exception
        settings = WebEngineSettings()
        
        # Verify colors.webpage.darkmode.enabled is NOT in _ATTRIBUTES when ForceDarkMode is unavailable
        assert 'colors.webpage.darkmode.enabled' not in settings._ATTRIBUTES


def test_copy_with_method_removed():
    """O07: _Definition.copy_with(attr, value) method should be removed."""
    # Check that copy_with method does not exist in _Definition
    assert not hasattr(_Definition, 'copy_with')
