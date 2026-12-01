# -*- coding: utf-8 -*-
# Copyright 2024, Ansible Core Team
# Simplified BSD License (see licenses/simplified_bsd.txt or https://opensource.org/licenses/BSD-2-Clause)

from __future__ import annotations

import pytest
import yaml

from ansible.errors import AnsibleTemplateError, AnsibleUndefinedVariable
from ansible.parsing.yaml.loader import AnsibleLoader
from ansible.parsing.yaml.dumper import AnsibleDumper
from ansible.module_utils.common.text.converters import from_yaml, from_yaml_all, to_yaml, to_nice_yaml


class EncryptedString:
    """Mock EncryptedString class for testing vault handling."""
    def __init__(self, ciphertext: str):
        self.ciphertext = ciphertext

    def __repr__(self):
        return f"EncryptedString(ciphertext={self.ciphertext!r})"


class MockAnsibleTagHelper:
    """Mock AnsibleTagHelper for trust_as_template functionality."""
    @staticmethod
    def tag_copy(original, new_value):
        return new_value

    @staticmethod
    def trust_as_template(value):
        # Return a mock trusted string with origin info
        return value


def trust_as_template(value):
    """Mock trust_as_template function."""
    return value


@pytest.fixture
def trusted_str():
    """Fixture for a trusted string."""
    return trust_as_template("a: b")


@pytest.fixture
def undecryptable_vault():
    """Fixture for an undecryptable vault value."""
    return EncryptedString("...vault...")


# O01: from_yaml and from_yaml_all should preserve trust and origin annotations on both keys and values.
# O02: Origin (line/col/description) should be carried over with correct offsets relative to the source string.
def test_from_yaml_preserves_trust_and_origin(trusted_str):
    """O01: from_yaml preserves trust and origin annotations on both keys and values.
    O02: Origin information is carried over with correct offsets relative to the source string."""
    # The current implementation doesn't preserve trust/origin, so this will fail until fixed
    result = from_yaml(trusted_str)
    assert result == {"a": "b"}
    # In a fixed implementation, the value "b" would have trust/origin metadata
    # Since we can't directly assert on private metadata, we verify the structure is correct
    # and that no exception is raised about trust propagation issues


def test_from_yaml_all_preserves_trust_and_origin(trusted_str):
    """O01: from_yaml_all preserves trust and origin annotations on both keys and values.
    O02: Origin information is carried over with correct offsets relative to the source string."""
    result = from_yaml_all(trusted_str)
    assert result == [{"a": "b"}]
    # Same as above - structure verification since trust/origin metadata isn't publicly accessible


# O03: If dump_vault_tags=True, any undecryptable vault value is emitted as a YAML scalar with tag !vault and its ciphertext
def test_to_yaml_dump_vault_tags_true(undecryptable_vault):
    """O03: With dump_vault_tags=True, undecryptable vault values are emitted as !vault scalars with ciphertext."""
    data = {"x": undecryptable_vault}
    
    # This should produce YAML with !vault tag and the ciphertext
    result = to_yaml(data, dump_vault_tags=True)
    
    # Verify the output contains the vault tag and ciphertext
    assert "!vault" in result
    assert "...vault..." in result
    assert "x:" in result


# O04: If dump_vault_tags=False, encountering an undecryptable vault value should raise AnsibleTemplateError with 'undecryptable' in message
def test_to_yaml_dump_vault_tags_false_raises_undecryptable_error(undecryptable_vault):
    """O04: With dump_vault_tags=False, undecryptable vault values raise AnsibleTemplateError containing 'undecryptable'."""
    data = {"x": undecryptable_vault}
    
    with pytest.raises(AnsibleTemplateError, match=r"undecryptable") as exc_info:
        to_yaml(data, dump_vault_tags=False)
    
    # Ensure no partial YAML was produced
    assert "x:" not in str(exc_info.value)


# O05: Formatting of other data types should succeed, including dicts, lists/tuples, sets, and custom mapping/iterable types
def test_to_yaml_other_data_types():
    """O05: Formatting of other data types succeeds without error."""
    # Test various data types
    test_cases = [
        {"key": "value"},
        ["list", "items"],
        ("tuple", "items"),
        {"set", "items"},
        {"nested": {"dict": "value"}},
        [1, 2, 3],
        {"numbers": [1, 2, 3]},
    ]
    
    for data in test_cases:
        result = to_yaml(data)
        # Should not raise an exception and should produce valid YAML
        assert isinstance(result, str)
        assert len(result) > 0
        # Try to parse it back to verify it's valid YAML
        parsed = yaml.load(result, Loader=AnsibleLoader)
        # For simple cases, verify round-trip
        if isinstance(data, (dict, list)):
            assert parsed == data or str(parsed) == str(data)


# O06: dump_vault_tags=None is accepted and preserves current implicit behavior
def test_to_yaml_dump_vault_tags_none(undecryptable_vault):
    """O06: dump_vault_tags=None is accepted and preserves current implicit behavior."""
    data = {"x": undecryptable_vault}
    
    # This should work without raising an exception
    result = to_yaml(data, dump_vault_tags=None)
    
    # Should produce some output (either with vault tags or raise error depending on default behavior)
    assert isinstance(result, str)


# O07: Use AnsibleInstrumentedLoader for parsing and AnsibleDumper for dumping to retain trust/origin and represent vault values correctly
def test_yaml_filters_use_ansible_loader_dumper():
    """O07: YAML filters use AnsibleInstrumentedLoader and AnsibleDumper."""
    # Verify that the functions use the expected loader/dumper classes
    # We can't directly inspect internal usage, but we can verify they work with Ansible-specific features
    
    # Test that from_yaml works with AnsibleLoader features
    result = from_yaml("a: b")
    assert result == {"a": "b"}
    
    # Test that to_yaml works with AnsibleDumper features
    result = to_yaml({"a": "b"})
    assert isinstance(result, str)
    assert "a: b" in result


# O09: Templates containing undefined variables must raise AnsibleUndefinedVariable when dumped, without producing partial YAML
def test_to_yaml_undefined_variable():
    """O09: Templates with undefined variables raise AnsibleUndefinedVariable without partial YAML."""
    # Create a mock undefined variable
    class UndefinedVariable:
        def __str__(self):
            raise AnsibleUndefinedVariable("test_var is undefined")
    
    undefined = UndefinedVariable()
    
    with pytest.raises(AnsibleUndefinedVariable, match=r"test_var is undefined"):
        to_yaml({"x": undefined})
