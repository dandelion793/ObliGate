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
import pytest
from unittest.mock import patch, mock_open, MagicMock

from ansible.errors import AnsibleParserError, AnsibleFileNotFound
from ansible.parsing.dataloader import DataLoader
from ansible.parsing.vault import VaultLib, b_HEADER, is_encrypted_file, parse_vaulttext_envelope
from ansible.module_utils.common.text.converters import to_bytes, to_text

from units.mock.vault_helper import TextVaultSecret


class TestObligateNogrM4:
    """Tests for the 'More efficient vars file reads' regression fix."""

    @pytest.fixture
    def loader(self):
        return DataLoader()

    @pytest.fixture
    def vaulted_content(self):
        """Create vaulted content for testing."""
        vault = VaultLib(secrets=[('default', TextVaultSecret('password'))])
        return vault.encrypt(b"---\nkey: value\n")

    @pytest.fixture
    def mock_vault_secrets(self):
        return [('default', TextVaultSecret('password'))]

    def test_load_from_file_accepts_cache_parameter(self, loader):
        """O01: The function `DataLoader.load_from_file` must accept a `cache` parameter with at least the values `'none'` and `'vaulted'`."""
        # Test that the method signature accepts the cache parameter
        # We'll test actual behavior in other tests, but first verify it exists
        try:
            # This should not raise TypeError about unexpected keyword argument
            loader.load_from_file('test.yml', cache='none')
        except TypeError as e:
            if "unexpected keyword argument" in str(e) and "cache" in str(e):
                pytest.fail("load_from_file does not accept cache parameter")
            raise

    def test_load_from_file_cache_none_does_not_add_to_cache(self, loader, mock_vault_secrets):
        """O01: When called with `cache='none'`, the function must return the parsed contents of the given file and must not add any entry to the internal file cache."""
        # Set up mock file reading
        mock_content = b"---\nkey: value\n"
        
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (mock_content, True)
            
            # Call with cache='none'
            result = loader.load_from_file('test.yml', cache='none')
            
            # Verify result is correct
            assert result == {'key': 'value'}
            
            # Verify cache is empty
            assert len(loader._FILE_CACHE) == 0

    def test_load_from_file_cache_vaulted_adds_to_cache_for_vaulted_files(self, loader, vaulted_content, mock_vault_secrets):
        """O01: When called with `cache='vaulted'` on a vaulted file, the function must return the parsed contents of the file and also add the parsed result into the internal file cache."""
        # Set vault secrets
        loader.set_vault_secrets(mock_vault_secrets)
        
        # Mock _get_file_contents to return vaulted content
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (vaulted_content, False)
            
            # Call with cache='vaulted'
            result = loader.load_from_file('test_vault.yml', cache='vaulted')
            
            # Verify result is correct
            assert result == {'key': 'value'}
            
            # Verify cache contains the file entry
            assert 'test_vault.yml' in loader._FILE_CACHE
            assert loader._FILE_CACHE['test_vault.yml'] == {'key': 'value'}

    def test_load_from_file_cache_vaulted_returns_cached_result_on_subsequent_calls(self, loader, vaulted_content, mock_vault_secrets):
        """O01: When a file has already been loaded with `cache='vaulted'`, a subsequent call to `load_from_file` with the same parameters must return the cached result from the internal file cache instead of re-reading the file."""
        # Set vault secrets
        loader.set_vault_secrets(mock_vault_secrets)
        
        # Mock _get_file_contents to track calls
        mock_get_contents = MagicMock()
        mock_get_contents.return_value = (vaulted_content, False)
        loader._get_file_contents = mock_get_contents
        
        # First call with cache='vaulted'
        result1 = loader.load_from_file('test_vault.yml', cache='vaulted')
        
        # Second call with cache='vaulted'
        result2 = loader.load_from_file('test_vault.yml', cache='vaulted')
        
        # Verify both results are identical
        assert result1 == result2 == {'key': 'value'}
        
        # Verify _get_file_contents was only called once
        assert mock_get_contents.call_count == 1

    def test_load_from_file_cache_none_multiple_times_keeps_cache_empty(self, loader, mock_vault_secrets):
        """O01: The internal file cache must remain empty if only `cache='none'` is used."""
        mock_content = b"---\nkey: value\n"
        
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (mock_content, True)
            
            # Multiple calls with cache='none'
            loader.load_from_file('test1.yml', cache='none')
            loader.load_from_file('test2.yml', cache='none')
            loader.load_from_file('test3.yml', cache='none')
            
            # Cache should remain empty
            assert len(loader._FILE_CACHE) == 0

    def test_load_from_file_cache_vaulted_only_for_vaulted_files(self, loader, mock_vault_secrets):
        """O01: The internal file cache must contain an entry if `cache='vaulted'` is used on a vaulted file."""
        # Set vault secrets
        loader.set_vault_secrets(mock_vault_secrets)
        
        # Mock _get_file_contents to return vaulted content
        vaulted_content = b"---\nkey: value\n"
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (vaulted_content, False)
            
            # Call with cache='vaulted' on what we're pretending is vaulted
            result = loader.load_from_file('test_vault.yml', cache='vaulted')
            
            # Verify cache contains the file entry
            assert 'test_vault.yml' in loader._FILE_CACHE
            assert loader._FILE_CACHE['test_vault.yml'] == {'key': 'value'}

    def test_load_from_file_cache_vaulted_vs_none_behavior_different(self, loader, vaulted_content, mock_vault_secrets):
        """O01: Verify different cache behaviors - 'vaulted' caches, 'none' doesn't."""
        # Set vault secrets
        loader.set_vault_secrets(mock_vault_secrets)
        
        # Mock _get_file_contents
        with patch.object(loader, '_get_file_contents') as mock_get_contents:
            mock_get_contents.return_value = (vaulted_content, False)
            
            # First call with cache='vaulted'
            result_vaulted = loader.load_from_file('test.yml', cache='vaulted')
            
            # Second call with cache='none' - should not use cache
            result_none = loader.load_from_file('test.yml', cache='none')
            
            # Both should return same data
            assert result_vaulted == result_none == {'key': 'value'}
            
            # But cache should only have entry from vaulted call
            assert 'test.yml' in loader._FILE_CACHE
            assert len(loader._FILE_CACHE) == 1

    def test_load_from_file_cache_parameter_validation(self, loader):
        """O01: Verify cache parameter accepts 'none' and 'vaulted' values."""
        # Test that valid values work
        try:
            # These should not raise errors
            loader.load_from_file('test.yml', cache='none')
            loader.load_from_file('test.yml', cache='vaulted')
        except TypeError:
            pytest.fail("load_from_file does not accept 'none' or 'vaulted' cache values")
