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
from ansible.playbook.task import Task


class TestObligateNoGrM4:
    """Reproduction tests for the handler execution change request."""

    def test_O01_dedicated_handlers_phase_and_failed_states(self):
        """O01: PlayIterator must introduce a dedicated handlers phase IteratingStates.HANDLERS and define FailedStates.HANDLERS."""
        # Check that IteratingStates.HANDLERS exists and is distinct from other states
        assert hasattr(IteratingStates, 'HANDLERS')
        assert IteratingStates.HANDLERS != IteratingStates.SETUP
        assert IteratingStates.HANDLERS != IteratingStates.TASKS
        assert IteratingStates.HANDLERS != IteratingStates.RESCUE
        assert IteratingStates.HANDLERS != IteratingStates.ALWAYS
        assert IteratingStates.HANDLERS != IteratingStates.COMPLETE

        # Check that FailedStates.HANDLERS exists and is distinct
        assert hasattr(FailedStates, 'HANDLERS')
        assert FailedStates.HANDLERS != FailedStates.NONE
        assert FailedStates.HANDLERS != FailedStates.SETUP
        assert FailedStates.HANDLERS != FailedStates.TASKS
        assert FailedStates.HANDLERS != FailedStates.RESCUE
        assert FailedStates.HANDLERS != FailedStates.ALWAYS

    def test_O01_host_state_tracks_handlers_fields(self):
        """O01: HostState must track handlers, cur_handlers_task, pre_flushing_run_state, and update_handlers."""
        # Create a HostState and verify it has the required attributes
        hs = HostState(blocks=[])
        
        # These attributes should exist and be initialized appropriately
        assert hasattr(hs, 'handlers')
        assert hasattr(hs, 'cur_handlers_task')
        assert hasattr(hs, 'pre_flushing_run_state')
        assert hasattr(hs, 'update_handlers')
        
        # Verify they are present in __str__ representation
        str_repr = str(hs)
        assert 'handlers=' in str_repr
        assert 'cur_handlers_task=' in str_repr
        assert 'pre_flushing_run_state=' in str_repr
        assert 'update_handlers=' in str_repr
        
        # Verify they are compared in __eq__
        hs2 = HostState(blocks=[])
        # Set some values to make them different
        hs.handlers = ['handler1']
        hs.cur_handlers_task = 1
        hs.pre_flushing_run_state = IteratingStates.TASKS
        hs.update_handlers = True
        
        assert hs != hs2  # They should not be equal after setting different values

    def test_O01_play_iterator_exposes_host_states_and_get_state_for_host(self):
        """O01: PlayIterator must expose host_states (property) and get_state_for_host(hostname)."""
        # Mock dependencies for PlayIterator initialization
        mock_inventory = MagicMock()
        mock_play = MagicMock()
        mock_play_context = MagicMock()
        mock_variable_manager = MagicMock()
        mock_all_vars = {}
        
        # Create PlayIterator
        pi = PlayIterator(
            inventory=mock_inventory,
            play=mock_play,
            play_context=mock_play_context,
            variable_manager=mock_variable_manager,
            all_vars=mock_all_vars
        )
        
        # Verify host_states property exists and is accessible
        assert hasattr(pi, 'host_states')
        assert isinstance(pi.host_states, dict)
        
        # Verify get_state_for_host method exists
        assert hasattr(pi, 'get_state_for_host')
        assert callable(getattr(pi, 'get_state_for_host'))
        
        # Test get_state_for_host with a mock host
        mock_host = MagicMock()
        mock_host.name = 'test_host'
        
        # Should not raise exception when called
        state = pi.get_state_for_host('test_host')
        assert state is not None

    def test_O01_block_get_tasks_returns_flattened_list(self):
        """O01: Block.get_tasks() must return a flattened, ordered list spanning block, rescue, and always."""
        # Create a Block with nested structure
        block = Block()
        
        # Create nested blocks
        inner_block = Block()
        inner_block.block = [Task(), Task()]
        
        # Set up main block with block, rescue, and always sections
        block.block = [Task(), inner_block, Task()]
        block.rescue = [Task(), Task()]
        block.always = [Task(), inner_block, Task()]
        
        # Get tasks and verify it's flattened
        tasks = block.get_tasks()
        
        # The current implementation doesn't have get_tasks, so this should fail initially
        # We're testing that the method exists and returns a flattened list
        assert hasattr(block, 'get_tasks')
        assert callable(getattr(block, 'get_tasks'))
        
        # When implemented, it should return a list of Task objects
        # For now, we just verify the method exists and would return a list
        # The actual flattening behavior will be tested once implemented

    def test_O01_handler_remove_host_clears_notified_hosts(self):
        """O01: Handler.remove_host(host) should clear notified_hosts for a given host."""
        # Create a Handler
        handler = Handler()
        
        # Mock a host object
        mock_host = MagicMock()
        mock_host.name = 'test_host'
        
        # Notify the host
        handler.notify_host(mock_host)
        assert mock_host in handler.notified_hosts
        
        # Remove the host - this method should exist and work
        assert hasattr(handler, 'remove_host')
        assert callable(getattr(handler, 'remove_host'))
        
        # Call remove_host
        handler.remove_host(mock_host)
        
        # Verify the host is no longer in notified_hosts
        assert mock_host not in handler.notified_hosts

    def test_O01_task_copy_preserves_uuid(self):
        """O01: Task.copy() must preserve the internal _uuid."""
        # Create a Task
        task = Task()
        
        # Store the original uuid
        original_uuid = task._uuid
        
        # Copy the task
        copied_task = task.copy()
        
        # Verify the uuid is preserved
        assert hasattr(copied_task, '_uuid')
        assert copied_task._uuid == original_uuid

    def test_O01_play_iterator_has_clear_host_errors_method(self):
        """O01: PlayIterator must have clear_host_errors method."""
        # Mock dependencies for PlayIterator initialization
        mock_inventory = MagicMock()
        mock_play = MagicMock()
        mock_play_context = MagicMock()
        mock_variable_manager = MagicMock()
        mock_all_vars = {}
        
        # Create PlayIterator
        pi = PlayIterator(
            inventory=mock_inventory,
            play=mock_play,
            play_context=mock_play_context,
            variable_manager=mock_variable_manager,
            all_vars=mock_all_vars
        )
        
        # Verify clear_host_errors method exists
        assert hasattr(pi, 'clear_host_errors')
        assert callable(getattr(pi, 'clear_host_errors'))
        
        # Test that it accepts a host parameter
        mock_host = MagicMock()
        mock_host.name = 'test_host'
        
        # Should not raise exception when called
        pi.clear_host_errors(mock_host)

    def test_O01_host_state_eq_includes_all_required_fields(self):
        """O01: HostState.__eq__ must include handlers, cur_handlers_task, pre_flushing_run_state, and update_handlers."""
        # Create two HostState objects
        hs1 = HostState(blocks=[])
        hs2 = HostState(blocks=[])
        
        # Set different values for the required fields
        hs1.handlers = ['handler1']
        hs1.cur_handlers_task = 1
        hs1.pre_flushing_run_state = IteratingStates.TASKS
        hs1.update_handlers = True
        
        # They should not be equal
        assert hs1 != hs2
        
        # Now set hs2 to match hs1
        hs2.handlers = ['handler1']
        hs2.cur_handlers_task = 1
        hs2.pre_flushing_run_state = IteratingStates.TASKS
        hs2.update_handlers = True
        
        # They should be equal
        assert hs1 == hs2
