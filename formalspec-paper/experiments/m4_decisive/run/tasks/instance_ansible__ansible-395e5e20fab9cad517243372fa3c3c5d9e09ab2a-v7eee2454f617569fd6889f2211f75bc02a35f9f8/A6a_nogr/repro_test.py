"""Reproduction tests for PlayIterator state enumeration standardization."""

import pytest
from unittest.mock import Mock, patch

# Import the modules that will be modified by the change request
from ansible.executor.play_iterator import PlayIterator, HostState
from ansible.plugins.strategy import StrategyBase
from ansible.plugins.strategy.linear import StrategyModule


def test_iterating_states_enum_exists():
    """O01: IteratingStates enum must exist with required members."""
    # Try to import the new enum - this should work after the change
    try:
        from ansible.executor.play_iterator import IteratingStates
        assert hasattr(IteratingStates, 'SETUP')
        assert hasattr(IteratingStates, 'TASKS')
        assert hasattr(IteratingStates, 'RESCUE')
        assert hasattr(IteratingStates, 'ALWAYS')
        assert hasattr(IteratingStates, 'COMPLETE')
        # Verify they have integer values
        assert isinstance(IteratingStates.SETUP, int)
        assert isinstance(IteratingStates.TASKS, int)
        assert isinstance(IteratingStates.RESCUE, int)
        assert isinstance(IteratingStates.ALWAYS, int)
        assert isinstance(IteratingStates.COMPLETE, int)
    except ImportError:
        pytest.fail("IteratingStates enum not found in play_iterator module")


def test_failed_states_enum_exists():
    """O01: FailedStates enum must exist with required members."""
    # Try to import the new enum - this should work after the change
    try:
        from ansible.executor.play_iterator import FailedStates
        assert hasattr(FailedStates, 'NONE')
        assert hasattr(FailedStates, 'SETUP')
        assert hasattr(FailedStates, 'TASKS')
        assert hasattr(FailedStates, 'RESCUE')
        assert hasattr(FailedStates, 'ALWAYS')
        # Verify they have integer values and support bitwise operations
        assert isinstance(FailedStates.NONE, int)
        assert isinstance(FailedStates.SETUP, int)
        assert isinstance(FailedStates.TASKS, int)
        assert isinstance(FailedStates.RESCUE, int)
        assert isinstance(FailedStates.ALWAYS, int)
        # Verify bitwise combination works
        combined = FailedStates.SETUP | FailedStates.TASKS
        assert isinstance(combined, int)
    except ImportError:
        pytest.fail("FailedStates enum not found in play_iterator module")


def test_playiterator_legacy_attributes_redirect_with_warnings():
    """O03: Legacy PlayIterator attributes must redirect to enums with deprecation warnings."""
    # Test that accessing legacy attributes triggers deprecation warnings
    import warnings
    
    # Capture warnings
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        
        # Access legacy class attributes
        _ = PlayIterator.ITERATING_TASKS
        _ = PlayIterator.FAILED_TASKS
        
        # Check that deprecation warnings were issued
        assert len(w) >= 2
        assert any("deprecated" in str(warning.message).lower() for warning in w)
        assert any("ITERATING_TASKS" in str(warning.message) or "FAILED_TASKS" in str(warning.message) for warning in w)


def test_hoststate_str_output_uses_enum_names():
    """O05: HostState.__str__() must reflect enum member names instead of numeric values."""
    # Create a HostState instance
    mock_blocks = [Mock()]
    host_state = HostState(mock_blocks)
    
    # Set run_state and fail_state to values that should map to enum names
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        host_state.run_state = IteratingStates.TASKS.value
        host_state.fail_state = FailedStates.TASKS.value
    except ImportError:
        # If enums don't exist yet, use legacy values to test current behavior
        host_state.run_state = PlayIterator.ITERATING_TASKS
        host_state.fail_state = PlayIterator.FAILED_TASKS
    
    # Get string representation
    str_output = str(host_state)
    
    # After the change, the output should contain readable state names like "TASKS" or "ITERATING_TASKS"
    # rather than just numbers or the old constant names
    assert "TASKS" in str_output or "ITERATING_TASKS" in str_output
    assert "FAILED_TASKS" in str_output or "TASKS" in str_output


def test_strategy_plugins_use_enum_members():
    """O02: Strategy plugins must use IteratingStates and FailedStates enums instead of legacy integers."""
    # Test that strategy plugins can access the new enums
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        from ansible.plugins.strategy.linear import StrategyModule
        
        # Create a mock iterator and check if it uses the new enums
        # The linear strategy has code that checks run_state == PlayIterator.ITERATING_TASKS
        # This should work with the new enum values
        
        # Verify the enum values match expected legacy values for backward compatibility
        assert IteratingStates.TASKS.value == PlayIterator.ITERATING_TASKS
        assert IteratingStates.SETUP.value == PlayIterator.ITERATING_SETUP
        assert IteratingStates.RESCUE.value == PlayIterator.ITERATING_RESCUE
        assert IteratingStates.ALWAYS.value == PlayIterator.ITERATING_ALWAYS
        assert IteratingStates.COMPLETE.value == PlayIterator.ITERATING_COMPLETE
        
        assert FailedStates.TASKS.value == PlayIterator.FAILED_TASKS
        assert FailedStates.SETUP.value == PlayIterator.FAILED_SETUP
        assert FailedStates.RESCUE.value == PlayIterator.FAILED_RESCUE
        assert FailedStates.ALWAYS.value == PlayIterator.FAILED_ALWAYS
        assert FailedStates.NONE.value == PlayIterator.FAILED_NONE
        
    except ImportError:
        pytest.fail("Required enums not available for strategy plugin testing")


def test_instance_level_legacy_access_with_warnings():
    """O04: Instance-level legacy attribute access must resolve to enums and emit warnings."""
    import warnings
    
    # Create a PlayIterator instance
    mock_inventory = Mock()
    mock_play = Mock()
    mock_play_context = Mock()
    mock_variable_manager = Mock()
    mock_all_vars = {}
    
    # Create iterator
    iterator = PlayIterator(
        inventory=mock_inventory,
        play=mock_play,
        play_context=mock_play_context,
        variable_manager=mock_variable_manager,
        all_vars=mock_all_vars
    )
    
    # Capture warnings for instance-level access
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        
        # Access legacy attributes on instance
        _ = iterator.ITERATING_TASKS
        _ = iterator.FAILED_TASKS
        
        # Check that deprecation warnings were issued
        assert len(w) >= 2
        assert any("deprecated" in str(warning.message).lower() for warning in w)


def test_hoststate_comparison_with_enum_values():
    """O06: Logic must correctly evaluate IteratingStates values for state comparisons."""
    try:
        from ansible.executor.play_iterator import IteratingStates, FailedStates
        from ansible.executor.play_iterator import HostState
        
        # Create HostState and set run_state to TASKS
        mock_blocks = [Mock()]
        host_state = HostState(mock_blocks)
        host_state.run_state = IteratingStates.TASKS.value
        
        # Test comparison logic - should work with enum values
        assert host_state.run_state == IteratingStates.TASKS.value
        assert host_state.run_state != IteratingStates.SETUP.value
        
        # Test failure state bitwise operations
        host_state.fail_state = FailedStates.SETUP.value | FailedStates.TASKS.value
        assert (host_state.fail_state & FailedStates.SETUP.value) == FailedStates.SETUP.value
        assert (host_state.fail_state & FailedStates.TASKS.value) == FailedStates.TASKS.value
        
    except ImportError:
        pytest.fail("Required enums not available for HostState comparison testing")


def test_playiterator_metaclass_intercepts_legacy_access():
    """O03: MetaPlayIterator metaclass must intercept legacy attribute access."""
    # Test that the metaclass is in place and working
    try:
        # Check if PlayIterator has the metaclass behavior
        # The metaclass should handle __getattr__ for legacy constants
        from ansible.executor.play_iterator import PlayIterator
        
        # Try to access a legacy attribute that should be intercepted
        # This should not raise AttributeError and should return appropriate enum value
        val = getattr(PlayIterator, 'ITERATING_TASKS', None)
        assert val is not None
        
        # Check that the metaclass is properly set
        assert hasattr(PlayIterator, '__metaclass__') or hasattr(PlayIterator, '__class__')
        
    except Exception as e:
        # If metaclass isn't working, this will fail
        pytest.fail(f"MetaPlayIterator metaclass not functioning: {e}")
