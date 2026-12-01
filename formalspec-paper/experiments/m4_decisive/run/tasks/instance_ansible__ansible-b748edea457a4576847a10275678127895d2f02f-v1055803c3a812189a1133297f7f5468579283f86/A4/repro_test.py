# -*- coding: utf-8 -*-
# (c) 2023 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest
import sys

from ansible.module_utils._text import to_bytes, to_text
from ansible.module_utils.six import PY2, PY3, string_types, binary_type
from ansible.module_utils.common._collections_compat import Mapping, Sequence
from ansible.errors import AnsibleActionFail


def test_prepare_multipart_exists():
    """O01: The function `prepare_multipart` should be present in `lib/ansible/module_utils/urls.py`"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        assert callable(prepare_multipart)
    except ImportError:
        pytest.fail("prepare_multipart function not found in ansible.module_utils.urls")


def test_prepare_multipart_basic_text_fields():
    """O01: `prepare_multipart` should generate multipart/form-data bodies and Content-Type headers from dictionaries with text fields"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    fields = {
        'field1': 'value1',
        'field2': 'value2'
    }
    
    content_type, body = prepare_multipart(fields)
    
    # Should return tuple of (content_type, body)
    assert isinstance(content_type, string_types)
    assert isinstance(body, binary_type)
    assert content_type.startswith('multipart/form-data; boundary=')
    assert b'--' in body
    assert b'Content-Disposition: form-data; name="field1"' in body
    assert b'value1' in body
    assert b'Content-Disposition: form-data; name="field2"' in body
    assert b'value2' in body


def test_prepare_multipart_file_field():
    """O01: `prepare_multipart` should support file fields with filename and content"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    fields = {
        'file': {
            'filename': 'test.txt',
            'content': b'file content',
            'mime_type': 'text/plain'
        }
    }
    
    content_type, body = prepare_multipart(fields)
    
    assert isinstance(content_type, string_types)
    assert isinstance(body, binary_type)
    assert content_type.startswith('multipart/form-data; boundary=')
    assert b'Content-Disposition: form-data; name="file"; filename="test.txt"' in body
    assert b'Content-Type: text/plain' in body
    assert b'file content' in body


def test_prepare_multipart_filename_only():
    """O01: `prepare_multipart` should handle fields with only filename (file reading logic will be tested elsewhere, but structure should be correct)"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with just filename - the function should accept this structure
    # Even if file reading fails in real usage, the structure validation should pass
    fields = {
        'file': {
            'filename': 'test.txt'
        }
    }
    
    content_type, body = prepare_multipart(fields)
    
    assert isinstance(content_type, string_types)
    assert isinstance(body, binary_type)
    assert content_type.startswith('multipart/form-data; boundary=')
    assert b'Content-Disposition: form-data; name="file"; filename="test.txt"' in body
    # Should default to application/octet-stream when mime_type not specified
    assert b'Content-Type: application/octet-stream' in body


def test_prepare_multipart_fields_not_mapping():
    """O01: `prepare_multipart` should raise TypeError when fields is not a Mapping"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with list instead of dict
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(['field1', 'field2'])
    assert "fields must be a mapping" in str(excinfo.value)

    # Test with string
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart("not a mapping")
    assert "fields must be a mapping" in str(excinfo.value)

    # Test with None
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(None)
    assert "fields must be a mapping" in str(excinfo.value)


def test_prepare_multipart_invalid_field_value_type():
    """O01: `prepare_multipart` should raise TypeError when field values are not string, bytes, or Mapping"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with integer value
    fields = {'field1': 123}
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields)
    assert "field values must be strings, bytes, or mappings" in str(excinfo.value)

    # Test with float value
    fields = {'field1': 3.14}
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields)
    assert "field values must be strings, bytes, or mappings" in str(excinfo.value)

    # Test with list value
    fields = {'field1': [1, 2, 3]}
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields)
    assert "field values must be strings, bytes, or mappings" in str(excinfo.value)


def test_prepare_multipart_mapping_missing_filename_and_content():
    """O01: `prepare_multipart` should raise ValueError when Mapping field has neither filename nor content"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Field mapping with neither filename nor content
    fields = {
        'field1': {}
    }
    with pytest.raises(ValueError) as excinfo:
        prepare_multipart(fields)
    assert "must contain at least a 'filename' or a 'content' key" in str(excinfo.value)

    # Field mapping with only invalid keys
    fields = {
        'field1': {'invalid_key': 'value'}
    }
    with pytest.raises(ValueError) as excinfo:
        prepare_multipart(fields)
    assert "must contain at least a 'filename' or a 'content' key" in str(excinfo.value)


def test_prepare_multipart_mime_type_fallback():
    """O01: `prepare_multipart` should default to application/octet-stream when MIME type cannot be determined"""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with filename that has no extension or unknown extension
    fields = {
        'file': {
            'filename': 'unknown',
            'content': b'test content'
        }
    }
    
    content_type, body = prepare_multipart(fields)
    
    # Should use fallback mime type
    assert b'Content-Type: application/octet-stream' in body

    # Test with empty filename
    fields = {
        'file': {
            'filename': '',
            'content': b'test content'
        }
    }
    
    content_type, body = prepare_multipart(fields)
    
    assert b'Content-Type: application/octet-stream' in body
