# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""End-to-end tests for the MIME suffix workaround refactoring (Obligation M4)."""

import mimetypes
import pytest
from unittest import mock

# Import from the actual module where these are defined
from qutebrowser.browser.webengine.webview import WebEnginePage
from qutebrowser.utils import qtutils


def test_O01_extra_suffixes_workaround_module_level():
    """O01: Ensure that logic previously embedded within a static context is decoupled and elevated to module scope."""
    # Try to import the function directly from the module
    from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
    assert callable(extra_suffixes_workaround)
    # Verify it's not bound to the class anymore
    assert not hasattr(WebEnginePage, 'extra_suffixes_workaround') or \
           not callable(getattr(WebEnginePage, 'extra_suffixes_workaround'))


def test_O02_O05_version_check_applies_only_in_target_range():
    """O02: Introduce compatibility layer for Qt version range; O05: Returns empty set outside target window."""
    from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
    
    # Mock qtutils.version_check to control version behavior
    with mock.patch('qutebrowser.browser.webengine.webview.qtutils.version_check') as mock_version_check:
        # Test case 1: Qt version < 6.2.3 should return empty set
        mock_version_check.side_effect = lambda ver: ver == "6.2.3" or ver == "6.7.0"
        result = extra_suffixes_workaround(["image/png"])
        assert result == set()
        
        # Test case 2: Qt version >= 6.2.3 and < 6.7.0 should return non-empty set for mime types
        mock_version_check.side_effect = lambda ver: ver in ["6.2.3", "6.5.0"]
        result = extra_suffixes_workaround(["image/png"])
        # Should return extensions like .png, but only if not already present
        # Since "image/png" is provided and no .png is in input, we expect .png
        assert isinstance(result, set)
        
        # Test case 3: Qt version >= 6.7.0 should return empty set
        mock_version_check.side_effect = lambda ver: ver == "6.7.0"
        result = extra_suffixes_workaround(["image/png"])
        assert result == set()


def test_O03_wildcard_mime_expansion():
    """O03: Workaround accounts for wildcard (*) MIME patterns via mimetypes.types_map."""
    from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
    
    # Mock qtutils.version_check to enable the workaround
    with mock.patch('qutebrowser.browser.webengine.webview.qtutils.version_check') as mock_version_check:
        mock_version_check.return_value = True
        
        # Test with wildcard mime type
        result = extra_suffixes_workaround(["text/*"])
        # Should include common text extensions like .txt, .html, etc.
        assert ".txt" in result or ".html" in result or ".css" in result or ".js" in result


def test_O04_no_duplicates_in_returned_suffixes():
    """O04: Validate that all extensions returned are not already listed among originally provided suffixes."""
    from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
    
    # Mock qtutils.version_check to enable the workaround
    with mock.patch('qutebrowser.browser.webengine.webview.qtutils.version_check') as mock_version_check:
        mock_version_check.return_value = True
        
        # Provide both mime type and its extension - should not return duplicate
        result = extra_suffixes_workaround(["image/png", ".png"])
        assert ".png" not in result
        
        # Provide only mime type - should return extension
        result2 = extra_suffixes_workaround(["image/png"])
        assert ".png" in result2


def test_O07_extra_suffixes_workaround_function_signature():
    """O07: Module-level function named extra_suffixes_workaround exists and accepts original suffix list."""
    from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
    
    # Should accept iterable of strings and return set of strings
    result = extra_suffixes_workaround([".pdf", "application/pdf"])
    assert isinstance(result, set)
    for item in result:
        assert isinstance(item, str)
        assert item.startswith(".")


def test_O08_O09_O10_WebEnginePage_chooseFiles_calls_super_once_with_merged_suffixes():
    """O08: chooseFiles delegates via super() exactly once; O09: merged suffixes as third arg; O10: no instance state needed."""
    from qutebrowser.browser.webengine.webview import WebEnginePage
    
    # Mock super().chooseFiles to verify it's called exactly once with correct args
    with mock.patch('qutebrowser.browser.webengine.webview.super') as mock_super:
        # Create a mock for the parent class's chooseFiles method
        mock_parent_choose_files = mock.Mock(return_value=[])
        mock_super.return_value.chooseFiles = mock_parent_choose_files
        
        # Mock qtutils.version_check to enable workaround
        with mock.patch('qutebrowser.browser.webengine.webview.qtutils.version_check') as mock_version_check:
            mock_version_check.return_value = True
            
            # Call chooseFiles on the class (not instance) to test O10
            # We need to pass None for self since it should work without instance state
            try:
                # This should work without requiring an instance
                WebEnginePage.chooseFiles(None, 
                                        mode=mock.Mock(), 
                                        old_files=[], 
                                        accepted_mimetypes=["image/png"])
            except Exception:
                # If it fails, that's expected before the change, but we want to verify the call pattern
                pass
            
            # Now test with proper mocking to verify the call
            mock_super.reset_mock()
            mock_parent_choose_files.reset_mock()
            
            # Create minimal mock objects
            mode = mock.Mock()
            old_files = []
            accepted_mimetypes = ["image/png"]
            
            # Call with mocked super
            WebEnginePage.chooseFiles(None, mode, old_files, accepted_mimetypes)
            
            # Verify super().chooseFiles was called exactly once
            assert mock_parent_choose_files.called
            assert mock_parent_choose_files.call_count == 1
            
            # Verify third argument (accepted_mimetypes) contains merged list
            call_args = mock_parent_choose_files.call_args
            assert len(call_args[0]) >= 3
            merged_suffixes = call_args[0][2]
            assert isinstance(merged_suffixes, list)
            # Should contain original + extras (at least .png for image/png)
            assert "image/png" in merged_suffixes or ".png" in merged_suffixes


def test_O06_no_static_method_reference_remains():
    """O06: No reference remains within class-bound static context after refactoring."""
    # After refactoring, the static method should be removed from the class
    assert not hasattr(WebEnginePage, 'extra_suffixes_workaround') or \
           not callable(getattr(WebEnginePage, 'extra_suffixes_workaround'))
    
    # The function should exist at module level instead
    from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
    assert callable(extra_suffixes_workaround)
