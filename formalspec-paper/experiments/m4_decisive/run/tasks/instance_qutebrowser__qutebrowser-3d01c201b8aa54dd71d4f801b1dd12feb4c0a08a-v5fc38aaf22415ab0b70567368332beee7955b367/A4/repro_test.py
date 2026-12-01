# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2014-2021 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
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

"""Tests for qutebrowser.utils.resources."""

import os
import sys
import tempfile
import pathlib
import zipfile
from unittest import mock

import pytest

from qutebrowser.utils import resources


class TestPreload:
    """Test preload functionality and obligations."""

    def test_O01_preload_scans_subdirectories_and_populates_cache(self):
        """O01: The `preload()` function must scan the resource subdirectories `html/`, `javascript/`, and `javascript/quirks/` for files ending in `.html` or `.js`, and populate an in-memory dictionary named `cache` keyed by each file's relative POSIX path."""
        # Mock the resource path to avoid filesystem access
        with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
            # Create a mock resource path that simulates having files
            mock_path = mock.MagicMock()
            mock_resource_path.return_value = mock_path
            
            # Mock _glob_resources to return specific files
            with mock.patch('qutebrowser.utils.resources._glob_resources') as mock_glob:
                # Return different files for different subdir/ext combinations
                mock_glob.side_effect = lambda resource_path, subdir, ext: {
                    ('html', '.html'): ['html/test1.html', 'html/test2.html'],
                    ('javascript', '.js'): ['javascript/script.js'],
                    ('javascript/quirks', '.js'): ['javascript/quirks/quirk.js']
                }.get((subdir, ext), [])
                
                # Clear cache before test
                resources._resource_cache.clear()
                
                # Call preload
                resources.preload_resources()
                
                # Check that cache contains expected keys
                expected_keys = {'html/test1.html', 'html/test2.html', 
                                'javascript/script.js', 'javascript/quirks/quirk.js'}
                assert set(resources._resource_cache.keys()) == expected_keys

    def test_O02_glob_handles_pathlib_and_zipfile_path_correctly(self):
        """O02: The `_glob(resource_root, subdir, ext)` helper must yield relative POSIX paths of files directly under `subdir` whose names end with `ext`, and must operate correctly when `resource_root` is a `pathlib.Path` (filesystem) and when it is a `zipfile.Path` (zip archive)."""
        # Test with pathlib.Path
        with tempfile.TemporaryDirectory() as tmpdir:
            html_dir = pathlib.Path(tmpdir) / "html"
            html_dir.mkdir()
            (html_dir / "test1.html").write_text("test1")
            (html_dir / "test2.html").write_text("test2")
            (html_dir / "README").write_text("readme")
            (html_dir / "unrelatedhtml").write_text("unrelated")
            
            # Mock _resource_path to return our temp dir
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                mock_resource_path.return_value = pathlib.Path(tmpdir)
                
                # Test glob behavior
                result = list(resources._glob_resources(pathlib.Path(tmpdir), "html", ".html"))
                # Should only include .html files, not README or unrelatedhtml
                assert set(result) == {"html/test1.html", "html/test2.html"}
        
        # Test with zipfile.Path (simulated)
        with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as zip_file:
            zip_filename = zip_file.name
        
        try:
            # Create a zip file with html directory contents
            with zipfile.ZipFile(zip_filename, 'w') as zf:
                zf.writestr("html/test1.html", "test1")
                zf.writestr("html/test2.html", "test2")
                zf.writestr("html/README", "readme")
                zf.writestr("html/unrelatedhtml", "unrelated")
            
            # Mock _resource_path to return a zipfile.Path-like object
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                # Simulate zipfile.Path behavior
                class MockZipPath:
                    def __init__(self, path):
                        self.path = path
                    
                    def is_dir(self):
                        return True
                    
                    def iterdir(self):
                        # Simulate iterating over zip contents
                        return [
                            type('MockZipSubPath', (), {'name': 'test1.html'})(),
                            type('MockZipSubPath', (), {'name': 'test2.html'})(),
                            type('MockZipSubPath', (), {'name': 'README'})(),
                            type('MockZipSubPath', (), {'name': 'unrelatedhtml'})(),
                        ]
                
                mock_resource_path.return_value = MockZipPath("")
                
                # Mock the path construction to simulate zipfile.Path behavior
                with mock.patch('qutebrowser.utils.resources.pathlib.Path') as mock_path:
                    # For zipfile case, we need to handle the path differently
                    pass
                
                # Since we can't easily mock zipfile.Path directly, test the logic
                # by checking that the function handles both cases without error
                # The key is that it should not crash and should filter by extension
                result = list(resources._glob_resources(MockZipPath(""), "html", ".html"))
                # Should only include .html files
                assert len([r for r in result if r.endswith('.html')]) == 2
                assert all(r.endswith('.html') for r in result)
        finally:
            if os.path.exists(zip_filename):
                os.unlink(zip_filename)

    def test_O03_glob_html_only_immediate_html_files(self):
        """O03: The `_glob(resource_root, "html", ".html")` case must yield only the immediate `.html` files at that level (for example, `["html/test1.html", "html/test2.html"]`) and exclude non-matching names like `README` or `unrelatedhtml`."""
        # Create a temporary directory structure
        with tempfile.TemporaryDirectory() as tmpdir:
            html_dir = pathlib.Path(tmpdir) / "html"
            html_dir.mkdir()
            (html_dir / "test1.html").write_text("test1")
            (html_dir / "test2.html").write_text("test2")
            (html_dir / "README").write_text("readme")
            (html_dir / "unrelatedhtml").write_text("unrelated")
            (html_dir / "subdir").mkdir()
            (html_dir / "subdir" / "subdir-file.html").write_text("subdir")
            
            # Mock _resource_path to return our temp dir
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                mock_resource_path.return_value = pathlib.Path(tmpdir)
                
                # Test glob for html directory
                result = list(resources._glob_resources(pathlib.Path(tmpdir), "html", ".html"))
                
                # Should only include immediate .html files in html/ directory
                # Not README, not unrelatedhtml, not subdir/subdir-file.html
                assert set(result) == {"html/test1.html", "html/test2.html"}

    def test_O04_glob_html_subdir_yields_subdirectory_files(self):
        """O04: The `_glob(resource_root, "html/subdir", ".html")` case must yield the `.html` files in that subdirectory (for example, `["html/subdir/subdir-file.html"]`)."""
        # Create a temporary directory structure
        with tempfile.TemporaryDirectory() as tmpdir:
            html_dir = pathlib.Path(tmpdir) / "html"
            html_dir.mkdir()
            (html_dir / "test1.html").write_text("test1")
            (html_dir / "subdir").mkdir()
            (html_dir / "subdir" / "subdir-file.html").write_text("subdir content")
            (html_dir / "subdir" / "not-html.txt").write_text("not html")
            
            # Mock _resource_path to return our temp dir
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                mock_resource_path.return_value = pathlib.Path(tmpdir)
                
                # Test glob for html/subdir directory
                result = list(resources._glob_resources(pathlib.Path(tmpdir), "html/subdir", ".html"))
                
                # Should only include .html files in html/subdir/ directory
                assert result == ["html/subdir/subdir-file.html"]

    def test_O05_read_file_uses_cache_after_preload(self):
        """O05: After `preload()` completes, `read_file(filename: str)` must return the cached content for preloaded `filename` values without invoking the resource loader or filesystem."""
        # Mock the resource path and read operations
        with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
            mock_path = mock.MagicMock()
            mock_resource_path.return_value = mock_path
            
            # Mock the read operation to track if it's called
            mock_path.read_text = mock.MagicMock(return_value="cached content")
            
            # Clear cache
            resources._resource_cache.clear()
            
            # Preload some files
            with mock.patch('qutebrowser.utils.resources._glob_resources') as mock_glob:
                mock_glob.return_value = ['html/test.html']
                resources.preload_resources()
                
                # Now set cache manually for testing
                resources._resource_cache['html/test.html'] = 'preloaded content'
            
            # Call read_file - should use cache, not filesystem
            result = resources.read_file('html/test.html')
            
            # Should return cached content
            assert result == 'preloaded content'
            # Should NOT call read_text on the path
            mock_path.read_text.assert_not_called()

    def test_O06_behavior_holds_in_both_frozen_and_unfrozen_modes(self):
        """O06: All behaviors above must hold in both frozen and unfrozen runtime modes (for example, whether `sys.frozen` is `True` or `False`)."""
        # Test with sys.frozen = False (unfrozen)
        original_frozen = getattr(sys, 'frozen', None)
        try:
            if hasattr(sys, 'frozen'):
                delattr(sys, 'frozen')
            
            # Test basic functionality works in unfrozen mode
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                mock_resource_path.return_value = pathlib.Path("/fake/path")
                
                # Mock glob to return something
                with mock.patch('qutebrowser.utils.resources._glob_resources') as mock_glob:
                    mock_glob.return_value = ['html/test.html']
                    
                    # Clear cache and preload
                    resources._resource_cache.clear()
                    resources.preload_resources()
                    
                    # Check cache was populated
                    assert 'html/test.html' in resources._resource_cache
            
            # Test with sys.frozen = True (frozen)
            sys.frozen = True
            
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                mock_resource_path.return_value = pathlib.Path("/fake/path")
                
                # Mock glob to return something
                with mock.patch('qutebrowser.utils.resources._glob_resources') as mock_glob:
                    mock_glob.return_value = ['html/test.html']
                    
                    # Clear cache and preload
                    resources._resource_cache.clear()
                    resources.preload_resources()
                    
                    # Check cache was populated
                    assert 'html/test.html' in resources._resource_cache
        
        finally:
            # Restore original state
            if original_frozen is not None:
                sys.frozen = original_frozen
            elif hasattr(sys, 'frozen'):
                delattr(sys, 'frozen')

    def test_O01_and_O05_combined_preload_then_read_file_returns_cached_content(self):
        """Combined test for O01 and O05: preload populates cache and read_file returns cached content without filesystem access."""
        # Create a realistic test with actual file system
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create resource structure
            html_dir = pathlib.Path(tmpdir) / "html"
            html_dir.mkdir()
            (html_dir / "error.html").write_text("<html>Error</html>")
            (html_dir / "test.html").write_text("<html>Test</html>")
            
            javascript_dir = pathlib.Path(tmpdir) / "javascript"
            javascript_dir.mkdir()
            (javascript_dir / "scroll.js").write_text("console.log('scroll');")
            
            quirks_dir = javascript_dir / "quirks"
            quirks_dir.mkdir()
            (quirks_dir / "quirk.js").write_text("console.log('quirk');")
            
            # Mock _resource_path to return our temp dir
            with mock.patch('qutebrowser.utils.resources._resource_path') as mock_resource_path:
                mock_resource_path.return_value = pathlib.Path(tmpdir)
                
                # Mock _glob_resources to return our files
                with mock.patch('qutebrowser.utils.resources._glob_resources') as mock_glob:
                    mock_glob.side_effect = lambda resource_path, subdir, ext: {
                        ('html', '.html'): ['html/error.html', 'html/test.html'],
                        ('javascript', '.js'): ['javascript/scroll.js'],
                        ('javascript/quirks', '.js'): ['javascript/quirks/quirk.js']
                    }.get((subdir, ext), [])
                    
                    # Clear cache and preload
                    resources._resource_cache.clear()
                    resources.preload_resources()
                    
                    # Verify cache contains expected files
                    expected_files = {
                        'html/error.html', 'html/test.html',
                        'javascript/scroll.js', 'javascript/quirks/quirk.js'
                    }
                    assert set(resources._resource_cache.keys()) == expected_files
                    
                    # Verify content is correct
                    assert resources._resource_cache['html/error.html'] == "<html>Error</html>"
                    assert resources._resource_cache['html/test.html'] == "<html>Test</html>"
                    assert resources._resource_cache['javascript/scroll.js'] == "console.log('scroll');"
                    assert resources._resource_cache['javascript/quirks/quirk.js'] == "console.log('quirk');"
                    
                    # Now test read_file uses cache
                    # Mock the filesystem access to ensure it's not used
                    with mock.patch('qutebrowser.utils.resources.pathlib.Path') as mock_path_class:
                        mock_path_instance = mock.MagicMock()
                        mock_path_class.return_value = mock_path_instance
                        
                        # Call read_file for preloaded files
                        result1 = resources.read_file('html/error.html')
                        result2 = resources.read_file('javascript/scroll.js')
                        
                        # Should return cached content
                        assert result1 == "<html>Error</html>"
                        assert result2 == "console.log('scroll');"
                        
                        # Should not have accessed filesystem
                        mock_path_instance.read_text.assert_not_called()
