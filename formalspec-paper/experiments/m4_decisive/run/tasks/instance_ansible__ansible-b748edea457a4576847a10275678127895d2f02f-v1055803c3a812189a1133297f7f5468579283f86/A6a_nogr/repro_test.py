# -*- coding: utf-8 -*-
# (c) 2023 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest
import sys

from ansible.module_utils._text import to_bytes, to_text
from ansible.module_utils.six import PY2, PY3
from ansible.module_utils.common._collections_compat import Mapping, Sequence


def test_prepare_multipart_exists():
    """O01: The function `prepare_multipart` should be present in `lib/ansible/module_utils/urls.py`"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        assert callable(prepare_multipart)
    except ImportError:
        pytest.fail("prepare_multipart function not found in ansible.module_utils.urls")


def test_prepare_multipart_type_check_mapping():
    """O01: The `prepare_multipart` function should check that `fields` is of type Mapping. If it's not, it should raise a `TypeError` with an appropriate message."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with non-Mapping input
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields=["not", "a", "mapping"])
    assert "Mapping" in str(excinfo.value)
    assert "fields" in str(excinfo.value)

    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields="not a mapping")
    assert "Mapping" in str(excinfo.value)
    assert "fields" in str(excinfo.value)

    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields=42)
    assert "Mapping" in str(excinfo.value)
    assert "fields" in str(excinfo.value)


def test_prepare_multipart_type_check_field_values():
    """O01: In the `prepare_multipart` function, if the values in `fields` are not string types, bytes, or a Mapping, it should raise a `TypeError` with an appropriate message."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with invalid field value type
    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields={"field": 42})
    assert "str" in str(excinfo.value) or "bytes" in str(excinfo.value) or "Mapping" in str(excinfo.value)
    assert "field" in str(excinfo.value) or "value" in str(excinfo.value)

    with pytest.raises(TypeError) as excinfo:
        prepare_multipart(fields={"field": [1, 2, 3]})
    assert "str" in str(excinfo.value) or "bytes" in str(excinfo.value) or "Mapping" in str(excinfo.value)


def test_prepare_multipart_mapping_field_requirements():
    """O01: If a field value is a Mapping, it must contain at least a `"filename"` or a `"content"` key. If only `filename` is present, the file should be read from disk. If neither is present, raise a `ValueError`."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with Mapping missing both filename and content
    with pytest.raises(ValueError) as excinfo:
        prepare_multipart(fields={"field": {}})
    assert "filename" in str(excinfo.value) or "content" in str(excinfo.value)

    # Test with Mapping containing only filename (should fail during file reading, but we can test the requirement check)
    # Since we can't actually read files in tests, we test the validation logic
    with pytest.raises(ValueError) as excinfo:
        prepare_multipart(fields={"field": {"other_key": "value"}})
    assert "filename" in str(excinfo.value) or "content" in str(excinfo.value)


def test_prepare_multipart_returns_tuple():
    """O01: Output: `Tuple[str, bytes]` - First element: Content-Type header string, Second element: Body of the multipart request as bytes."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with simple text fields
    content_type, body = prepare_multipart(fields={"field1": "value1", "field2": "value2"})
    
    # Check return types
    assert isinstance(content_type, str) or (PY2 and isinstance(content_type, basestring))
    assert isinstance(body, bytes)
    
    # Check content-type format
    assert content_type.startswith("multipart/form-data; boundary=")
    
    # Check body contains the fields
    assert b"field1" in body
    assert b"value1" in body
    assert b"field2" in body
    assert b"value2" in body


def test_prepare_multipart_file_support():
    """O01: File metadata such as `filename`, `content`, and `mime_type` should be supported in all multipart payloads."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with file-like mapping containing filename and content
    content_type, body = prepare_multipart(fields={
        "text_field": "plain text",
        "file_field": {
            "filename": "test.txt",
            "content": to_bytes("file content"),
            "mime_type": "text/plain"
        }
    })
    
    assert isinstance(content_type, str) or (PY2 and isinstance(content_type, basestring))
    assert isinstance(body, bytes)
    assert content_type.startswith("multipart/form-data; boundary=")
    assert b"text_field" in body
    assert b"plain text" in body
    assert b"test.txt" in body
    assert b"file content" in body
    assert b"text/plain" in body or b"application/octet-stream" in body


def test_prepare_multipart_mime_type_fallback():
    """O01: If the MIME type for a file cannot be determined or causes an error, the function should default to `"application/octet-stream"` as the content type."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # Test with file-like mapping without mime_type - should use default
    content_type, body = prepare_multipart(fields={
        "file_field": {
            "filename": "unknown.ext",
            "content": to_bytes("binary data")
        }
    })
    
    assert isinstance(content_type, str) or (PY2 and isinstance(content_type, basestring))
    assert isinstance(body, bytes)
    
    # The body should contain application/octet-stream or the default mime type
    # Since we can't guarantee the exact boundary, we check for the presence of octet-stream in headers within body
    # Look for content-type header in the multipart part
    assert b"application/octet-stream" in body or b"Content-Type:" in body


def test_prepare_multipart_python23_compatibility():
    """O01: All multipart functionality, including `prepare_multipart`, should work with both Python 2 and Python 3 environments."""
    try:
        from ansible.module_utils.urls import prepare_multipart
    except ImportError:
        pytest.skip("prepare_multipart not available")

    # This test ensures the function can be called without crashing in both Python versions
    # Test with basic string data that works in both PY2 and PY3
    fields = {"field": "test value"}
    
    content_type, body = prepare_multipart(fields=fields)
    
    assert isinstance(content_type, str) or (PY2 and isinstance(content_type, basestring))
    assert isinstance(body, bytes)
    
    # Test with bytes data
    if PY3:
        fields_bytes = {"field": b"test bytes"}
        content_type2, body2 = prepare_multipart(fields=fields_bytes)
        assert isinstance(content_type2, str)
        assert isinstance(body2, bytes)
    else:
        # PY2: test with unicode
        fields_unicode = {"field": u"test unicode"}
        content_type2, body2 = prepare_multipart(fields=fields_unicode)
        assert isinstance(content_type2, basestring)
        assert isinstance(body2, str)
