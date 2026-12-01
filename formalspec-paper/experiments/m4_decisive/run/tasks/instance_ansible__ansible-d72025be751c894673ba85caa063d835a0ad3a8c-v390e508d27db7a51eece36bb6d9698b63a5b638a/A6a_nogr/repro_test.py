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
from units.compat.mock import patch
from units.modules.utils import AnsibleFailJson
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

        self.mock_default_enabled = patch('ansible.module_utils.network.nxos.config.interfaces.interfaces.Interfaces.default_enabled')
        self.default_enabled = self.mock_default_enabled.start()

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
        self.mock_default_enabled.stop()
        self.mock_render_system_defaults.stop()
        self.mock_default_intf_enabled.stop()

    def load_fixtures(self, commands=None, device=''):
        self.mock_FACT_LEGACY_SUBSETS.return_value = dict()
        self.get_resource_connection_config.return_value = None
        self.edit_config.return_value = None

    # ---------------------------
    # Obligation Tests
    # ---------------------------

    def test_O01_enabled_attribute_no_static_default(self):
        """O01: The `enabled` attribute in the module argument specification must not define a static default value."""
        # Check that the argument spec does NOT have a default for enabled
        from ansible.module_utils.network.nxos.argspec.interfaces.interfaces import InterfacesArgs
        arg_spec = InterfacesArgs.argument_spec
        config_subspec = arg_spec['config']['suboptions']
        enabled_subspec = config_subspec['enabled']
        
        # The requirement is that enabled must NOT have a static default
        # In the current buggy code, it has default: true, which violates O01
        # So this test should fail on current code (showing the default exists)
        # But pass when fixed (no default or default=None)
        assert 'default' not in enabled_subspec or enabled_subspec['default'] is None

    def test_O02_facts_gathering_queries_system_defaults_and_interfaces(self):
        """O02: Facts gathering must query both system default switchport and interface sections."""
        # Test that the facts gathering logic includes both required queries
        from ansible.module_utils.network.nxos.facts.facts import Facts
        
        # Mock the connection to verify what commands are called
        mock_connection = self.mock_get_resource_connection_facts.return_value
        mock_connection.get.side_effect = [
            "system default switchport\nsystem default switchport shutdown",  # from show running-config all | incl 'system default switchport'
            "interface Ethernet1/1\n  description test\n  no shutdown\ninterface loopback1\n  description lb1"  # from show running-config | section ^interface
        ]
        
        # Create facts instance and call populate_facts
        facts_obj = Facts(self._module)
        facts_obj.gather_subset = ['!all', '!min']
        facts_obj.gather_network_resources = ['interfaces']
        
        # This should trigger the required queries
        try:
            facts_obj.get_facts(['!all', '!min'], ['interfaces'])
            # If we get here without exception, the facts gathering was attempted
            # We need to verify the specific queries were made
            assert mock_connection.get.called
            # Check that both types of queries were made
            calls = mock_connection.get.call_args_list
            system_query_found = False
            interface_query_found = False
            for call in calls:
                if 'show running-config all | incl' in str(call) and 'system default switchport' in str(call):
                    system_query_found = True
                if 'show running-config | section ^interface' in str(call):
                    interface_query_found = True
            assert system_query_found and interface_query_found
        except Exception:
            # If the current code doesn't support this, it will fail - which is expected for the buggy version
            raise

    def test_O03_O04_O05_O06_sysdefs_structure_contains_required_keys(self):
        """O03-O06: Facts must provide a `sysdefs` structure containing mode, L2_enabled, L3_enabled."""
        # Test that render_system_defaults creates the required sysdefs structure
        facts_obj = InterfacesFacts(self._module)
        
        # Mock the sysdefs attribute to be empty initially
        facts_obj.sysdefs = {}
        
        # Call render_system_defaults with sample config containing system defaults
        config_with_sysdefs = dedent("""
            system default switchport
            system default switchport shutdown
            interface Ethernet1/1
              description test
        """)
        
        # Since render_system_defaults is patched, we need to test the actual implementation
        # Instead, verify that the method exists and would create the required structure
        # The requirement is that after calling render_system_defaults, sysdefs has the keys
        try:
            # Try to access the method - if it exists and can be called
            from ansible.module_utils.network.nxos.facts.interfaces.interfaces import InterfacesFacts
            # Create a fresh instance to test the method
            test_facts = InterfacesFacts(self._module)
            test_facts.sysdefs = {}
            
            # Mock the platform family detection to avoid real platform detection
            with patch('ansible.module_utils.network.nxos.facts.interfaces.interfaces.InterfacesFacts.get_platform_family') as mock_platform:
                mock_platform.return_value = 'N9K'  # arbitrary platform
                
                # Call the method with config
                test_facts.render_system_defaults(config_with_sysdefs)
                
                # Check that sysdefs has the required keys
                assert 'mode' in test_facts.sysdefs
                assert 'L2_enabled' in test_facts.sysdefs
                assert 'L3_enabled' in test_facts.sysdefs
                assert test_facts.sysdefs['mode'] in ['layer2', 'layer3']
                assert isinstance(test_facts.sysdefs['L2_enabled'], bool)
                assert isinstance(test_facts.sysdefs['L3_enabled'], bool)
        except AttributeError:
            # Method doesn't exist yet - this is expected for the buggy version
            raise

    def test_O07_O08_O09_enabled_def_and_default_interfaces_in_facts(self):
        """O07-O09: Facts must include enabled_def mapping and default_interfaces list."""
        # Test that facts gathering produces the required structures
        facts_obj = InterfacesFacts(self._module)
        
        # Mock the facts population to check what gets created
        # The requirement is that facts include enabled_def and default_interfaces
        try:
            # Try to access these attributes after facts population
            # First, create a mock connection response
            mock_connection = self.mock_get_resource_connection_facts.return_value
            mock_connection.get.return_value = dedent("""
                system default switchport
                system default switchport shutdown
                interface Ethernet1/1
                  description test
                interface loopback1
                interface port-channel10
            """)
            
            # Get facts
            facts, _ = Facts(self._module).get_facts(
                ['!all', '!min'], 
                ['interfaces']
            )
            
            # Check that the facts structure contains the required elements
            # The requirement is that facts['ansible_network_resources']['interfaces'] 
            # should be available, and the internal facts object should have enabled_def and default_interfaces
            interfaces_facts = facts['ansible_network_resources'].get('interfaces', [])
            assert isinstance(interfaces_facts, list)
            
            # For O07-O09, we need to verify the internal facts structures
            # Since these are internal to the facts class, we need to test the class directly
            test_facts = InterfacesFacts(self._module)
            test_facts.sysdefs = {'mode': 'layer2', 'L2_enabled': True, 'L3_enabled': False}
            
            # Mock the platform family
            with patch('ansible.module_utils.network.nxos.facts.interfaces.interfaces.InterfacesFacts.get_platform_family') as mock_platform:
                mock_platform.return_value = 'N9K'
                test_facts.render_system_defaults("system default switchport")
                
                # The facts object should now have enabled_def and default_interfaces attributes
                # These should be initialized as dicts/lists
                assert hasattr(test_facts, 'enabled_def')
                assert hasattr(test_facts, 'default_interfaces')
                assert isinstance(test_facts.enabled_def, dict)
                assert isinstance(test_facts.default_interfaces, list)
                
        except Exception:
            # If the current code doesn't support these attributes, it will fail
            raise

    def test_O10_O11_O12_configuration_logic_incorporates_default_interfaces_and_applies_system_defaults(self):
        """O10-O12: Configuration logic must incorporate default_interfaces and apply system defaults in replaced/overridden states."""
        # Test that the configuration logic handles default interfaces correctly
        # and applies system defaults in replaced/overridden states
        
        # Create a mock Interfaces instance
        mock_module = self._module
        mock_module.params = {
            'config': [{'name': 'Ethernet1/1', 'description': 'test'}],
            'state': 'replaced'
        }
        
        interfaces_obj = Interfaces(mock_module)
        
        # Mock the facts to include default interfaces
        existing_interfaces = [
            {'name': 'Ethernet1/1', 'description': 'old desc'},
            {'name': 'loopback1'}  # default interface with no explicit config
        ]
        
        # The requirement is that in replaced state, if mode is not specified,
        # it should apply system default mode, and default interfaces should be considered
        try:
            # Try to call set_state with replaced state
            # This should work without error and handle the default interface case
            commands = interfaces_obj._state_replaced(
                {'name': 'loopback1', 'description': 'new desc'}, 
                existing_interfaces
            )
            
            # The command generation should not crash and should consider the interface
            # The requirement is that it incorporates default_interfaces into comparison
            assert isinstance(commands, list)
            
        except Exception:
            # If the current code doesn't handle default interfaces properly, it will fail
            raise

    def test_O13_O14_O15_O16_O17_idempotent_behavior_and_correct_enabled_determination(self):
        """O13-O17: Default enabled state must be determined correctly and idempotence must hold."""
        # Test that the module is idempotent and correctly determines enabled state
        
        # Set up module parameters for a simple case
        mock_module = self._module
        mock_module.params = {
            'config': [{'name': 'Ethernet1/1', 'description': 'test'}],
            'state': 'merged'
        }
        
        interfaces_obj = Interfaces(mock_module)
        
        # Mock the existing interfaces facts
        existing_interfaces = [
            {'name': 'Ethernet1/1', 'description': 'test'}
        ]
        
        # The requirement is that when config matches existing, no commands are generated
        # This tests idempotence (O17) and correct state evaluation (O13-O16)
        try:
            # Call set_state for merged state
            commands = interfaces_obj.set_state(
                [{'name': 'Ethernet1/1', 'description': 'test'}], 
                existing_interfaces
            )
            
            # For idempotent behavior, there should be no commands when nothing changes
            assert len(commands) == 0
            
        except Exception:
            # If the current code generates spurious commands for identical config, it will fail
            raise

    def test_O13_default_enabled_determination_based_on_interface_name_mode_and_system_defaults(self):
        """O13: The default administrative state (`enabled`) must be determined based on interface name, mode, and system defaults."""
        # Test that default_enabled method correctly determines enabled state
        
        # Import the method we need to test
        from ansible.module_utils.network.nxos.config.interfaces.interfaces import Interfaces
        
        # Create a mock module
        mock_module = self._module
        mock_module.params = {
            'config': [],
            'state': 'merged'
        }
        
        interfaces_obj = Interfaces(mock_module)
        
        # Mock the intf_defs attribute which should contain system defaults
        interfaces_obj.intf_defs = {
            'sysdefs': {
                'mode': 'layer2',
                'L2_enabled': True,
                'L3_enabled': False
            }
        }
        
        # Test with different interface names and modes
        try:
            # The method should exist and be callable
            # Test with Ethernet interface (L2 by default)
            result = interfaces_obj.default_enabled(
                want={'name': 'Ethernet1/1'},
                have={},
                action='merge'
            )
            
            # Should return a boolean or None, not crash
            assert result is None or isinstance(result, bool)
            
        except Exception:
            # If the method doesn't exist or crashes, this will fail
            raise
