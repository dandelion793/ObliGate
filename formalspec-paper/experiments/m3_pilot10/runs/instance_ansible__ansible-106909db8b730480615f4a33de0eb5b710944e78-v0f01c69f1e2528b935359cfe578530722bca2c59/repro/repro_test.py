# -*- coding: utf-8 -*-
# (c) 2024 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import os
import base64

from email.message import Message

import pytest

from ansible.module_utils.urls import prepare_multipart


def test_prepare_multipart_supports_multipart_encoding_key():
    """The `prepare_multipart` function must support a `multipart_encoding` key in each file's mapping value that specifies the encoding type for that file."""
    # This test verifies that prepare_multipart accepts and processes multipart_encoding key
    # without raising an error (which it would on current code since the key is unrecognized)
    
    here = os.path.dirname(__file__)
    client_txt = os.path.join(here, 'fixtures/client.txt')
    
    fields = {
        'file1': {
            'filename': client_txt,
            'multipart_encoding': 'base64'
        }
    }
    
    # This should not raise an exception about unknown keys
    content_type, b_data = prepare_multipart(fields)
    
    # Verify we got multipart content
    headers = Message()
    headers['Content-Type'] = content_type
    assert headers.get_content_type() == 'multipart/form-data'


def test_prepare_multipart_defaults_to_base64_encoding():
    """When a file's mapping value does not include `multipart_encoding`, `prepare_multipart` must encode that file using `'base64'`."""
    here = os.path.dirname(__file__)
    client_txt = os.path.join(here, 'fixtures/client.txt')
    
    fields = {
        'file1': {
            'filename': client_txt
        }
    }
    
    content_type, b_data = prepare_multipart(fields)
    
    # Parse the boundary and find the part for file1
    headers = Message()
    headers['Content-Type'] = content_type
    boundary = headers.get_boundary()
    
    # The part should contain Content-Transfer-Encoding: base64
    # Since we can't easily parse the full multipart, we check that base64-encoded content appears
    # and that the encoding header is present in the part
    part_separator = b'--' + boundary.encode() + b'\r\n'
    parts = b_data.split(part_separator)
    
    # Find the part that contains our filename
    file_part = None
    for part in parts:
        if b'filename="client.txt"' in part:
            file_part = part
            break
    
    assert file_part is not None, "File part not found in multipart data"
    assert b'Content-Transfer-Encoding: base64' in file_part


def test_set_multipart_encoding_function_exists_and_returns_callable():
    """The implementation must create a `set_multipart_encoding` function that maps encoding type strings to encoder functions."""
    # Import inside the test to avoid import errors if function doesn't exist yet
    from ansible.module_utils.urls import set_multipart_encoding
    
    # This should not raise ImportError
    encoder = set_multipart_encoding('base64')
    
    # Should return a callable
    assert callable(encoder)
    
    # Test with 7or8bit as well
    encoder2 = set_multipart_encoding('7or8bit')
    assert callable(encoder2)


def test_set_multipart_encoding_supports_base64_and_7or8bit():
    """The `set_multipart_encoding` function must support `'base64'` and `'7or8bit'` as valid encoding types."""
    from ansible.module_utils.urls import set_multipart_encoding
    
    # These should not raise ValueError
    encoder_base64 = set_multipart_encoding('base64')
    encoder_7or8bit = set_multipart_encoding('7or8bit')
    
    assert callable(encoder_base64)
    assert callable(encoder_7or8bit)


def test_set_multipart_encoding_raises_valueerror_for_unsupported_type():
    """The `set_multipart_encoding` function must raise a `ValueError` when called with an unsupported encoding type."""
    from ansible.module_utils.urls import set_multipart_encoding
    
    with pytest.raises(ValueError):
        set_multipart_encoding('invalid_encoding')


def test_set_multipart_encoding_base64_encoder_sets_headers_and_encodes_payload():
    """For `'base64'` the returned callable must set the message's `Content-Transfer-Encoding` header to `base64` and base64-encode the payload."""
    from ansible.module_utils.urls import set_multipart_encoding
    
    encoder = set_multipart_encoding('base64')
    
    # Create a message with some payload
    msg = Message()
    original_payload = b"test content"
    msg.set_payload(original_payload)
    
    # Apply the encoder
    encoder(msg)
    
    # Check that Content-Transfer-Encoding is set correctly
    assert msg.get('Content-Transfer-Encoding') == 'base64'
    
    # Check that payload is base64 encoded
    encoded_payload = msg.get_payload()
    decoded_payload = base64.b64decode(encoded_payload)
    assert decoded_payload == original_payload


def test_set_multipart_encoding_7or8bit_encoder_sets_correct_headers_and_leaves_payload_unencoded():
    """For `'7or8bit'` it must set `Content-Transfer-Encoding` to `7bit` for a pure-ASCII payload and `8bit` otherwise, leaving the payload unencoded."""
    from ansible.module_utils.urls import set_multipart_encoding
    
    encoder = set_multipart_encoding('7or8bit')
    
    # Test with ASCII payload
    msg_ascii = Message()
    ascii_payload = b"hello world"
    msg_ascii.set_payload(ascii_payload)
    encoder(msg_ascii)
    assert msg_ascii.get('Content-Transfer-Encoding') == '7bit'
    assert msg_ascii.get_payload() == ascii_payload.decode('ascii')
    
    # Test with non-ASCII payload
    msg_nonascii = Message()
    nonascii_payload = b"hello \xc3\xa9 world"  # contains UTF-8 bytes
    msg_nonascii.set_payload(nonascii_payload)
    encoder(msg_nonascii)
    assert msg_nonascii.get('Content-Transfer-Encoding') == '8bit'
    assert msg_nonascii.get_payload() == nonascii_payload.decode('latin-1')  # email.Message default decode


def test_multipart_encoding_applies_only_to_filename_parts():
    """Encoding (default base64, or multipart_encoding) applies only to parts whose data is read from `filename`; parts supplied via `content` remain unencoded as before."""
    here = os.path.dirname(__file__)
    client_txt = os.path.join(here, 'fixtures/client.txt')
    
    fields = {
        'file_from_filename': {
            'filename': client_txt,
            'multipart_encoding': '7or8bit'
        },
        'content_part': {
            'content': 'plain text content',
            'filename': 'text.txt'
        }
    }
    
    content_type, b_data = prepare_multipart(fields)
    
    # Parse the boundary
    headers = Message()
    headers['Content-Type'] = content_type
    boundary = headers.get_boundary()
    
    # Split into parts
    part_separator = b'--' + boundary.encode() + b'\r\n'
    parts = b_data.split(part_separator)
    
    # Find the part for file_from_filename
    file_part = None
    content_part = None
    for part in parts:
        if b'filename="client.txt"' in part:
            file_part = part
        elif b'filename="text.txt"' in part:
            content_part = part
    
    assert file_part is not None, "File part not found"
    assert content_part is not None, "Content part not found"
    
    # The file part should have Content-Transfer-Encoding: 7bit or 8bit (not base64)
    assert b'Content-Transfer-Encoding: base64' not in file_part
    assert (b'Content-Transfer-Encoding: 7bit' in file_part or 
            b'Content-Transfer-Encoding: 8bit' in file_part)
    
    # The content part should not have Content-Transfer-Encoding header (since content parts are unencoded)
    # or if it does, it shouldn't be base64 (current behavior is no CTE for content parts)
    if b'Content-Transfer-Encoding:' in content_part:
        cte_line = [line for line in content_part.split(b'\r\n') if b'Content-Transfer-Encoding:' in line]
        assert len(cte_line) == 1
        assert b'base64' not in cte_line[0]
