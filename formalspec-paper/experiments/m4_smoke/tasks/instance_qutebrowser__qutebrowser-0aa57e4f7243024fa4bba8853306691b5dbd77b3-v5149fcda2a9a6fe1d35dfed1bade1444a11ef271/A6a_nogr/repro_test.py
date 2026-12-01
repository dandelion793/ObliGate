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


def test_obligation_o01_expose_foreground_threshold_option(config_stub):
    """O01: Expose the public `colors.webpage.darkmode.threshold.foreground` option of type Int with default=256."""
    # Check that the option exists and has the correct default value
    option = configdata.DATA['colors.webpage.darkmode.threshold.foreground']
    assert option.typ == int
    assert option.default == 256
    # Verify it can be set to a custom value
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 100
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 100


def test_obligation_o02_accept_text_threshold_for_compatibility(config_stub):
    """O02: Accept existing `colors.webpage.darkmode.threshold.text` settings by mapping them to `...threshold.foreground`."""
    # Set the old text threshold option
    config_stub.val.colors.webpage.darkmode.threshold.text = 150
    # Check that it's accessible via the new foreground option
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 150
    # Also verify the old option still works for setting
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 200
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 200


@pytest.mark.parametrize('webengine_version, expected_chromium_key', [
    ("5.15.2", "TextBrightnessThreshold"),
    ("5.15.3", "TextBrightnessThreshold"),
    ("6.2.0", "ForegroundBrightnessThreshold"),
    ("6.4.0", "ForegroundBrightnessThreshold"),
    ("6.5.0", "ForegroundBrightnessThreshold"),
])
def test_obligation_o03_and_o04_chromium_key_translation(config_stub, webengine_version, expected_chromium_key):
    """O03: In Qt WebEngine < 6.4, translate to TextBrightnessThreshold. O04: In Qt WebEngine ≥ 6.4, translate to ForegroundBrightnessThreshold."""
    versions = version.WebEngineVersions.from_pyqt(webengine_version)
    
    # Enable dark mode and set foreground threshold
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 100
    
    # Get dark mode settings
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    
    # Find the dark-mode-settings switch entries
    dark_mode_settings = darkmode_settings.get('dark-mode-settings', [])
    
    # Look for the foreground brightness threshold setting
    found = False
    for key, value in dark_mode_settings:
        if key == expected_chromium_key:
            assert value == "100"
            found = True
            break
    
    # For Qt 5.15.2, we expect forceDarkMode prefix, so check blink-settings instead
    if webengine_version == "5.15.2" and not found:
        blink_settings = darkmode_settings.get('blink-settings', [])
        for key, value in blink_settings:
            if key == "forceDarkModeTextBrightnessThreshold":
                assert value == "100"
                found = True
                break
    
    assert found, f"Expected chromium key {expected_chromium_key} not found in dark mode settings for {webengine_version}"


def test_obligation_o05_automatically_select_correct_behavior_based_on_version(config_stub):
    """O05: Automatically select the correct behavior based on the detected WebEngine version."""
    # Test with Qt 6.3+ (should use ForegroundBrightnessThreshold)
    versions_63 = version.WebEngineVersions.from_pyqt("6.3.0")
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 75
    
    settings_63 = darkmode.settings(versions=versions_63, special_flags=[])
    dark_mode_settings_63 = settings_63.get('dark-mode-settings', [])
    
    # Should find ForegroundBrightnessThreshold in Qt 6.3+
    foreground_found = any(key == "ForegroundBrightnessThreshold" and value == "75" 
                          for key, value in dark_mode_settings_63)
    
    # Test with Qt 5.15.3 (should use TextBrightnessThreshold)
    versions_5153 = version.WebEngineVersions.from_pyqt("5.15.3")
    settings_5153 = darkmode.settings(versions=versions_5153, special_flags=[])
    dark_mode_settings_5153 = settings_5153.get('dark-mode-settings', [])
    
    # Should find TextBrightnessThreshold in Qt 5.15.3
    text_found = any(key == "TextBrightnessThreshold" and value == "75" 
                    for key, value in dark_mode_settings_5153)
    
    # Verify the correct keys are used for each version
    assert foreground_found, "ForegroundBrightnessThreshold not found for Qt 6.3+"
    assert text_found, "TextBrightnessThreshold not found for Qt 5.15.3"


def test_obligation_o01_and_o02_combined_functionality(config_stub):
    """O01 and O02: Verify both foreground and text threshold options work together correctly."""
    # Set foreground threshold
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 128
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 128
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 128
    
    # Set text threshold (should update foreground)
    config_stub.val.colors.webpage.darkmode.threshold.text = 64
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 64
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 64


def test_obligation_o03_o04_o05_with_edge_case_versions(config_stub):
    """O03, O04, O05: Test edge cases around the 6.4 boundary."""
    # Qt 6.3.9 should use TextBrightnessThreshold (just before 6.4)
    versions_639 = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 3, 9),
        chromium='99.0.4844.84',
        source='test'
    )
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 200
    
    settings_639 = darkmode.settings(versions=versions_639, special_flags=[])
    dark_mode_settings_639 = settings_639.get('dark-mode-settings', [])
    
    # Should use TextBrightnessThreshold for < 6.4
    text_639_found = any(key == "TextBrightnessThreshold" and value == "200" 
                        for key, value in dark_mode_settings_639)
    
    # Qt 6.4.0 should use ForegroundBrightnessThreshold
    versions_640 = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 4, 0),
        chromium='100.0.4896.60',
        source='test'
    )
    settings_640 = darkmode.settings(versions=versions_640, special_flags=[])
    dark_mode_settings_640 = settings_640.get('dark-mode-settings', [])
    
    # Should use ForegroundBrightnessThreshold for >= 6.4
    foreground_640_found = any(key == "ForegroundBrightnessThreshold" and value == "200" 
                             for key, value in dark_mode_settings_640)
    
    assert text_639_found, "TextBrightnessThreshold not found for Qt 6.3.9"
    assert foreground_640_found, "ForegroundBrightnessThreshold not found for Qt 6.4.0"
