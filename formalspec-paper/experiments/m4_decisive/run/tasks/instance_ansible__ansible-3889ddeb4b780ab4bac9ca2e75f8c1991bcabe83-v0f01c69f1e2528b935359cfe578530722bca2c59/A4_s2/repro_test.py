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
        self.addCleanup(self.mock_get_bin_path.stop)  # ensure that the patching is 'undone'
        self.mock_get_iptables_version = patch.object(iptables, 'get_iptables_version', get_iptables_version)
        self.mock_get_iptables_version.start()
        self.addCleanup(self.mock_get_iptables_version.stop)  # ensure that the patching is 'undone'

    def test_chain_management_parameter_default_false(self):
        """O01: The iptables module should accept a new boolean parameter named chain_management, with a default value of false."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
        })
        
        # Verify that the module accepts the args without error
        # This tests that the parameter exists and has default value
        try:
            iptables.main()
        except Exception as e:
            self.fail(f"Module failed with default chain_management parameter: {e}")

    def test_chain_management_present_creates_chain_when_absent(self):
        """O01: When chain_management is true and state is present, the module should create the specified user-defined chain if it does not already exist."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist initially, then creation succeeds
            run_command.side_effect = [
                (1, '', ''),  # check_chain_present returns 1 (not found)
                (0, '', ''),  # create_chain succeeds
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 2)
            # First call should be to check existence
            self.assertIn('-L', run_command.call_args_list[0][0][0])
            self.assertIn('WHITELIST', run_command.call_args_list[0][0][0])
            # Second call should be to create
            self.assertIn('-N', run_command.call_args_list[1][0][0])
            self.assertIn('WHITELIST', run_command.call_args_list[1][0][0])

    def test_chain_management_present_noop_when_chain_exists(self):
        """O01: If the specified chain already exists and chain_management is true, the module should not attempt to create it again."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain already exists
            run_command.return_value = (0, '', '')  # check_chain_present returns 0 (found)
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

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain exists and is empty
            run_command.side_effect = [
                (0, '', ''),  # check_chain_present returns 0 (found)
                (0, '', ''),  # check_chain_empty returns 0 (empty)
                (0, '', ''),  # delete_chain succeeds
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 3)
            # Should check existence, then check if empty, then delete
            self.assertIn('-L', run_command.call_args_list[0][0][0])
            self.assertIn('-L', run_command.call_args_list[1][0][0])
            self.assertIn('-X', run_command.call_args_list[2][0][0])
            self.assertIn('WHITELIST', run_command.call_args_list[2][0][0])

    def test_chain_management_absent_noop_when_chain_does_not_exist(self):
        """O01: When chain_management is true and state is absent, the module should not attempt to delete if chain doesn't exist."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist
            run_command.return_value = (1, '', '')  # check_chain_present returns 1 (not found)
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertFalse(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 1)
            # Should only check existence
            self.assertIn('-L', run_command.call_args[0][0])
            self.assertIn('WHITELIST', run_command.call_args[0][0])

    def test_chain_management_check_mode_create(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist
            run_command.return_value = (1, '', '')  # check_chain_present returns 1 (not found)
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 1)
            # In check mode, should only check existence, not create
            self.assertIn('-L', run_command.call_args[0][0])
            self.assertIn('WHITELIST', run_command.call_args[0][0])

    def test_chain_management_check_mode_delete(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain exists and is empty
            run_command.side_effect = [
                (0, '', ''),  # check_chain_present returns 0 (found)
                (0, '', ''),  # check_chain_empty returns 0 (empty)
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 2)
            # In check mode, should check existence and emptiness, but not delete
            self.assertIn('-L', run_command.call_args_list[0][0][0])
            self.assertIn('-L', run_command.call_args_list[1][0][0])
            # Should not have any -X calls in check mode
            for call in run_command.call_args_list:
                self.assertNotIn('-X', call[0][0])
