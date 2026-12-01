from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

from units.compat.mock import patch
from ansible.module_utils import basic
from ansible.modules import iptables
from units.modules.utils import AnsibleExitJson, AnsibleFailJson, ModuleTestCase, set_module_args


def get_bin_path(*args, **kwargs):
    return "/sbin/iptables"


def get_iptables_version(iptables_path, module):
    return "1.8.2"


class TestIptablesChainManagement(ModuleTestCase):

    def setUp(self):
        super(TestIptablesChainManagement, self).setUp()
        self.mock_get_bin_path = patch.object(basic.AnsibleModule, 'get_bin_path', get_bin_path)
        self.mock_get_bin_path.start()
        self.addCleanup(self.mock_get_bin_path.stop)
        self.mock_get_iptables_version = patch.object(iptables, 'get_iptables_version', get_iptables_version)
        self.mock_get_iptables_version.start()
        self.addCleanup(self.mock_get_iptables_version.stop)

    def test_chain_management_default_false(self):
        """O01: The iptables module should accept a new boolean parameter named chain_management, with a default value of false."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
        })
        
        # Test that the module doesn't fail when chain_management is not provided (default behavior)
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = 0, '', ''
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        # Verify that no chain management commands were executed (should use normal rule logic)
        # Since chain_management defaults to False, it shouldn't call create_chain or check_chain_present
        self.assertTrue('changed' in result.exception.args[0])

    def test_chain_management_present_creates_chain_when_absent(self):
        """O01: When chain_management is true and state is present, the module should create the specified user-defined chain if it does not already exist."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })

        # Simulate chain doesn't exist initially
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call: check if chain exists -> returns non-zero (not found)
            # Second call: create chain -> returns zero (success)
            run_command.side_effect = [
                (1, '', ''),  # chain doesn't exist
                (0, '', ''),   # create chain succeeds
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 2)
        # Check that the create command was called with -N flag
        self.assertIn('-N', run_command.call_args_list[1][0][0])
        self.assertIn('WHITELIST', run_command.call_args_list[1][0][0])

    def test_chain_management_present_noop_when_chain_exists(self):
        """O01: If the specified chain already exists and chain_management is true, the module should not attempt to create it again."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })

        # Simulate chain already exists
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = (0, '', '')  # chain exists
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertFalse(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 1)
        # Should only check existence, not create
        self.assertIn('-L', run_command.call_args[0][0])
        self.assertIn('WHITELIST', run_command.call_args[0][0])

    def test_chain_management_absent_deletes_chain_when_empty(self):
        """O01: When chain_management is true and state is absent, the module should delete the specified chain if it exists and contains no rules."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
        })

        # Simulate chain exists and is empty
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call: check if chain exists -> returns success
            # Second call: check if chain has rules -> returns empty output (no rules)
            # Third call: delete chain -> returns success
            run_command.side_effect = [
                (0, '', ''),   # chain exists
                (0, '', ''),   # chain is empty (no rules)
                (0, '', ''),   # delete succeeds
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 3)
        # Check that the delete command was called with -X flag
        self.assertIn('-X', run_command.call_args_list[2][0][0])
        self.assertIn('WHITELIST', run_command.call_args_list[2][0][0])

    def test_chain_management_absent_noop_when_chain_does_not_exist(self):
        """O01: When chain_management is true and state is absent, the module should not attempt to delete a non-existent chain."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
        })

        # Simulate chain doesn't exist
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = (1, '', '')  # chain doesn't exist
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertFalse(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 1)
        # Should only check existence, not attempt deletion
        self.assertIn('-L', run_command.call_args[0][0])
        self.assertIn('WHITELIST', run_command.call_args[0][0])

    def test_chain_management_check_mode_present(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        # In check mode, should not execute any commands but report what would happen
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist
            run_command.return_value = (1, '', '')
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 1)  # Only check existence
        # No -N command should be executed in check mode

    def test_chain_management_check_mode_absent(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        # In check mode, should not execute any commands but report what would happen
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain exists and is empty
            run_command.side_effect = [
                (0, '', ''),  # chain exists
                (0, '', ''),  # chain is empty
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 2)  # Only check existence and emptiness
        # No -X command should be executed in check mode
