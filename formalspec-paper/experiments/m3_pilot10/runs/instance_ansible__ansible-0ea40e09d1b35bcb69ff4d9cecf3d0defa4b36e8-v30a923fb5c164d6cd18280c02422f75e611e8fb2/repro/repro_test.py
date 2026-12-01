# (c) 2012-2014, Michael DeHaan <michael.dehaan@gmail.com>
# (c) 2015, Toshio Kuraotmi <tkuratomi@ansible.com>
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

from ansible.errors import AnsibleError
from ansible.utils.vars import combine_vars
from ansible.vars.manager import VarsWithSources


class TestLeakfreeRepro:
    def test_vars_with_sources_must_interoperate_with_standard_mapping_on_left_hand_side_of_union_operator(self):
        """VarsWithSources must interoperate with a standard mapping on the left-hand side of the union operator (`|`). When a standard mapping is the left operand and a VarsWithSources instance is the right operand (`mapping | VarsWithSources`), the operation must succeed and produce a dict-like mapping that contains the keys from both sides, without raising an exception."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        
        # Create a standard dict and VarsWithSources instance
        mapping = {'a': 1}
        vws = VarsWithSources({'b': 2})
        
        # This should work without raising TypeError
        result = mapping | vws
        
        # Verify the result contains keys from both sides
        assert 'a' in result
        assert 'b' in result
        assert result['a'] == 1
        assert result['b'] == 2

    def test_combine_vars_with_dict_and_vars_with_sources_must_succeed_in_replace_mode(self):
        """In the "replace" path of ansible.utils.vars.combine_vars (when DEFAULT_HASH_BEHAVIOUR='replace' and no explicit merge is requested), both operands must be validated as mutable mappings and the result must be produced via the union `a | b`, yielding a dict mapping. In particular, combining a plain `dict` as `a` with a `VarsWithSources` as `b` must succeed and return the merged mapping rather than raising `TypeError: unsupported operand type(s) for |`."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible import constants as C
        
        # Store original DEFAULT_HASH_BEHAVIOUR and restore after test
        original_hash_behaviour = C.DEFAULT_HASH_BEHAVIOUR
        try:
            # Set to 'replace' mode
            C.DEFAULT_HASH_BEHAVIOUR = 'replace'
            
            # Prepare test data
            a = {'a': 1}
            b = VarsWithSources({'b': 2})
            
            # This should succeed without raising TypeError
            result = combine_vars(a, b)
            
            # Verify the result is a mapping with expected content
            assert isinstance(result, dict) or hasattr(result, 'keys')
            assert 'a' in result
            assert 'b' in result
            assert result['a'] == 1
            assert result['b'] == 2
            
        finally:
            # Restore original setting
            C.DEFAULT_HASH_BEHAVIOUR = original_hash_behaviour

    def test_combine_vars_with_dict_and_vars_with_sources_in_replace_mode_must_have_b_keys_preval(self):
        """In the "replace" path of ansible.utils.vars.combine_vars (when DEFAULT_HASH_BEHAVIOUR='replace' and no explicit merge is requested), combining a plain `dict` as `a` with a `VarsWithSources` as `b` must succeed and return the merged mapping where keys of the second operand prevail in case of a conflict."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible import constants as C
        
        # Store original DEFAULT_HASH_BEHAVIOUR and restore after test
        original_hash_behaviour = C.DEFAULT_HASH_BEHAVIOUR
        try:
            # Set to 'replace' mode
            C.DEFAULT_HASH_BEHAVIOUR = 'replace'
            
            # Prepare test data with conflicting key
            a = {'a': 1, 'conflict': 'from_a'}
            b = VarsWithSources({'b': 2, 'conflict': 'from_b'})
            
            # This should succeed without raising TypeError
            result = combine_vars(a, b)
            
            # Verify the result has keys from both and conflict key comes from b
            assert 'a' in result
            assert 'b' in result
            assert 'conflict' in result
            assert result['a'] == 1
            assert result['b'] == 2
            assert result['conflict'] == 'from_b'
            
        finally:
            # Restore original setting
            C.DEFAULT_HASH_BEHAVIOUR = original_hash_behaviour

    def test_combine_vars_with_dict_and_vars_with_sources_must_not_raise_typeerror_for_union_operation(self):
        """When executing logic that calls `ansible.utils.vars.combine_vars(a, b)` with `a` of type `dict` and `b` of type `VarsWithSources`, with `DEFAULT_HASH_BEHAVIOUR='replace'`, a `TypeError` must not occur when attempting to apply the join operation between the two types."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible import constants as C
        
        # Store original DEFAULT_HASH_BEHAVIOUR and restore after test
        original_hash_behaviour = C.DEFAULT_HASH_BEHAVIOUR
        try:
            # Set to 'replace' mode
            C.DEFAULT_HASH_BEHAVIOUR = 'replace'
            
            # Prepare test data as specified in steps to reproduce
            a = {'a': 1}
            b = VarsWithSources({'b': 2})
            
            # This should NOT raise TypeError
            result = combine_vars(a, b)
            
            # Verify we got a result
            assert result is not None
            
        finally:
            # Restore original setting
            C.DEFAULT_HASH_BEHAVIOUR = original_hash_behaviour

    def test_combine_vars_with_dict_and_vars_with_sources_must_return_dict_like_mapping(self):
        """combine_vars should correctly combine a `dict` with a `VarsWithSources` and return a resulting mapping (dict-like) without throwing exceptions; the keys of the second operand should prevail in case of a conflict in replace mode."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible import constants as C
        
        # Store original DEFAULT_HASH_BEHAVIOUR and restore after test
        original_hash_behaviour = C.DEFAULT_HASH_BEHAVIOUR
        try:
            # Set to 'replace' mode
            C.DEFAULT_HASH_BEHAVIOUR = 'replace'
            
            # Prepare test data
            a = {'a': 1}
            b = VarsWithSources({'b': 2})
            
            # Call combine_vars
            result = combine_vars(a, b)
            
            # Verify result is dict-like (has keys, __getitem__, etc.)
            assert hasattr(result, 'keys')
            assert hasattr(result, '__getitem__')
            assert callable(getattr(result, 'keys'))
            
            # Verify content
            assert result['a'] == 1
            assert result['b'] == 2
            
        finally:
            # Restore original setting
            C.DEFAULT_HASH_BEHAVIOUR = original_hash_behaviour

    def test_vars_with_sources_must_be_mutable_mapping_for_combine_vars_validation(self):
        """_validate_mutable_mappings must accept VarsWithSources as a MutableMapping so that combine_vars can proceed with the union operation."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible.utils.vars import _validate_mutable_mappings
        from collections.abc import MutableMapping
        
        # Prepare test data
        a = {'a': 1}
        b = VarsWithSources({'b': 2})
        
        # This should not raise AnsibleError
        _validate_mutable_mappings(a, b)
        
        # Verify VarsWithSources is indeed a MutableMapping
        assert isinstance(b, MutableMapping)

    def test_combine_vars_with_dict_and_vars_with_sources_must_work_with_empty_dict(self):
        """combine_vars must work when the first operand is an empty dict and the second is VarsWithSources."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible import constants as C
        
        # Store original DEFAULT_HASH_BEHAVIOUR and restore after test
        original_hash_behaviour = C.DEFAULT_HASH_BEHAVIOUR
        try:
            # Set to 'replace' mode
            C.DEFAULT_HASH_BEHAVIOUR = 'replace'
            
            # Prepare test data with empty dict
            a = {}
            b = VarsWithSources({'b': 2, 'c': 3})
            
            # This should succeed
            result = combine_vars(a, b)
            
            # Verify result contains only keys from b
            assert len(result) == 2
            assert 'b' in result
            assert 'c' in result
            assert result['b'] == 2
            assert result['c'] == 3
            
        finally:
            # Restore original setting
            C.DEFAULT_HASH_BEHAVIOUR = original_hash_behaviour

    def test_combine_vars_with_dict_and_vars_with_sources_must_work_with_empty_vars_with_sources(self):
        """combine_vars must work when the second operand is an empty VarsWithSources and the first is a dict."""
        # Import VarsWithSources inside the test to avoid import errors if module doesn't exist
        from ansible.vars.manager import VarsWithSources
        from ansible import constants as C
        
        # Store original DEFAULT_HASH_BEHAVIOUR and restore after test
        original_hash_behaviour = C.DEFAULT_HASH_BEHAVIOUR
        try:
            # Set to 'replace' mode
            C.DEFAULT_HASH_BEHAVIOUR = 'replace'
            
            # Prepare test data with empty VarsWithSources
            a = {'a': 1, 'b': 2}
            b = VarsWithSources({})
            
            # This should succeed
            result = combine_vars(a, b)
            
            # Verify result contains only keys from a
            assert len(result) == 2
            assert 'a' in result
            assert 'b' in result
            assert result['a'] == 1
            assert result['b'] == 2
            
        finally:
            # Restore original setting
            C.DEFAULT_HASH_BEHAVIOUR = original_hash_behaviour
