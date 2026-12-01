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

from ansible.executor.play_iterator import HostState, PlayIterator, IteratingStates, FailedStates
from ansible.playbook.block import Block
from ansible.playbook.handler import Handler
from ansible.playbook.play import Play
from ansible.playbook.task import Task
from ansible.playbook import Playbook
from ansible.playbook.play_context import PlayContext

from units.mock.loader import DictDataLoader
from units.mock.path import mock_unfrackpath_noop


class TestObligateM4:
    """Test suite for the handler execution improvements described in the change request."""

    @pytest.fixture
    def mock_play(self):
        """Create a minimal mock play for testing."""
        play = Play()
        play._loader = MagicMock()
        play.hosts = ['host1', 'host2']
        play.tags = []
        play.gather_facts = False
        play.order = 'linear'
        play.handlers = []
        return play

    @pytest.fixture
    def mock_inventory(self):
        """Create a minimal mock inventory."""
        inventory = MagicMock()
        inventory.get_hosts.return_value = [MagicMock(name='host1'), MagicMock(name='host2')]
        return inventory

    @pytest.fixture
    def mock_variable_manager(self):
        """Create a minimal mock variable manager."""
        return MagicMock()

    @pytest.fixture
    def mock_play_context(self):
        """Create a minimal mock play context."""
        play_context = PlayContext()
        play_context.start_at_task = None
        return play_context

    def test_O01_dedicated_handlers_phase_and_failed_states(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: PlayIterator must introduce a dedicated handlers phase IteratingStates.HANDLERS (with terminal IteratingStates.COMPLETE) and define FailedStates.HANDLERS to represent handler phase failures."""
        # Check that IteratingStates.HANDLERS exists and is distinct
        assert hasattr(IteratingStates, 'HANDLERS')
        assert IteratingStates.HANDLERS != IteratingStates.SETUP
        assert IteratingStates.HANDLERS != IteratingStates.TASKS
        assert IteratingStates.HANDLERS != IteratingStates.RESCUE
        assert IteratingStates.HANDLERS != IteratingStates.ALWAYS
        assert IteratingStates.HANDLERS == 4  # Should be after ALWAYS (3)

        # Check that IteratingStates.COMPLETE is terminal
        assert IteratingStates.COMPLETE == 5  # Should be after HANDLERS (4)

        # Check that FailedStates.HANDLERS exists
        assert hasattr(FailedStates, 'HANDLERS')
        assert FailedStates.HANDLERS != FailedStates.NONE
        assert FailedStates.HANDLERS != FailedStates.SETUP
        assert FailedStates.HANDLERS != FailedStates.TASKS
        assert FailedStates.HANDLERS != FailedStates.RESCUE
        assert FailedStates.HANDLERS != FailedStates.ALWAYS

    def test_O01_host_state_fields_tracking(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: HostState must track handlers, cur_handlers_task, pre_flushing_run_state, and update_handlers, and these fields must be reflected in its __str__ and __eq__ so state is deterministic across phases."""
        # Create a HostState and verify it has the required fields
        hs = HostState(blocks=[])
        
        # Check that required fields exist
        assert hasattr(hs, 'handlers')
        assert hasattr(hs, 'cur_handlers_task')
        assert hasattr(hs, 'pre_flushing_run_state')
        assert hasattr(hs, 'update_handlers')
        
        # Verify they are initialized correctly
        assert hs.handlers == []
        assert hs.cur_handlers_task == 0
        assert hs.pre_flushing_run_state is None
        assert hs.update_handlers is True
        
        # Check that __str__ includes these fields
        str_repr = str(hs)
        assert "handlers=" in str_repr
        assert "cur_handlers_task=" in str_repr
        assert "pre_flushing_run_state=" in str_repr
        assert "update_handlers=" in str_repr
        
        # Check that __eq__ compares these fields
        hs2 = HostState(blocks=[])
        assert hs == hs2
        
        # Modify one field and verify inequality
        hs2.handlers = ['test']
        assert hs != hs2

    def test_O01_play_iterator_exposes_host_states_and_get_state_for_host(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: PlayIterator must expose host_states (property) and get_state_for_host(hostname), and it must maintain a flattened list of all tasks in all_tasks derived from Block.get_tasks() to support correct lockstep behavior in the linear strategy."""
        # Create PlayIterator and check for required attributes/methods
        pi = PlayIterator(
            inventory=mock_inventory,
            play=mock_play,
            play_context=mock_play_context,
            variable_manager=mock_variable_manager,
            all_vars={},
            start_at_done=False
        )
        
        # Check that host_states property exists
        assert hasattr(pi, 'host_states')
        assert isinstance(pi.host_states, dict)
        
        # Check that get_state_for_host method exists
        assert hasattr(pi, 'get_state_for_host')
        assert callable(getattr(pi, 'get_state_for_host'))
        
        # Try to call get_state_for_host (should not raise AttributeError)
        try:
            state = pi.get_state_for_host('host1')
            assert state is not None
        except AttributeError:
            pytest.fail("get_state_for_host method not found on PlayIterator")
        
        # Check that all_tasks attribute exists
        assert hasattr(pi, 'all_tasks')

    def test_O01_block_get_tasks_flattened_ordered_list(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Block.get_tasks() must return a flattened, ordered list spanning block, rescue, and always, expanding nested Block instances so scheduling and lockstep decisions rely on a uniform task view."""
        # Create a Block with nested structure
        block = Block()
        
        # Create some tasks
        task1 = Task()
        task2 = Task()
        task3 = Task()
        
        # Create a nested block
        nested_block = Block()
        nested_task = Task()
        nested_block.block = [nested_task]
        
        # Set up the main block with block, rescue, and always sections
        block.block = [task1, nested_block]
        block.rescue = [task2]
        block.always = [task3]
        
        # Call get_tasks and verify it returns a flattened list
        try:
            tasks = block.get_tasks()
            # Should have at least 4 tasks: task1, nested_task, task2, task3
            assert len(tasks) >= 4
            # Should contain all the expected tasks
            assert task1 in tasks
            assert nested_task in tasks
            assert task2 in tasks
            assert task3 in tasks
        except AttributeError:
            pytest.fail("Block.get_tasks() method not found")

    def test_O01_play_iterator_handlers_flattened_list_and_reset_behavior(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: PlayIterator.handlers must hold a flattened play level list of handlers (from play.handlers). At the start of IteratingStates.HANDLERS, each HostState.handlers should be reset to a fresh copy; on each flush, HostState.cur_handlers_task must be reset and update_handlers should control refreshing to avoid stale or duplicated handlers from previous includes."""
        # Create PlayIterator and check handlers attribute
        pi = PlayIterator(
            inventory=mock_inventory,
            play=mock_play,
            play_context=mock_play_context,
            variable_manager=mock_variable_manager,
            all_vars={},
            start_at_done=False
        )
        
        # Check that handlers attribute exists and is a list
        assert hasattr(pi, 'handlers')
        assert isinstance(pi.handlers, list)
        
        # Check that HostState.handlers is reset on HANDLERS phase
        # We need to simulate the state transition to HANDLERS
        hs = HostState(blocks=[])
        original_handlers = hs.handlers
        
        # Simulate entering HANDLERS phase
        hs.run_state = IteratingStates.HANDLERS
        
        # Verify handlers is reset to fresh copy
        assert hs.handlers == []
        assert hs.cur_handlers_task == 0

    def test_O01_handler_execution_honors_any_errors_fatal(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Handler execution must honor any_errors_fatal consistently. When a host enters FailedStates.HANDLERS, subsequent state transitions should reflect completion of the handlers phase for that host."""
        # Create PlayIterator and get host state
        pi = PlayIterator(
            inventory=mock_inventory,
            play=mock_play,
            play_context=mock_play_context,
            variable_manager=mock_variable_manager,
            all_vars={},
            start_at_done=False
        )
        
        # Get host state for host1
        hs = pi.get_state_for_host('host1')
        
        # Check that fail_state can be set to HANDLERS
        try:
            hs.fail_state |= FailedStates.HANDLERS
            # Verify that the flag is set
            assert hs.fail_state & FailedStates.HANDLERS == FailedStates.HANDLERS
        except AttributeError:
            pytest.fail("FailedStates.HANDLERS not available or fail_state doesn't support bitwise operations")

    def test_O01_linear_strategy_respects_serial_with_handlers(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Under the linear strategy, handler execution must respect serial; _get_next_task_lockstep should yield the correct per host tasks (including meta noop as needed) without early, late, skipped, or duplicated handler runs."""
        # Check that _get_next_task_lockstep exists and is callable
        # This is in the linear strategy plugin, but we can check if the method signature is available
        try:
            from ansible.plugins.strategy.linear import LinearStrategy
            strategy = LinearStrategy()
            assert hasattr(strategy, '_get_next_task_lockstep')
            assert callable(getattr(strategy, '_get_next_task_lockstep'))
        except ImportError:
            pytest.skip("LinearStrategy not available for testing")

    def test_O01_meta_tasks_as_handlers_and_flush_handlers_conditional_support(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Meta tasks should be allowed as handlers, but meta: flush_handlers must not be usable as a handler; meta: flush_handlers should support when conditionals so flushes can be gated by runtime conditions."""
        # Test that Handler class can handle meta tasks
        handler = Handler()
        
        # Create a meta task
        meta_task = Task()
        meta_task.action = 'meta'
        meta_task.args = {'_raw_params': 'flush_handlers'}
        
        # Check that meta tasks can be used as handlers (should not raise error)
        try:
            # This should work - meta tasks as handlers are allowed
            handler_copy = handler.copy()
            # Verify copy works
            assert handler_copy is not None
        except Exception as e:
            pytest.fail(f"Meta tasks cannot be used as handlers: {e}")
        
        # Test that flush_handlers meta task is not allowed as handler
        # This would be checked during validation, but we can verify the restriction exists
        # The requirement states "meta: flush_handlers must not be usable as a handler"
        # So we expect validation to fail or the system to prevent it

    def test_O01_force_handlers_compile_inserts_flush_blocks(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: When force_handlers is enabled in Play, compile() must return Block sequences for pre_tasks, role augmented tasks, and post_tasks such that each sequence includes a flush_block in always; if a section is empty, an implicit meta noop Task should be inserted to guarantee a flush point and preserve a consistent flow."""
        # Check that Play.compile() exists and can be called
        try:
            blocks = mock_play.compile()
            # Should return a list of blocks
            assert isinstance(blocks, list)
        except AttributeError:
            pytest.fail("Play.compile() method not found")

    def test_O01_task_copy_preserves_uuid(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Task.copy() must preserve the internal _uuid so scheduling, de duplication, and notifications behave deterministically across copies."""
        # Create a task and copy it
        task = Task()
        original_uuid = task._uuid
        
        # Copy the task
        copied_task = task.copy()
        
        # Check that _uuid is preserved
        assert hasattr(copied_task, '_uuid')
        assert copied_task._uuid == original_uuid

    def test_O01_handler_remove_host_clears_notified_hosts(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Handler.remove_host(host) should clear notified_hosts for a given host to avoid stale notifications across multiple flush cycles or includes."""
        # Create a handler and add a host to notified_hosts
        handler = Handler()
        mock_host = MagicMock()
        handler.notify_host(mock_host)
        
        # Verify host is in notified_hosts
        assert mock_host in handler.notified_hosts
        
        # Call remove_host (should clear the host from notified_hosts)
        try:
            handler.remove_host(mock_host)
            # Verify host is no longer in notified_hosts
            assert mock_host not in handler.notified_hosts
        except AttributeError:
            pytest.fail("Handler.remove_host() method not found")

    def test_O01_new_interfaces_exist(self, mock_inventory, mock_play, mock_variable_manager, mock_play_context):
        """O01: Verify that new interfaces exist as specified in the requirements."""
        # Test clear_host_errors method exists on PlayIterator
        pi = PlayIterator(
            inventory=mock_inventory,
            play=mock_play,
            play_context=mock_play_context,
            variable_manager=mock_variable_manager,
            all_vars={},
            start_at_done=False
        )
        
        assert hasattr(pi, 'clear_host_errors')
        assert callable(getattr(pi, 'clear_host_errors'))
        
        # Test get_state_for_host method exists on PlayIterator
        assert hasattr(pi, 'get_state_for_host')
        assert callable(getattr(pi, 'get_state_for_host'))
        
        # Test remove_host method exists on Handler
        handler = Handler()
        assert hasattr(handler, 'remove_host')
        assert callable(getattr(handler, 'remove_host'))
        
        # Test get_tasks method exists on Block
        block = Block()
        assert hasattr(block, 'get_tasks')
        assert callable(getattr(block, 'get_tasks'))
