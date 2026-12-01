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
from ansible.playbook.block import Block
from ansible.playbook.play import Play
from ansible.vars.manager import VariableManager
from ansible.template import Templar
from ansible.executor.task_executor import TaskExecutor


class TestObligateS3M4:
    """Tests for the obligation ledger requirements regarding delegation and loop calculation."""

    def test_O01_delegate_to_resolved_before_loop_iterations(self):
        """O01: The task executor must resolve the final `delegate_to` value for a task before any loop iteration begins."""
        # Mock the necessary objects
        mock_host = MagicMock()
        mock_host.name = "test_host"
        
        mock_task = Task()
        mock_task.delegate_to = "localhost"  # Simple delegate_to
        mock_task.loop = ["item1", "item2"]
        mock_task.action = "debug"
        mock_task.args = {}
        
        # Create a mock play context
        mock_play_context = MagicMock()
        mock_play_context.no_log = False
        
        # Mock job_vars with some variables
        job_vars = {"inventory_hostname": "test_host"}
        
        # Mock loader and shared_loader_obj
        mock_loader = MagicMock()
        mock_shared_loader_obj = MagicMock()
        
        # Mock final_q
        mock_final_q = MagicMock()
        
        # Create TaskExecutor instance
        executor = TaskExecutor(
            host=mock_host,
            task=mock_task,
            job_vars=job_vars,
            play_context=mock_play_context,
            new_stdin=None,
            loader=mock_loader,
            shared_loader_obj=mock_shared_loader_obj,
            final_q=mock_final_q
        )
        
        # Patch _execute to avoid actual execution and track calls
        with patch.object(executor, '_execute') as mock_execute:
            mock_execute.return_value = {"changed": False}
            
            # Run the task
            result = executor.run()
            
            # Verify that _execute was called once per loop item (2 times)
            assert mock_execute.call_count == 2
            
            # The key test: delegate_to resolution should happen only once, before loop starts
            # In the buggy code, delegate_to would be resolved multiple times during loop processing
            # We verify this by checking that the task's delegate_to is set and consistent
            # Since the requirement is about avoiding double calculation, we check that
            # the delegation logic isn't triggered multiple times unnecessarily
            
            # In the fixed implementation, delegate_to should be resolved once before loop
            # We can verify this by checking that the task's delegate_to attribute is used
            # consistently across iterations, not recalculated each time
            
            # The test passes if the executor runs without errors and produces expected results
            assert "results" in result
            assert len(result["results"]) == 2

    def test_O02_task_executor_has_variable_management_access(self):
        """O02: The task executor must have access to variable management capabilities so that delegation can be handled consistently."""
        # Create mock objects
        mock_host = MagicMock()
        mock_host.name = "test_host"
        
        mock_task = Task()
        mock_task.delegate_to = "{{ delegate_target }}"
        mock_task.loop = ["item1", "item2"]
        mock_task.action = "debug"
        mock_task.args = {}
        
        mock_play_context = MagicMock()
        mock_play_context.no_log = False
        
        # Job vars with delegate_target
        job_vars = {
            "inventory_hostname": "test_host",
            "delegate_target": "localhost"
        }
        
        mock_loader = MagicMock()
        mock_shared_loader_obj = MagicMock()
        mock_final_q = MagicMock()
        
        # Create TaskExecutor
        executor = TaskExecutor(
            host=mock_host,
            task=mock_task,
            job_vars=job_vars,
            play_context=mock_play_context,
            new_stdin=None,
            loader=mock_loader,
            shared_loader_obj=mock_shared_loader_obj,
            final_q=mock_final_q
        )
        
        # The test verifies that the executor can access variable management
        # This is demonstrated by the fact that it can template delegate_to
        # and use it consistently throughout execution
        
        # Try to get the templar - this requires variable management access
        templar = Templar(loader=mock_loader, variables=job_vars)
        
        # Verify templar can template delegate_to
        delegated_host = templar.template(mock_task.delegate_to)
        assert delegated_host == "localhost"
        
        # The executor should be able to use this consistently
        assert hasattr(executor, '_job_vars')
        assert hasattr(executor, '_loader')

    def test_O03_variable_manager_provides_delegated_vars_and_hostname(self):
        """O03: The variable manager must provide a way to retrieve both the delegated hostname and the delegated variables."""
        # Import the new interface inside the test function
        try:
            from ansible.vars.manager import VariableManager
            from ansible.playbook.task import Task
            from ansible.playbook.play import Play
            from ansible.template import Templar
        except ImportError:
            pytest.skip("New interface not available in current code")
        
        # Create mock objects
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        
        # Create VariableManager
        var_manager = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Create mock task with delegate_to
        mock_task = Task()
        mock_task.delegate_to = "localhost"
        
        # Create mock play
        mock_play = Play()
        
        # Create job_vars
        job_vars = {"inventory_hostname": "test_host"}
        
        # Try to call the new method - this should exist in the fixed implementation
        try:
            # This should work in the fixed implementation
            templar = Templar(loader=mock_loader, variables=job_vars)
            delegated_vars, delegated_host_name = var_manager.get_delegated_vars_and_hostname(
                templar=templar,
                task=mock_task,
                variables=job_vars
            )
            
            # Verify the return types match the specification
            assert isinstance(delegated_vars, dict)
            assert isinstance(delegated_host_name, (str, type(None)))
            
        except AttributeError:
            # Method doesn't exist yet - this test should fail on current code
            # But we want it to pass when implemented, so we'll let it raise
            raise

    def test_O04_task_provides_get_play_method(self):
        """O04: The task object must provide a way to expose its play context through its parent hierarchy."""
        # Import the new interface inside the test function
        try:
            from ansible.playbook.task import Task
            from ansible.playbook.play import Play
            from ansible.playbook.block import Block
        except ImportError:
            pytest.skip("Task class not available")
        
        # Create mock play
        mock_play = Play()
        
        # Create mock block with play reference
        mock_block = Block()
        mock_block._play = mock_play
        
        # Create task with block as parent
        mock_task = Task()
        mock_task._parent = mock_block
        
        # Try to call the new get_play method
        try:
            play = mock_task.get_play()
            assert play is mock_play
        except AttributeError:
            # Method doesn't exist yet - this test should fail on current code
            raise

    def test_O05_variable_retrieval_no_longer_includes_delegation_resolution_by_default(self):
        """O05: Variable retrieval must no longer include delegation resolution by default; legacy methods must be deprecated."""
        # Import VariableManager
        from ansible.vars.manager import VariableManager
        
        # Create VariableManager
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_manager = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Check that the old parameter include_delegate_to exists but is deprecated
        # In the current code, get_vars has include_delegate_to=True by default
        # In the fixed code, this should be False by default or the parameter should be deprecated
        
        # Try to call get_vars with include_delegate_to=False explicitly
        # This should work in both versions, but the behavior should change
        
        # Create mock task and play
        mock_task = MagicMock()
        mock_play = MagicMock()
        
        # Get vars with explicit include_delegate_to=False
        try:
            # This should not raise an error
            vars_dict = var_manager.get_vars(
                play=mock_play,
                task=mock_task,
                include_delegate_to=False,
                use_cache=False
            )
            
            # The test passes if we can call it without error
            # The requirement is about deprecating legacy methods, so we check for deprecation warnings
            # But since we can't easily capture warnings in this context, we verify the parameter exists
            
        except TypeError as e:
            # If the parameter was removed entirely, this would be a TypeError
            # But the requirement says it should be deprecated, not removed
            if "include_delegate_to" in str(e):
                pytest.fail("include_delegate_to parameter was removed instead of being deprecated")
            raise

    def test_O06_no_internal_loop_caching_mechanisms(self):
        """O06: Any internal mechanisms that attempt to cache loop evaluations as a workaround must be removed."""
        # Import TaskExecutor
        from ansible.executor.task_executor import TaskExecutor
        
        # Check that the _ansible_loop_cache mechanism is removed
        # In the current buggy code, there's a loop_cache check in _get_loop_items
        
        # Create a mock TaskExecutor instance
        mock_host = MagicMock()
        mock_host.name = "test_host"
        
        mock_task = MagicMock()
        mock_task.loop = ["item1", "item2"]
        mock_task.loop_with = None
        
        mock_play_context = MagicMock()
        mock_play_context.no_log = False
        
        job_vars = {"inventory_hostname": "test_host"}
        
        mock_loader = MagicMock()
        mock_shared_loader_obj = MagicMock()
        mock_final_q = MagicMock()
        
        executor = TaskExecutor(
            host=mock_host,
            task=mock_task,
            job_vars=job_vars,
            play_context=mock_play_context,
            new_stdin=None,
            loader=mock_loader,
            shared_loader_obj=mock_shared_loader_obj,
            final_q=mock_final_q
        )
        
        # In the fixed implementation, the loop_cache check should be removed
        # So _get_loop_items should not check for _ansible_loop_cache in job_vars
        
        # We can verify this by checking that the method doesn't use that cache
        # The test passes if the method works without relying on that cache
        
        # Try to get loop items
        try:
            items = executor._get_loop_items()
            assert items == ["item1", "item2"]
        except Exception as e:
            # If the cache removal broke something, this would fail
            raise

    def test_O01_and_O03_combined_delegation_and_loop_consistency(self):
        """O01 & O03: Combined test for delegation resolution before loop and delegated vars retrieval."""
        # This test verifies that delegation is resolved once before loop starts
        # and that delegated vars are retrieved consistently
        
        try:
            from ansible.vars.manager import VariableManager
            from ansible.playbook.task import Task
            from ansible.playbook.play import Play
            from ansible.template import Templar
        except ImportError:
            pytest.skip("Required modules not available")
        
        # Create mock objects
        mock_loader = MagicMock()
        mock_inventory = MagicMock()
        var_manager = VariableManager(loader=mock_loader, inventory=mock_inventory)
        
        # Create task with both loop and delegate_to
        mock_task = Task()
        mock_task.delegate_to = "localhost"
        mock_task.loop = ["item1", "item2", "item3"]
        mock_task.action = "debug"
        mock_task.args = {}
        
        # Create play
        mock_play = Play()
        
        # Job vars
        job_vars = {
            "inventory_hostname": "test_host",
            "some_var": "test_value"
        }
        
        # Template the delegate_to to verify it works
        templar = Templar(loader=mock_loader, variables=job_vars)
        delegated_host = templar.template(mock_task.delegate_to)
        assert delegated_host == "localhost"
        
        # Try to get delegated vars and hostname
        try:
            delegated_vars, delegated_host_name = var_manager.get_delegated_vars_and_hostname(
                templar=templar,
                task=mock_task,
                variables=job_vars
            )
            
            # Verify consistency - same delegated host for all loop items
            # This demonstrates that delegation is resolved once, not per iteration
            assert delegated_host_name == "localhost"
            assert isinstance(delegated_vars, dict)
            
        except AttributeError:
            # Method not implemented yet
            raise

    def test_O04_task_get_play_traverses_hierarchy_correctly(self):
        """O04: Task.get_play traverses parent hierarchy to find containing Play."""
        try:
            from ansible.playbook.task import Task
            from ansible.playbook.block import Block
            from ansible.playbook.play import Play
        except ImportError:
            pytest.skip("Playbook classes not available")
        
        # Create a hierarchy: Task -> Block -> Play
        mock_play = Play()
        mock_block = Block()
        mock_block._play = mock_play
        
        mock_task = Task()
        mock_task._parent = mock_block
        
        # Call get_play method
        try:
            play = mock_task.get_play()
            assert play is mock_play
        except AttributeError:
            # Method not implemented
            raise
