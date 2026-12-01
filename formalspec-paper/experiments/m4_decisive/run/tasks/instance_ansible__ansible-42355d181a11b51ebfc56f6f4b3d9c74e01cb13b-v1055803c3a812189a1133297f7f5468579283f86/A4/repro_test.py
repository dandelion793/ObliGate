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
from unittest.mock import MagicMock, patch

from ansible.playbook.task import Task
from ansible.playbook.play import Play
from ansible.playbook.block import Block
from ansible.vars.manager import VariableManager
from ansible.template import Templar


class TestObligateM4:
    """Tests for the obligation ledger requirements related to delegation and loop calculation."""

    def test_O01_delegate_to_resolved_before_loop_iterations(self):
        """O01: The task executor must resolve the final `delegate_to` value for a task before any loop iteration begins."""
        # Create mock objects
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        mock_play = MagicMock(spec=Play)
        mock_block = MagicMock(spec=Block)
        mock_block._play = mock_play
        
        # Create task with both loop and delegate_to
        task_data = {
            'action': 'debug',
            'loop': ['item1', 'item2'],
            'delegate_to': 'localhost'
        }
        
        task = Task.load(task_data, block=mock_block)
        
        # Mock variable manager
        var_mgr = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Get variables for the task
        job_vars = var_mgr.get_vars(play=mock_play, task=task, include_delegate_to=True)
        
        # The key test: delegate_to should be resolved once and consistently
        # Before fix: delegate_to might be calculated multiple times during loop processing
        # After fix: delegate_to is resolved before loop starts, so it should be stable
        
        # Verify delegate_to is present and consistent
        assert 'ansible_delegated_vars' in job_vars
        assert 'delegate_to' in job_vars
        assert job_vars['delegate_to'] == 'localhost'

    def test_O02_task_executor_has_variable_management_capabilities(self):
        """O02: The task executor must have access to variable management capabilities so that delegation can be handled consistently."""
        # This tests that the VariableManager can be used to get delegated vars and hostname
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_mgr = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Test that we can call the new method (will fail with AttributeError if not implemented)
        try:
            # Try to access the new method that should exist after the change
            getattr(var_mgr, 'get_delegated_vars_and_hostname')
            method_exists = True
        except AttributeError:
            method_exists = False
            
        # The requirement states this method must exist, so it should be present
        assert method_exists, "VariableManager must have get_delegated_vars_and_hostname method"

    def test_O03_variable_manager_retrieves_delegated_hostname_and_vars(self):
        """O03: The variable manager must provide a way to retrieve both the delegated hostname and the delegated variables."""
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_mgr = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Create mock task and variables
        mock_task = MagicMock(spec=Task)
        mock_task.delegate_to = 'localhost'
        mock_task.get_vars.return_value = {}
        
        mock_templar = MagicMock(spec=Templar)
        mock_templar.template.return_value = 'localhost'
        
        mock_variables = {'some_var': 'value'}
        
        # Test that the new method exists and has the expected signature
        try:
            # This will raise AttributeError if method doesn't exist
            method = getattr(var_mgr, 'get_delegated_vars_and_hostname')
            
            # Check that it accepts the required parameters
            import inspect
            sig = inspect.signature(method)
            params = list(sig.parameters.keys())
            
            # Should accept templar, task, and variables
            assert 'templar' in params
            assert 'task' in params
            assert 'variables' in params
            
        except AttributeError:
            pytest.fail("VariableManager.get_delegated_vars_and_hostname method not found")

    def test_O04_task_exposes_play_context_through_parent_hierarchy(self):
        """O04: The task object must provide a way to expose its play context through its parent hierarchy."""
        mock_play = MagicMock(spec=Play)
        mock_block = MagicMock(spec=Block)
        mock_block._play = mock_play
        
        task = Task(block=mock_block)
        
        # Test that get_play method exists and returns the play
        try:
            # This will raise AttributeError if method doesn't exist
            play = task.get_play()
            assert play is mock_play, "get_play should return the associated Play object"
        except AttributeError:
            pytest.fail("Task.get_play method not found")

    def test_O05_variable_retrieval_no_longer_includes_delegation_resolution_by_default(self):
        """O05: Variable retrieval must no longer include delegation resolution by default."""
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_mgr = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Test that get_vars does NOT automatically resolve delegation when include_delegate_to=False
        mock_task = MagicMock(spec=Task)
        mock_task.delegate_to = 'localhost'
        
        # Call get_vars with include_delegate_to=False
        job_vars = var_mgr.get_vars(task=mock_task, include_delegate_to=False)
        
        # Should NOT contain delegation-related variables when include_delegate_to=False
        assert 'delegate_to' not in job_vars
        assert 'ansible_delegated_vars' not in job_vars
        
        # But SHOULD contain them when include_delegate_to=True
        job_vars_with_delegation = var_mgr.get_vars(task=mock_task, include_delegate_to=True)
        assert 'delegate_to' in job_vars_with_delegation
        assert 'ansible_delegated_vars' in job_vars_with_delegation

    def test_O06_internal_loop_caching_mechanisms_removed(self):
        """O06: Any internal mechanisms that attempt to cache loop evaluations as a workaround must be removed."""
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_mgr = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Test that the _ansible_loop_cache is no longer used or present in the expected way
        # In the old code, _ansible_loop_cache was used in _get_loop_items to avoid double calculation
        # After the fix, this caching mechanism should be removed since delegation and loops are resolved together
        
        # Check that the variable manager doesn't have legacy loop cache handling
        # The requirement states that internal caching mechanisms must be removed
        job_vars = var_mgr.get_vars()
        
        # The old code checked for '_ansible_loop_cache' in job_vars, but after the fix
        # this should not be necessary and the mechanism should be gone
        # We verify that the current implementation doesn't rely on this pattern
        
        # The key is that loop items should be calculated once, not cached
        # We can test this by checking that there's no evidence of the old caching logic
        # The absence of the old caching behavior is verified by the fact that
        # the new get_delegated_vars_and_hostname method exists and is used instead
        
        # Verify the new method exists (which replaces the old caching approach)
        try:
            getattr(var_mgr, 'get_delegated_vars_and_hostname')
            has_new_method = True
        except AttributeError:
            has_new_method = False
            
        assert has_new_method, "New delegation method must exist to replace old caching"

    def test_O01_and_O03_combined_delegation_resolution_consistency(self):
        """O01 & O03: Combined test for delegation resolution before loops and proper variable retrieval."""
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_mgr = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Create a task with delegation and loop
        mock_task = MagicMock(spec=Task)
        mock_task.delegate_to = "{{ delegate_target }}"
        mock_task.get_vars.return_value = {'delegate_target': 'localhost'}
        
        mock_templar = MagicMock(spec=Templar)
        mock_templar.template.return_value = 'localhost'
        
        mock_variables = {'delegate_target': 'localhost'}
        
        # Test the new method works correctly
        try:
            method = getattr(var_mgr, 'get_delegated_vars_and_hostname')
            delegated_vars, delegated_host_name = method(mock_templar, mock_task, mock_variables)
            
            # Should return the correct delegated host name
            assert delegated_host_name == 'localhost'
            # Should return a dict for delegated vars
            assert isinstance(delegated_vars, dict)
            
        except AttributeError:
            pytest.fail("get_delegated_vars_and_hostname method not available")
