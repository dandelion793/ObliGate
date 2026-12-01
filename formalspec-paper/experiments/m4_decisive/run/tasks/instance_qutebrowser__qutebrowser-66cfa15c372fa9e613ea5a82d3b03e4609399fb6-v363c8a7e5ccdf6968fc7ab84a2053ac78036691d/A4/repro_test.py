# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:
# Copyright 2017-2021 Florian Bruhin (The Compiler) <mail@qutebrowser.org>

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

import sys
import pathlib
import logging
from unittest.mock import patch, MagicMock

import pytest

from qutebrowser import qutebrowser
from qutebrowser.config import qtargs
from qutebrowser.utils import usertypes, version, utils
from helpers import testutils


@pytest.fixture
def parser(mocker):
    """Fixture to provide an argparser.

    Monkey-patches .exit() of the argparser so it doesn't exit on errors.
    """
    parser = qutebrowser.get_argparser()
    mocker.patch.object(parser, 'exit', side_effect=Exception)
    return parser


@pytest.fixture
def version_patcher(monkeypatch):
    """Get a patching function to patch the QtWebEngine version."""
    def run(ver):
        versions = version.WebEngineVersions.from_pyqt(ver)
        monkeypatch.setattr(qtargs.objects, 'backend', usertypes.Backend.QtWebEngine)
        monkeypatch.setattr(version, 'qtwebengine_versions',
                            lambda avoid_init: versions)

    return run


@pytest.fixture
def reduce_args(config_stub, version_patcher):
    """Make sure no --disable-shared-workers/referer argument get added."""
    version_patcher('5.15.0')
    config_stub.val.content.headers.referer = 'always'


class TestObligateM4:

    @pytest.mark.parametrize('locale_name,expected_pak', [
        # en/en-PH/en-LR → en-US
        ('en', 'en-US'),
        ('en-PH', 'en-US'),
        ('en-LR', 'en-US'),
        # any en-* → en-GB
        ('en-GB', 'en-GB'),
        ('en-AU', 'en-GB'),
        ('en-CA', 'en-GB'),
        # any es-* → es-419
        ('es-ES', 'es-419'),
        ('es-MX', 'es-419'),
        ('es-AR', 'es-419'),
        # exactly pt → pt-BR
        ('pt', 'pt-BR'),
        # any pt-* → pt-PT
        ('pt-PT', 'pt-PT'),
        ('pt-BR', 'pt-PT'),
        # zh-HK/zh-MO → zh-TW
        ('zh-HK', 'zh-TW'),
        ('zh-MO', 'zh-TW'),
        # exactly zh or any zh-* → zh-CN
        ('zh', 'zh-CN'),
        ('zh-CN', 'zh-CN'),
        ('zh-SG', 'zh-CN'),
        # otherwise the base language before the hyphen
        ('de-CH', 'de'),
        ('fr-CA', 'fr'),
        ('it-IT', 'it'),
        ('ja-JP', 'ja'),
    ])
    def test_get_pak_name(self, locale_name, expected_pak):
        """O01: _get_pak_name maps BCP-47 locale to Chromium's expected .pak locale."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_pak_name
        assert _get_pak_name(locale_name) == expected_pak

    def test_get_locale_pak_path(self):
        """O01: _get_locale_pak_path constructs filesystem path to locale's .pak."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_locale_pak_path
        locales_path = pathlib.Path('/usr/share/qt5/translations/qtwebengine_locales')
        locale_name = 'de-CH'
        result = _get_locale_pak_path(locales_path, locale_name)
        assert isinstance(result, pathlib.Path)
        assert result == locales_path / 'de-CH.pak'

    def test_get_lang_override_disabled_by_default(self, config_stub, monkeypatch):
        """O01: _get_lang_override produces no override when config.val.qt.workarounds.locale is disabled."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Mock QLibraryInfo to return a valid translations path
        mock_translations_path = pathlib.Path('/usr/share/qt5/translations')
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        mock_locale = MagicMock()
        mock_locale.bcp47Name.return_value = 'de-CH'
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Ensure config is disabled
        config_stub.val.qt.workarounds.locale = False
        
        # Call the function - should return None since workaround is disabled
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), 'de-CH')
        assert result is None

    def test_get_lang_override_linux_only(self, config_stub, monkeypatch):
        """O01: _get_lang_override only considers override on Linux with QtWebEngine 5.15.3."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Mock QLibraryInfo to return a valid translations path
        mock_translations_path = pathlib.Path('/usr/share/qt5/translations')
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Enable the workaround
        config_stub.val.qt.workarounds.locale = True
        
        # Test on non-Linux (should return None)
        with patch('qutebrowser.utils.utils.is_linux', False):
            result = _get_lang_override(utils.VersionNumber(5, 15, 3), 'de-CH')
            assert result is None
        
        # Test on Linux but wrong version (should return None)
        with patch('qutebrowser.utils.utils.is_linux', True):
            result = _get_lang_override(utils.VersionNumber(5, 15, 2), 'de-CH')
            assert result is None
            
            result = _get_lang_override(utils.VersionNumber(5, 15, 4), 'de-CH')
            assert result is None
            
            result = _get_lang_override(utils.VersionNumber(6, 0, 0), 'de-CH')
            assert result is None

    def test_get_lang_override_locales_path_not_found(self, config_stub, monkeypatch, caplog):
        """O01: _get_lang_override returns None and logs when locales directory is unavailable."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Mock QLibraryInfo to return a non-existent path
        mock_translations_path = pathlib.Path('/nonexistent/translations')
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Enable the workaround and set Linux
        config_stub.val.qt.workarounds.locale = True
        with patch('qutebrowser.utils.utils.is_linux', True):
            result = _get_lang_override(utils.VersionNumber(5, 15, 3), 'de-CH')
            assert result is None
            assert f"{mock_translations_path} not found, skipping workaround!" in caplog.text

    def test_get_lang_override_original_pak_exists(self, config_stub, monkeypatch, caplog, tmp_path):
        """O01: _get_lang_override returns None and logs when original locale's .pak exists."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Create a temporary locales directory with the original .pak file
        locales_dir = tmp_path / 'qtwebengine_locales'
        locales_dir.mkdir()
        (locales_dir / 'de-CH.pak').write_text('dummy')
        
        # Mock QLibraryInfo to return our temp path
        mock_translations_path = tmp_path
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Enable the workaround and set Linux
        config_stub.val.qt.workarounds.locale = True
        with patch('qutebrowser.utils.utils.is_linux', True):
            result = _get_lang_override(utils.VersionNumber(5, 15, 3), 'de-CH')
            assert result is None
            assert "Found" in caplog.text and "de-CH.pak" in caplog.text and "skipping workaround" in caplog.text

    def test_get_lang_override_fallback_pak_exists(self, config_stub, monkeypatch, caplog, tmp_path):
        """O01: _get_lang_override returns fallback and logs when mapped .pak exists."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Create a temporary locales directory with the fallback .pak file
        locales_dir = tmp_path / 'qtwebengine_locales'
        locales_dir.mkdir()
        # de-CH maps to 'de', so create de.pak
        (locales_dir / 'de.pak').write_text('dummy')
        
        # Mock QLibraryInfo to return our temp path
        mock_translations_path = tmp_path
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Enable the workaround and set Linux
        config_stub.val.qt.workarounds.locale = True
        with patch('qutebrowser.utils.utils.is_linux', True):
            result = _get_lang_override(utils.VersionNumber(5, 15, 3), 'de-CH')
            assert result == 'de'
            assert "Found" in caplog.text and "de.pak" in caplog.text and "applying workaround" in caplog.text

    def test_get_lang_override_fallback_pak_missing(self, config_stub, monkeypatch, caplog, tmp_path):
        """O01: _get_lang_override returns 'en-US' and logs when neither original nor mapped .pak exists."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Create a temporary locales directory with no relevant .pak files
        locales_dir = tmp_path / 'qtwebengine_locales'
        locales_dir.mkdir()
        
        # Mock QLibraryInfo to return our temp path
        mock_translations_path = tmp_path
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Enable the workaround and set Linux
        config_stub.val.qt.workarounds.locale = True
        with patch('qutebrowser.utils.utils.is_linux', True):
            result = _get_lang_override(utils.VersionNumber(5, 15, 3), 'de-CH')
            assert result == 'en-US'
            assert "Can't find pak in" in caplog.text and "de-CH" in caplog.text and "de" in caplog.text

    def test_qt_args_includes_lang_override(self, config_stub, version_patcher, monkeypatch, tmp_path):
        """O01: qt_args appends --lang=<override> when _get_lang_override returns a value."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import qt_args
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Set up QtWebEngine 5.15.3
        version_patcher('5.15.3')
        
        # Create a temporary locales directory with the fallback .pak file
        locales_dir = tmp_path / 'qtwebengine_locales'
        locales_dir.mkdir()
        (locales_dir / 'de.pak').write_text('dummy')
        
        # Mock QLibraryInfo to return our temp path
        mock_translations_path = tmp_path
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Enable the workaround and set Linux
        config_stub.val.qt.workarounds.locale = True
        with patch('qutebrowser.utils.utils.is_linux', True):
            # Get qt args
            args = qt_args(qutebrowser.get_argparser().parse_args([]))
            # Should contain --lang=de
            assert '--lang=de' in args

    def test_qt_args_no_lang_override_when_disabled(self, config_stub, version_patcher, monkeypatch):
        """O01: qt_args makes no change when _get_lang_override does not return a value."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import qt_args
        from PyQt5.QtCore import QLibraryInfo, QLocale
        
        # Set up QtWebEngine 5.15.3
        version_patcher('5.15.3')
        
        # Mock QLibraryInfo to return a valid path
        mock_translations_path = pathlib.Path('/usr/share/qt5/translations')
        monkeypatch.setattr(QLibraryInfo, 'location', 
                           lambda x: str(mock_translations_path) if x == QLibraryInfo.TranslationsPath else '')
        
        # Mock QLocale to return a specific locale
        monkeypatch.setattr(QLocale, '__init__', lambda self: None)
        monkeypatch.setattr(QLocale, 'bcp47Name', lambda self: 'de-CH')
        
        # Disable the workaround
        config_stub.val.qt.workarounds.locale = False
        with patch('qutebrowser.utils.utils.is_linux', True):
            # Get qt args
            args = qt_args(qutebrowser.get_argparser().parse_args([]))
            # Should NOT contain --lang=...
            assert not any(arg.startswith('--lang=') for arg in args)
