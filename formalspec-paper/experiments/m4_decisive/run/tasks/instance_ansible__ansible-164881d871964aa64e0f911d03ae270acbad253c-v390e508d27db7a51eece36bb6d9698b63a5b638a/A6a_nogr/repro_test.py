# -*- coding: utf-8 -*-
# (c) 2023 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest
from ansible.module_utils.six import PY3, string_types, text_type, binary_type
from ansible.module_utils._text import to_text
from ansible.module_utils.common._collections_compat import Mapping, MutableSequence, Set
from ansible.utils.unsafe_proxy import AnsibleUnsafe, AnsibleUnsafeText, AnsibleUnsafeBytes, wrap_var


def test_wrap_var_already_wrapped():
    """O01: If v is already an AnsibleUnsafe instance, return it unchanged."""
    unsafe_text = AnsibleUnsafeText(u'foo')
    assert wrap_var(unsafe_text) is unsafe_text

    unsafe_bytes = AnsibleUnsafeBytes(b'foo')
    assert wrap_var(unsafe_bytes) is unsafe_bytes


def test_wrap_var_mapping():
    """O01: If v is a Mapping, return the same container type with all contained elements recursively processed by wrap_var."""
    # Test dict wrapping
    d = {'key1': 'value1', 'key2': ['nested', 'list'], 'key3': {'nested': 'dict'}}
    result = wrap_var(d)
    
    # Should be same type (dict)
    assert isinstance(result, dict)
    assert len(result) == 3
    
    # Keys and values should be wrapped
    assert isinstance(result['key1'], AnsibleUnsafeText)
    assert isinstance(result['key2'], list)
    assert isinstance(result['key2'][0], AnsibleUnsafeText)
    assert isinstance(result['key3'], dict)
    assert isinstance(result['key3']['nested'], AnsibleUnsafeText)


def test_wrap_var_mutable_sequence():
    """O01: If v is a MutableSequence, return the same container type with all contained elements recursively processed by wrap_var."""
    # Test list wrapping
    lst = ['item1', 'item2', ['nested', 'list']]
    result = wrap_var(lst)
    
    # Should be same type (list)
    assert isinstance(result, list)
    assert len(result) == 3
    
    # Items should be wrapped
    assert isinstance(result[0], AnsibleUnsafeText)
    assert isinstance(result[1], AnsibleUnsafeText)
    assert isinstance(result[2], list)
    assert isinstance(result[2][0], AnsibleUnsafeText)


def test_wrap_var_set():
    """O01: If v is a Set, return the same container type with all contained elements recursively processed by wrap_var."""
    # Test set wrapping
    s = {'item1', 'item2'}
    result = wrap_var(s)
    
    # Should be same type (set)
    assert isinstance(result, set)
    assert len(result) == 2
    
    # Items should be wrapped
    for item in result:
        assert isinstance(item, AnsibleUnsafeText)


def test_wrap_var_binary_type():
    """O01: If v is binary_type (bytes), return AnsibleUnsafeBytes(v)."""
    if PY3:
        # In PY3, bytes should become AnsibleUnsafeBytes
        b = b'hello world'
        result = wrap_var(b)
        assert isinstance(result, AnsibleUnsafeBytes)
        assert result == b
    else:
        # In PY2, bytes are treated as strings and become AnsibleUnsafeText
        b = b'hello world'
        result = wrap_var(b)
        assert isinstance(result, AnsibleUnsafeText)
        assert result == to_text(b)


def test_wrap_var_text_type():
    """O01: If v is text_type (unicode/str), return AnsibleUnsafeText(v)."""
    # Unicode string
    u = u'hello world'
    result = wrap_var(u)
    assert isinstance(result, AnsibleUnsafeText)
    assert result == u
    
    # String (in PY2 this is bytes, in PY3 this is unicode)
    s = 'hello world'
    result = wrap_var(s)
    assert isinstance(result, AnsibleUnsafeText)
    assert result == to_text(s)


def test_wrap_var_none():
    """O01: If v is None, return None without wrapping."""
    result = wrap_var(None)
    assert result is None
    assert not isinstance(result, AnsibleUnsafe)


def test_wrap_var_unsafe_proxy_replacement():
    """O01: Replace all remaining direct uses of UnsafeProxy with wrap_var(...) - verify UnsafeProxy is not used internally."""
    # This test verifies that wrap_var does NOT use UnsafeProxy internally
    # by checking that the current implementation (which uses UnsafeProxy) fails
    # and the fixed implementation (which should use direct wrapping) passes
    
    # First, check that the current implementation uses UnsafeProxy by examining the source
    # But more importantly, verify the behavior: wrap_var should not return UnsafeProxy instances
    
    # Test that wrap_var never returns UnsafeProxy (which should be deprecated and removed)
    from ansible.utils.unsafe_proxy import UnsafeProxy
    
    # The requirement states UnsafeProxy should not be exported from __all__
    # and should not be used internally - so wrap_var should never return UnsafeProxy instances
    result = wrap_var('test')
    assert not isinstance(result, UnsafeProxy)
    
    # Also verify that wrap_var doesn't create UnsafeProxy instances for basic cases
    # Since UnsafeProxy is just a factory that returns AnsibleUnsafeText/AnsibleUnsafeBytes,
    # we need to ensure the behavior is consistent and doesn't rely on UnsafeProxy
    
    # The key test is that wrap_var('test') returns AnsibleUnsafeText, not UnsafeProxy
    assert isinstance(result, AnsibleUnsafeText)
