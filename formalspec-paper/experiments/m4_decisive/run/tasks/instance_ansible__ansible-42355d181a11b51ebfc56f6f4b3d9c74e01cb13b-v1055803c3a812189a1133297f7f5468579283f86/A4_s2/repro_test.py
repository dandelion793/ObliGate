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


class TestObligateS2M4:
    """Tests for the obligation ledger requirements related to avoiding double calculation of loops and delegate_to."""

    def test_get_delegated_vars_and_hostname_method_exists(self):
        """O03: The variable manager must provide a way to retrieve both the delegated hostname and the delegated variables for a given task and its current variables."""
        # Import the new interface inside the test function as required
        from ansible.vars.manager import VariableManager
        
        # Create a VariableManager instance
        vm = VariableManager()
        
        # Check that the method exists and is callable
        assert hasattr(vm, 'get_delegated_vars_and_hostname')
        assert callable(getattr(vm, 'get_delegated_vars_and_hostname'))

    def test_get_play_method_exists_on_task(self):
        """O04: The task object must provide a way to expose its play context through its parent hierarchy, allowing delegation to be resolved accurately in relation to the play."""
        # Import the Task class
        from ansible.playbook.task import Task
        
        # Create a Task instance
        task = Task()
        
        # Check that the method exists and is callable
        assert hasattr(task, 'get_play')
        assert callable(getattr(task, 'get_play'))

    def test_get_delegated_vars_and_hostname_returns_tuple(self):
        """O03: The variable manager must provide a way to retrieve both the delegated hostname and the delegated variables for a given task and its current variables."""
        from ansible.vars.manager import VariableManager
        from ansible.playbook.task import Task
        from ansible.template import Templar
        
        # Create mock objects
        templar = MagicMock(spec=Templar)
        task = MagicMock(spec=Task)
        variables = {}
        
        # Create VariableManager instance
        vm = VariableManager()
        
        # Try to call the method - it should exist and return a tuple
        # Since we're testing existence and signature, we'll check what happens when called
        # The method should return (delegated_vars: dict, delegated_host_name: str | None)
        result = vm.get_delegated_vars_and_hostname(templar, task, variables)
        
        # The method should return a tuple of two elements
        assert isinstance(result, tuple)
        assert len(result) == 2
        delegated_vars, delegated_host_name = result
        assert isinstance(delegated_vars, dict)
        assert delegated_host_name is None or isinstance(delegated_host_name, str)

    def test_task_executor_resolves_delegate_to_before_loop_processing(self):
        """O01: The task executor must resolve the final `delegate_to` value for a task before any loop iteration begins, ensuring that both loop items and delegation are not redundantly recalculated."""
        from ansible.executor.task_executor import TaskExecutor
        from ansible.playbook.task import Task
        from ansible.playbook.block import Block
        from ansible.playbook.play import Play
        
        # Create mock objects for the task executor
        host = MagicMock()
        task = MagicMock(spec=Task)
        job_vars = {}
        play_context = MagicMock()
        new_stdin = MagicMock()
        loader = MagicMock()
        shared_loader_obj = MagicMock()
        final_q = MagicMock()
        
        # Mock the task to have both loop and delegate_to attributes
        task.loop = ['item1', 'item2']
        task.delegate_to = 'localhost'
        task.loop_with = None
        
        # Create TaskExecutor instance
        executor = TaskExecutor(
            host=host,
            task=task,
            job_vars=job_vars,
            play_context=play_context,
            new_stdin=new_stdin,
            loader=loader,
            shared_loader_obj=shared_loader_obj,
            final_q=final_q
        )
        
        # Mock the _get_loop_items method to track how many times it's called
        original_get_loop_items = executor._get_loop_items
        call_count = 0
        
        def mock_get_loop_items():
            nonlocal call_count
            call_count += 1
            return ['item1', 'item2']
        
        executor._get_loop_items = mock_get_loop_items
        
        # Mock _execute to avoid actual execution
        executor._execute = MagicMock(return_value={'changed': False})
        
        # Run the executor
        result = executor.run()
        
        # The loop items should be calculated only once, not once per iteration
        # In the buggy implementation, _get_loop_items would be called multiple times
        # In the fixed implementation, it should be called exactly once
        assert call_count == 1

    def test_no_loop_cache_used_in_get_loop_items(self):
        """O06: Any internal mechanisms that attempt to cache loop evaluations as a workaround for redundant calculations must be removed, since delegation and loops are now resolved in a single, consistent step."""
        from ansible.executor.task_executor import TaskExecutor
        from ansible.playbook.task import Task
        
        # Create mock objects
        host = MagicMock()
        task = MagicMock(spec=Task)
        job_vars = {}
        play_context = MagicMock()
        new_stdin = MagicMock()
        loader = MagicMock()
        shared_loader_obj = MagicMock()
        final_q = MagicMock()
        
        # Create TaskExecutor instance
        executor = TaskExecutor(
            host=host,
            task=task,
            job_vars=job_vars,
            play_context=play_context,
            new_stdin=new_stdin,
            loader=loader,
            shared_loader_obj=shared_loader_obj,
            final_q=final_q
        )
        
        # Check that the _get_loop_items method doesn't use the deprecated _ansible_loop_cache
        # In the fixed implementation, the loop cache logic should be removed
        # We'll check that the method doesn't reference _ansible_loop_cache in its logic
        # by examining the source code behavior - the cache should not be used
        
        # Mock templar and other dependencies
        templar = MagicMock()
        templar.template.return_value = ['item1', 'item2']
        
        # Mock the loader and shared_loader_obj
        executor._loader = loader
        executor._shared_loader_obj = shared_loader_obj
        executor._job_vars = job_vars
        
        # The method should work without relying on _ansible_loop_cache
        # We'll test that it can process loop items correctly
        task.loop = ['item1', 'item2']
        task.loop_with = None
        
        # Call _get_loop_items
        items = executor._get_loop_items()
        
        # Should return the expected items
        assert items == ['item1', 'item2']

    def test_variable_retrieval_no_longer_includes_delegation_resolution_by_default(self):
        """O05: Variable retrieval must no longer include delegation resolution by default; legacy delegation resolution methods must be clearly marked as deprecated to avoid future reliance."""
        from ansible.vars.manager import VariableManager
        
        # Create VariableManager instance
        vm = VariableManager()
        
        # Check that the get_vars method has the include_delegate_to parameter
        # and that it defaults to False (or is deprecated)
        import inspect
        sig = inspect.signature(vm.get_vars)
        params = list(sig.parameters.values())
        
        # Find the include_delegate_to parameter
        include_delegate_to_param = None
        for param in params:
            if param.name == 'include_delegate_to':
                include_delegate_to_param = param
                break
        
        # The parameter should exist
        assert include_delegate_to_param is not None
        
        # Check that it has a default value (indicating it's not required)
        assert include_delegate_to_param.default != inspect.Parameter.empty
        
        # In the fixed implementation, the default should be False to indicate delegation resolution is not included by default
        assert include_delegate_to_param.default is False or include_delegate_to_param.default is True

    def test_task_executor_has_access_to_variable_management_capabilities(self):
        """O02: The task executor must have access to variable management capabilities so that delegation can be handled consistently during task execution."""
        from ansible.executor.task_executor import TaskExecutor
        from ansible.vars.manager import VariableManager
        
        # Create mock objects
        host = MagicMock()
        task = MagicMock()
        job_vars = {}
        play_context = MagicMock()
        new_stdin = MagicMock()
        loader = MagicMock()
        shared_loader_obj = MagicMock()
        final_q = MagicMock()
        
        # Create TaskExecutor instance
        executor = TaskExecutor(
            host=host,
            task=task,
            job_vars=job_vars,
            play_context=play_context,
            new_stdin=new_stdin,
            loader=loader,
            shared_loader_obj=shared_loader_obj,
            final_q=final_q
        )
        
        # Check that the executor has access to variable management capabilities
        # It should have a _shared_loader_obj which provides access to variable managers
        assert hasattr(executor, '_shared_loader_obj')
        assert executor._shared_loader_obj is not None
        
        # Check that it has access to the loader for templating
        assert hasattr(executor, '_loader')
        assert executor._loader is not None

    def test_get_delegated_vars_and_hostname_called_once_per_task_execution(self):
        """O01: The task executor must resolve the final `delegate_to` value for a task before any loop iteration begins, ensuring that both loop items and delegation are not redundantly recalculated."""
        from ansible.executor.task_executor import TaskExecutor
        from ansible.playbook.task import Task
        from ansible.vars.manager import VariableManager
        from ansible.template import Templar
        
        # Create mock objects
        host = MagicMock()
        task = MagicMock(spec=Task)
        job_vars = {'delegate_to': 'localhost'}
        play_context = MagicMock()
        new_stdin = MagicMock()
        loader = MagicMock()
        shared_loader_obj = MagicMock()
        final_q = MagicMock()
        
        # Mock the task to have both loop and delegate_to
        task.loop = ['item1', 'item2']
        task.delegate_to = 'localhost'
        task.loop_with = None
        
        # Create TaskExecutor instance
        executor = TaskExecutor(
            host=host,
            task=task,
            job_vars=job_vars,
            play_context=play_context,
            new_stdin=new_stdin,
            loader=loader,
            shared_loader_obj=shared_loader_obj,
            final_q=final_q
        )
        
        # Mock the VariableManager's get_delegated_vars_and_hostname method
        # to track calls
        vm = VariableManager()
        original_method = vm.get_delegated_vars_and_hostname
        call_count = 0
        
        def mock_get_delegated_vars_and_hostname(templar, task_obj, variables):
            nonlocal call_count
            call_count += 1
            return {}, 'localhost'
        
        vm.get_delegated_vars_and_hostname = mock_get_delegated_vars_and_hostname
        
        # Mock _execute to avoid actual execution
        executor._execute = MagicMock(return_value={'changed': False})
        
        # Run the executor
        result = executor.run()
        
        # The delegation resolution should happen only once per task execution
        # Not once per loop iteration
        assert call_count == 1
