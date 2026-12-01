# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later


import pytest

from qutebrowser.config import configdata
from qutebrowser.utils import usertypes, version, utils
from qutebrowser.browser.webengine import darkmode
from qutebrowser.misc import objects


@pytest.fixture(autouse=True)
def patch_backend(monkeypatch):
    monkeypatch.setattr(objects, 'backend', usertypes.Backend.QtWebEngine)


def test_foreground_threshold_option_exposed(config_stub):
    """O01: Expose the public colors.webpage.darkmode.threshold.foreground option of type Int with default=256"""
    # Check that the option exists and has the correct default
    option = configdata.DATA['colors.webpage.darkmode.threshold.foreground']
    assert option.typ == int
    assert option.default == 256


def test_text_threshold_mapping_to_foreground(config_stub):
    """O02: Accept existing colors.webpage.darkmode.threshold.text settings by mapping them to foreground"""
    # Set the old text threshold option
    config_stub.val.colors.webpage.darkmode.threshold.text = 100
    
    # The foreground option should reflect this value
    assert config_stub.val.colors.webpage.darkmode.threshold.foreground == 100
    
    # Also verify that setting foreground affects text threshold
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 200
    assert config_stub.val.colors.webpage.darkmode.threshold.text == 200


@pytest.mark.parametrize('webengine_version, expected_key', [
    ("5.15.2", "TextBrightnessThreshold"),
    ("5.15.3", "TextBrightnessThreshold"),
    ("6.2.0", "TextBrightnessThreshold"),
    ("6.3.0", "ForegroundBrightnessThreshold"),
    ("6.4.0", "ForegroundBrightnessThreshold"),
    ("6.5.0", "ForegroundBrightnessThreshold"),
])
def test_threshold_key_translation(config_stub, webengine_version, expected_key):
    """O03/O04: Translate foreground threshold to correct Chromium key based on QtWebEngine version"""
    # Enable dark mode
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.threshold.foreground = 100
    
    versions = version.WebEngineVersions.from_pyqt(webengine_version)
    
    # Get dark mode settings
    darkmode_settings = darkmode.settings(versions=versions, special_flags=[])
    
    # Find the threshold setting in the result
    found_setting = None
    for switch_name, settings_list in darkmode_settings.items():
        for key, value in settings_list:
            if key == expected_key:
                found_setting = (key, value)
                break
        if found_setting:
            break
    
    assert found_setting is not None, f"Expected key {expected_key} not found in darkmode settings for {webengine_version}"
    assert found_setting[0] == expected_key
    assert found_setting[1] == "100"


def test_threshold_key_translation_with_old_text_option(config_stub):
    """O02/O03/O04: Verify text option mapping works with correct key translation"""
    # Set the old text threshold option
    config_stub.val.colors.webpage.darkmode.threshold.text = 150
    config_stub.val.colors.webpage.darkmode.enabled = True
    
    # Test with Qt 6.4+ where it should use ForegroundBrightnessThreshold
    versions_64 = version.WebEngineVersions.from_pyqt("6.4.0")
    darkmode_settings_64 = darkmode.settings(versions=versions_64, special_flags=[])
    
    # Should find ForegroundBrightnessThreshold with value "150"
    found_64 = False
    for switch_name, settings_list in darkmode_settings_64.items():
        for key, value in settings_list:
            if key == "ForegroundBrightnessThreshold" and value == "150":
                found_64 = True
                break
        if found_64:
            break
    
    assert found_64, "ForegroundBrightnessThreshold with value '150' not found for Qt 6.4+"
    
    # Test with Qt 5.15.3 where it should use TextBrightnessThreshold
    versions_5153 = version.WebEngineVersions.from_pyqt("5.15.3")
    darkmode_settings_5153 = darkmode.settings(versions=versions_5153, special_flags=[])
    
    # Should find TextBrightnessThreshold with value "150"
    found_5153 = False
    for switch_name, settings_list in darkmode_settings_5153.items():
        for key, value in settings_list:
            if key == "TextBrightnessThreshold" and value == "150":
                found_5153 = True
                break
        if found_5153:
            break
    
    assert found_5153, "TextBrightnessThreshold with value '150' not found for Qt 5.15.3"


def test_threshold_default_value_applies(config_stub):
    """O01: Verify default value 256 is applied when not explicitly set"""
    # Don't set any threshold value - should use default
    config_stub.val.colors.webpage.darkmode.enabled = True
    
    # Test with Qt 6.4+ 
    versions_64 = version.WebEngineVersions.from_pyqt("6.4.0")
    darkmode_settings_64 = darkmode.settings(versions=versions_64, special_flags=[])
    
    # Should find ForegroundBrightnessThreshold with default value "256"
    found_default = False
    for switch_name, settings_list in darkmode_settings_64.items():
        for key, value in settings_list:
            if key == "ForegroundBrightnessThreshold" and value == "256":
                found_default = True
                break
        if found_default:
            break
    
    assert found_default, "ForegroundBrightnessThreshold with default value '256' not found"


def test_version_detection_logic(config_stub):
    """O05: Automatically select correct behavior based on detected WebEngine version"""
    # Test that the _variant function correctly identifies versions
    from qutebrowser.browser.webengine.darkmode import _variant
    
    # Qt 6.3 and above should use qt_63 variant
    versions_63 = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 3),
        chromium='91.0.4472.124',
        source='test'
    )
    assert _variant(versions_63) == darkmode.Variant.qt_63
    
    # Qt 6.4 and above should also use qt_63 variant
    versions_64 = version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 4),
        chromium='92.0.4515.107',
        source='test'
    )
    assert _variant(versions_64) == darkmode.Variant.qt_63
    
    # Qt 5.15.3 should use qt_515_3 variant
    versions_5153 = version.WebEngineVersions(
        webengine=utils.VersionNumber(5, 15, 3),
        chromium='87.0.4280.144',
        source='test'
    )
    assert _variant(versions_5153) == darkmode.Variant.qt_515_3
    
    # Qt 5.15.2 should use qt_515_2 variant
    versions_5152 = version.WebEngineVersions(
        webengine=utils.VersionNumber(5, 15, 2),
        chromium='87.0.4280.144',
        source='test'
    )
    assert _variant(versions_5152) == darkmode.Variant.qt_515_2
