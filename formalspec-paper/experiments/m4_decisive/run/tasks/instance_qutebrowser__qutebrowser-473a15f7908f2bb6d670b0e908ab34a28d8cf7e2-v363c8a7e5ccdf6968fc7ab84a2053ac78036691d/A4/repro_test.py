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
import tempfile
import pathlib
from unittest import mock

import pytest

from qutebrowser.config import qtargs
from qutebrowser.utils import usertypes, version, utils
from helpers import testutils


@pytest.fixture
def config_stub(config_stub):
    """Configure config stub for QtWebEngine backend."""
    config_stub.val.qt.workarounds.locale = False
    return config_stub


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
def linux_platform(monkeypatch):
    """Mock platform to be Linux."""
    monkeypatch.setattr(qtargs.utils, 'is_linux', True)
    monkeypatch.setattr(qtargs.sys, 'platform', 'linux')


@pytest.fixture
def windows_platform(monkeypatch):
    """Mock platform to be Windows."""
    monkeypatch.setattr(qtargs.utils, 'is_linux', False)
    monkeypatch.setattr(qtargs.sys, 'platform', 'win32')


@pytest.fixture
def mock_qtwebengine_locales_dir(monkeypatch):
    """Mock qtwebengine_locales directory existence."""
    # Create a temporary directory for qtwebengine_locales
    with tempfile.TemporaryDirectory() as tmpdir:
        locales_dir = pathlib.Path(tmpdir) / 'qtwebengine_locales'
        locales_dir.mkdir()
        
        # Mock the path where Qt would install locales
        mock_path = mock.MagicMock()
        mock_path.return_value = locales_dir
        monkeypatch.setattr(qtargs, '_get_qtwebengine_locales_path', mock_path)
        
        yield locales_dir


@pytest.fixture
def mock_locale_pak_files(mock_qtwebengine_locales_dir):
    """Create some .pak files in the mocked locales directory."""
    # Create en-US.pak and en-GB.pak for testing fallbacks
    (mock_qtwebengine_locales_dir / 'en-US.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'en-GB.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'es-419.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'pt-BR.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'pt-PT.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'zh-CN.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'zh-TW.pak').write_text('dummy')
    (mock_qtwebengine_locales_dir / 'de-CH.pak').write_text('dummy')


class TestObligateM4:

    def test_O01_O19_get_lang_override_and_get_locale_pak_path_exist(self):
        """O01: _get_lang_override function exists. O19: _get_locale_pak_path exists."""
        # These functions should be defined in qtargs.py
        assert hasattr(qtargs, '_get_lang_override')
        assert hasattr(qtargs, '_get_locale_pak_path')
        # They should be callable
        assert callable(qtargs._get_lang_override)
        assert callable(qtargs._get_locale_pak_path)

    def test_O02_O09_activation_conditions_all_required(self, config_stub, version_patcher, 
                                                         linux_platform, mock_qtwebengine_locales_dir,
                                                         mock_locale_pak_files, monkeypatch):
        """O02-O09: All activation conditions must be met for workaround to trigger."""
        # Set up conditions: enable workaround, Linux, QtWebEngine 5.15.3, locales dir exists, no de-CH.pak
        config_stub.val.qt.workarounds.locale = True
        version_patcher('5.15.3')
        
        # Mock locale to be de-CH which doesn't exist in our mock (we only created en-US, en-GB, etc.)
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('de_CH', 'UTF-8'))
        
        # Remove de-CH.pak to make it missing
        (mock_qtwebengine_locales_dir / 'de-CH.pak').unlink(missing_ok=True)
        
        # Now call _get_lang_override - should return --lang=en-US because de-CH.pak is missing
        # and fallback logic applies
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'

    def test_O04_O05_O06_O07_O08_activation_conditions_not_met(self, config_stub, version_patcher,
                                                                linux_platform, mock_qtwebengine_locales_dir,
                                                                mock_locale_pak_files, monkeypatch):
        """O04-O08: Workaround should be skipped if any activation condition is not met."""
        # Test case 1: workaround disabled
        config_stub.val.qt.workarounds.locale = False
        version_patcher('5.15.3')
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('de_CH', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result is None

        # Test case 2: not Linux
        config_stub.val.qt.workarounds.locale = True
        monkeypatch.setattr(qtargs.utils, 'is_linux', False)
        result = qtargs._get_lang_override()
        assert result is None

        # Test case 3: wrong QtWebEngine version
        monkeypatch.setattr(qtargs.utils, 'is_linux', True)
        version_patcher('5.15.2')
        result = qtargs._get_lang_override()
        assert result is None

        # Test case 4: qtwebengine_locales directory doesn't exist
        # We'll mock the function to return None
        monkeypatch.setattr(qtargs, '_get_qtwebengine_locales_path', lambda: None)
        result = qtargs._get_lang_override()
        assert result is None

        # Test case 5: .pak file exists for current locale
        # First create de-CH.pak
        (mock_qtwebengine_locales_dir / 'de-CH.pak').write_text('dummy')
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('de_CH', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result is None

    def test_O10_O18_fallback_locale_mapping_rules(self, config_stub, version_patcher,
                                                   linux_platform, mock_qtwebengine_locales_dir,
                                                   mock_locale_pak_files, monkeypatch):
        """O10-O18: Verify fallback locale mapping rules are applied correctly."""
        config_stub.val.qt.workarounds.locale = True
        version_patcher('5.15.3')
        
        # Test each rule with locale that doesn't have corresponding .pak file
        # First remove all existing .pak files except en-US and en-GB for testing
        for pak in mock_qtwebengine_locales_dir.glob('*.pak'):
            if pak.name not in ['en-US.pak', 'en-GB.pak', 'es-419.pak', 'pt-BR.pak', 'pt-PT.pak', 'zh-CN.pak', 'zh-TW.pak']:
                pak.unlink()
        
        # Rule O11: en, en-PH, en-LR -> en-US
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en_PH', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en_LR', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'
        
        # Rule O12: other en-* -> en-GB
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en_GB', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-GB'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en_AU', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-GB'
        
        # Rule O13: es-* -> es-419
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('es_ES', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=es-419'
        
        # Rule O14: pt -> pt-BR
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('pt', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=pt-BR'
        
        # Rule O15: other pt-* -> pt-PT
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('pt_PT', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=pt-PT'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('pt_BR', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=pt-PT'
        
        # Rule O16: zh-HK, zh-MO -> zh-TW
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('zh_HK', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=zh-TW'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('zh_MO', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=zh-TW'
        
        # Rule O17: zh or other zh-* -> zh-CN
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('zh', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=zh-CN'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('zh_CN', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=zh-CN'
        
        # Rule O18: other locales -> primary language subtag
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('fr_FR', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=fr'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('de_DE', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=de'

    def test_O20_O21_O22_fallback_pak_file_checking(self, config_stub, version_patcher,
                                                   linux_platform, mock_qtwebengine_locales_dir,
                                                   mock_locale_pak_files, monkeypatch):
        """O20-O22: Check fallback .pak file existence and use en-US failsafe."""
        config_stub.val.qt.workarounds.locale = True
        version_patcher('5.15.3')
        
        # Remove en-GB.pak so fallback to en-US
        (mock_qtwebengine_locales_dir / 'en-GB.pak').unlink()
        
        # Test that when en-GB.pak doesn't exist but en-US.pak does, we get en-US
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en_GB', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'
        
        # Remove en-US.pak too, then we should still get en-US as final failsafe
        (mock_qtwebengine_locales_dir / 'en-US.pak').unlink()
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'

    def test_O23_final_chosen_locale_passed_as_arg(self, config_stub, version_patcher,
                                                  linux_platform, mock_qtwebengine_locales_dir,
                                                  mock_locale_pak_files, monkeypatch):
        """O23: Final chosen locale name should be passed as --lang=<locale_name>."""
        config_stub.val.qt.workarounds.locale = True
        version_patcher('5.15.3')
        
        # Test various cases to ensure proper formatting
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('en_US', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=en-US'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('es_ES', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=es-419'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('pt_BR', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=pt-PT'
        
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('zh_CN', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=zh-CN'
        
        # Test language-only fallback
        monkeypatch.setattr(qtargs.locale, 'getlocale', lambda: ('fr_FR', 'UTF-8'))
        result = qtargs._get_lang_override()
        assert result == '--lang=fr'
