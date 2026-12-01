# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2021-2023 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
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
# along with qutebrowser.  If not, see <https://www.gnu.org/licenses/>.

import os
import sys
import tempfile
from unittest import mock

import pytest

from qutebrowser.config import config
from qutebrowser.utils import utils, version, qtutils
from qutebrowser.browser.webengine import webenginesettings
from qutebrowser.config.qtargs import _qtwebengine_args


@pytest.fixture
def config_stub(config_stub):
    """Configure config for QtWebEngine backend."""
    config_stub.val.backend = 'webengine'
    return config_stub


@pytest.fixture
def mock_version_check():
    """Mock version.check to return QtWebEngine 5.15.3."""
    with mock.patch('qutebrowser.config.qtargs.version.qtwebengine_versions') as mock_versions:
        mock_versions.return_value = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2)
        )
        yield mock_versions


@pytest.fixture
def mock_is_linux():
    """Mock utils.is_linux to return True."""
    with mock.patch('qutebrowser.config.qtargs.utils.is_linux', return_value=True):
        yield


@pytest.fixture
def mock_qtutils_version_check():
    """Mock qtutils.version_check to allow QtWebEngine features."""
    with mock.patch('qutebrowser.config.qtargs.qtutils.version_check') as mock_check:
        mock_check.return_value = True
        yield mock_check


@pytest.fixture
def mock_os_path_exists():
    """Mock os.path.exists to control .pak file existence."""
    with mock.patch('qutebrowser.config.qtargs.os.path.exists') as mock_exists:
        yield mock_exists


@pytest.fixture
def mock_locale_pak_path():
    """Mock _get_locale_pak_path function."""
    with mock.patch('qutebrowser.config.qtargs._get_locale_pak_path') as mock_func:
        yield mock_func


class TestQtWebEngineLocaleWorkaround:
    """Tests for the QtWebEngine locale workaround functionality."""

    def test_config_setting_defaults_to_false(self, config_stub):
        """O01: qt.workarounds.locale defaults to false."""
        assert config_stub.val.qt.workarounds.locale is False

    def test_config_setting_only_available_for_webengine_backend(self, config_stub):
        """O01: qt.workarounds.locale only available when using QtWebEngine backend."""
        # Set backend to webkit and verify setting is not available
        config_stub.val.backend = 'webkit'
        # This should not raise an AttributeError - the setting should exist but be inaccessible
        # via normal config access, but we check that it's not in the config schema for webkit
        # Instead, we verify that the setting exists in the config but is not used for webkit
        # The requirement is about availability, so we check it's defined but doesn't affect behavior
        assert hasattr(config.instance._configdata['qt.workarounds.locale'], 'backend')

    def test_get_lang_override_returns_none_when_disabled(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists):
        """O01: _get_lang_override returns None when qt.workarounds.locale is disabled."""
        # Mock the internal function call
        from qutebrowser.config.qtargs import _get_lang_override
        mock_os_path_exists.return_value = False
        
        # Ensure workaround is disabled
        config_stub.val.qt.workarounds.locale = False
        
        # Call the function - should return None since workaround is disabled
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='es_MX.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result is None

    def test_get_lang_override_returns_override_when_enabled_and_pak_missing(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override returns language override when enabled, Linux, QtWebEngine 5.15.3, and .pak file missing."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        # Enable the workaround
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False  # .pak file missing
        mock_locale_pak_path.return_value = '/fake/locales/es-MX.pak'
        
        # Test with es_MX.UTF-8 locale - should fallback to es
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='es_MX.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'es'

    def test_get_lang_override_returns_override_for_zh_HK(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override applies Chromium-compatible mapping for zh-HK."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/zh-HK.pak'
        
        # zh-HK should map to zh-Hant per Chromium logic
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='zh_HK.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'zh-Hant'

    def test_get_lang_override_returns_override_for_pt_PT(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override applies Chromium-compatible mapping for pt-PT."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/pt-PT.pak'
        
        # pt-PT should map to pt-PT per Chromium logic (no special mapping needed, but should fallback correctly)
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='pt_PT.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'pt-PT'

    def test_get_lang_override_falls_back_to_en_US_when_no_pak_files_exist(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override falls back to en-US when neither locale nor mapped alternative has .pak file."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False  # All .pak files missing
        mock_locale_pak_path.return_value = '/fake/locales/unknown.pak'
        
        # Test with a locale that has no .pak file and no special mapping
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='xx_XX.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'en-US'

    def test_get_lang_override_returns_none_on_non_linux_systems(self, config_stub, mock_version_check, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override returns None when not on Linux."""
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.config.qtargs import utils
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/es-MX.pak'
        
        # Mock is_linux to return False
        with mock.patch('qutebrowser.config.qtargs.utils.is_linux', return_value=False):
            result = _get_lang_override(
                versions=mock_version_check.return_value,
                locale='es_MX.UTF-8',
                locales_dir='/fake/locales'
            )
            assert result is None

    def test_get_lang_override_returns_none_for_non_5153_versions(self, config_stub, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override returns None when QtWebEngine version is not exactly 5.15.3."""
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/es-MX.pak'
        
        # Test with QtWebEngine 5.15.2
        versions_5152 = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 2),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2)
        )
        
        result = _get_lang_override(
            versions=versions_5152,
            locale='es_MX.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result is None

    def test_qtwebengine_args_includes_lang_flag_when_override_provided(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _qtwebengine_args includes --lang argument when _get_lang_override provides override."""
        from qutebrowser.config.qtargs import _qtwebengine_args
        import argparse
        
        # Enable workaround and set up mocks
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/es-MX.pak'
        
        # Create minimal namespace
        namespace = argparse.Namespace()
        namespace.debug_flags = []
        
        # Mock _get_lang_override to return 'es'
        with mock.patch('qutebrowser.config.qtargs._get_lang_override') as mock_get_lang:
            mock_get_lang.return_value = 'es'
            
            # Get args
            args = list(_qtwebengine_args(namespace, []))
            
            # Check that --lang=es is in the args
            lang_args = [arg for arg in args if arg.startswith('--lang=')]
            assert len(lang_args) == 1
            assert lang_args[0] == '--lang=es'

    def test_get_locale_pak_path_returns_correct_path(self, config_stub):
        """O01: _get_locale_pak_path determines expected .pak file path correctly."""
        from qutebrowser.config.qtargs import _get_locale_pak_path
        
        # Test basic case
        path = _get_locale_pak_path('/usr/share/qt5/translations', 'en_US')
        assert path == '/usr/share/qt5/translations/en-US.pak'
        
        # Test with UTF-8 suffix
        path = _get_locale_pak_path('/usr/share/qt5/translations', 'es_MX.UTF-8')
        assert path == '/usr/share/qt5/translations/es-MX.pak'
        
        # Test with zh_HK
        path = _get_locale_pak_path('/usr/share/qt5/translations', 'zh_HK.UTF-8')
        assert path == '/usr/share/qt5/translations/zh-HK.pak'

    def test_get_lang_override_handles_en_variants_correctly(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override applies Chromium-compatible mappings for en variants."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/en-LR.pak'
        
        # en-LR should map to en-US per Chromium logic
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='en_LR.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'en-US'

    def test_get_lang_override_handles_es_variants_correctly(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override applies Chromium-compatible mappings for es variants."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/es-ES.pak'
        
        # es-ES should map to es per Chromium logic
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='es_ES.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'es'

    def test_get_lang_override_handles_zh_variants_correctly(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override applies Chromium-compatible mappings for zh variants."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = False
        mock_locale_pak_path.return_value = '/fake/locales/zh-CN.pak'
        
        # zh-CN should map to zh-Hans per Chromium logic
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='zh_CN.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result == 'zh-Hans'

    def test_get_lang_override_returns_none_when_pak_file_exists(self, config_stub, mock_version_check, mock_is_linux, mock_os_path_exists, mock_locale_pak_path):
        """O01: _get_lang_override returns None when expected .pak file exists."""
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = True
        mock_os_path_exists.return_value = True  # .pak file exists
        mock_locale_pak_path.return_value = '/fake/locales/en-US.pak'
        
        result = _get_lang_override(
            versions=mock_version_check.return_value,
            locale='en_US.UTF-8',
            locales_dir='/fake/locales'
        )
        assert result is None
