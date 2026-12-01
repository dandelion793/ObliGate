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
from ansible.errors import AnsibleError, AnsibleOptionsError
from ansible.galaxy import collection, api
from ansible.galaxy.role import GalaxyRole
from ansible.module_utils._text import to_bytes, to_native, to_text
from ansible.utils import context_objects as co
from ansible.utils.display import Display


def call_galaxy_cli(args):
    orig = co.GlobalCLIArgs._Singleton__instance
    co.GlobalCLIArgs._Singleton__instance = None
    try:
        GalaxyCLI(args=['ansible-galaxy'] + args).run()
    finally:
        co.GlobalCLIArgs._Singleton__instance = orig


def artifact_json(namespace, name, version, dependencies, server):
    json_str = json.dumps({
        'artifact': {
            'filename': '%s-%s-%s.tar.gz' % (namespace, name, version),
            'sha256': '2d76f3b8c4bab1072848107fb3914c345f71a12a1722f25c08f5d3f51f4ab5fd',
            'size': 1234,
        },
        'download_url': '%s/download/%s-%s-%s.tar.gz' % (server, namespace, name, version),
        'metadata': {
            'namespace': namespace,
            'name': name,
            'dependencies': dependencies,
        },
        'version': version
    })
    return to_text(json_str)


def artifact_versions_json(namespace, name, versions, galaxy_api, available_api_versions=None):
    results = []
    available_api_versions = available_api_versions or {}
    api_version = 'v2'
    if 'v3' in available_api_versions:
        api_version = 'v3'
    for version in versions:
        results.append({
            'href': '%s/api/%s/%s/%s/versions/%s/' % (galaxy_api.api_server, api_version, namespace, name, version),
            'version': version,
        })

    if api_version == 'v2':
        json_str = json.dumps({
            'count': len(versions),
            'next': None,
            'previous': None,
            'results': results
        })

    if api_version == 'v3':
        json_str = json.dumps({
            'count': len(versions),
            'next': None,
            'previous': None,
            'results': results
        })

    return to_text(json_str)


@pytest.fixture
def requirements_file(tmp_path):
    """Create a requirements.yml file with both roles and collections"""
    req_file = tmp_path / "requirements.yml"
    content = """collections:
- geerlingguy.k8s
- geerlingguy.php_roles
roles:
- geerlingguy.docker
- geerlingguy.java
"""
    req_file.write_text(content)
    return str(req_file)


@pytest.fixture
def empty_requirements_file(tmp_path):
    """Create an empty requirements.yml file"""
    req_file = tmp_path / "requirements.yml"
    req_file.write_text("")
    return str(req_file)


@pytest.fixture
def invalid_requirements_file(tmp_path):
    """Create a requirements file with wrong extension"""
    req_file = tmp_path / "requirements.json"
    req_file.write_text("{}")
    return str(req_file)


@pytest.fixture
def mock_collection_api():
    """Mock GalaxyAPI for collections"""
    mock_api = MagicMock()
    mock_api.get_collection_version_metadata.return_value = MagicMock(
        download_url="https://example.com/download/geerlingguy-k8s-0.9.2.tar.gz",
        artifact_sha256="abc123",
        dependencies={}
    )
    mock_api.api_server = "https://galaxy.ansible.com"
    return mock_api


class TestGalaxyInstallRequirements:
    """Test cases for ansible-galaxy install -r requirements.yml behavior"""

    @pytest.mark.parametrize("args,expected_message", [
        (['install', '-r'], "requires at least one argument"),
        (['install', '-r', 'nonexistent.yml'], "No such file or directory"),
    ])
    def test_install_requires_requirements_file(self, args, expected_message):
        """O01: CLI must reject invalid requirements files"""
        # This test ensures the command fails when no requirements file is provided
        # or when the file doesn't exist
        with pytest.raises(SystemExit) as exc_info:
            call_galaxy_cli(args)
        assert expected_message.lower() in str(exc_info.value).lower()

    def test_install_with_custom_path_skips_collections_warning(self, requirements_file, monkeypatch):
        """O01: When custom path is set with -p, command should install only roles and warn about skipped collections"""
        # Mock the role installation to avoid actual network calls
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        # Mock the collection installation to verify it's not called
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            captured_output.append(msg)
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        
        # Patch the display to use our captured version
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run the command with custom path
        with pytest.raises(SystemExit):
            call_galaxy_cli(['install', '-r', requirements_file, '-p', '/tmp/roles'])
        
        # Check that warning about skipped collections is present
        warning_found = any("collections which will be ignored" in msg for msg in captured_output)
        assert warning_found, f"Expected warning about skipped collections not found in output: {captured_output}"
        
        # Check that role installation was attempted
        assert mock_role_install.called, "Role installation should have been called"
        
        # Check that collection installation was NOT called
        assert not mock_collection_install.called, "Collection installation should not have been called"

    def test_role_install_subcommand_skips_collections_message(self, requirements_file, monkeypatch):
        """O01: ansible-galaxy role install -r should install only roles and display message about skipped collections"""
        # Mock role installation
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        # Mock collection installation
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            captured_output.append(msg)
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run role install subcommand
        with pytest.raises(SystemExit):
            call_galaxy_cli(['role', 'install', '-r', requirements_file])
        
        # Check for message about skipped collections
        message_found = any("collections which will be ignored" in msg for msg in captured_output)
        assert message_found, f"Expected message about skipped collections not found: {captured_output}"
        
        # Check role installation was called
        assert mock_role_install.called, "Role installation should have been called"
        
        # Check collection installation was NOT called
        assert not mock_collection_install.called, "Collection installation should not have been called"

    def test_collection_install_subcommand_skips_roles_message(self, requirements_file, monkeypatch):
        """O01: ansible-galaxy collection install -r should install only collections and display message about skipped roles"""
        # Mock collection installation
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Mock role installation
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            captured_output.append(msg)
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run collection install subcommand
        with pytest.raises(SystemExit):
            call_galaxy_cli(['collection', 'install', '-r', requirements_file])
        
        # Check for message about skipped roles
        message_found = any("roles which will be ignored" in msg for msg in captured_output)
        assert message_found, f"Expected message about skipped roles not found: {captured_output}"
        
        # Check collection installation was called
        assert mock_collection_install.called, "Collection installation should have been called"
        
        # Check role installation was NOT called
        assert not mock_role_install.called, "Role installation should not have been called"

    def test_install_without_custom_path_installs_both(self, requirements_file, monkeypatch):
        """O01: ansible-galaxy install -r without custom path should install both roles and collections"""
        # Mock both installations
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            captured_output.append(msg)
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run install without custom path
        with pytest.raises(SystemExit):
            call_galaxy_cli(['install', '-r', requirements_file])
        
        # Check that both installations were attempted
        assert mock_role_install.called, "Role installation should have been called"
        assert mock_collection_install.called, "Collection installation should have been called"
        
        # Check for messages indicating both processes started
        role_start_found = any("Starting galaxy role install process" in msg for msg in captured_output)
        collection_start_found = any("Starting galaxy collection install process" in msg for msg in captured_output)
        
        assert role_start_found, "Expected role install start message not found"
        assert collection_start_found, "Expected collection install start message not found"

    def test_install_empty_requirements_file(self, empty_requirements_file, monkeypatch):
        """O01: CLI must skip installation and display 'Skipping install, no requirements found' when no requirements detected"""
        # Mock installations to ensure they're not called
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            captured_output.append(msg)
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run install on empty requirements file
        with pytest.raises(SystemExit):
            call_galaxy_cli(['install', '-r', empty_requirements_file])
        
        # Check for the skipping message
        skip_message_found = any("Skipping install, no requirements found" in msg for msg in captured_output)
        assert skip_message_found, f"Expected skip message not found: {captured_output}"
        
        # Check that neither installation was called
        assert not mock_role_install.called, "Role installation should not have been called for empty requirements"
        assert not mock_collection_install.called, "Collection installation should not have been called for empty requirements"

    def test_install_invalid_requirements_extension(self, invalid_requirements_file, monkeypatch):
        """O01: CLI must reject role requirements files that do not end in .yml or .yaml"""
        # Mock installations
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            if "ERROR" in str(msg) or "error" in str(msg).lower():
                captured_output.append(str(msg))
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run install on invalid extension file
        with pytest.raises((SystemExit, AnsibleOptionsError, AnsibleError)) as exc_info:
            call_galaxy_cli(['install', '-r', invalid_requirements_file])
        
        # Check for error message about invalid format
        error_found = any("invalid" in msg.lower() and ("format" in msg.lower() or "extension" in msg.lower()) 
                         for msg in captured_output)
        assert error_found or "json" in str(exc_info.value).lower(), \
            f"Expected error about invalid format not found: {captured_output} | {exc_info.value}"

    def test_install_implicit_role_subcommand_with_custom_path(self, requirements_file, monkeypatch):
        """O01: When ansible-galaxy install is called without subcommand but with -p, it should treat as implicit role and warn about collections"""
        # Mock installations
        mock_role_install = MagicMock()
        monkeypatch.setattr(GalaxyRole, 'install', mock_role_install)
        
        mock_collection_install = MagicMock()
        monkeypatch.setattr(collection, 'install_collections', mock_collection_install)
        
        # Capture output
        display = Display()
        original_display = display.display
        captured_output = []
        
        def capture_display(msg, *args, **kwargs):
            captured_output.append(msg)
            return original_display(msg, *args, **kwargs)
        
        display.display = capture_display
        monkeypatch.setattr('ansible.utils.display.Display', lambda: display)
        
        # Run install without explicit subcommand but with -p (this should be treated as implicit role)
        with pytest.raises(SystemExit):
            call_galaxy_cli(['install', '-r', requirements_file, '-p', '/tmp/roles'])
        
        # Check for warning about collections being ignored due to roles path
        warning_found = any("collections cannot be installed to a roles path" in msg for msg in captured_output)
        assert warning_found or any("collections which will be ignored" in msg for msg in captured_output), \
            f"Expected warning about collections and roles path not found: {captured_output}"
        
        # Check role installation was called
        assert mock_role_install.called, "Role installation should have been called"
        
        # Check collection installation was NOT called
        assert not mock_collection_install.called, "Collection installation should not have been called"
