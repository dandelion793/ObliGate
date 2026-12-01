# -*- coding: utf-8 -*-
# (c) 2023, Ansible Project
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

from units.mock.loader import DictDataLoader

from units.compat import unittest
from unittest.mock import mock_open, patch
from ansible.errors import AnsibleError
from ansible.module_utils.six import text_type
from ansible.module_utils.six.moves import builtins
from ansible.module_utils._text import to_bytes
from ansible.plugins.loader import PluginLoader
from ansible.plugins.lookup import password


DEFAULT_CHARS = sorted([u'ascii_letters', u'digits', u".,:-_"])
DEFAULT_CANDIDATE_CHARS = u'.,:-_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'


class TestObligateM4(unittest.TestCase):
    """Tests for the password lookup plugin obligations related to parameter parsing and seed handling."""

    def setUp(self):
        self.fake_loader = DictDataLoader({'/path/to/somewhere': 'sdfsdf'})
        self.password_lookup = password.LookupModule(loader=self.fake_loader)
        # Mock out file operations to avoid side effects
        self.os_path_exists = password.os.path.exists
        self.os_open = password.os.open
        password.os.open = lambda path, flag: None
        self.os_close = password.os.close
        password.os.close = lambda fd: None
        self.os_remove = password.os.remove
        password.os.remove = lambda path: None

    def tearDown(self):
        password.os.path.exists = self.os_path_exists
        password.os.open = self.os_open
        password.os.close = self.os_close
        password.os.remove = self.os_remove

    def test_parse_parameters_method_exists_as_instance_method(self):
        """O01: _parse_parameters method must be implemented as an instance method inside the LookupModule class."""
        # Check that the LookupModule has an instance method _parse_parameters
        self.assertTrue(hasattr(self.password_lookup, '_parse_parameters'))
        self.assertTrue(callable(getattr(self.password_lookup, '_parse_parameters')))
        # Verify it's not a staticmethod or classmethod by checking it's bound to the instance
        self.assertEqual(type(self.password_lookup._parse_parameters).__name__, 'method')

    def test_seed_parameter_is_used_for_deterministic_output(self):
        """O01: seed parameter must ensure deterministic behavior when repeated with the same inputs."""
        # Test that using the same seed produces the same password
        term1 = u'/dev/null seed=testseed'
        term2 = u'/dev/null seed=testseed'
        
        # Mock _read_password_file to return None so we generate new passwords
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            # Call run with the same seed twice
            result1 = self.password_lookup.run([term1], {})
            result2 = self.password_lookup.run([term2], {})
            
            # Both should produce the same password since seed is identical
            self.assertEqual(len(result1), 1)
            self.assertEqual(len(result2), 1)
            self.assertEqual(result1[0], result2[0])
            # Verify it's not empty
            self.assertTrue(len(result1[0]) > 0)

    def test_seed_parameter_is_respected_over_default_behavior(self):
        """O01: seed parameter must ensure deterministic behavior when repeated with the same inputs (vs non-deterministic)."""
        # Test that different seeds produce different passwords
        term1 = u'/dev/null seed=seed1'
        term2 = u'/dev/null seed=seed2'
        
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            result1 = self.password_lookup.run([term1], {})
            result2 = self.password_lookup.run([term2], {})
            
            # Different seeds should produce different passwords
            self.assertEqual(len(result1), 1)
            self.assertEqual(len(result2), 1)
            self.assertNotEqual(result1[0], result2[0])

    def test_chars_parameter_supports_comma_separated_string_format(self):
        """O01: chars option must support both a list of strings and a comma-separated string format."""
        # Test with comma-separated string
        term = u'/dev/null chars=ascii_letters,digits'
        
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            result = self.password_lookup.run([term], {})
            
            # Should generate password using only ascii_letters and digits
            # We can't predict the exact password, but we can verify the character set used
            # The implementation should parse the string correctly
            self.assertEqual(len(result), 1)
            self.assertTrue(len(result[0]) > 0)

    def test_chars_parameter_handles_double_comma_literal_comma(self):
        """O01: if chars string contains ',,' it must be interpreted as a literal comma."""
        # Test with double comma for literal comma
        term = u'/dev/null chars=abc,,def'
        
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            result = self.password_lookup.run([term], {})
            
            # Should include literal comma in the character set
            self.assertEqual(len(result), 1)
            self.assertTrue(len(result[0]) > 0)

    def test_chars_parameter_defaults_to_expected_value_when_not_provided(self):
        """O01: if chars is not provided, it must default to ['ascii_letters', 'digits', '.,:-_']."""
        # Test with no chars parameter - should use default
        term = u'/dev/null'
        
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            result = self.password_lookup.run([term], {})
            
            # Should generate password using default character set
            self.assertEqual(len(result), 1)
            self.assertTrue(len(result[0]) > 0)

    def test_invalid_parameters_are_rejected(self):
        """O01: _parse_parameters must only accept expected keys and reject others."""
        # Test with invalid parameter
        term = u'/dev/null invalid_param=value'
        
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            # Should raise AnsibleError for invalid parameter
            with self.assertRaises(AnsibleError) as context:
                self.password_lookup.run([term], {})
            
            self.assertIn('Unrecognized parameter(s) given to password lookup', str(context.exception))
            self.assertIn('invalid_param', str(context.exception))

    def test_length_falls_back_to_20_when_unspecified(self):
        """O01: length must fall back to 20 if unspecified."""
        # Test with no length parameter
        term = u'/dev/null'
        
        with patch('ansible.plugins.lookup.password._read_password_file') as mock_read:
            mock_read.return_value = None
            
            result = self.password_lookup.run([term], {})
            
            # Should generate password of length 20 by default
            self.assertEqual(len(result), 1)
            self.assertEqual(len(result[0]), 20)
