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


def test_obligation_o01_exposes_foreground_threshold_option(config_stub):
    """O01: Expose the public `colors.webpage.darkmode.threshold.foreground` option of type Int with default=256."""
    # Check that the option exists and has the correct default value
    option = configdata.DATA['colors.webpage.darkmode.threshold.foreground']
    assert option.typ == int
    assert option.default == 256


def test_obligation_o02_accepts_text_threshold_for_compatibility(config_stub):
    """O02: Accept existing `colors.webpage.darkmode.threshold.text` settings by mapping them to `...threshold.foreground`."""
    # Set the old text threshold option
    config_stub.val.colors.webpage.darkmode.threshold.text = 100
    
    # Verify that the foreground threshold is now set to the same value
    # This tests that the configuration system maps the old option to the new one
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 100


@pytest.mark.parametrize('webengine_version, expected_chromium_key', [
    ("5.15.2", "TextBrightnessThreshold"),
    ("5.15.3", "TextBrightnessThreshold"),
    ("6.2.0", "ForegroundBrightnessThreshold"),
    ("6.4.0", "ForegroundBrightnessThreshold"),
    ("6.5.0", "ForegroundBrightnessThreshold"),
])
def test_obligation_o03_and_o04_chromium_key_translation(config_stub, webengine_version, expected_chromium_key):
    """O03: In Qt WebEngine < 6.4, translate to `TextBrightnessThreshold`. O04: In Qt WebEngine ≥ 6.4, translate to `ForegroundBrightnessThreshold`."""
    # Set foreground threshold to a non-default value
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 100
    config_stub.val.colors.webpage.darkmode.enabled = True
    
    versions = version.WebEngineVersions.from_pyqt(webengine_version)
    
    # Get dark mode settings
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    
    # Find the threshold setting in the dark-mode-settings
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    # Look for the brightness threshold setting
    threshold_setting = None
    for key, value in dark_mode_settings:
        if key == expected_chromium_key:
            threshold_setting = (key, value)
            break
    
    # Assert that the correct chromium key is used
    assert threshold_setting is not None, f"Expected {expected_chromium_key} not found in dark-mode-settings for {webengine_version}"
    assert threshold_setting[1] == "100"


def test_obligation_o05_automatically_selects_correct_behavior_based_on_version(config_stub):
    """O05: Automatically select the correct behavior based on the detected WebEngine version."""
    # Test with Qt 6.3+ (should use ForegroundBrightnessThreshold)
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 150
    config_stub.val.colors.webpage.darkmode.enabled = True
    
    # Qt 6.3 should use ForegroundBrightnessThreshold
    versions_63 = version.WebEngineVersions.from_pyqt("6.3.0")
    darkmode_settings_63 = darkmode.settings(versions=versions_63, special_flags=[])
    dark_mode_settings_63 = darkmode_settings_63.get('dark-mode-settings', [])
    
    # Find ForegroundBrightnessThreshold
    foreground_key_found = any(key == "ForegroundBrightnessThreshold" for key, _ in dark_mode_settings_63)
    assert foreground_key_found, "ForegroundBrightnessThreshold not found for Qt 6.3"
    
    # Qt 5.15.3 should still use TextBrightnessThreshold
    versions_5153 = version.WebEngineVersions.from_pyqt("5.15.3")
    darkmode_settings_5153 = darkmode.settings(versions=versions_5153, special_flags=[])
    dark_mode_settings_5153 = darkmode_settings_5153.get('dark-mode-settings', [])
    
    # Find TextBrightnessThreshold
    text_key_found = any(key == "TextBrightnessThreshold" for key, _ in dark_mode_settings_5153)
    assert text_key_found, "TextBrightnessThreshold not found for Qt 5.15.3"


def test_obligation_o01_and_o02_combined_foreground_threshold_functionality(config_stub):
    """O01 & O02: Verify foreground threshold is settable and works with both old and new names."""
    # Test setting via new name
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 75
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 75
    
    # Test that old name maps correctly
    config_stub.val.colors.webpage.darkmode.threshold.text = 125
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 125
    
    # Test that setting new name doesn't affect old name (they should be independent mappings)
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 200
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 125  # unchanged
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 200


def test_obligation_o03_o04_o05_with_specific_versions(config_stub):
    """O03, O04, O05: Comprehensive test with specific version boundaries."""
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 99
    
    # Qt 6.3.9 (≥ 6.4 is false, so should use TextBrightnessThreshold)
    versions_639 = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 3, 9),
        chromium='99.0.4844.84',
        source='test'
    )
    settings_639 = darkmode.settings(versions=versions_639, special_flags=[])
    dark_mode_settings_639 = settings_639.get('dark-mode-settings', [])
    
    # Qt 6.4.0 (≥ 6.4 is true, so should use ForegroundBrightnessThreshold)
    versions_640 = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 4, 0),
        chromium='100.0.4896.127',
        source='test'
    )
    settings_640 = darkmode.settings(versions=versions_640, special_flags=[])
    dark_mode_settings_640 = settings_640.get('dark-mode-settings', [])
    
    # Verify 6.3.9 uses TextBrightnessThreshold
    text_key_639 = [v for k, v in dark_mode_settings_639 if k == "TextBrightnessThreshold"]
    assert len(text_key_639) == 1
    assert text_key_639[0] == "99"
    
    # Verify 6.4.0 uses ForegroundBrightnessThreshold
    foreground_key_640 = [v for k, v in dark_mode_settings_640 if k == "ForegroundBrightnessThreshold"]
    assert len(foreground_key_640) == 1
    assert foreground_key_640[0] == "99"
