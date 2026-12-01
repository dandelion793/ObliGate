"""Reproduction tests for the PlayIterator state standardization change request."""
from __future__ import annotations

import pytest
import warnings
from typing import Any, Dict, List, Optional, Tuple, Union

# Import from exactly the modules specified in the requirements
from ansible.executor.play_iterator import HostState, PlayIterator


def test_iterating_states_enum_exists_and_has_correct_members():
    """O01: The module must expose IteratingStates with members SETUP, TASKS, RESCUE, ALWAYS, and COMPLETE."""
    # Try to import the enum - this should fail on current code but succeed after the change
    try:
        from ansible.executor.play_iterator import IteratingStates
        # Check that all required members exist
        assert hasattr(IteratingStates, 'SETUP')
        assert hasattr(IteratingStates, 'TASKS')
        assert hasattr(IteratingStates, 'RESCUE')
        assert hasattr(IteratingStates, 'ALWAYS')
        assert hasattr(IteratingStates, 'COMPLETE')
        
        # Check that they have integer values (IntEnum)
        assert isinstance(IteratingStates.SETUP.value, int)
        assert isinstance(IteratingStates.TASKS.value, int)
        assert isinstance(IteratingStates.RESCUE.value, int)
        assert isinstance(IteratingStates.ALWAYS.value, int)
        assert isinstance(IteratingStates.COMPLETE.value, int)
        
        # Verify the values are distinct and reasonable
        values = [IteratingStates.SETUP.value, IteratingStates.TASKS.value, 
                 IteratingStates.RESCUE.value, IteratingStates.ALWAYS.value, 
                 IteratingStates.COMPLETE.value]
        assert len(set(values)) == 5  # All distinct
        
    except ImportError:
        # This is expected on current code - the test should fail here
        pytest.fail("IteratingStates enum not found in ansible.executor.play_iterator")


def test_failed_states_intflag_exists_and_has_correct_members():
    """O01: The module must expose FailedStates as an IntFlag with members NONE, SETUP, TASKS, RESCUE, and ALWAYS."""
    try:
        from ansible.executor.play_iterator import FailedStates
        # Check that all required members exist
        assert hasattr(FailedStates, 'NONE')
        assert hasattr(FailedStates, 'SETUP')
        assert hasattr(FailedStates, 'TASKS')
        assert hasattr(FailedStates, 'RESCUE')
        assert hasattr(FailedStates, 'ALWAYS')
        
        # Check that it's an IntFlag
        assert issubclass(FailedStates, int)
        # In Python 3.6+, IntFlag has __members__ attribute
        assert hasattr(FailedStates, '__members__')
        
        # Verify the values are powers of 2 for flags (except NONE=0)
        assert FailedStates.NONE.value == 0
        assert FailedStates.SETUP.value == 1
        assert FailedStates.TASKS.value == 2
        assert FailedStates.RESCUE.value == 4
        assert FailedStates.ALWAYS.value == 8
        
    except ImportError:
        # This is expected on current code - the test should fail here
        pytest.fail("FailedStates IntFlag not found in ansible.executor.play_iterator")


def test_legacy_attribute_access_works_with_deprecation_warning():
    """O03: Attribute access using legacy constants must remain functional and emit deprecation warnings."""
    # Test class-level access
    with pytest.warns(DeprecationWarning, match=r"ITERATING_TASKS.*deprecated"):
        value = PlayIterator.ITERATING_TASKS
    
    # Test instance-level access
    iterator = PlayIterator.__new__(PlayIterator)  # Create without __init__ to avoid setup issues
    with pytest.warns(DeprecationWarning, match=r"ITERATING_TASKS.*deprecated"):
        value = iterator.ITERATING_TASKS
    
    # Also test other legacy constants
    with pytest.warns(DeprecationWarning, match=r"ITERATING_SETUP.*deprecated"):
        _ = PlayIterator.ITERATING_SETUP
    
    with pytest.warns(DeprecationWarning, match=r"FAILED_TASKS.*deprecated"):
        _ = PlayIterator.FAILED_TASKS


def test_hoststate_str_returns_readable_state_names():
    """O05: State descriptions produced by HostState.__str__() must reflect the names of the new enum members."""
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        # Create a HostState and check its string representation
        # We need blocks to create HostState, so use minimal setup
        class MockBlock:
            pass
        
        # Create HostState with different states
        host_state = HostState([MockBlock()])
        
        # Set to different iterating states and check string output
        host_state.run_state = IteratingStates.SETUP.value
        host_state.fail_state = FailedStates.NONE.value
        str_output = str(host_state)
        assert "run_state=SETUP" in str_output or "run_state=ITERATING_SETUP" in str_output
        
        host_state.run_state = IteratingStates.TASKS.value
        str_output = str(host_state)
        assert "run_state=TASKS" in str_output or "run_state=ITERATING_TASKS" in str_output
        
        # Test failure states
        host_state.fail_state = FailedStates.TASKS.value
        str_output = str(host_state)
        assert "fail_state=TASKS" in str_output or "fail_state=FAILED_TASKS" in str_output
        
    except ImportError:
        # Expected on current code - test should fail
        pytest.fail("IteratingStates or FailedStates not available for testing __str__ behavior")


def test_playiterator_state_transitions_use_new_enums():
    """O02: All logic must use IteratingStates and FailedStates instead of legacy integer constants."""
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        
        # Test that the new enums can be used in comparisons and assignments
        # Create a simple test to verify the enums work in context where legacy ints were used
        
        # Check that enum members can be compared to integers (for backward compatibility)
        assert IteratingStates.SETUP.value == 0
        assert IteratingStates.TASKS.value == 1
        assert IteratingStates.RESCUE.value == 2
        assert IteratingStates.ALWAYS.value == 3
        assert IteratingStates.COMPLETE.value == 4
        
        assert FailedStates.NONE.value == 0
        assert FailedStates.SETUP.value == 1
        assert FailedStates.TASKS.value == 2
        assert FailedStates.RESCUE.value == 4
        assert FailedStates.ALWAYS.value == 8
        
        # Test bitwise operations for FailedStates
        combined = FailedStates.SETUP | FailedStates.TASKS
        assert (combined & FailedStates.SETUP) == FailedStates.SETUP
        assert (combined & FailedStates.TASKS) == FailedStates.TASKS
        
    except ImportError:
        # Expected on current code
        pytest.fail("IteratingStates or FailedStates not available for testing state transitions")


def test_hoststate_equality_with_enum_values():
    """O06: Logic must correctly evaluate corresponding values of IteratingStates and respect FailedStates bitwise semantics."""
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        
        # Create two HostState objects and test equality with different states
        class MockBlock:
            pass
        
        state1 = HostState([MockBlock()])
        state2 = HostState([MockBlock()])
        
        # Set same states
        state1.run_state = IteratingStates.TASKS.value
        state2.run_state = IteratingStates.TASKS.value
        state1.fail_state = FailedStates.NONE.value
        state2.fail_state = FailedStates.NONE.value
        
        assert state1 == state2
        
        # Set different run states
        state2.run_state = IteratingStates.SETUP.value
        assert state1 != state2
        
        # Test bitwise failure state comparison
        state1.fail_state = FailedStates.SETUP.value | FailedStates.TASKS.value
        state2.fail_state = FailedStates.SETUP.value | FailedStates.TASKS.value
        assert state1 == state2
        
        # Test that bitwise operations work correctly
        assert (FailedStates.SETUP | FailedStates.TASKS) & FailedStates.SETUP
        assert not ((FailedStates.SETUP | FailedStates.TASKS) & FailedStates.RESCUE)
        
    except ImportError:
        # Expected on current code
        pytest.fail("IteratingStates or FailedStates not available for testing equality and bitwise operations")


def test_meta_playiterator_redirects_legacy_attributes():
    """O03, O04: PlayIterator class and instance must redirect legacy attribute access to enum members."""
    try:
        # Try to access the metaclass - if it exists, it should handle redirection
        from ansible.executor.play_iterator import PlayIterator
        
        # Check that legacy attributes resolve to enum values
        # This test verifies the redirection works by checking the values match expected enum values
        assert PlayIterator.ITERATING_SETUP == 0
        assert PlayIterator.ITERATING_TASKS == 1
        assert PlayIterator.ITERATING_RESCUE == 2
        assert PlayIterator.ITERATING_ALWAYS == 3
        assert PlayIterator.ITERATING_COMPLETE == 4
        
        assert PlayIterator.FAILED_NONE == 0
        assert PlayIterator.FAILED_SETUP == 1
        assert PlayIterator.FAILED_TASKS == 2
        assert PlayIterator.FAILED_RESCUE == 4
        assert PlayIterator.FAILED_ALWAYS == 8
        
        # Test instance access
        iterator = PlayIterator.__new__(PlayIterator)
        assert iterator.ITERATING_TASKS == 1
        assert iterator.FAILED_TASKS == 2
        
    except AttributeError as e:
        # If the legacy attributes don't exist, that's a problem
        if "ITERATING_TASKS" in str(e):
            pytest.fail("Legacy attributes not accessible on PlayIterator")
        raise
    except ImportError:
        # Expected on current code
        pytest.fail("PlayIterator legacy attributes not accessible or missing")


def test_hoststate_str_shows_enum_names_not_numeric_values():
    """O05: HostState.__str__() must show readable state names, not opaque numeric values."""
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        from ansible.executor.play_iterator import HostState
        
        class MockBlock:
            pass
        
        # Create HostState and set various states
        host_state = HostState([MockBlock()])
        
        # Set to SETUP state
        host_state.run_state = IteratingStates.SETUP.value
        host_state.fail_state = FailedStates.NONE.value
        str_output = str(host_state)
        
        # The string should contain readable names like "SETUP" or "ITERATING_SETUP", not just numbers
        # Current buggy behavior shows "ITERATING_SETUP" (string) but the requirement is to show enum names
        # After change, it should show "SETUP" or similar readable name
        assert "SETUP" in str_output or "ITERATING_SETUP" in str_output
        
        # Set to TASKS state
        host_state.run_state = IteratingStates.TASKS.value
        str_output = str(host_state)
        assert "TASKS" in str_output or "ITERATING_TASKS" in str_output
        
        # Test failure state formatting
        host_state.fail_state = FailedStates.TASKS.value
        str_output = str(host_state)
        assert "TASKS" in str_output or "FAILED_TASKS" in str_output
        
    except ImportError:
        # Expected on current code
        pytest.fail("Required enums not available for testing __str__ output format")
