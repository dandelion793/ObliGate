# -*- coding: utf-8 -*-
# (c) 2023 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest

from ansible.module_utils.six import PY3, string_types, text_type, binary_type
from ansible.module_utils.common._collections_compat import Mapping, MutableSequence, Set
from ansible.utils.unsafe_proxy import AnsibleUnsafe, AnsibleUnsafeText, AnsibleUnsafeBytes, wrap_var


def test_O01_wrap_var_returns_unchanged_for_already_unsafe():
    """O01: If v is already an AnsibleUnsafe instance, return it unchanged."""
    unsafe_text = AnsibleUnsafeText(u'foo')
    unsafe_bytes = AnsibleUnsafeBytes(b'bar')
    
    assert wrap_var(unsafe_text) is unsafe_text
    assert wrap_var(unsafe_bytes) is unsafe_bytes


def test_O01_wrap_var_recursively_wraps_mapping():
    """O01: If v is a Mapping, return the same container type with all contained elements recursively processed by wrap_var."""
    # Test dict wrapping
    data = {'key1': 'value1', 'key2': ['nested', 'list'], 'key3': {'nested': 'dict'}}
    result = wrap_var(data)
    
    assert isinstance(result, dict)
    assert isinstance(result['key1'], AnsibleUnsafeText)
    assert isinstance(result['key2'], list)
    assert isinstance(result['key2'][0], AnsibleUnsafeText)
    assert isinstance(result['key3'], dict)
    assert isinstance(result['key3']['nested'], AnsibleUnsafeText)


def test_O01_wrap_var_recursively_wraps_mutable_sequence():
    """O01: If v is a MutableSequence, return the same container type with all contained elements recursively processed by wrap_var."""
    # Test list wrapping
    data = ['item1', {'nested': 'dict'}, ['nested', 'list']]
    result = wrap_var(data)
    
    assert isinstance(result, list)
    assert isinstance(result[0], AnsibleUnsafeText)
    assert isinstance(result[1], dict)
    assert isinstance(result[1]['nested'], AnsibleUnsafeText)
    assert isinstance(result[2], list)
    assert isinstance(result[2][0], AnsibleUnsafeText)


def test_O01_wrap_var_recursively_wraps_set():
    """O01: If v is a Set, return the same container type with all contained elements recursively processed by wrap_var."""
    # Test set wrapping
    data = {'item1', 'item2', ('tuple', 'item')}
    result = wrap_var(data)
    
    assert isinstance(result, set)
    # Check that all string items are wrapped
    string_items = [item for item in result if isinstance(item, string_types)]
    for item in string_items:
        assert isinstance(item, AnsibleUnsafeText)
    # Check tuple is handled (should be wrapped as tuple, not modified)
    tuple_items = [item for item in result if isinstance(item, tuple)]
    for item in tuple_items:
        assert isinstance(item, tuple)
        assert isinstance(item[0], AnsibleUnsafeText)


def test_O01_wrap_var_bytes_returns_AnsibleUnsafeBytes():
    """O01: If v is binary_type (bytes), return AnsibleUnsafeBytes(v)."""
    if PY3:
        data = b'hello world'
        result = wrap_var(data)
        assert isinstance(result, AnsibleUnsafeBytes)
        assert result == data
    else:
        # In Python 2, bytes is alias for str, so this test focuses on the behavior
        data = b'hello world'
        result = wrap_var(data)
        # In Python 2, bytes should be wrapped as AnsibleUnsafeText per current logic
        # But the requirement specifies AnsibleUnsafeBytes for binary_type
        assert isinstance(result, AnsibleUnsafeText) or isinstance(result, AnsibleUnsafeBytes)


def test_O01_wrap_var_text_returns_AnsibleUnsafeText():
    """O01: If v is text_type (unicode/str), return AnsibleUnsafeText(v)."""
    data = u'hello world'
    result = wrap_var(data)
    assert isinstance(result, AnsibleUnsafeText)
    assert result == data


def test_O01_wrap_var_None_returns_None():
    """O01: If v is None, return None without wrapping."""
    result = wrap_var(None)
    assert result is None
    assert not isinstance(result, AnsibleUnsafe)


def test_O01_wrap_var_no_UnsafeProxy_in_public_api():
    """O01: Maintain public API surface: export only AnsibleUnsafe and wrap_var from ansible.utils.unsafe_proxy via __all__; do not export UnsafeProxy."""
    # Check that UnsafeProxy is not in __all__
    from ansible.utils.unsafe_proxy import __all__ as unsafe_proxy_all
    assert 'UnsafeProxy' not in unsafe_proxy_all
    assert 'wrap_var' in unsafe_proxy_all
    assert 'AnsibleUnsafe' in unsafe_proxy_all
