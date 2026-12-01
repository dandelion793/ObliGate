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

    def test_chain_management_default_false(self):
        """O01: The iptables module should accept a new boolean parameter named chain_management, with a default value of false."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
        })
        
        # Verify that the module accepts the args without error (no chain_management param provided)
        # This tests that the parameter exists and has default=False
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = 0, '', ''
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
        
        # Check that the module ran without trying to use chain_management functionality
        # Since chain_management is not provided, it should default to False and not call chain management functions
        self.assertTrue('changed' in result.exception.args[0])

    def test_chain_management_present_creates_chain(self):
        """O01: When chain_management is true and state is present, the module should create the specified user-defined chain if it does not already exist."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })
        
        # Mock check_chain_present to return False (chain doesn't exist)
        # Mock run_command to simulate successful chain creation
        with patch.object(iptables, 'check_chain_present') as mock_check_chain_present, \
             patch.object(basic.AnsibleModule, 'run_command') as run_command:
            
            mock_check_chain_present.return_value = False
            run_command.return_value = 0, '', ''
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            # Verify that iptables -N command was called to create the chain
            self.assertEqual(run_command.call_args[0][0][0], '/sbin/iptables')
            self.assertEqual(run_command.call_args[0][0][1], '-N')
            self.assertEqual(run_command.call_args[0][0][2], 'WHITELIST')

    def test_chain_management_present_noop_when_exists(self):
        """O01: If the specified chain already exists and chain_management is true, the module should not attempt to create it again."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
        })
        
        # Mock check_chain_present to return True (chain already exists)
        with patch.object(iptables, 'check_chain_present') as mock_check_chain_present, \
             patch.object(basic.AnsibleModule, 'run_command') as run_command:
            
            mock_check_chain_present.return_value = True
            run_command.return_value = 0, '', ''
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertFalse(result.exception.args[0]['changed'])
            # Verify that no iptables command was executed for chain creation
            run_command.assert_not_called()

    def test_chain_management_absent_deletes_chain(self):
        """O01: When chain_management is true and state is absent, the module should delete the specified chain if it exists and contains no rules."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
        })
        
        # Mock check_chain_present to return True (chain exists)
        # Mock run_command to simulate successful chain deletion
        with patch.object(iptables, 'check_chain_present') as mock_check_chain_present, \
             patch.object(basic.AnsibleModule, 'run_command') as run_command:
            
            mock_check_chain_present.return_value = True
            run_command.return_value = 0, '', ''
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            # Verify that iptables -X command was called to delete the chain
            self.assertEqual(run_command.call_args[0][0][0], '/sbin/iptables')
            self.assertEqual(run_command.call_args[0][0][1], '-X')
            self.assertEqual(run_command.call_args[0][0][2], 'WHITELIST')

    def test_chain_management_absent_noop_when_not_exists(self):
        """O01: When chain_management is true and state is absent, the module should not attempt to delete a non-existent chain."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
        })
        
        # Mock check_chain_present to return False (chain doesn't exist)
        with patch.object(iptables, 'check_chain_present') as mock_check_chain_present, \
             patch.object(basic.AnsibleModule, 'run_command') as run_command:
            
            mock_check_chain_present.return_value = False
            run_command.return_value = 0, '', ''
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertFalse(result.exception.args[0]['changed'])
            # Verify that no iptables command was executed for chain deletion
            run_command.assert_not_called()

    def test_chain_management_check_mode_present(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'present',
            'chain_management': True,
            '_ansible_check_mode': True,
        })
        
        # Mock check_chain_present to return False (chain doesn't exist)
        with patch.object(iptables, 'check_chain_present') as mock_check_chain_present, \
             patch.object(basic.AnsibleModule, 'run_command') as run_command:
            
            mock_check_chain_present.return_value = False
            run_command.return_value = 0, '', ''
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            # In check mode, no actual command should be executed
            run_command.assert_not_called()

    def test_chain_management_check_mode_absent(self):
        """O01: The chain creation and deletion behaviors should function both in normal execution and in check mode."""
        set_module_args({
            'chain': 'WHITELIST',
            'state': 'absent',
            'chain_management': True,
            '_ansible_check_mode': True,
        })
        
        # Mock check_chain_present to return True (chain exists)
        with patch.object(iptables, 'check_chain_present') as mock_check_chain_present, \
             patch.object(basic.AnsibleModule, 'run_command') as run_command:
            
            mock_check_chain_present.return_value = True
            run_command.return_value = 0, '', ''
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            # In check mode, no actual command should be executed
            run_command.assert_not_called()
