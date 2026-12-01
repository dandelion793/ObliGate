# This file is part of Ansible
#
# Ansible is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Ansible is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Ansible.  If not, see <http://www.gnu.org/licenses/>.

from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
from unittest.mock import Mock, patch

from ansible.module_utils.facts.network.linux import LinuxNetwork
from ansible.module_utils.basic import AnsibleModule


class TestLinuxNetworkGetLocallyReachableIps:
    """Test cases for LinuxNetwork.get_locally_reachable_ips method."""

    @pytest.fixture
    def linux_network_instance(self):
        """Create a LinuxNetwork instance with a mocked module."""
        module = Mock()
        module.run_command = Mock()
        module.get_bin_path = Mock(return_value='/sbin/ip')
        return LinuxNetwork(module=module)

    def test_get_locally_reachable_ips_returns_dict_with_ipv4_and_ipv6_keys(self, linux_network_instance):
        """LinuxNetwork must provide a get_locally_reachable_ips(ip_path) method that returns a dictionary with ipv4 and ipv6 keys, each containing a list of locally reachable addresses and prefixes."""
        # The method should exist and return a dict with the required keys
        assert hasattr(linux_network_instance, 'get_locally_reachable_ips')
        
        # Call the method - it should return a dict with ipv4 and ipv6 keys
        result = linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Check structure
        assert isinstance(result, dict)
        assert 'ipv4' in result
        assert 'ipv6' in result
        assert isinstance(result['ipv4'], list)
        assert isinstance(result['ipv6'], list)

    def test_get_locally_reachable_ips_calls_run_command_with_correct_ipv4_command(self, linux_network_instance):
        """The method must call self.module.run_command with [ip_path, '-4', 'route', 'show', 'table', 'local'] for IPv4."""
        # Setup mock to return expected output
        linux_network_instance.module.run_command.return_value = (0, 'local 127.0.0.1 dev lo proto kernel scope host src 127.0.0.1\n', '')
        
        # Call the method
        linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Verify the IPv4 command was called
        expected_ipv4_cmd = ['/sbin/ip', '-4', 'route', 'show', 'table', 'local']
        linux_network_instance.module.run_command.assert_any_call(expected_ipv4_cmd)

    def test_get_locally_reachable_ips_calls_run_command_with_correct_ipv6_command(self, linux_network_instance):
        """The method must call self.module.run_command with [ip_path, '-6', 'route', 'show', 'table', 'local'] for IPv6."""
        # Setup mock to return expected output
        linux_network_instance.module.run_command.return_value = (0, 'local ::1 dev lo proto kernel metric 256 pref medium\n', '')
        
        # Call the method
        linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Verify the IPv6 command was called
        expected_ipv6_cmd = ['/sbin/ip', '-6', 'route', 'show', 'table', 'local']
        linux_network_instance.module.run_command.assert_any_call(expected_ipv6_cmd)

    def test_get_locally_reachable_ips_calls_run_command_with_only_command_list_no_kwargs(self, linux_network_instance):
        """Each run_command invocation must receive only the command list as a single positional argument, without additional keyword arguments."""
        # Setup mock to capture calls
        mock_run_command = Mock(return_value=(0, '', ''))
        linux_network_instance.module.run_command = mock_run_command
        
        # Call the method
        linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Check that run_command was called with exactly one positional argument (the command list)
        # and no keyword arguments
        for call in mock_run_command.call_args_list:
            # Should have exactly one positional argument (the command list)
            assert len(call[0]) == 1
            assert len(call[1]) == 0  # No keyword arguments
            assert isinstance(call[0][0], list)

    def test_get_locally_reachable_ips_includes_only_lines_with_first_token_local(self, linux_network_instance):
        """Only output lines whose first token is local must be included, using the second token as the address or prefix."""
        # Setup mock to return mixed output
        mock_output = (
            "local 127.0.0.1 dev lo proto kernel scope host src 127.0.0.1\n"
            "broadcast 127.255.255.255 dev lo proto kernel scope link src 127.0.0.1\n"
            "local ::1 dev lo proto kernel metric 256 pref medium\n"
            "multicast ff00::/8 dev lo proto kernel metric 256 pref medium\n"
            "local 192.168.1.100 dev eth0 proto kernel scope host src 192.168.1.100\n"
        )
        linux_network_instance.module.run_command.return_value = (0, mock_output, '')
        
        # Call the method
        result = linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Should only include 'local' lines, taking second token (address/prefix)
        assert result['ipv4'] == ['127.0.0.1', '192.168.1.100']
        assert result['ipv6'] == ['::1']

    def test_get_locally_reachable_ips_excludes_broadcast_and_multicast_lines(self, linux_network_instance):
        """Lines beginning with other route types, including broadcast and multicast, must be excluded."""
        # Setup mock to return mixed output
        mock_output = (
            "local 127.0.0.1 dev lo proto kernel scope host src 127.0.0.1\n"
            "broadcast 127.255.255.255 dev lo proto kernel scope link src 127.0.0.1\n"
            "multicast ff00::/8 dev lo proto kernel metric 256 pref medium\n"
            "local ::1 dev lo proto kernel metric 256 pref medium\n"
        )
        linux_network_instance.module.run_command.return_value = (0, mock_output, '')
        
        # Call the method
        result = linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Should exclude broadcast and multicast lines
        assert result['ipv4'] == ['127.0.0.1']
        assert result['ipv6'] == ['::1']

    def test_get_locally_reachable_ips_returns_ipv4_entries_in_ipv4_list_and_ipv6_in_ipv6_list(self, linux_network_instance):
        """IPv4 entries must be returned in the ipv4 list and IPv6 entries in the ipv6 list, preserving their order in the command output."""
        # Setup mock to return mixed IPv4 and IPv6 output in specific order
        mock_ipv4_output = (
            "local 127.0.0.1 dev lo proto kernel scope host src 127.0.0.1\n"
            "local 192.168.1.100 dev eth0 proto kernel scope host src 192.168.1.100\n"
        )
        mock_ipv6_output = (
            "local ::1 dev lo proto kernel metric 256 pref medium\n"
            "local fe80::1 dev lo proto kernel metric 256 pref medium\n"
        )
        
        # Mock run_command to return different outputs for IPv4 vs IPv6 calls
        def mock_run_command_side_effect(cmd, *args, **kwargs):
            if cmd == ['/sbin/ip', '-4', 'route', 'show', 'table', 'local']:
                return (0, mock_ipv4_output, '')
            elif cmd == ['/sbin/ip', '-6', 'route', 'show', 'table', 'local']:
                return (0, mock_ipv6_output, '')
            else:
                return (0, '', '')
        
        linux_network_instance.module.run_command.side_effect = mock_run_command_side_effect
        
        # Call the method
        result = linux_network_instance.get_locally_reachable_ips('/sbin/ip')
        
        # Check IPv4 entries are in ipv4 list in order
        assert result['ipv4'] == ['127.0.0.1', '192.168.1.100']
        # Check IPv6 entries are in ipv6 list in order
        assert result['ipv6'] == ['::1', 'fe80::1']
