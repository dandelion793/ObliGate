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
import os
import logging
from pathlib import Path

import pytest
from unittest import mock

from qutebrowser.config import qtargs
from qutebrowser.utils import usertypes, version, utils
from helpers import testutils


@pytest.fixture
def config_stub(config_stub):
    """Configure the config stub to enable the locale workaround."""
    config_stub.val.qt.workarounds.locale = True
    return config_stub


@pytest.fixture
def linux_platform(monkeypatch):
    """Force Linux platform detection."""
    monkeypatch.setattr(utils, 'is_linux', True)
    monkeypatch.setattr(utils, 'is_mac', False)
    monkeypatch.setattr(utils, 'is_windows', False)


@pytest.fixture
def mock_qt_translations_path(monkeypatch):
    """Mock QLibraryInfo.TranslationsPath to return a known path."""
    mock_path = Path("/usr/lib/qt5/translations")
    monkeypatch.setattr(qtargs, 'QLibraryInfo', mock.Mock())
    qtargs.QLibraryInfo.TranslationsPath = mock_path
    return mock_path


@pytest.fixture
def mock_locales_dir(monkeypatch, mock_qt_translations_path):
    """Create and mock the qtwebengine_locales directory."""
    locales_dir = mock_qt_translations_path / "qtwebengine_locales"
    monkeypatch.setattr(qtargs.os.path, 'exists', lambda p: str(p).startswith(str(locales_dir)))
    return locales_dir


@pytest.fixture
def mock_pak_exists(monkeypatch, mock_locales_dir):
    """Mock _get_locale_pak_path to control which .pak files exist."""
    existing_paks = set()
    
    def mock_get_locale_pak_path(locales_dir, locale_name):
        return mock_locales_dir / f"{locale_name}.pak"
    
    def mock_exists(path):
        # Check if this is a .pak file in our mocked locales dir
        if path.parent == mock_locales_dir and path.suffix == '.pak':
            return path.name in existing_paks
        return False
    
    monkeypatch.setattr(qtargs, '_get_locale_pak_path', mock_get_locale_pak_path)
    monkeypatch.setattr(qtargs.os.path, 'exists', mock_exists)
    return existing_paks


class TestObligateM4:

    def test_O01_get_locale_pak_path(self, mock_qt_translations_path, mock_locales_dir):
        """O01: _get_locale_pak_path constructs filesystem location correctly."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_locale_pak_path
        
        locales_dir = mock_qt_translations_path / "qtwebengine_locales"
        path = _get_locale_pak_path(locales_dir, "en-US")
        
        assert path == locales_dir / "en-US.pak"
        assert isinstance(path, Path)

    def test_O02_get_lang_override_disabled_when_config_off(self, config_stub, linux_platform, mock_qt_translations_path, mock_locales_dir):
        """O02: _get_lang_override produces no override when config is disabled."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        
        config_stub.val.qt.workarounds.locale = False
        result = _get_lang_override("5.15.3", "en-US")
        assert result is None

    def test_O03_get_lang_override_only_on_linux_5153(self, config_stub, mock_qt_translations_path, mock_locales_dir):
        """O03: _get_lang_override only active on Linux with QtWebEngine 5.15.3."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        
        # Test non-Linux platforms
        with mock.patch('qutebrowser.utils.utils.is_linux', False):
            result = _get_lang_override("5.15.3", "en-US")
            assert result is None
        
        # Test different versions
        result = _get_lang_override("5.15.2", "en-US")
        assert result is None
        result = _get_lang_override("5.15.4", "en-US")
        assert result is None
        result = _get_lang_override("5.14.0", "en-US")
        assert result is None
        
        # Test Linux with 5.15.3
        with mock.patch('qutebrowser.utils.utils.is_linux', True):
            result = _get_lang_override("5.15.3", "en-US")
            # Should return something (not None) when conditions are met
            # We'll check the actual behavior in other tests

    def test_O04_get_lang_override_no_locales_dir(self, config_stub, linux_platform, mock_qt_translations_path, monkeypatch):
        """O04: _get_lang_override yields no override when locales directory unavailable."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        
        # Mock os.path.exists to return False for the locales directory
        locales_dir = mock_qt_translations_path / "qtwebengine_locales"
        monkeypatch.setattr(qtargs.os.path, 'exists', lambda p: False)
        
        result = _get_lang_override("5.15.3", "en-US")
        assert result is None

    def test_O05_get_lang_override_original_pak_exists(self, config_stub, linux_platform, mock_qt_translations_path, mock_locales_dir, mock_pak_exists):
        """O05: _get_lang_override refrains from override when original .pak exists."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        
        # Make original en-US.pak exist
        mock_pak_exists.add("en-US.pak")
        
        result = _get_lang_override("5.15.3", "en-US")
        assert result is None

    def test_O06_get_lang_override_fallback_rules(self, config_stub, linux_platform, mock_qt_translations_path, mock_locales_dir, mock_pak_exists):
        """O06: _get_lang_override computes Chromium-compatible fallbacks correctly."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        
        # Make sure no pak exists initially so fallback logic triggers
        # We'll test each case separately
        
        # en, en-PH, en-LR -> en-US
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "en")
        assert result == "en-US"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "en-PH")
        assert result == "en-US"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "en-LR")
        assert result == "en-US"
        
        # other en-* -> en-GB
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "en-GB")
        assert result == "en-GB"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "en-AU")
        assert result == "en-GB"
        
        # es-* -> es-419
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "es-ES")
        assert result == "es-419"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "es-MX")
        assert result == "es-419"
        
        # pt -> pt-BR
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "pt")
        assert result == "pt-BR"
        
        # other pt-* -> pt-PT
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "pt-PT")
        assert result == "pt-PT"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "pt-BR")
        assert result == "pt-PT"
        
        # zh-HK or zh-MO -> zh-TW
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "zh-HK")
        assert result == "zh-TW"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "zh-MO")
        assert result == "zh-TW"
        
        # zh or other zh-* -> zh-CN
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "zh")
        assert result == "zh-CN"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "zh-CN")
        assert result == "zh-CN"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "zh-SG")
        assert result == "zh-CN"
        
        # otherwise base language
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "fr-FR")
        assert result == "fr"
        
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "de-DE")
        assert result == "de"

    def test_O07_get_lang_override_fallback_pak_exists_or_en_US_default(self, config_stub, linux_platform, mock_qt_translations_path, mock_locales_dir, mock_pak_exists):
        """O07: _get_lang_override returns fallback only when its .pak exists, else en-US."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _get_lang_override
        
        # Case 1: fallback en-US.pak exists -> return en-US
        mock_pak_exists.clear()
        mock_pak_exists.add("en-US.pak")
        result = _get_lang_override("5.15.3", "en-PH")
        assert result == "en-US"
        
        # Case 2: fallback en-GB.pak exists -> return en-GB
        mock_pak_exists.clear()
        mock_pak_exists.add("en-GB.pak")
        result = _get_lang_override("5.15.3", "en-AU")
        assert result == "en-GB"
        
        # Case 3: fallback es-419.pak exists -> return es-419
        mock_pak_exists.clear()
        mock_pak_exists.add("es-419.pak")
        result = _get_lang_override("5.15.3", "es-ES")
        assert result == "es-419"
        
        # Case 4: no fallback pak exists -> return en-US
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "en-PH")
        assert result == "en-US"
        
        # Case 5: original doesn't exist, fallback doesn't exist, en-US doesn't exist -> en-US
        # (en-US is always the final default regardless of existence)
        mock_pak_exists.clear()
        result = _get_lang_override("5.15.3", "xx-XX")
        assert result == "en-US"

    def test_O08_no_runtime_chromium_arg_injection(self, config_stub, linux_platform, mock_qt_translations_path, mock_locales_dir):
        """O08: No --lang injection in _qtwebengine_args (verify function exists but doesn't modify args)."""
        # Import the function inside the test to avoid import errors if not implemented
        from qutebrowser.config.qtargs import _qtwebengine_args
        
        # This test verifies that _qtwebengine_args doesn't contain --lang injection
        # We can check that the function exists and doesn't raise an error
        # The requirement is about avoiding modification, so we just ensure the function is callable
        
        # Create minimal namespace for testing
        class Namespace:
            debug_flags = []
        
        # Mock version to avoid actual version checking
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=None,
            qt=None,
            compiled=False
        )
        
        # Mock special_flags as empty
        special_flags = []
        
        # Call the function - it should not crash and should not inject --lang
        args = list(_qtwebengine_args(Namespace(), special_flags))
        
        # Verify no --lang arguments are present
        lang_args = [arg for arg in args if arg.startswith('--lang=')]
        assert len(lang_args) == 0
