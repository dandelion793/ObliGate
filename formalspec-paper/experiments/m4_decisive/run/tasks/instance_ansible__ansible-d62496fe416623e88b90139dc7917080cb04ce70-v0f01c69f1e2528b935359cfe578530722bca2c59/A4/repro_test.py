# -*- coding: utf-8 -*-
# Copyright 2023, Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import pytest

from ansible.module_utils.common.text.formatters import human_to_bytes


@pytest.mark.parametrize(
    'input_data',
    [
        "10 BBQ sticks please",
        "1 EBOOK please",
        "3 prettybytes",
        "12,000 MB",
        "1\u200b000 MB",  # U+200B zero-width space
        "8𖭙B",
        "᭔ MB",
    ]
)
def test_human_to_bytes_invalid_inputs(input_data):
    """O01: The human_to_bytes filter must reject malformed inputs by enforcing stricter format validation.
    O02: Input validation must enforce the use of ASCII-only numeric characters.
    O03: Unit validation must be performed against a predefined mapping of valid forms.
    O04: Errors related to malformed numeric input or non-ASCII digits must raise a ValueError with the message "can't interpret following string".
    O05: Errors related to invalid or unrecognized units must raise a ValueError with the message "Value is not a valid string".
    O06: Whitespace handling must be robust, preventing acceptance of malformed inputs."""
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes(input_data)
    
    # Check that the error message contains one of the expected phrases
    error_msg = str(exc_info.value)
    assert ("can't interpret following string" in error_msg or 
            "Value is not a valid string" in error_msg)


def test_human_to_bytes_trailing_text():
    """O01: The human_to_bytes filter must reject malformed inputs with trailing text after valid number and unit."""
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes("10MB extra text")
    error_msg = str(exc_info.value)
    assert ("can't interpret following string" in error_msg or 
            "Value is not a valid string" in error_msg)


def test_human_to_bytes_non_ascii_digits():
    """O02: Input validation must enforce the use of ASCII-only numeric characters, rejecting non-ASCII representations."""
    # Myanmar digit '1' (U+1041) and '0' (U+1040)
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes("၁၀MB")
    error_msg = str(exc_info.value)
    assert "can't interpret following string" in error_msg


def test_human_to_bytes_zero_width_space_in_number():
    """O02: Input validation must reject zero-width spaces in numbers."""
    # Zero-width space (U+200B) between digits
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes("1\u200b000MB")
    error_msg = str(exc_info.value)
    assert "can't interpret following string" in error_msg


def test_human_to_bytes_invalid_unit_prefix():
    """O03: Unit validation must be performed against a predefined mapping of valid forms."""
    # "BBQ" is not a valid unit prefix
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes("10BBQ")
    error_msg = str(exc_info.value)
    assert "Value is not a valid string" in error_msg


def test_human_to_bytes_mixed_case_unit_validation():
    """O03: Unit validation must support consistent case handling for valid units."""
    # Valid units should work in mixed case
    assert human_to_bytes("1Kb", isbits=True) == 8192
    assert human_to_bytes("1KB") == 1024
    # But invalid combinations should fail
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes("1Kb")  # Should fail when isbits=False (default)
    error_msg = str(exc_info.value)
    assert "Value is not a valid string" in error_msg


def test_human_to_bytes_comma_in_number():
    """O01: The human_to_bytes filter must reject malformed inputs with commas in numbers."""
    with pytest.raises(ValueError) as exc_info:
        human_to_bytes("1,000MB")
    error_msg = str(exc_info.value)
    assert "can't interpret following string" in error_msg
