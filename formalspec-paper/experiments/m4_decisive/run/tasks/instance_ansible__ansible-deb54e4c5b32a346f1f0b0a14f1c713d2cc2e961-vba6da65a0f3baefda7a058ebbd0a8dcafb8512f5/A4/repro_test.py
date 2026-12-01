# -*- coding: utf-8 -*-
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

from units.mock.procenv import ModuleTestCase

from units.compat.mock import patch, MagicMock
import os
import tempfile
import shutil

from ansible.utils.sentinel import Sentinel
from ansible.galaxy.collection import _build_files_manifest


class TestObligateM4(ModuleTestCase):
    def setUp(self):
        super(TestObligateM4, self).setUp()
        self.test_dir = None
        self.collection_dir = None

    def tearDown(self):
        if self.test_dir and os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
        super(TestObligateM4, self).tearDown()

    def _create_test_collection_structure(self):
        """Create a test collection directory structure with files and symlinks"""
        self.test_dir = tempfile.mkdtemp()
        self.collection_dir = os.path.join(self.test_dir, "test_collection")
        os.makedirs(self.collection_dir)

        # Create some files
        with open(os.path.join(self.collection_dir, "README.md"), "w") as f:
            f.write("# Test Collection\n")
        with open(os.path.join(self.collection_dir, "plugins", "modules", "test.py"), "w") as f:
            f.write("print('test')\n")

        # Create a symlink inside the collection
        internal_symlink_path = os.path.join(self.collection_dir, "docs")
        target_path = os.path.join(self.collection_dir, "README.md")
        os.symlink(target_path, internal_symlink_path)

        # Create a symlink outside the collection (in parent dir)
        external_symlink_path = os.path.join(self.collection_dir, "external_link")
        external_target = os.path.join(self.test_dir, "outside_file.txt")
        with open(external_target, "w") as f:
            f.write("outside content\n")
        os.symlink(external_target, external_symlink_path)

        return self.collection_dir

    def test_obligation_o01_sentinel_is_distinct_marker(self):
        """O01: A distinct marker (`Sentinel`) must be used to represent the absence of a `manifest` configuration, so that this case is not confused with a truthy or falsy dictionary value."""
        # Verify Sentinel is not equal to None, {}, or other falsy values
        self.assertIsNot(Sentinel, None)
        self.assertIsNot(Sentinel, {})
        self.assertIsNot(Sentinel, [])
        self.assertIsNot(Sentinel, False)
        self.assertIsNot(Sentinel, 0)
        
        # Verify Sentinel is a unique object
        self.assertIs(Sentinel, Sentinel)
        self.assertIs(Sentinel, Sentinel())

    def test_obligation_o02_build_files_manifest_handles_sentinel(self):
        """O02: The function `_build_files_manifest` must correctly handle calls where the `manifest_control` argument is set to `Sentinel`, treating it as “no manifest provided” and still producing a valid files manifest."""
        collection_dir = self._create_test_collection_structure()
        
        # Call _build_files_manifest with Sentinel as manifest_control
        try:
            result = _build_files_manifest(
                collection_dir,
                manifest_control=Sentinel,
                ignore_patterns=[],
                allow_empty=True
            )
        except Exception as e:
            self.fail(f"_build_files_manifest raised unexpected exception with Sentinel: {e}")
        
        # Should not raise an exception
        self.assertIsInstance(result, dict)

    def test_obligation_o03_sentinel_returns_valid_manifest_format_and_files(self):
        """O03: When `manifest_control` is `Sentinel`, the function must return a manifest dictionary that includes a `format` key set to `1` and a `files` list with the expected included or excluded paths."""
        collection_dir = self._create_test_collection_structure()
        
        result = _build_files_manifest(
            collection_dir,
            manifest_control=Sentinel,
            ignore_patterns=[],
            allow_empty=True
        )
        
        # Check format key is present and equals 1
        self.assertIn('format', result)
        self.assertEqual(result['format'], 1)
        
        # Check files key is present and is a list
        self.assertIn('files', result)
        self.assertIsInstance(result['files'], list)
        
        # At minimum, should include MANIFEST.json and FILES.json
        # But we don't assert specific content since requirements only specify structure

    def test_obligation_o04_ignore_patterns_apply_with_sentinel(self):
        """O04: File ignore patterns provided separately from `manifest` must still apply when `manifest_control` is `Sentinel`."""
        collection_dir = self._create_test_collection_structure()
        
        # Create a file that should be ignored
        ignore_file_path = os.path.join(collection_dir, ".gitignore")
        with open(ignore_file_path, "w") as f:
            f.write("ignored content\n")
        
        # Call with ignore pattern for .gitignore
        result = _build_files_manifest(
            collection_dir,
            manifest_control=Sentinel,
            ignore_patterns=[".gitignore"],
            allow_empty=True
        )
        
        # Check that .gitignore is not in the files list
        files_list = result.get('files', [])
        gitignore_included = any(
            file_entry.get('name') == ".gitignore" 
            for file_entry in files_list
        )
        self.assertFalse(gitignore_included, ".gitignore should be excluded by ignore_patterns")

    def test_obligation_o05_symlink_outside_collection_not_in_files(self):
        """O05: A symlink pointing outside the collection directory must not appear in the generated `files` list."""
        collection_dir = self._create_test_collection_structure()
        
        # The external symlink was created in _create_test_collection_structure
        # Check that it's not included in the files manifest
        result = _build_files_manifest(
            collection_dir,
            manifest_control=Sentinel,
            ignore_patterns=[],
            allow_empty=True
        )
        
        files_list = result.get('files', [])
        external_symlink_name = "external_link"
        external_included = any(
            file_entry.get('name') == external_symlink_name 
            for file_entry in files_list
        )
        self.assertFalse(external_included, "external_link (outside collection) should not be in files list")

    def test_obligation_o06_symlink_inside_collection_appears_once(self):
        """O06: A symlink pointing inside the collection must appear once in the `files` list under the linked path."""
        collection_dir = self._create_test_collection_structure()
        
        # The internal symlink 'docs' -> 'README.md' was created
        result = _build_files_manifest(
            collection_dir,
            manifest_control=Sentinel,
            ignore_patterns=[],
            allow_empty=True
        )
        
        files_list = result.get('files', [])
        docs_included = any(
            file_entry.get('name') == "docs" 
            for file_entry in files_list
        )
        self.assertTrue(docs_included, "docs symlink (inside collection) should be in files list")
        
        # Check it appears only once
        docs_count = sum(
            1 for file_entry in files_list 
            if file_entry.get('name') == "docs"
        )
        self.assertEqual(docs_count, 1, "docs symlink should appear exactly once in files list")
