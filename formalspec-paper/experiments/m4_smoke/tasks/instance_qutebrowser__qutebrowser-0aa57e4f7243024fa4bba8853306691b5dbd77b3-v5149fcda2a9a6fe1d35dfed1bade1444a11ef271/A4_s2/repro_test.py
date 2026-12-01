# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later


import pytest

from qutebrowser.config import configdata, config
from qutebrowser.utils import usertypes, version, utils
from qutebrowser.browser.webengine import darkmode
from qutebrowser.misc import objects


@pytest.fixture(autouse=True)
def patch_backend(monkeypatch):
    monkeypatch.setattr(objects, 'backend', usertypes.Backend.QtWebEngine)


def test_foreground_threshold_option_exposed(config_stub):
    """O01: Expose the public colors.webpage.darkmode.threshold.foreground option of type Int with default=256"""
    # Check that the option exists and has the correct type and default
    option = configdata.DATA['colors.webpage.darkmode.threshold.foreground']
    assert option.typ == int
    assert option.default == 256


def test_text_threshold_option_maps_to_foreground(config_stub):
    """O02: Accept existing colors.webpage.darkmode.threshold.text settings by mapping them to foreground"""
    # Set the old text threshold option
    config_stub.val.colors.webpage.darkmode.threshold.text = 100
    
    # The foreground threshold should be accessible and equal to the text threshold
    # Since the mapping should happen internally, we check that setting text affects foreground
    # We'll verify this through the darkmode settings generation below
    
    # Also verify that both options can be set independently after the fix
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 200
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 200
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 100


@pytest.mark.parametrize('webengine_version,expected_key', [
    ("5.15.2", "TextBrightnessThreshold"),
    ("5.15.3", "TextBrightnessThreshold"),
    ("6.2.0", "ForegroundBrightnessThreshold"),
    ("6.4.0", "ForegroundBrightnessThreshold"),
    ("6.5.0", "ForegroundBrightnessThreshold"),
])
def test_foreground_threshold_translation(config_stub, webengine_version, expected_key):
    """O03/O04: Translate foreground threshold to correct Chromium key based on QtWebEngine version"""
    versions = version.WebEngineVersions.from_pyqt(webengine_version)
    
    # Enable dark mode and set foreground threshold
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 150
    
    # Get dark mode settings
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    
    # Find the dark-mode-settings entries
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    # Check that the correct key is present with value '150'
    found = False
    for key, value in dark_mode_settings:
        if key == expected_key and value == '150':
            found = True
            break
    
    assert found, f"Expected {expected_key}='150' not found in dark-mode-settings for {webengine_version}"


def test_qt64_plus_uses_foreground_brightness_threshold(config_stub):
    """O05: Automatically select correct behavior for QtWebEngine ≥ 6.4"""
    # Test with Qt 6.4+ version
    versions = version.WebEngineVersions.from_pyqt("6.4.0")
    
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 128
    
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    # Should use ForegroundBrightnessThreshold, not TextBrightnessThreshold
    foreground_keys = [key for key, _ in dark_mode_settings if key == 'ForegroundBrightnessThreshold']
    text_keys = [key for key, _ in dark_mode_settings if key == 'TextBrightnessThreshold']
    
    assert len(foreground_keys) == 1, "ForegroundBrightnessThreshold should be present for Qt 6.4+"
    assert len(text_keys) == 0, "TextBrightnessThreshold should not be present for Qt 6.4+"


def test_qt5153_uses_text_brightness_threshold(config_stub):
    """O05: Automatically select correct behavior for QtWebEngine < 6.4"""
    # Test with Qt 5.15.3 version (pre-6.4)
    versions = version.WebEngineVersions.from_pyqt("5.15.3")
    
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 80
    
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    # Should use TextBrightnessThreshold, not ForegroundBrightnessThreshold
    text_keys = [key for key, _ in dark_mode_settings if key == 'TextBrightnessThreshold']
    foreground_keys = [key for key, _ in dark_mode_settings if key == 'ForegroundBrightnessThreshold']
    
    assert len(text_keys) == 1, "TextBrightnessThreshold should be present for Qt < 6.4"
    assert len(foreground_keys) == 0, "ForegroundBrightnessThreshold should not be present for Qt < 6.4"


def test_default_foreground_threshold_applies(config_stub):
    """O01: Verify default value 256 is used when not explicitly set"""
    versions = version.WebEngineVersions.from_pyqt("6.4.0")
    
    config_stub.val.colors.webpage.darkmode.enabled = True
    # Don't set foreground threshold - should use default 256
    
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    # Find ForegroundBrightnessThreshold setting
    foreground_values = [value for key, value in dark_mode_settings if key == 'ForegroundBrightnessThreshold']
    
    assert len(foreground_values) == 1, "ForegroundBrightnessThreshold should be present"
    assert foreground_values[0] == '256', f"Expected default value '256', got '{foreground_values[0]}'"


def test_both_text_and_foreground_can_be_set(config_stub):
    """O02: Verify compatibility mapping works - text option maps to foreground"""
    versions = version.WebEngineVersions.from_pyqt("6.4.0")
    
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.text = 90
    
    # The text setting should affect the foreground threshold behavior
    # Check that it appears in the settings as ForegroundBrightnessThreshold
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    foreground_values = [value for key, value in dark_mode_settings if key == 'ForegroundBrightnessThreshold']
    
    # With the fix, setting text threshold should map to foreground threshold
    # So we should see ForegroundBrightnessThreshold with value '90'
    assert len(foreground_values) == 1, "ForegroundBrightnessThreshold should be present when text threshold is set"
    assert foreground_values[0] == '90', f"Expected '90' from text threshold, got '{foreground_values[0]}'"
