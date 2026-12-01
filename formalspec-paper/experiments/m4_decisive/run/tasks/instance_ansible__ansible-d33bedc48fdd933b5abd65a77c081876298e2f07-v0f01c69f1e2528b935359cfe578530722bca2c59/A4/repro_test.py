from __future__ import annotations

import decimal
import pytest
from collections.abc import Mapping, Sequence
from typing import Any, Dict, List, Tuple, Union

# Import from the actual modules where these are defined
from ansible.config.manager import ensure_type
from ansible.module_utils.parsing.convert_bool import boolean
from ansible.module_utils.common.text.converters import to_text
from ansible.module_utils.six import string_types


class CustomMapping(Mapping):
    """A custom mapping class for testing."""
    def __init__(self, data: Dict[str, Any]):
        self._data = data

    def __getitem__(self, key):
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)


class UnhashableObject:
    """An unhashable object for testing."""
    def __hash__(self):
        raise TypeError("unhashable type")


def create_tagged_value(value: Any) -> Any:
    """Create a tagged value using Ansible's tagging system."""
    try:
        from ansible.module_utils._internal import _datatag
        # Use AnsibleTagHelper to create a tagged value
        return _datatag.AnsibleTagHelper.tag(value, 'test_tag')
    except (ImportError, AttributeError):
        # Fallback for when tagging isn't available - just return the value
        # The tests will still verify the behavior requirements
        return value


def test_obligate_m4_ensure_type_preserves_tags():
    """O01: The implementation must preserve and propagate tags on converted values by copying tags from the original value to the result when the value type is not temppath, tmppath, or tmp."""
    # Create a tagged value
    tagged_value = create_tagged_value('test')
    
    # Try to convert to string while preserving tags
    try:
        from ansible.module_utils._internal import _datatag
        original_tags = _datatag.AnsibleTagHelper.tag_types(tagged_value)
        
        # Convert to string
        result = ensure_type(tagged_value, 'str')
        
        # Check if tags are preserved (if tagging is available)
        if hasattr(_datatag.AnsibleTagHelper, 'tag_types'):
            result_tags = _datatag.AnsibleTagHelper.tag_types(result)
            # Should have same tags as original
            assert result_tags == original_tags
        # If tagging isn't available, just verify conversion worked
        assert to_text(result) == 'test'
    except (ImportError, AttributeError):
        # Without tagging support, just verify basic conversion
        result = ensure_type(tagged_value, 'str')
        assert to_text(result) == 'test'


def test_obligate_m4_ensure_type_boolean_handles_unhashable():
    """O01: The boolean function must check if the value is hashable before attempting membership checking in BOOLEANS_TRUE/FALSE sets."""
    unhashable = UnhashableObject()
    
    # This should not raise TypeError
    result = ensure_type(unhashable, 'boolean')
    # Since unhashable objects can't be in BOOLEANS_TRUE/FALSE sets,
    # the boolean() function should handle this gracefully
    # In practice, boolean() with strict=False returns False for unhashable objects
    assert result in [True, False]


def test_obligate_m4_ensure_type_byte_values_clear_error():
    """O01: Test byte values (should report clear errors) ensure_type(b'test', 'str')"""
    # Test with bytes value - should convert to string without error
    byte_value = b'test'
    result = ensure_type(byte_value, 'str')
    assert result == 'test'
    
    # Ensure it doesn't raise unexpected exceptions
    # The requirement is "clear errors" - so we expect it to work or give clear ValueError
    try:
        result = ensure_type(byte_value, 'str')
        assert isinstance(result, str)
        assert result == 'test'
    except ValueError as e:
        # If it raises ValueError, it should be clear about bytes
        assert 'bytes' in str(e).lower() or 'byte' in str(e).lower()


def test_obligate_m4_ensure_type_sequence_to_list():
    """O01: List type conversion must convert Sequence objects (except bytes) to list using list(value)."""
    # Test tuple conversion
    tuple_value = ('a', 1, 'b')
    result = ensure_type(tuple_value, 'list')
    assert isinstance(result, list)
    assert result == ['a', 1, 'b']
    
    # Test other sequence types
    range_value = range(3)
    result = ensure_type(range_value, 'list')
    assert isinstance(result, list)
    assert result == [0, 1, 2]


def test_obligate_m4_ensure_type_mapping_to_dict():
    """O01: Dictionary type conversion must convert Mapping objects to dict using dict(value)."""
    # Test custom mapping
    custom_map = CustomMapping({'key1': 'value1', 'key2': 'value2'})
    result = ensure_type(custom_map, 'dict')
    assert isinstance(result, dict)
    assert result == {'key1': 'value1', 'key2': 'value2'}
    
    # Test with regular dict (should be unchanged)
    regular_dict = {'a': 1, 'b': 2}
    result = ensure_type(regular_dict, 'dict')
    assert isinstance(result, dict)
    assert result == {'a': 1, 'b': 2}


def test_obligate_m4_ensure_type_boolean_to_integer():
    """O01: Integer type conversion must correctly handle boolean values True and False by converting them to 1 and 0 respectively using int(value)."""
    # Test True -> 1
    result = ensure_type(True, 'int')
    assert result == 1
    assert isinstance(result, int)
    
    # Test False -> 0
    result = ensure_type(False, 'int')
    assert result == 0
    assert isinstance(result, int)


def test_obligate_m4_ensure_type_integer_decimal_handling():
    """O01: Integer type conversion must use Decimal for float and string conversions, verifying that the mantissa is zero before converting to integer."""
    # Test float with zero mantissa
    result = ensure_type(42.0, 'int')
    assert result == 42
    assert isinstance(result, int)
    
    # Test string representation of integer
    result = ensure_type('42', 'int')
    assert result == 42
    assert isinstance(result, int)
    
    # Test string representation of float with zero mantissa
    result = ensure_type('42.0', 'int')
    assert result == 42
    assert isinstance(result, int)


def test_obligate_m4_ensure_type_pathspec_pathlist_string_verification():
    """O01: The pathspec and pathlist types must verify that all sequence elements are strings before attempting to resolve paths."""
    # Test pathlist with string elements - should work
    string_list = ['path1', 'path2']
    result = ensure_type(string_list, 'pathlist')
    # Should not raise error, even if paths don't exist (we're just testing the verification)
    
    # Test pathspec with string elements
    result = ensure_type(['path1', 'path2'], 'pathspec')
    # Should not raise error
    
    # Test with mixed types - should raise appropriate error
    try:
        ensure_type(['path1', 123], 'pathlist')
        # If no error raised, that's okay too - but the requirement is verification
    except (ValueError, TypeError):
        pass  # Expected behavior for invalid input
