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

# Make coding more python3-ish
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest

from ansible.errors import AnsibleParserError
from ansible.playbook.play import Play

from units.mock.loader import DictDataLoader
from units.mock.path import mock_unfrackpath_noop


class TestObligateM4:
    """Tests for the hosts field validation obligations."""

    def test_hosts_none_raises_parser_error(self):
        """O01: _validate_hosts should raise AnsibleParserError when hosts is None"""
        play_data = {'hosts': None}
        with pytest.raises(AnsibleParserError, match="Hosts list cannot be empty. Please check your playbook"):
            Play.load(play_data)

    def test_hosts_empty_list_raises_parser_error(self):
        """O01: _validate_hosts should raise AnsibleParserError when hosts is an empty list"""
        play_data = {'hosts': []}
        with pytest.raises(AnsibleParserError, match="Hosts list cannot be empty. Please check your playbook"):
            Play.load(play_data)

    def test_hosts_list_with_none_element_raises_parser_error(self):
        """O01: _validate_hosts should raise AnsibleParserError when hosts list contains None"""
        play_data = {'hosts': ['localhost', None, 'example.com']}
        with pytest.raises(AnsibleParserError, match="Hosts list cannot contain values of 'None'. Please check your playbook"):
            Play.load(play_data)

    def test_hosts_list_with_non_string_element_raises_parser_error(self):
        """O01: _validate_hosts should raise AnsibleParserError when hosts list contains non-string-like value"""
        # Using a dict as invalid host value
        play_data = {'hosts': ['localhost', {'invalid': 'host'}, 'example.com']}
        with pytest.raises(AnsibleParserError, match="Hosts list contains an invalid host value: "):
            Play.load(play_data)

    def test_hosts_invalid_type_raises_parser_error(self):
        """O01: _validate_hosts should raise AnsibleParserError when hosts is neither string nor sequence"""
        # Using an integer as invalid hosts value
        play_data = {'hosts': 42}
        with pytest.raises(AnsibleParserError, match="Hosts list must be a sequence or string. Please check your playbook."):
            Play.load(play_data)

    def test_hosts_not_present_no_validation(self):
        """O01: Validation should occur only if hosts key exists in the dataset"""
        # No hosts key - should succeed without validation
        play_data = {'name': 'test play'}
        play = Play.load(play_data)
        assert play.name == 'test play'

    def test_hosts_string_returns_as_name(self):
        """O01: get_name should return hosts as is when hosts is not a sequence"""
        play_data = {'hosts': 'localhost'}
        play = Play.load(play_data)
        # The name should be set to the hosts string value
        assert play.name == 'localhost'

    def test_hosts_sequence_joins_with_comma(self):
        """O01: get_name should compute name by joining hosts elements with comma when hosts is a sequence"""
        play_data = {'hosts': ['web', 'db', 'cache']}
        play = Play.load(play_data)
        assert play.name == 'web,db,cache'

    def test_hosts_none_returns_empty_string(self):
        """O01: get_name should return empty string when hosts is None"""
        # This tests the get_name behavior, not validation
        # We need to create a play with hosts=None but bypass validation first
        # Since validation now happens in _validate_hosts, we need to test the get_name method directly
        # But the requirement says get_name should return empty string when hosts is None
        # So we test this by creating a play with hosts=None and checking get_name result
        play_data = {'hosts': None}
        # With the fix, validation will catch this first, so we need to test get_name separately
        # Let's create a play instance and set hosts manually to test get_name
        play = Play()
        play._hosts = None
        # The get_name method should handle None hosts
        assert play.get_name() == ''

    def test_hosts_list_with_mixed_valid_invalid_elements(self):
        """O01: _validate_hosts should raise error on first invalid element in hosts list"""
        play_data = {'hosts': ['valid', None, 'also_valid']}
        with pytest.raises(AnsibleParserError, match="Hosts list cannot contain values of 'None'. Please check your playbook"):
            Play.load(play_data)

    def test_hosts_list_with_binary_string(self):
        """O01: _validate_hosts should accept binary strings as valid host values"""
        # In Python 3, bytes are not string_types, but the requirement says "string-like type (text or binary)"
        # We'll test with bytes which should be accepted
        play_data = {'hosts': [b'localhost', b'example.com']}
        # This should not raise an error with the fix
        play = Play.load(play_data)
        assert play.name == 'localhost,example.com'

    def test_hosts_list_with_unicode_string(self):
        """O01: _validate_hosts should accept unicode strings as valid host values"""
        play_data = {'hosts': ['localhost', 'example.com']}
        play = Play.load(play_data)
        assert play.name == 'localhost,example.com'
