# -*- coding: utf-8 -*-
# Copyright: (c) 2019, Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

# Make coding more python3-ish
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import copy
import json
import os
import pytest
import re
import shutil
import stat
import tarfile
import yaml

from io import BytesIO, StringIO
from units.compat.mock import MagicMock, patch

import ansible.module_utils.six.moves.urllib.error as urllib_error

from ansible import context
from ansible.cli.galaxy import GalaxyCLI
from ansible.errors import AnsibleError
from ansible.galaxy import collection, api
from ansible.module_utils._text import to_bytes, to_native, to_text
from ansible.utils import context_objects as co
from ansible.utils.display import Display


def call_galaxy_cli(args):
    orig = co.GlobalCLIArgs._Singleton__instance
    co.GlobalCLIArgs._Singleton__instance = None
    try:
        GalaxyCLI(args=['ansible-galaxy', 'install'] + args).run()
    finally:
        co.GlobalCLIArgs._Singleton__instance = orig


def call_galaxy_role_cli(args):
    orig = co.GlobalCLIArgs._Singleton__instance
    co.GlobalCLIArgs._Singleton__instance = None
    try:
        GalaxyCLI(args=['ansible-galaxy', 'role', 'install'] + args).run()
    finally:
        co.GlobalCLIArgs._Singleton__instance = orig


def call_galaxy_collection_cli(args):
    orig = co.GlobalCLIArgs._Singleton__instance
    co.GlobalCLIArgs._Singleton__instance = None
    try:
        GalaxyCLI(args=['ansible-galaxy', 'collection', 'install'] + args).run()
    finally:
        co.GlobalCLIArgs._Singleton__instance = orig


@pytest.fixture
def requirements_file(tmp_path):
    """Create a requirements.yml file with both roles and collections."""
    requirements_content = {
        'collections': [
            {'name': 'geerlingguy.k8s', 'version': '0.9.2'},
            {'name': 'geerlingguy.php_roles', 'version': '0.9.5'}
        ],
        'roles': [
            {'name': 'geerlingguy.docker', 'version': '2.6.1'},
            {'name': 'geerlingguy.java', 'version': '1.9.7'}
        ]
    }
    
    req_file = tmp_path / "requirements.yml"
    with open(req_file, 'w') as f:
        yaml.dump(requirements_content, f)
    
    return req_file


@pytest.fixture
def requirements_yaml_file(tmp_path):
    """Create a requirements.yaml file with both roles and collections."""
    requirements_content = {
        'collections': [
            {'name': 'geerlingguy.k8s', 'version': '0.9.2'},
            {'name': 'geerlingguy.php_roles', 'version': '0.9.5'}
        ],
        'roles': [
            {'name': 'geerlingguy.docker', 'version': '2.6.1'},
            {'name': 'geerlingguy.java', 'version': '1.9.7'}
        ]
    }
    
    req_file = tmp_path / "requirements.yaml"
    with open(req_file, 'w') as f:
        yaml.dump(requirements_content, f)
    
    return req_file


@pytest.fixture
def empty_requirements_file(tmp_path):
    """Create an empty requirements.yml file."""
    req_file = tmp_path / "empty_requirements.yml"
    with open(req_file, 'w') as f:
        yaml.dump({}, f)
    
    return req_file


class TestObligateNoGrM4:
    """Test cases for the obligation ledger O01."""

    @pytest.mark.parametrize("req_file_name", ["requirements.yml", "requirements.yaml"])
    def test_install_both_roles_and_collections_with_default_paths(self, tmp_path, req_file_name):
        """O01: The `ansible-galaxy install -r requirements.yml` command should install all roles to `~/.ansible/roles` and all collections to `~/.ansible/collections/ansible_collections` when no custom path is provided."""
        # Create requirements file
        requirements_content = {
            'collections': [
                {'name': 'geerlingguy.k8s', 'version': '0.9.2'},
                {'name': 'geerlingguy.php_roles', 'version': '0.9.5'}
            ],
            'roles': [
                {'name': 'geerlingguy.docker', 'version': '2.6.1'},
                {'name': 'geerlingguy.java', 'version': '1.9.7'}
            ]
        }
        
        req_file = tmp_path / req_file_name
        with open(req_file, 'w') as f:
            yaml.dump(requirements_content, f)
        
        # Mock the collection installation process to avoid network calls
        with patch('ansible.galaxy.collection.install_collections') as mock_install_collections, \
             patch('ansible.galaxy.role.GalaxyRole.install') as mock_role_install, \
             patch('ansible.galaxy.collection.find_existing_collections') as mock_find_existing, \
             patch('ansible.galaxy.collection.download_collections') as mock_download_collections:
            
            # Setup mocks
            mock_find_existing.return_value = {}
            mock_download_collections.return_value = []
            
            # Capture output
            display = Display()
            display.set_verbosity(0)
            
            # Call the CLI
            try:
                call_galaxy_cli(['-r', str(req_file)])
                # If we get here without exception, the command succeeded
                # We need to verify that both role and collection install were called
                assert mock_role_install.called
                assert mock_install_collections.called
            except SystemExit as e:
                # Check if it's an expected exit due to missing dependencies
                if e.code != 0:
                    raise

    def test_install_with_custom_path_skips_collections_and_warns(self, tmp_path, requirements_file):
        """O01: If a custom path is set with `-p`, the command should install only roles to that path, skip collections, and display a warning stating collections are ignored and how to install them."""
        # Create a custom roles path
        custom_roles_path = tmp_path / "custom_roles"
        custom_roles_path.mkdir()
        
        # Mock the collection installation process
        with patch('ansible.galaxy.collection.install_collections') as mock_install_collections, \
             patch('ansible.galaxy.role.GalaxyRole.install') as mock_role_install, \
             patch('ansible.galaxy.collection.find_existing_collections') as mock_find_existing, \
             patch('ansible.galaxy.collection.download_collections') as mock_download_collections, \
             patch('ansible.utils.display.Display.display') as mock_display, \
             patch('ansible.utils.display.Display.warning') as mock_warning:
            
            mock_find_existing.return_value = {}
            mock_download_collections.return_value = []
            
            # Call the CLI with custom path
            try:
                call_galaxy_cli(['-r', str(requirements_file), '-p', str(custom_roles_path)])
            except SystemExit as e:
                if e.code != 0:
                    raise
            
            # Verify that collections were skipped and warning was displayed
            assert not mock_install_collections.called
            assert mock_role_install.called
            
            # Check that warning about collections being ignored was displayed
            warning_calls = [call for call in mock_warning.call_args_list 
                           if 'collections which will be ignored' in str(call)]
            assert len(warning_calls) > 0

    def test_role_install_subcommand_skips_collections_and_warns(self, tmp_path, requirements_file):
        """O01: The `ansible-galaxy role install -r requirements.yml` command should install only roles, skip collections, and display a message stating collections are ignored and how to install them."""
        # Mock the collection installation process
        with patch('ansible.galaxy.collection.install_collections') as mock_install_collections, \
             patch('ansible.galaxy.role.GalaxyRole.install') as mock_role_install, \
             patch('ansible.galaxy.collection.find_existing_collections') as mock_find_existing, \
             patch('ansible.galaxy.collection.download_collections') as mock_download_collections, \
             patch('ansible.utils.display.Display.display') as mock_display, \
             patch('ansible.utils.display.Display.warning') as mock_warning:
            
            mock_find_existing.return_value = {}
            mock_download_collections.return_value = []
            
            # Call the CLI with role subcommand
            try:
                call_galaxy_role_cli(['-r', str(requirements_file)])
            except SystemExit as e:
                if e.code != 0:
                    raise
            
            # Verify that collections were skipped and warning was displayed
            assert not mock_install_collections.called
            assert mock_role_install.called
            
            # Check that warning about collections being ignored was displayed
            warning_calls = [call for call in mock_warning.call_args_list 
                           if 'collections which will be ignored' in str(call)]
            assert len(warning_calls) > 0

    def test_collection_install_subcommand_skips_roles_and_warns(self, tmp_path, requirements_file):
        """O01: The `ansible-galaxy collection install -r requirements.yml` command should install only collections, skip roles, and display a message stating roles are ignored and how to install them."""
        # Mock the role installation process
        with patch('ansible.galaxy.collection.install_collections') as mock_install_collections, \
             patch('ansible.galaxy.role.GalaxyRole.install') as mock_role_install, \
             patch('ansible.galaxy.collection.find_existing_collections') as mock_find_existing, \
             patch('ansible.galaxy.collection.download_collections') as mock_download_collections, \
             patch('ansible.utils.display.Display.display') as mock_display, \
             patch('ansible.utils.display.Display.warning') as mock_warning:
            
            mock_find_existing.return_value = {}
            mock_download_collections.return_value = []
            
            # Call the CLI with collection subcommand
            try:
                call_galaxy_collection_cli(['-r', str(requirements_file)])
            except SystemExit as e:
                if e.code != 0:
                    raise
            
            # Verify that roles were skipped and warning was displayed
            assert not mock_role_install.called
            assert mock_install_collections.called
            
            # Check that warning about roles being ignored was displayed
            warning_calls = [call for call in mock_warning.call_args_list 
                           if 'roles which will be ignored' in str(call)]
            assert len(warning_calls) > 0

    def test_skip_install_no_requirements_found(self, tmp_path, empty_requirements_file):
        """O01: The CLI must skip installation entirely and display “Skipping install, no requirements found” if neither roles nor collections are detected in the input."""
        with patch('ansible.utils.display.Display.display') as mock_display:
            try:
                call_galaxy_cli(['-r', str(empty_requirements_file)])
            except SystemExit as e:
                if e.code != 0:
                    raise
            
            # Check that the skip message was displayed
            display_calls = [call for call in mock_display.call_args_list 
                           if 'Skipping install, no requirements found' in str(call)]
            assert len(display_calls) > 0

    def test_reject_invalid_requirements_file_extension(self, tmp_path):
        """O01: The CLI must reject role requirements files that do not end in `.yml` or `.yaml` and must raise an error indicating that the format is invalid."""
        # Create invalid requirements file
        invalid_req_file = tmp_path / "requirements.json"
        with open(invalid_req_file, 'w') as f:
            f.write('{}')
        
        # Expect an AnsibleError to be raised
        with pytest.raises(AnsibleError, match=r"Requirements file.*must end with.*\.yml.*\.yaml"):
            call_galaxy_cli(['-r', str(invalid_req_file)])

    def test_implicit_install_treated_as_roles_subcommand(self, tmp_path, requirements_file):
        """O01: If `ansible-galaxy install` is called without specifying a subcommand (`role` or `collection`), the CLI must treat the command as implicitly targeting roles and apply collection skipping logic based on path arguments."""
        # This test verifies the implicit behavior by checking that the same logic applies
        # as when explicitly calling 'ansible-galaxy role install'
        with patch('ansible.galaxy.collection.install_collections') as mock_install_collections, \
             patch('ansible.galaxy.role.GalaxyRole.install') as mock_role_install, \
             patch('ansible.galaxy.collection.find_existing_collections') as mock_find_existing, \
             patch('ansible.galaxy.collection.download_collections') as mock_download_collections, \
             patch('ansible.utils.display.Display.warning') as mock_warning:
            
            mock_find_existing.return_value = {}
            mock_download_collections.return_value = []
            
            # Call the implicit install command
            try:
                call_galaxy_cli(['-r', str(requirements_file)])
            except SystemExit as e:
                if e.code != 0:
                    raise
            
            # Verify that collections were skipped (since no custom collection path was provided,
            # but the implicit command should still handle both)
            # In the unified behavior, both should be installed, so we expect both mocks to be called
            assert mock_role_install.called
            assert mock_install_collections.called

    def test_requirements_file_with_yaml_extension_works(self, tmp_path, requirements_yaml_file):
        """O01: The CLI must accept requirements files ending in .yaml extension."""
        # Mock the installation processes
        with patch('ansible.galaxy.collection.install_collections') as mock_install_collections, \
             patch('ansible.galaxy.role.GalaxyRole.install') as mock_role_install, \
             patch('ansible.galaxy.collection.find_existing_collections') as mock_find_existing, \
             patch('ansible.galaxy.collection.download_collections') as mock_download_collections:
            
            mock_find_existing.return_value = {}
            mock_download_collections.return_value = []
            
            # Call the CLI with .yaml file
            try:
                call_galaxy_cli(['-r', str(requirements_yaml_file)])
            except SystemExit as e:
                if e.code != 0:
                    raise
            
            # Verify both role and collection install were attempted
            assert mock_role_install.called
            assert mock_install_collections.called
