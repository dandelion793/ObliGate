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


@pytest.fixture
def qt66_versions():
    return version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 6, 0),
        chromium='112.0.0.0',
        source='faked',
    )


@pytest.fixture
def qt65_versions():
    return version.WebEngineVersions(
        webengine=utils.VersionNumber(6, 5, 0),
        chromium='110.0.0.0',
        source='faked',
    )


@pytest.fixture
def qt5153_versions():
    return version.WebEngineVersions(
        webengine=utils.VersionNumber(5, 15, 3),
        chromium='90.0.0.0',
        source='faked',
    )


def test_obligate_m4_O01_smart_simple_accepted(config_stub, qt66_versions):
    """O01: The colors.webpage.darkmode.policy.images setting should accept a new value "smart-simple" that enables simplified image classification on QtWebEngine 6.6 or newer."""
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.policy.images = "smart-simple"
    
    # This should not raise an exception - the setting should be accepted
    darkmode_settings = darkmode.settings(versions=qt66_versions, special_flags=[])
    
    # Verify we got some settings back (no crash/exception)
    assert isinstance(darkmode_settings, dict)


def test_obligate_m4_O02_smart_vs_smart_simple_qt66(config_stub, qt66_versions):
    """O02: On QtWebEngine 6.6+, the "smart" policy should emit ImagePolicy=2 and ImageClassifierPolicy=0 settings, while "smart-simple" should emit ImagePolicy=2 and ImageClassifierPolicy=1."""
    # Test "smart" policy
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.policy.images = "smart"
    
    darkmode_settings = darkmode.settings(versions=qt66_versions, special_flags=[])
    
    # Extract dark-mode-settings entries
    dm_settings = darkmode_settings.get('dark-mode-settings', [])
    image_policy = None
    classifier_policy = None
    for key, value in dm_settings:
        if key == 'ImagePolicy':
            image_policy = int(value)
        elif key == 'ImageClassifierPolicy':
            classifier_policy = int(value)
    
    assert image_policy == 2
    assert classifier_policy == 0
    
    # Test "smart-simple" policy
    config_stub.val.colors.webpage.darkmode.policy.images = "smart-simple"
    darkmode_settings = darkmode.settings(versions=qt66_versions, special_flags=[])
    
    dm_settings = darkmode_settings.get('dark-mode-settings', [])
    image_policy = None
    classifier_policy = None
    for key, value in dm_settings:
        if key == 'ImagePolicy':
            image_policy = int(value)
        elif key == 'ImageClassifierPolicy':
            classifier_policy = int(value)
    
    assert image_policy == 2
    assert classifier_policy == 1


def test_obligate_m4_O03_smart_simple_identical_to_smart_qt65(config_stub, qt65_versions):
    """O03: On QtWebEngine 6.5 and older, both "smart" and "smart-simple" values should behave identically, emitting only ImagePolicy=2 without any classifier policy setting."""
    # Test "smart" policy on Qt 6.5
    config_stub.val.colors.webpage.darkmode.enabled = True
    config_stub.val.colors.webpage.darkmode.policy.images = "smart"
    
    darkmode_settings = darkmode.settings(versions=qt65_versions, special_flags=[])
    
    dm_settings = darkmode_settings.get('dark-mode-settings', [])
    image_policy = None
    classifier_policy = None
    for key, value in dm_settings:
        if key == 'ImagePolicy':
            image_policy = int(value)
        elif key == 'ImageClassifierPolicy':
            classifier_policy = int(value)
    
    assert image_policy == 2
    assert classifier_policy is None
    
    # Test "smart-simple" policy on Qt 6.5
    config_stub.val.colors.webpage.darkmode.policy.images = "smart-simple"
    darkmode_settings = darkmode.settings(versions=qt65_versions, special_flags=[])
    
    dm_settings = darkmode_settings.get('dark-mode-settings', [])
    image_policy = None
    classifier_policy = None
    for key, value in dm_settings:
        if key == 'ImagePolicy':
            image_policy = int(value)
        elif key == 'ImageClassifierPolicy':
            classifier_policy = int(value)
    
    assert image_policy == 2
    assert classifier_policy is None


def test_obligate_m4_O04_variant_detection_includes_qt66(config_stub, qt66_versions):
    """O04: The Qt version variant detection should include support for QtWebEngine 6.6 to enable proper feature gating for the image classifier functionality."""
    # This test verifies that _variant() returns a valid variant for Qt 6.6
    # and that the code doesn't crash when processing Qt 6.6 versions
    
    # Get the variant for Qt 6.6
    variant = darkmode._variant(qt66_versions)
    
    # Should not be None and should be a valid Variant enum
    assert variant is not None
    assert isinstance(variant, darkmode.Variant)
    
    # Verify that the definition exists for this variant
    # This will fail if the variant isn't handled properly in _DEFINITIONS
    definition = darkmode._DEFINITIONS.get(variant)
    assert definition is not None


def test_obligate_m4_O05_existing_values_unchanged_qt66(config_stub, qt66_versions):
    """O05: Existing image policy values (always, never, smart) should continue to work unchanged across all Qt versions to maintain backward compatibility."""
    # Test all existing values work on Qt 6.6
    config_stub.val.colors.webpage.darkmode.enabled = True
    
    for policy in ["always", "never", "smart"]:
        config_stub.val.colors.webpage.darkmode.policy.images = policy
        darkmode_settings = darkmode.settings(versions=qt66_versions, special_flags=[])
        
        # Should get dark-mode-settings with ImagePolicy set appropriately
        dm_settings = darkmode_settings.get('dark-mode-settings', [])
        image_policy = None
        for key, value in dm_settings:
            if key == 'ImagePolicy':
                image_policy = int(value)
                break
        
        # Verify mapping is correct
        expected_mapping = {"always": 0, "never": 1, "smart": 2}
        assert image_policy == expected_mapping[policy]


def test_obligate_m4_O05_existing_values_unchanged_qt5153(config_stub, qt5153_versions):
    """O05: Existing image policy values (always, never, smart) should continue to work unchanged across all Qt versions to maintain backward compatibility."""
    # Test all existing values work on Qt 5.15.3
    config_stub.val.colors.webpage.darkmode.enabled = True
    
    for policy in ["always", "never", "smart"]:
        config_stub.val.colors.webpage.darkmode.policy.images = policy
        darkmode_settings = darkmode.settings(versions=qt5153_versions, special_flags=[])
        
        # Should get dark-mode-settings with ImagePolicy set appropriately
        dm_settings = darkmode_settings.get('dark-mode-settings', [])
        image_policy = None
        for key, value in dm_settings:
            if key == 'ImagePolicy':
                image_policy = int(value)
                break
        
        # Verify mapping is correct
        expected_mapping = {"always": 0, "never": 1, "smart": 2}
        assert image_policy == expected_mapping[policy]
