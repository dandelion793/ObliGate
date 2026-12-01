# coding: utf-8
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
import yaml

from ansible.parsing.yaml.dumper import AnsibleDumper
from ansible.template import AnsibleUndefined
from jinja2.exceptions import UndefinedError
from ansible.errors import AnsibleUndefinedVariable
from ansible.plugins.filter.core import to_yaml, to_nice_yaml


class TestLeakfreeRepro:
    """Reproduction tests for the undefined value dumping behavior change."""

    def test_represent_undefined_propagates_jinja2_undefinederror(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must propagate the templating engine's own undefined-variable error, `UndefinedError` from `jinja2.exceptions`, rather than being converted into this project's own templating error, `AnsibleUndefinedVariable`, or reported as a YAML representation failure."""
        # Create an AnsibleUndefined instance
        undefined_val = AnsibleUndefined(name='test_var')
        
        # Try to dump it - should raise UndefinedError, not RepresenterError or AnsibleUndefinedVariable
        with pytest.raises(UndefinedError) as exc_info:
            yaml.dump(undefined_val, Dumper=AnsibleDumper, allow_unicode=True)
        
        # Verify it's the Jinja2 UndefinedError, not AnsibleUndefinedVariable
        assert isinstance(exc_info.value, UndefinedError)
        assert 'test_var' in str(exc_info.value) or 'undefined' in str(exc_info.value).lower()

    def test_represent_undefined_does_not_emit_serialized_yaml(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must not emit serialized YAML for that value and must not coerce it to a null value."""
        undefined_val = AnsibleUndefined(name='test_var')
        
        # The dump should fail before producing any YAML output
        with pytest.raises(UndefinedError):
            result = yaml.dump(undefined_val, Dumper=AnsibleDumper, allow_unicode=True)
            # If we get here, it produced YAML which violates the requirement
            assert result is not None, "Should not produce YAML output for undefined values"

    def test_represent_undefined_does_not_coerce_to_null(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must not emit serialized YAML for that value and must not coerce it to a null value."""
        undefined_val = AnsibleUndefined(name='test_var')
        
        # Test that it doesn't produce 'null' or similar YAML representation
        with pytest.raises(UndefinedError):
            result = yaml.dump(undefined_val, Dumper=AnsibleDumper, allow_unicode=True)
            # If we get here, check that result doesn't contain null representation
            assert 'null' not in result.lower(), "Should not coerce to null value"
            assert 'none' not in result.lower(), "Should not coerce to none value"

    def test_to_yaml_filter_propagates_undefinederror_for_undefined_values(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must propagate the templating engine's own undefined-variable error, `UndefinedError` from `jinja2.exceptions`, instead of returning a representation for it or being converted into this project's own templating error, `AnsibleUndefinedVariable`, so no serialized YAML is emitted for that value."""
        undefined_val = AnsibleUndefined(name='test_var')
        
        # Test the to_yaml filter specifically
        with pytest.raises(UndefinedError) as exc_info:
            to_yaml(undefined_val)
        
        assert isinstance(exc_info.value, UndefinedError)
        assert 'test_var' in str(exc_info.value) or 'undefined' in str(exc_info.value).lower()

    def test_to_nice_yaml_filter_propagates_undefinederror_for_undefined_values(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must propagate the templating engine's own undefined-variable error, `UndefinedError` from `jinja2.exceptions`, instead of returning a representation for it or being converted into this project's own templating error, `AnsibleUndefinedVariable`, so no serialized YAML is emitted for that value."""
        undefined_val = AnsibleUndefined(name='test_var')
        
        # Test the to_nice_yaml filter specifically
        with pytest.raises(UndefinedError) as exc_info:
            to_nice_yaml(undefined_val)
        
        assert isinstance(exc_info.value, UndefinedError)
        assert 'test_var' in str(exc_info.value) or 'undefined' in str(exc_info.value).lower()

    def test_represent_undefined_does_not_raise_ansibleundefinedvariable(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must propagate the templating engine's own undefined-variable error, `UndefinedError` from `jinja2.exceptions`, rather than being converted into this project's own templating error, `AnsibleUndefinedVariable`."""
        undefined_val = AnsibleUndefined(name='test_var')
        
        # Should NOT raise AnsibleUndefinedVariable
        with pytest.raises(UndefinedError) as exc_info:
            yaml.dump(undefined_val, Dumper=AnsibleDumper, allow_unicode=True)
        
        # Verify it's not AnsibleUndefinedVariable
        assert not isinstance(exc_info.value, AnsibleUndefinedVariable)

    def test_other_data_types_remain_unchanged(self):
        """The handling of the other data types that `AnsibleDumper` already supports must remain unchanged."""
        # Test that regular data types still work correctly
        test_cases = [
            ({"key": "value"}, "dict"),
            ([1, 2, 3], "list"),
            ("string", "string"),
            (42, "int"),
            (3.14, "float"),
            (True, "bool"),
            (None, "none"),
        ]
        
        for value, _ in test_cases:
            try:
                result = yaml.dump(value, Dumper=AnsibleDumper, allow_unicode=True)
                # Should not raise any exception for supported types
                assert isinstance(result, str)
                assert len(result.strip()) > 0
            except Exception as e:
                pytest.fail(f"Supported data type {type(value).__name__} failed with exception: {e}")

    def test_ansibleundefined_is_not_converted_to_ansibleundefinedvariable(self):
        """When a value of type `AnsibleUndefined` is dumped through `AnsibleDumper`, the dump must not be converted into this project's own templating error, `AnsibleUndefinedVariable`."""
        undefined_val = AnsibleUndefined(name='test_var')
        
        # The error should be UndefinedError, not AnsibleUndefinedVariable
        with pytest.raises(UndefinedError) as exc_info:
            yaml.dump(undefined_val, Dumper=AnsibleDumper, allow_unicode=True)
        
        # Check that the exception message doesn't suggest AnsibleUndefinedVariable
        error_msg = str(exc_info.value).lower()
        assert 'ansibleundefinedvariable' not in error_msg
        assert 'undefinederror' in error_msg or 'undefined' in error_msg
