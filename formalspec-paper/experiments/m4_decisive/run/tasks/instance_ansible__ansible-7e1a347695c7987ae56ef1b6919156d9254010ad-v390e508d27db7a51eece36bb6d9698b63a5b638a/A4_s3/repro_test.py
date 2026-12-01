# -*- coding: utf-8 -*-
#
# Copyright: (c) 2023, Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)


import pytest
from unittest.mock import MagicMock, patch

from test.units.modules.cloud.xenserver.FakeAnsibleModule import FakeAnsibleModule, ExitJsonException, FailJsonException


class TestIcxLinkaggModule:
    @pytest.fixture
    def fake_module(self):
        return FakeAnsibleModule()

    def test_range_to_members_single_port(self):
        """O01: range_to_members function must convert port range strings to individual member list format."""
        # Import the function inside the test to avoid import errors when module doesn't exist yet
        from lib.ansible.modules.network.icx.icx_linkagg import range_to_members
        
        result = range_to_members("ethernet 1/1/1")
        assert result == ["ethernet 1/1/1"]
        
        result = range_to_members("ethe 1/1/1")
        assert result == ["ethe 1/1/1"]

    def test_range_to_members_port_range(self):
        """O01: range_to_members function must convert port range strings to individual member list format."""
        from lib.ansible.modules.network.icx.icx_linkagg import range_to_members
        
        result = range_to_members("ethernet 1/1/1 to ethernet 1/1/3")
        assert result == ["ethernet 1/1/1", "ethernet 1/1/2", "ethernet 1/1/3"]
        
        result = range_to_members("ethe 1/1/4 to ethe 1/1/6")
        assert result == ["ethe 1/1/4", "ethe 1/1/5", "ethe 1/1/6"]

    def test_range_to_members_with_prefix(self):
        """O01: range_to_members function must convert port range strings to individual member list format and apply prefix if specified."""
        from lib.ansible.modules.network.icx.icx_linkagg import range_to_members
        
        result = range_to_members("1/1/1 to 1/1/2", prefix="ethernet ")
        assert result == ["ethernet 1/1/1", "ethernet 1/1/2"]

    def test_map_config_to_obj_parses_lag_entries(self):
        """O01: map_config_to_obj function must parse current device configuration and convert it to object structure."""
        from lib.ansible.modules.network.icx.icx_linkagg import map_config_to_obj
        
        # Mock module with get_config returning fixture-style config
        mock_module = MagicMock()
        mock_module.get_config.return_value = """lag LAG1 dynamic id 1
 ports ethernet 1/1/1
 ports ethernet 1/1/2
!
lag LAG2 static id 2
 ports ethernet 2/1/1
 ports ethernet 2/1/2
 ports ethernet 2/1/3
!
"""
        
        result = map_config_to_obj(mock_module)
        
        # Should return dict with group IDs as keys
        assert "1" in result
        assert "2" in result
        assert result["1"]["name"] == "LAG1"
        assert result["1"]["mode"] == "dynamic"
        assert result["1"]["group"] == "1"
        assert "ethernet 1/1/1" in result["1"]["members"]
        assert "ethernet 1/1/2" in result["1"]["members"]
        assert result["2"]["name"] == "LAG2"
        assert result["2"]["mode"] == "static"
        assert result["2"]["group"] == "2"
        assert len(result["2"]["members"]) == 3

    def test_is_member_function(self):
        """O01: is_member function must verify if a specific port is already a member of a port list."""
        from lib.ansible.modules.network.icx.icx_linkagg import is_member, range_to_members
        
        members = range_to_members("ethernet 1/1/1 to ethernet 1/1/3")
        assert is_member("ethernet 1/1/2", members) is True
        assert is_member("ethernet 1/1/4", members) is False
        
        # Test with 'ethe' abbreviation
        members = range_to_members("ethe 1/1/1 to ethe 1/1/3")
        assert is_member("ethe 1/1/2", members) is True

    def test_map_obj_to_commands_creates_lag(self):
        """O01: map_obj_to_commands function must generate necessary configuration commands based on differences between current and desired state."""
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        
        # Mock module
        mock_module = MagicMock()
        mock_module.check_mode = False
        
        # Want: create LAG1 dynamic id 1 with ports
        want = [{
            "group": "1",
            "name": "LAG1",
            "mode": "dynamic",
            "members": ["ethernet 1/1/1", "ethernet 1/1/2"],
            "state": "present"
        }]
        
        # Have: empty config
        have = {}
        
        commands = map_obj_to_commands((want, have), mock_module)
        
        # Should generate lag creation command, ports commands, and exit
        assert "lag LAG1 dynamic id 1" in commands
        assert "ports ethernet 1/1/1" in commands
        assert "ports ethernet 1/1/2" in commands
        assert "exit" in commands

    def test_map_obj_to_commands_deletes_lag(self):
        """O01: map_obj_to_commands function must generate necessary configuration commands based on differences between current and desired state."""
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        
        mock_module = MagicMock()
        mock_module.check_mode = False
        
        # Want: empty (purge mode)
        want = []
        
        # Have: existing LAG
        have = {
            "1": {
                "group": "1",
                "name": "LAG1",
                "mode": "dynamic",
                "members": ["ethernet 1/1/1"],
                "state": "present"
            }
        }
        
        commands = map_obj_to_commands((want, have), mock_module)
        
        # Should generate no lag command
        assert "no lag LAG1 dynamic id 1" in commands

    def test_map_obj_to_commands_modifies_members(self):
        """O01: The module must handle LAG modification by generating separate 'no ports' commands for members being removed and 'ports' commands for members being added."""
        from lib.ansible.modules.network.icx.icx_linkagg import map_obj_to_commands
        
        mock_module = MagicMock()
        mock_module.check_mode = False
        
        # Want: LAG1 with different members
        want = [{
            "group": "1",
            "name": "LAG1",
            "mode": "dynamic",
            "members": ["ethernet 1/1/1", "ethernet 1/1/3"],
            "state": "present"
        }]
        
        # Have: LAG1 with different members
        have = {
            "1": {
                "group": "1",
                "name": "LAG1",
                "mode": "dynamic",
                "members": ["ethernet 1/1/1", "ethernet 1/1/2"],
                "state": "present"
            }
        }
        
        commands = map_obj_to_commands((want, have), mock_module)
        
        # Should generate no ports for removed member and ports for added member
        assert "no ports ethernet 1/1/2" in commands
        assert "ports ethernet 1/1/3" in commands
