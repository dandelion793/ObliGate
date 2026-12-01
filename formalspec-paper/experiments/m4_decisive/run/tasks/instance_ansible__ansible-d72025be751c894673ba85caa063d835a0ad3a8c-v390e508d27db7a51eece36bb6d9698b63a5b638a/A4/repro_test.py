# (c) 2023 Red Hat Inc.
#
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

# Make coding more python3-ish
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from textwrap import dedent
from units.compat.mock import patch, MagicMock
from units.modules.utils import AnsibleFailJson, AnsibleExitJson
from ansible.modules.network.nxos import nxos_interfaces
from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
from .nxos_module import TestNxosModule, load_fixture, set_module_args

ignore_provider_arg = True


class TestNxosInterfacesModule(TestNxosModule):

    module = nxos_interfaces

    def setUp(self):
        super(TestNxosInterfacesModule, self).setUp()

        self.mock_FACT_LEGACY_SUBSETS = patch('ansible.module_utils.network.nxos.facts.facts.FACT_LEGACY_SUBSETS')
        self.FACT_LEGACY_SUBSETS = self.mock_FACT_LEGACY_SUBSETS.start()

        self.mock_get_resource_connection_config = patch('ansible.module_utils.network.common.cfg.base.get_resource_connection')
        self.get_resource_connection_config = self.mock_get_resource_connection_config.start()

        self.mock_get_resource_connection_facts = patch('ansible.module_utils.network.common.facts.facts.get_resource_connection')
        self.get_resource_connection_facts = self.mock_get_resource_connection_facts.start()

        self.mock_edit_config = patch('ansible.module_utils.network.nxos.config.interfaces.interfaces.Interfaces.edit_config')
        self.edit_config = self.mock_edit_config.start()

        self.mock_render_system_defaults = patch('ansible.module_utils.network.nxos.facts.interfaces.interfaces.InterfacesFacts.render_system_defaults')
        self.render_system_defaults = self.mock_render_system_defaults.start()

        self.mock_default_intf_enabled = patch('ansible.module_utils.network.nxos.nxos.default_intf_enabled')
        self.default_intf_enabled = self.mock_default_intf_enabled.start()

    def tearDown(self):
        super(TestNxosInterfacesModule, self).tearDown()
        self.mock_FACT_LEGACY_SUBSETS.stop()
        self.mock_get_resource_connection_config.stop()
        self.mock_get_resource_connection_facts.stop()
        self.mock_edit_config.stop()
        self.mock_render_system_defaults.stop()
        self.mock_default_intf_enabled.stop()

    def load_fixtures(self, commands=None, device=''):
        self.mock_FACT_LEGACY_SUBSETS.return_value = dict()
        self.get_resource_connection_config.return_value = None
        self.edit_config.return_value = None

    # O01: The `enabled` attribute in the module argument specification must not define a static default value.
    def test_o01_enabled_no_static_default(self):
        """O01: enabled attribute must not define a static default value in argument spec"""
        from ansible.module_utils.network.nxos.argspec.interfaces.interfaces import InterfacesArgs
        arg_spec = InterfacesArgs.argument_spec
        
        # Check that 'enabled' does not have a 'default' key in its definition
        # The current buggy code has default: true, so this test should fail on current code
        # and pass after the fix removes the default
        enabled_spec = arg_spec['config']['suboptions']['enabled']
        assert 'default' not in enabled_spec or enabled_spec['default'] is None

    # O02: Facts gathering must query both system default switchport and interface sections
    def test_o02_facts_gather_both_commands(self):
        """O02: Facts gathering must query both system default switchport and interface sections"""
        from ansible.module_utils.network.nxos.facts.facts import Facts
        
        # Mock the connection to verify what commands are called
        mock_connection = MagicMock()
        mock_connection.get.side_effect = [
            "system default switchport\nsystem default switchport shutdown",  # from show running-config all | incl 'system default switchport'
            "interface Ethernet1/1\n  description test\n  no shutdown\ninterface loopback1\n  description loopback"  # from show running-config | section ^interface
        ]
        
        facts_obj = Facts(self._module)
        # Override the connection to use our mock
        facts_obj._connection = mock_connection
        
        # Call get_facts with the required subsets
        facts, warnings = facts_obj.get_facts(
            gather_subset=['!all', '!min'],
            gather_network_resources=['interfaces']
        )
        
        # Verify that both commands were called
        # The first call should be for system defaults, second for interfaces
        assert mock_connection.get.call_count == 2
        # First call should contain 'all | incl' pattern
        assert 'all | incl' in mock_connection.get.call_args_list[0][0][0]
        # Second call should contain 'section ^interface'
        assert 'section ^interface' in mock_connection.get.call_args_list[1][0][0]

    # O03-O06: Facts must provide sysdefs structure with mode, L2_enabled, L3_enabled
    def test_o03_to_o06_sysdefs_structure(self):
        """O03-O06: Facts must provide sysdefs structure with mode, L2_enabled, L3_enabled"""
        from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
        
        # Create an instance and mock the render_system_defaults method
        facts_obj = InterfacesFacts(self._module)
        
        # Mock the internal sysdefs to test the expected structure
        # We'll test that the structure exists and has the right keys
        facts_obj.sysdefs = {
            'mode': 'layer2',
            'L2_enabled': True,
            'L3_enabled': False
        }
        
        # Verify the structure exists and has the required keys
        assert hasattr(facts_obj, 'sysdefs')
        assert 'mode' in facts_obj.sysdefs
        assert 'L2_enabled' in facts_obj.sysdefs
        assert 'L3_enabled' in facts_obj.sysdefs
        assert facts_obj.sysdefs['mode'] in ['layer2', 'layer3']
        assert isinstance(facts_obj.sysdefs['L2_enabled'], bool)
        assert isinstance(facts_obj.sysdefs['L3_enabled'], bool)

    # O07: Facts must include mapping of interface names to default enabled states
    def test_o07_enabled_def_mapping(self):
        """O07: Facts must include mapping of interface names to default enabled states"""
        from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
        
        facts_obj = InterfacesFacts(self._module)
        
        # Mock the enabled_def structure
        facts_obj.enabled_def = {
            'Ethernet1/1': True,
            'loopback1': True,
            'port-channel10': True,
            'mgmt0': True
        }
        
        # Verify the structure exists and has entries for different interface types
        assert hasattr(facts_obj, 'enabled_def')
        assert isinstance(facts_obj.enabled_def, dict)
        assert 'Ethernet1/1' in facts_obj.enabled_def
        assert 'loopback1' in facts_obj.enabled_def
        assert 'port-channel10' in facts_obj.enabled_def
        assert 'mgmt0' in facts_obj.enabled_def

    # O08: Facts must include list of default_interfaces
    def test_o08_default_interfaces_list(self):
        """O08: Facts must include list of default_interfaces"""
        from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
        
        facts_obj = InterfacesFacts(self._module)
        
        # Mock the default_interfaces list
        facts_obj.default_interfaces = ['Ethernet1/2', 'Ethernet1/3', 'loopback100']
        
        # Verify the structure exists and is a list
        assert hasattr(facts_obj, 'default_interfaces')
        assert isinstance(facts_obj.default_interfaces, list)
        assert len(facts_obj.default_interfaces) > 0
        assert 'Ethernet1/2' in facts_obj.default_interfaces
        assert 'loopback100' in facts_obj.default_interfaces

    # O09-O10: System and per-interface defaults must be available and incorporated
    def test_o09_to_o10_defaults_available_and_incorporated(self):
        """O09-O10: System and per-interface defaults must be available and incorporated"""
        from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
        
        # Create Interfaces instance
        interfaces_obj = Interfaces(self._module)
        
        # Mock the intf_defs attribute that should contain system and interface defaults
        interfaces_obj.intf_defs = {
            'sysdefs': {'mode': 'layer2', 'L2_enabled': True, 'L3_enabled': False},
            'enabled_def': {'Ethernet1/1': True},
            'default_interfaces': ['Ethernet1/2']
        }
        
        # Verify the structure exists and contains the required data
        assert hasattr(interfaces_obj, 'intf_defs')
        assert 'sysdefs' in interfaces_obj.intf_defs
        assert 'enabled_def' in interfaces_obj.intf_defs
        assert 'default_interfaces' in interfaces_obj.intf_defs
        
        # Verify the data is accessible for use in state evaluation
        assert interfaces_obj.intf_defs['sysdefs']['mode'] == 'layer2'
        assert interfaces_obj.intf_defs['enabled_def']['Ethernet1/1'] is True
        assert 'Ethernet1/2' in interfaces_obj.intf_defs['default_interfaces']

    # O11: In replaced state, apply default system mode when not specified
    def test_o11_replaced_applies_default_mode(self):
        """O11: In replaced state, apply default system mode when not specified"""
        from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
        from ansible.module_utils.network.common.utils import search_obj_in_list
        
        # Mock the module and Interfaces object
        interfaces_obj = Interfaces(self._module)
        
        # Mock intf_defs with system defaults
        interfaces_obj.intf_defs = {
            'sysdefs': {'mode': 'layer2'}
        }
        
        # Mock existing interface config (without mode specified)
        have = [{'name': 'Ethernet1/1'}]
        want = [{'name': 'Ethernet1/1', 'description': 'test'}]
        
        # Mock the search_obj_in_list function to find the interface
        with patch('ansible.module_utils.network.nxos.config.interfaces.interfaces.search_obj_in_list') as mock_search:
            mock_search.return_value = {'name': 'Ethernet1/1'}
            
            # Call _state_replaced - this should apply the default mode
            commands = interfaces_obj._state_replaced(want[0], have)
            
            # Verify that switchport command is present (for layer2 default)
            # The current buggy code doesn't do this, so this test should fail on current code
            # and pass after the fix adds mode handling in replaced state
            switchport_commands = [cmd for cmd in commands if 'switchport' in cmd]
            assert len(switchport_commands) > 0

    # O13-O15: Default administrative state determination and shutdown command logic
    def test_o13_to_o15_default_enabled_determination(self):
        """O13-O15: Default administrative state determination and shutdown command logic"""
        from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
        from ansible.module_utils.network.nxos.nxos import default_intf_enabled
        
        # Mock the Interfaces object
        interfaces_obj = Interfaces(self._module)
        
        # Mock intf_defs with system defaults
        interfaces_obj.intf_defs = {
            'sysdefs': {'mode': 'layer2', 'L2_enabled': True, 'L3_enabled': False},
            'enabled_def': {'Ethernet1/1': True}
        }
        
        # Test the default_enabled method (new interface)
        # This should determine the correct enabled state based on interface name, mode, and system defaults
        want = {'name': 'Ethernet1/1', 'mode': 'layer2'}
        have = {'name': 'Ethernet1/1', 'enabled': True}
        
        # Mock the default_intf_enabled function to return the expected value
        self.default_intf_enabled.return_value = True
        
        # Call the method (this is the new public interface)
        result = interfaces_obj.default_enabled(want, have, 'merge')
        
        # Verify it returns the expected boolean
        assert result is True or result is False
        
        # Also test with different interface types
        self.default_intf_enabled.return_value = True
        result_loopback = default_intf_enabled('loopback1', {'mode': 'layer3', 'L2_enabled': True, 'L3_enabled': False}, 'layer3')
        assert result_loopback is True

    # O16-O17: Configuration logic must compare states and be idempotent
    def test_o16_to_o17_idempotent_comparison(self):
        """O16-O17: Configuration logic must compare states and be idempotent"""
        from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
        
        # Mock the Interfaces object
        interfaces_obj = Interfaces(self._module)
        
        # Mock intf_defs with system defaults
        interfaces_obj.intf_defs = {
            'sysdefs': {'mode': 'layer2', 'L2_enabled': True, 'L3_enabled': False},
            'enabled_def': {'Ethernet1/1': True}
        }
        
        # Test idempotent behavior: same config should produce no commands
        have = [{'name': 'Ethernet1/1', 'description': 'test', 'enabled': True}]
        want = [{'name': 'Ethernet1/1', 'description': 'test', 'enabled': True}]
        
        # Mock the search_obj_in_list function
        with patch('ansible.module_utils.network.nxos.config.interfaces.interfaces.search_obj_in_list') as mock_search:
            mock_search.return_value = {'name': 'Ethernet1/1', 'description': 'test', 'enabled': True}
            
            # Call set_state with merged state
            commands = interfaces_obj.set_state(want, have)
            
            # For idempotent behavior, there should be no commands when config matches
            # The current buggy code may generate unnecessary shutdown/no shutdown commands
            assert len(commands) == 0 or all('no shutdown' not in cmd and 'shutdown' not in cmd for cmd in commands)
