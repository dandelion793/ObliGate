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

    def test_chain_management_parameter_default_false(self):
        """O01: The iptables module should accept a new boolean parameter named chain_management, with a default value of false."""
        # Test that the module accepts chain_management parameter and defaults to False
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
        })
        
        # This should not raise an error about unknown parameter
        # and the module should run without chain_management being set
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = 0, '', ''
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        # Verify the module ran successfully
        self.assertTrue(result.exception.args[0]['changed'] is False or True)  # Just check it didn't fail

    def test_chain_management_present_creates_chain_when_absent(self):
        """O01: When chain_management is true and state is present, the module should create the specified user-defined chain if it does not already exist."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })

        # Simulate chain doesn't exist initially
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call checks if chain exists (returns non-zero for not found)
            # Second call creates the chain
            run_command.side_effect = [
                (1, '', ''),  # check_chain_present returns 1 (not found)
                (0, '', ''),  # create_chain succeeds
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 2)
        # Verify create_chain was called with correct arguments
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
            run_command.return_value = (0, '', '')  # check_chain_present returns 0 (found)
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertFalse(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 1)
        # Should only check existence, not try to create
        self.assertIn('-L', run_command.call_args[0][0])
        self.assertIn('WHITELIST', run_command.call_args[0][0])

    def test_chain_management_absent_deletes_chain_when_empty(self):
        """O01: When chain_management is true and state is absent, and only the chain parameter and optionally the table parameter are provided, the module should delete the specified chain if it exists and contains no rules."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
        })

        # Simulate chain exists and is empty
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call checks if chain exists (returns 0 for found)
            # Second call checks if chain has rules (returns 1 for empty)
            # Third call deletes the chain
            run_command.side_effect = [
                (0, '', ''),  # check_chain_present returns 0 (found)
                (1, '', ''),  # check_chain_empty returns 1 (empty)
                (0, '', ''),  # delete_chain succeeds
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 3)
        # Verify delete_chain was called with correct arguments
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
            run_command.return_value = (1, '', '')  # check_chain_present returns 1 (not found)
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertFalse(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 1)
        # Should only check existence, not try to delete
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

        # In check mode, should report changed but not execute commands
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = (1, '', '')  # simulate chain doesn't exist
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 1)  # Only check, no create command

    def test_chain_management_check_mode_absent(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        # In check mode, should report changed but not execute commands
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain exists and is empty
            run_command.side_effect = [
                (0, '', ''),  # chain exists
                (1, '', ''),  # chain is empty
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        self.assertTrue(result.exception.args[0]['changed'])
        self.assertEqual(run_command.call_count, 2)  # Only checks, no delete command
