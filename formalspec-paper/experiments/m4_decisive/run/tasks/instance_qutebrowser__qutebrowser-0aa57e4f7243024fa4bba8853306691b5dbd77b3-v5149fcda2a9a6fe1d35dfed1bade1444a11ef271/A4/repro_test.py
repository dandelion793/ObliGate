# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later


import logging

import pytest

from qutebrowser.config import configdata
from qutebrowser.utils import usertypes, version, utils
from qutebrowser.browser.webengine import darkmode
from qutebrowser.misc import objects


@pytest.fixture(autouse=True)
def patch_backend(monkeypatch):
    monkeypatch.setattr(objects, 'backend', usertypes.Backend.QtWebEngine)


def test_obligation_o01_expose_foreground_threshold_option(config_stub):
    """O01: Expose the public `colors.webpage.darkmode.threshold.foreground` option of type Int with default=256."""
    # Check that the option exists and has the correct default value
    option = configdata.DATA['colors.webpage.darkmode.threshold.foreground']
    assert option.typ == int
    assert option.default == 256


def test_obligation_o02_accept_text_threshold_compatibility(config_stub):
    """O02: Accept existing `colors.webpage.darkmode.threshold.text` settings by mapping them to `...threshold.foreground`."""
    # Set the old text threshold option
    config_stub.val.colors.webpage.darkmode.threshold.text = 100
    
    # Verify that the new foreground threshold reflects the same value
    # This tests the internal mapping behavior
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 100


def test_obligation_o03_translate_to_text_brightness_threshold_qt5(config_stub):
    """O03: In Qt WebEngine < 6.4, translate `colors.webpage.darkmode.threshold.foreground` to `TextBrightnessThreshold`."""
    # Use Qt 5.15.3 version (which is < 6.4)
    versions = version.WebEngineVersions.from_pyqt("5.15.3")
    
    # Set foreground threshold
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 100
    
    # Get dark mode settings
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    
    # Check that TextBrightnessThreshold is present in dark-mode-settings
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    text_threshold_keys = [key for key, _ in dark_mode_settings if key == 'TextBrightnessThreshold']
    assert len(text_threshold_keys) == 1
    # Verify the value is correctly set
    for key, value in dark_mode_settings:
        if key == 'TextBrightnessThreshold':
            assert value == '100'


def test_obligation_o04_translate_to_foreground_brightness_threshold_qt64(config_stub):
    """O04: In Qt WebEngine ≥ 6.4, translate `colors.webpage.darkmode.threshold.foreground` to `ForegroundBrightnessThreshold`."""
    # Use Qt 6.4 version (which is ≥ 6.4)
    versions = version.WebEngineVersions.from_pyqt("6.4.0")
    
    # Set foreground threshold
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 150
    
    # Get dark mode settings
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    
    # Check that ForegroundBrightnessThreshold is present in dark-mode-settings
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    foreground_threshold_keys = [key for key, _ in dark_mode_settings if key == 'ForegroundBrightnessThreshold']
    assert len(foreground_threshold_keys) == 1
    # Verify the value is correctly set
    for key, value in dark_mode_settings:
        if key == 'ForegroundBrightnessThreshold':
            assert value == '150'


def test_obligation_o05_automatically_select_correct_behavior_qt64(config_stub):
    """O05: Automatically select the correct behavior based on detected WebEngine version (≥ 6.4)."""
    # Test with Qt 6.4+ - should use ForegroundBrightnessThreshold
    versions_64 = version.WebEngineVersions.from_pyqt("6.4.0")
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 200
    
    darkmode_settings_64 = darkmode.settings(versions=versions_64, special_flags=[])
    dark_mode_settings_64 = darkmode_settings_64.get('dark-mode-settings', [])
    
    # Should have ForegroundBrightnessThreshold, not TextBrightnessThreshold
    foreground_keys = [key for key, _ in dark_mode_settings_64 if key == 'ForegroundBrightnessThreshold']
    text_keys = [key for key, _ in dark_mode_settings_64 if key == 'TextBrightnessThreshold']
    
    assert len(foreground_keys) == 1
    assert len(text_keys) == 0
    
    # Verify the value is correct
    for key, value in dark_mode_settings_64:
        if key == 'ForegroundBrightnessThreshold':
            assert value == '200'


def test_obligation_o05_automatically_select_correct_behavior_qt5(config_stub):
    """O05: Automatically select the correct behavior based on detected WebEngine version (< 6.4)."""
    # Test with Qt 5.15.3 - should use TextBrightnessThreshold
    versions_515 = version.WebEngineVersions.from_pyqt("5.15.3")
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 250
    
    darkmode_settings_515 = darkmode.settings(versions=versions_515, special_flags=[])
    dark_mode_settings_515 = darkmode_settings_515.get('dark-mode-settings', [])
    
    # Should have TextBrightnessThreshold, not ForegroundBrightnessThreshold
    text_keys = [key for key, _ in dark_mode_settings_515 if key == 'TextBrightnessThreshold']
    foreground_keys = [key for key, _ in dark_mode_settings_515 if key == 'ForegroundBrightnessThreshold']
    
    assert len(text_keys) == 1
    assert len(foreground_keys) == 0
    
    # Verify the value is correct
    for key, value in dark_mode_settings_515:
        if key == 'TextBrightnessThreshold':
            assert value == '250'


def test_obligation_o01_settable_foreground_threshold(config_stub):
    """O01: The `colors.webpage.darkmode.threshold.foreground` option should be settable (e.g., `100`) and applied to the backend."""
    # Set the foreground threshold to a custom value
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 75
    
    # Verify it can be read back correctly
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 75
    
    # Also verify the old text threshold is updated (for compatibility)
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 75


def test_obligation_o02_backward_compatibility_text_threshold_still_works(config_stub):
    """O02: Existing `colors.webpage.darkmode.threshold.text` settings should continue to work via internal mapping."""
    # Set the old text threshold
    config_stub.val.colors.webpage.darkmode.threshold.text = 125
    
    # Verify the new foreground threshold reflects the same value
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 125
    
    # Also verify setting foreground threshold updates the old text threshold
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 175
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 175
