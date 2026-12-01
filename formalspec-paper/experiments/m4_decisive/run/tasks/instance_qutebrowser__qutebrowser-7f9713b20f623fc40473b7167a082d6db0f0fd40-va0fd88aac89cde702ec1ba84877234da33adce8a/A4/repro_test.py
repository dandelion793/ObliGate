# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""Tests for the extra_suffixes_workaround function and chooseFiles behavior."""

import pytest
from unittest import mock

from qutebrowser.qt import machinery
from qutebrowser.qt.webenginecore import QWebEnginePage

from helpers import testutils


@pytest.fixture
def webview_module():
    """Import the webview module with proper Qt version mocking."""
    # We need to import after setting up the machinery mock
    import qutebrowser.browser.webengine.webview as webview_module
    return webview_module


@pytest.fixture
def mock_qt_version():
    """Mock Qt version to simulate different versions for testing."""
    with mock.patch('qutebrowser.qt.machinery.IS_QT6', True):
        yield


class TestExtraSuffixesWorkaround:
    """Tests for the extra_suffixes_workaround function."""

    @pytest.mark.parametrize('qt_version,expected', [
        # Qt < 6.2.3 should return empty set
        ((6, 2, 2), set()),
        # Qt >= 6.2.3 and < 6.7.0 should apply workaround
        ((6, 2, 3), {'.jpg', '.jpe', '.jpeg'}),
        ((6, 5, 2), {'.jpg', '.jpe', '.jpeg'}),
        ((6, 6, 9), {'.jpg', '.jpe', '.jpeg'}),
        # Qt >= 6.7.0 should return empty set
        ((6, 7, 0), set()),
        ((6, 8, 0), set()),
    ])
    def test_O02_version_dependent_behavior(self, qt_version, expected, webview_module, mock_qt_version):
        """O02: The function should only apply the workaround for Qt versions ≥6.2.3 and <6.7.0."""
        # Mock the Qt version
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', f'{qt_version[0]}.{qt_version[1]}.{qt_version[2]}'):
            # Import the function after mocking the version
            from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
            result = extra_suffixes_workaround(['image/jpeg'])
            assert result == expected

    def test_O01_accepts_iterable_and_returns_set(self, webview_module, mock_qt_version):
        """O01: The function should accept a list of MIME types and filename extensions, then return a set."""
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', '6.5.2'):
            from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
            # Test with MIME type string
            result = extra_suffixes_workaround(['image/jpeg'])
            assert isinstance(result, set)
            assert '.jpg' in result or '.jpe' in result or '.jpeg' in result
            
            # Test with mixed input (MIME types and extensions)
            result2 = extra_suffixes_workaround(['image/jpeg', '.png'])
            assert isinstance(result2, set)

    def test_O03_wildcard_mime_patterns(self, webview_module, mock_qt_version):
        """O03: When processing wildcard MIME patterns like 'image/*', include all matching extensions."""
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', '6.5.2'):
            from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
            result = extra_suffixes_workaround(['image/*'])
            # Should include common image extensions
            assert '.jpg' in result
            assert '.jpeg' in result
            assert '.jpe' in result
            assert '.png' in result
            assert '.gif' in result
            assert '.bmp' in result
            assert '.tiff' in result
            assert '.webp' in result

    def test_O04_specific_mime_types(self, webview_module, mock_qt_version):
        """O04: For specific MIME type inputs like 'image/jpeg', return missing extensions."""
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', '6.5.2'):
            from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
            # Test with image/jpeg - should return jpg, jpe, jpeg extensions
            result = extra_suffixes_workaround(['image/jpeg'])
            assert result == {'.jpg', '.jpe', '.jpeg'}
            
            # Test with image/png - should return png extension
            result2 = extra_suffixes_workaround(['image/png'])
            assert result2 == {'.png'}
            
            # Test with image/gif - should return gif extension
            result3 = extra_suffixes_workaround(['image/gif'])
            assert result3 == {'.gif'}

    def test_O06_no_duplicate_extensions(self, webview_module, mock_qt_version):
        """O06: File extension processing should handle both MIME type strings and existing extension strings."""
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', '6.5.2'):
            from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
            # Input already contains .jpg, so it shouldn't be added again
            result = extra_suffixes_workaround(['image/jpeg', '.jpg'])
            assert '.jpg' not in result
            assert '.jpe' in result
            assert '.jpeg' in result
            
            # Input contains multiple extensions that overlap with MIME types
            result2 = extra_suffixes_workaround(['image/jpeg', '.jpg', '.png', 'image/png'])
            assert '.jpg' not in result2
            assert '.png' not in result2
            assert '.jpe' in result2
            assert '.jpeg' in result2

    def test_O01_empty_input(self, webview_module, mock_qt_version):
        """O01: Function should handle empty input gracefully."""
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', '6.5.2'):
            from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
            result = extra_suffixes_workaround([])
            assert result == set()


class TestChooseFilesIntegration:
    """Tests for the chooseFiles method integration with extra_suffixes_workaround."""

    def test_O05_choose_files_calls_workaround(self, webview_module, mock_qt_version):
        """O05: The chooseFiles method should call extra_suffixes_workaround with accepted MIME types."""
        with mock.patch('qutebrowser.qt.machinery.QT_VERSION_STR', '6.5.2'):
            # Mock the parent chooseFiles to avoid actual file dialog
            with mock.patch.object(QWebEnginePage, 'chooseFiles') as mock_parent_choose:
                mock_parent_choose.return_value = []
                
                # Create a WebEnginePage instance
                from qutebrowser.qt.core import QUrl
                from qutebrowser.qt.webenginecore import QWebEngineProfile
                profile = QWebEngineProfile()
                page = webview_module.WebEnginePage(theme_color=None, profile=profile)
                
                # Mock the extra_suffixes_workaround function
                with mock.patch('qutebrowser.browser.webengine.webview.extra_suffixes_workaround') as mock_workaround:
                    mock_workaround.return_value = {'.jpg', '.png'}
                    
                    # Call chooseFiles with image MIME types
                    result = page.chooseFiles(
                        mode=QWebEnginePage.FileSelectionMode.FileSelectOpen,
                        old_files=[],
                        accepted_mimetypes=['image/jpeg', 'image/png']
                    )
                    
                    # Verify workaround was called with the correct arguments
                    mock_workaround.assert_called_once_with(['image/jpeg', 'image/png'])
                    
                    # Verify parent chooseFiles was called with merged extensions
                    # The call should include the original mimetypes plus the extra suffixes
                    call_args = mock_parent_choose.call_args
                    assert call_args is not None
                    # Check that the accepted_mimetypes parameter contains both original and extra
                    accepted_types = call_args[1]['accepted_mimetypes']
                    assert 'image/jpeg' in accepted_types
                    assert 'image/png' in accepted_types
                    assert '.jpg' in accepted_types
                    assert '.png' in accepted_types
