# (c) 2012-2014, Michael DeHaan <michael.dehaan@gmail.com>
#
# This file is part of Ansible
#
# Ansible is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Ansible is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Ansible.  If not, see <http://www.gnu.org/licenses/>.

from __future__ import annotations

import os
import tempfile
from unittest.mock import patch, mock_open, MagicMock

import pytest
from ansible.errors import AnsibleParserError, AnsibleFileNotFound
from ansible.parsing.dataloader import DataLoader
from ansible.parsing.vault import VaultLib, VaultSecret
from ansible.module_utils.common.text.converters import to_bytes, to_text


class TestObligateM4:
    """Tests for the 'More efficient vars file reads' change request."""

    @pytest.fixture
    def loader(self):
        return DataLoader()

    @pytest.fixture
    def vault_secret(self):
        return VaultSecret(b"test_password")

    @pytest.fixture
    def vault_lib(self, vault_secret):
        vault = VaultLib()
        vault.secrets = [("default", vault_secret)]
        return vault

    def test_load_from_file_accepts_cache_parameter(self, loader):
        """O01: The function `DataLoader.load_from_file` must accept a `cache` parameter with at least the values `'none'` and `'vaulted'`."""
        # This should not raise TypeError
        try:
            loader.load_from_file("test.yml", cache="none")
        except TypeError as e:
            if "unexpected keyword argument" in str(e) or "cache" in str(e):
                pytest.fail(f"load_from_file does not accept 'cache' parameter: {e}")
        
        try:
            loader.load_from_file("test.yml", cache="vaulted")
        except TypeError as e:
            if "unexpected keyword argument" in str(e) or "cache" in str(e):
                pytest.fail(f"load_from_file does not accept 'cache' parameter: {e}")

    def test_load_from_file_cache_none_does_not_add_to_cache(self, loader):
        """O01: When called with `cache='none'`, the function must return the parsed contents of the given file and must not add any entry to the internal file cache."""
        # Mock _get_file_contents to return simple data
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (b"---\na: 1\n", True)
            
            # Call with cache='none'
            result = loader.load_from_file("test.yml", cache="none")
            
            # Verify result is correct
            assert result == {"a": 1}
            
            # Verify cache is empty
            assert len(loader._FILE_CACHE) == 0

    def test_load_from_file_cache_vaulted_adds_to_cache_for_vaulted_files(self, loader, vault_lib):
        """O01: When called with `cache='vaulted'` on a vaulted file, the function must return the parsed contents of the file and also add the parsed result into the internal file cache."""
        # Mock _get_file_contents to return vaulted content
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            # Simulate vaulted content (with vault header)
            vaulted_content = b"$ANSIBLE_VAULT;1.1;AES256\n" + b"a" * 100
            mock_get_contents.return_value = (vaulted_content, False)
            
            # Set vault secrets
            loader._vault = vault_lib
            
            # Call with cache='vaulted'
            result = loader.load_from_file("test.yml", cache="vaulted")
            
            # Verify result is not None (we don't care about exact value for this test)
            assert result is not None
            
            # Verify cache contains the file
            assert "test.yml" in loader._FILE_CACHE
            assert len(loader._FILE_CACHE) == 1

    def test_load_from_file_cache_vaulted_returns_cached_result_on_subsequent_calls(self, loader, vault_lib):
        """O01: When a file has already been loaded with `cache='vaulted'`, a subsequent call to `load_from_file` with the same parameters must return the cached result from the internal file cache instead of re-reading the file."""
        # Mock _get_file_contents to track calls
        mock_get_contents = MagicMock()
        # First call returns vaulted content
        mock_get_contents.return_value = (b"$ANSIBLE_VAULT;1.1;AES256\n" + b"a" * 100, False)
        
        with patch.object(loader, '_get_file_contents', mock_get_contents):
            # Set vault secrets
            loader._vault = vault_lib
            
            # First call
            result1 = loader.load_from_file("test.yml", cache="vaulted")
            
            # Second call - should use cache, not call _get_file_contents again
            result2 = loader.load_from_file("test.yml", cache="vaulted")
            
            # Verify _get_file_contents was called only once
            assert mock_get_contents.call_count == 1
            
            # Verify results are the same (deep copy behavior means they should be equal)
            assert result1 == result2

    def test_load_from_file_cache_none_keeps_cache_empty_when_only_none_used(self, loader):
        """O01: The internal file cache must remain empty if only `cache='none'` is used."""
        # Mock _get_file_contents
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (b"---\na: 1\n", True)
            
            # Multiple calls with cache='none'
            loader.load_from_file("test1.yml", cache="none")
            loader.load_from_file("test2.yml", cache="none")
            loader.load_from_file("test3.yml", cache="none")
            
            # Cache should still be empty
            assert len(loader._FILE_CACHE) == 0

    def test_load_from_file_cache_vaulted_populates_cache_when_vaulted_used(self, loader, vault_lib):
        """O01: The internal file cache must contain an entry if `cache='vaulted'` is used on a vaulted file."""
        # Mock _get_file_contents to return vaulted content
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            vaulted_content = b"$ANSIBLE_VAULT;1.1;AES256\n" + b"a" * 100
            mock_get_contents.return_value = (vaulted_content, False)
            
            # Set vault secrets
            loader._vault = vault_lib
            
            # Call with cache='vaulted'
            loader.load_from_file("test.yml", cache="vaulted")
            
            # Cache should contain the file
            assert "test.yml" in loader._FILE_CACHE
            assert len(loader._FILE_CACHE) == 1

    def test_load_from_file_cache_none_vs_vaulted_different_behavior(self, loader, vault_lib):
        """O01: Verify different cache behaviors - 'none' doesn't cache, 'vaulted' does cache for vaulted files."""
        # Mock _get_file_contents
        mock_get_contents = MagicMock()
        vaulted_content = b"$ANSIBLE_VAULT;1.1;AES256\n" + b"a" * 100
        mock_get_contents.return_value = (vaulted_content, False)
        
        with patch.object(loader, '_get_file_contents', mock_get_contents):
            # Set vault secrets
            loader._vault = vault_lib
            
            # First call with cache='none'
            loader.load_from_file("test.yml", cache="none")
            assert len(loader._FILE_CACHE) == 0
            
            # Second call with cache='vaulted'
            loader.load_from_file("test.yml", cache="vaulted")
            assert len(loader._FILE_CACHE) == 1
            
            # Third call with cache='none' again - cache should remain unchanged
            loader.load_from_file("test2.yml", cache="none")
            assert len(loader._FILE_CACHE) == 1
            
            # Fourth call with cache='vaulted' for another file
            loader.load_from_file("test2.yml", cache="vaulted")
            assert len(loader._FILE_CACHE) == 2
