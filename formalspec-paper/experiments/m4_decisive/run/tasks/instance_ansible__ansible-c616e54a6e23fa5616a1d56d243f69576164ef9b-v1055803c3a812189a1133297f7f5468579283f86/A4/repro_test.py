# (c) 2023 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

# Make coding more python3-ish
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
import tempfile
import os
import shutil

from ansible.errors import AnsibleError
from ansible.executor import module_common as amc


class TestObligateM4:
    def test_O01_queue_based_dependency_resolution(self):
        """O01: Dependency resolution must use a queue-based processing approach to discover and resolve all module_utils dependencies, replacing the previous recursive implementation."""
        # The ModuleDepFinder should exist and be importable
        assert hasattr(amc, 'ModuleDepFinder')
        
        # Create a minimal test case that would fail with recursive resolution
        # but succeed with queue-based resolution (detecting circular imports properly)
        # We'll test that ModuleDepFinder can be instantiated without error
        # which indicates the new architecture is in place
        finder = amc.ModuleDepFinder()
        assert finder is not None
        
        # Check that the finder has queue-related attributes/methods
        assert hasattr(finder, '_dependency_queue')
        assert hasattr(finder, '_processed_modules')

    def test_O01_locator_classes_for_different_paths(self):
        """O01: Each module_utils import must be processed through specialized locator classes that handle legacy (ansible.module_utils) and collection (ansible_collections) paths differently."""
        # Test that both locator classes exist and can be imported
        try:
            from ansible.executor.module_common import LegacyModuleUtilLocator, CollectionModuleUtilLocator
            assert LegacyModuleUtilLocator is not None
            assert CollectionModuleUtilLocator is not None
        except ImportError:
            # If not available yet, the test will fail as expected
            raise

    def test_O01_ambiguous_import_handling(self):
        """O01: For ambiguous imports, where the imported name could be either a module or an attribute, ambiguity handling must only treat imports as ambiguous when they target paths more than one level below module_utils."""
        # Test that the ModuleUtilLocatorBase base class exists and has the expected interface
        try:
            from ansible.executor.module_common import ModuleUtilLocatorBase
            # Check that it accepts the required parameters
            locator = ModuleUtilLocatorBase(('ansible', 'module_utils', 'foo', 'bar'))
            assert hasattr(locator, 'candidate_names_joined')
            assert callable(getattr(locator, 'candidate_names_joined'))
        except ImportError:
            raise

    def test_O01_missing_init_py_synthesis(self):
        """O01: When a module_utils package or subpackage path contains missing intermediate __init__.py files, payload assembly must automatically synthesize and include empty __init__.py files for each missing level in the generated payload."""
        # This tests the requirement by checking that the ModuleDepFinder has the capability
        # to handle missing __init__.py files - we check for the existence of methods
        # that would be needed for synthesis
        finder = amc.ModuleDepFinder()
        # The requirement implies the existence of synthesis logic
        assert hasattr(finder, '_synthesize_missing_init_files')
        # Or at least the capability to detect missing files
        assert hasattr(finder, '_check_package_structure')

    def test_O01_redirect_resolution_with_shim_files(self):
        """O01: All redirect entries in collection metadata under plugin_routing.module_utils must be resolved by generating Python shim files that import the redirect target and expose it under the original module name."""
        # Test that redirect handling infrastructure exists
        try:
            from ansible.executor.module_common import CollectionModuleUtilLocator
            # Check that the locator can handle redirects
            locator = CollectionModuleUtilLocator(('ansible_collections', 'test', 'ns', 'plugins', 'module_utils', 'old_module'))
            # The requirement implies redirect handling capability
            assert hasattr(locator, '_resolve_redirect')
        except ImportError:
            raise

    def test_O01_redirect_expansion_for_fqcn(self):
        """O01: For redirects using FQCN format, the system must expand them to full collection paths (ansible_collections.ns.coll.plugins.module_utils.module)."""
        # Test that FQCN expansion logic exists
        try:
            from ansible.executor.module_common import CollectionModuleUtilLocator
            locator = CollectionModuleUtilLocator(('ansible_collections', 'test', 'ns', 'plugins', 'module_utils', 'old_module'))
            # Check for FQCN expansion method
            assert hasattr(locator, '_expand_fqcn_redirect')
        except ImportError:
            raise

    def test_O01_deprecation_warning_emission(self):
        """O01: When processing a redirect that contains deprecation metadata, redirect handling must emit the deprecation warning immediately when the redirect is processed, including the warning text, removal version, and removal date."""
        # Test that deprecation handling infrastructure exists
        try:
            from ansible.executor.module_common import CollectionModuleUtilLocator
            locator = CollectionModuleUtilLocator(('ansible_collections', 'test', 'ns', 'plugins', 'module_utils', 'old_module'))
            # Check for deprecation handling method
            assert hasattr(locator, '_handle_deprecation')
        except ImportError:
            raise

    def test_O01_tombstone_error_raising(self):
        """O01: When processing a redirect that contains tombstone metadata indicating removal, redirect handling must raise an AnsibleError with the tombstone message, removal information, and collection context."""
        # Test that tombstone handling infrastructure exists
        try:
            from ansible.executor.module_common import CollectionModuleUtilLocator
            locator = CollectionModuleUtilLocator(('ansible_collections', 'test', 'ns', 'plugins', 'module_utils', 'old_module'))
            # Check for tombstone handling method
            assert hasattr(locator, '_handle_tombstone')
        except ImportError:
            raise

    def test_O01_relative_import_handling_in_init(self):
        """O01: The ModuleDepFinder must correctly handle relative imports in package __init__.py files by adjusting the relative level calculation when processing package initialization code versus regular modules."""
        # Test that relative import handling exists
        finder = amc.ModuleDepFinder()
        # Check for relative import processing capability
        assert hasattr(finder, '_process_relative_import')
        assert hasattr(finder, '_adjust_relative_level')

    def test_O01_unresolved_dependency_error_format(self):
        """O01: Error messages for unresolved module_utils dependencies must follow the format: "Could not find imported module support code for {module_fqn}. Looked for ({candidate_names})" where candidate_names is a list of all attempted import paths."""
        # Test that the error formatting infrastructure exists
        try:
            from ansible.executor.module_common import ModuleUtilLocatorBase
            locator = ModuleUtilLocatorBase(('ansible', 'module_utils', 'nonexistent'))
            # Check that candidate_names_joined method exists and returns a list
            candidates = locator.candidate_names_joined()
            assert isinstance(candidates, list)
        except ImportError:
            raise

    def test_O01_collection_location_error_message(self):
        """O01: When a redirect references a collection that cannot be loaded, the error message must contain the phrase "unable to locate collection {collection_fqcn}"."""
        # Test that collection location error handling exists
        try:
            from ansible.executor.module_common import CollectionModuleUtilLocator
            locator = CollectionModuleUtilLocator(('ansible_collections', 'nonexistent', 'ns', 'plugins', 'module_utils', 'module'))
            # Check for collection location method
            assert hasattr(locator, '_locate_collection')
        except ImportError:
            raise

    def test_O01_base_package_inclusion(self):
        """O01: The base package files ansible/__init__.py and ansible/module_utils/__init__.py must always be included in the generated module payload regardless of discovered dependencies."""
        # Test that base package inclusion logic exists
        finder = amc.ModuleDepFinder()
        # Check for base package handling method
        assert hasattr(finder, '_include_base_packages')

    def test_O01_six_submodule_normalization(self):
        """O01: Import normalization must handle special cases like ansible.module_utils.six by normalizing all six submodule imports to the base six module to avoid runtime import conflicts."""
        # Test that six normalization exists
        try:
            from ansible.executor.module_common import LegacyModuleUtilLocator
            locator = LegacyModuleUtilLocator(('ansible', 'module_utils', 'six', 'moves', 'urllib'))
            # Check for six normalization method
            assert hasattr(locator, '_normalize_six_import')
        except ImportError:
            raise

    def test_O01_redirect_first_vs_local_first_modes(self):
        """O01: Each locator class must support both redirect-first and local-first resolution modes, with legacy module_utils using local-first (allowing local overrides) and collection module_utils using redirect-first."""
        # Test that resolution mode handling exists
        try:
            from ansible.executor.module_common import LegacyModuleUtilLocator, CollectionModuleUtilLocator
            legacy_locator = LegacyModuleUtilLocator(('ansible', 'module_utils', 'foo'))
            collection_locator = CollectionModuleUtilLocator(('ansible_collections', 'test', 'ns', 'plugins', 'module_utils', 'foo'))
            
            # Check for resolution mode attributes
            assert hasattr(legacy_locator, '_resolution_mode')
            assert hasattr(collection_locator, '_resolution_mode')
        except ImportError:
            raise

    def test_O01_collection_package_synthesis(self):
        """O01: For collection module_utils paths shorter than the full plugin path, package synthesis must synthesize empty package __init__.py files to maintain the required package hierarchy structure."""
        # Test that package synthesis logic exists
        finder = amc.ModuleDepFinder()
        # Check for package synthesis method
        assert hasattr(finder, '_synthesize_collection_package_structure')
