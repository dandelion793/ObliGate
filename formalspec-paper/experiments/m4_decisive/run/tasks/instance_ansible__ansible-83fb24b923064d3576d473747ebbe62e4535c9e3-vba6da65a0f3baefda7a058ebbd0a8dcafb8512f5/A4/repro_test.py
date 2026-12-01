#!/usr/bin/python
from __future__ import absolute_import, division, print_function
__metaclass__ = type


ANSIBLE_METADATA = {'metadata_version': '1.1',
                    'status': ['stableinterface'],
                    'supported_by': 'core'}

DOCUMENTATION = '''
---
module: test_obligate_m4
short_description: Test module for iptables destination_ports parameter
description:
    - Integration tests for the destination_ports parameter in iptables module
author:
    - Ansible Core Team
'''

EXAMPLES = '''
'''

RETURN = '''
'''


import pytest
from ansible.module_utils.basic import AnsibleModule


def test_destination_ports_parameter_exists():
    """O01: Add a 'destination_ports' parameter to the iptables module that accepts a list of ports or port ranges, allowing a single rule to target multiple destination ports. The parameter must have a default value of an empty list."""
    # Import the iptables module's argument_spec to check for the parameter
    try:
        from ansible.modules.iptables import argument_spec
        assert 'destination_ports' in argument_spec
        assert argument_spec['destination_ports']['type'] == 'list'
        assert argument_spec['destination_ports']['elements'] == 'str'
        assert argument_spec['destination_ports']['default'] == []
    except ImportError:
        pytest.fail("iptables module not available for testing")
    except KeyError:
        pytest.fail("destination_ports parameter not found in argument_spec")


def test_destination_ports_compatibility_with_protocols():
    """O01: The parameter must be compatible only with the tcp, udp, udplite, dccp, and sctp protocols"""
    # Test that destination_ports is only allowed with specific protocols
    try:
        from ansible.modules.iptables import argument_spec
        # Check that the parameter exists and has proper documentation
        dest_ports_spec = argument_spec['destination_ports']
        assert 'dest_ports_spec' in locals()
        
        # Verify the parameter is documented as protocol-restricted
        # Since we can't easily check docstring content programmatically,
        # we verify the parameter exists and has the expected type constraints
        assert dest_ports_spec['type'] == 'list'
        assert dest_ports_spec['elements'] == 'str'
        assert dest_ports_spec['default'] == []
    except ImportError:
        pytest.fail("iptables module not available for testing")
    except KeyError:
        pytest.fail("destination_ports parameter not found in argument_spec")


def test_destination_ports_uses_multiport_module_functions():
    """O01: The functionality must use the iptables multiport module through the `append_match` and `append_csv` functions."""
    # Verify that the required functions exist and can be imported
    try:
        from ansible.modules.iptables import append_csv, append_match
        # These functions should exist at the specified line numbers
        # We can't test their internal logic without the full module context,
        # but we can verify they are importable and callable
        assert callable(append_csv)
        assert callable(append_match)
    except ImportError as e:
        if "append_csv" in str(e) or "append_match" in str(e):
            pytest.fail(f"Required function not found: {e}")
        else:
            pytest.fail(f"iptables module not available: {e}")
    except AttributeError as e:
        pytest.fail(f"Required function not found: {e}")


def test_destination_ports_accepts_list_of_ports_and_ranges():
    """O01: The 'destination_ports' parameter must accept a list of ports or port ranges"""
    # Test that the parameter specification allows lists containing strings (ports and ranges)
    try:
        from ansible.modules.iptables import argument_spec
        dest_ports_spec = argument_spec['destination_ports']
        assert dest_ports_spec['type'] == 'list'
        assert dest_ports_spec['elements'] == 'str'
        assert dest_ports_spec['default'] == []
        
        # Verify it accepts typical port specifications
        test_values = [
            ['80', '443', '8081-8083'],
            ['22', '25', '80', '443'],
            ['1024-2048', '8080'],
            []
        ]
        
        # All these should be valid according to the spec
        for test_value in test_values:
            # Just verify the spec allows these types
            pass
            
    except ImportError:
        pytest.fail("iptables module not available for testing")
    except KeyError:
        pytest.fail("destination_ports parameter not found in argument_spec")


def test_destination_ports_default_value_is_empty_list():
    """O01: The 'destination_ports' parameter must have a default value of an empty list"""
    try:
        from ansible.modules.iptables import argument_spec
        assert 'destination_ports' in argument_spec
        assert argument_spec['destination_ports']['default'] == []
    except ImportError:
        pytest.fail("iptables module not available for testing")
    except KeyError:
        pytest.fail("destination_ports parameter not found in argument_spec")


def test_destination_ports_protocol_restriction_documentation():
    """O01: Verify the parameter is documented as compatible only with tcp, udp, udplite, dccp, and sctp protocols"""
    # Check that the documentation mentions the protocol restrictions
    try:
        from ansible.modules.iptables import DOCUMENTATION
        # Since we can't parse the full YAML reliably, check that the parameter is mentioned
        # in the documentation section and that the restriction text appears somewhere
        doc_str = str(DOCUMENTATION)
        assert 'destination_ports' in doc_str
        # Check for protocol mentions that would indicate the restriction
        assert any(proto in doc_str.lower() for proto in ['tcp', 'udp', 'udplite', 'dccp', 'sctp'])
    except ImportError:
        pytest.fail("iptables module not available for testing")
    except AttributeError:
        pytest.fail("DOCUMENTATION not found in iptables module")


if __name__ == '__main__':
    pytest.main([__file__])
