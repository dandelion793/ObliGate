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


class TestIptablesObligateM4(ModuleTestCase):

    def setUp(self):
        super(TestIptablesObligateM4, self).setUp()
        self.mock_get_bin_path = patch.object(basic.AnsibleModule, 'get_bin_path', get_bin_path)
        self.mock_get_bin_path.start()
        self.addCleanup(self.mock_get_bin_path.stop)  # ensure that the patching is 'undone'
        self.mock_get_iptables_version = patch.object(iptables, 'get_iptables_version', get_iptables_version)
        self.mock_get_iptables_version.start()
        self.addCleanup(self.mock_get_iptables_version.stop)  # ensure that the patching is 'undone'

    def test_create_empty_chain_with_chain_management_true(self):
        """O01: When state: present, chain_management: true, and no rule arguments are provided, the module must create an empty chain without any default rules."""
        set_module_args({
            'state': 'present',
            'chain': 'TESTCHAIN',
            'chain_management': True,
        })

        # Mock run_command to simulate chain creation and listing
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call: check if chain exists (iptables -L TESTCHAIN)
            # Second call: create chain (iptables -N TESTCHAIN)
            # Third call: list chain to verify it's empty (iptables -nL TESTCHAIN)
            run_command.side_effect = [
                (1, '', ''),  # Chain doesn't exist yet (exit code 1 means not found)
                (0, '', ''),   # iptables -N TESTCHAIN succeeds
                (0, 'Chain TESTCHAIN (0 references)\ntarget     prot opt source               destination\n', '')  # Empty chain listing
            ]
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 3)
            # Verify the commands executed
            self.assertEqual(run_command.call_args_list[0][0][0], ['/sbin/iptables', '-t', 'filter', '-L', 'TESTCHAIN'])
            self.assertEqual(run_command.call_args_list[1][0][0], ['/sbin/iptables', '-t', 'filter', '-N', 'TESTCHAIN'])
            self.assertEqual(run_command.call_args_list[2][0][0], ['/sbin/iptables', '-t', 'filter', '-nL', 'TESTCHAIN'])

    def test_idempotent_empty_chain_creation(self):
        """O01: When chain already exists, no commands beyond a presence check should be executed, and changed must be False."""
        set_module_args({
            'state': 'present',
            'chain': 'TESTCHAIN',
            'chain_management': True,
        })

        # Mock run_command to simulate chain already exists
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call: check if chain exists (iptables -L TESTCHAIN) - returns success (0)
            run_command.return_value = (0, 'Chain TESTCHAIN (0 references)\ntarget     prot opt source               destination\n', '')
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertFalse(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 1)
            self.assertEqual(run_command.call_args[0][0], ['/sbin/iptables', '-t', 'filter', '-L', 'TESTCHAIN'])

    def test_chain_management_false_on_nonexistent_chain_fails(self):
        """O01: When chain_management: false, the module must not create new chains. Any operation on non-existent chains should fail appropriately."""
        set_module_args({
            'state': 'present',
            'chain': 'NONEXISTENT_CHAIN',
            'chain_management': False,
        })

        # Mock run_command to simulate chain doesn't exist
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = (1, '', '')  # Chain doesn't exist
            
            with self.assertRaises(AnsibleFailJson) as result:
                iptables.main()
            
            # Should fail with clear error about chain not existing
            self.assertIn('does not exist', result.exception.args[0]['msg'])
            self.assertEqual(run_command.call_count, 1)
            self.assertEqual(run_command.call_args[0][0], ['/sbin/iptables', '-t', 'filter', '-L', 'NONEXISTENT_CHAIN'])

    def test_create_chain_with_rule_arguments_creates_chain_and_rule(self):
        """O01: When rule arguments are provided, the module must manage rules according to state and honor requested action."""
        set_module_args({
            'state': 'present',
            'chain': 'TESTCHAIN',
            'chain_management': True,
            'source': '192.168.1.1',
            'jump': 'DROP',
            'comment': 'Block bad host',
        })

        # Mock run_command to simulate chain creation and rule addition
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # First call: check if chain exists -> not found
            # Second call: create chain
            # Third call: add rule to chain
            # Fourth call: list chain to verify rule exists
            run_command.side_effect = [
                (1, '', ''),  # Chain doesn't exist
                (0, '', ''),   # iptables -N TESTCHAIN
                (0, '', ''),   # iptables -A TESTCHAIN -s 192.168.1.1 -j DROP -m comment --comment "Block bad host"
                (0, 'Chain TESTCHAIN (0 references)\ntarget     prot opt source               destination\nDROP       all  --  192.168.1.1          0.0.0.0/0           /* Block bad host */\n', '')  # Chain with rule
            ]
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 4)
            # Verify the rule command was executed (not just chain creation)
            self.assertEqual(run_command.call_args_list[2][0][0][0], '/sbin/iptables')
            self.assertIn('-A', run_command.call_args_list[2][0][0])
            self.assertIn('TESTCHAIN', run_command.call_args_list[2][0][0])
            self.assertIn('-s', run_command.call_args_list[2][0][0])
            self.assertIn('192.168.1.1', run_command.call_args_list[2][0][0])
            self.assertIn('-j', run_command.call_args_list[2][0][0])
            self.assertIn('DROP', run_command.call_args_list[2][0][0])

    def test_check_mode_empty_chain_creation_reports_changed_without_execution(self):
        """O01: In check mode, the module must report accurate changed status without modifying the system."""
        set_module_args({
            'state': 'present',
            'chain': 'TESTCHAIN',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        # Mock run_command to simulate chain doesn't exist
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = (1, '', '')  # Chain doesn't exist
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertTrue(result.exception.args[0]['changed'])
            # Should only make one call to check existence, no creation calls
            self.assertEqual(run_command.call_count, 1)
            self.assertEqual(run_command.call_args[0][0], ['/sbin/iptables', '-t', 'filter', '-L', 'TESTCHAIN'])

    def test_check_mode_existing_chain_reports_unchanged_without_execution(self):
        """O01: In check mode, when chain already exists, changed must be False without executing any commands beyond presence check."""
        set_module_args({
            'state': 'present',
            'chain': 'TESTCHAIN',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        # Mock run_command to simulate chain exists
        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            run_command.return_value = (0, 'Chain TESTCHAIN (0 references)\ntarget     prot opt source               destination\n', '')
            
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            
            self.assertFalse(result.exception.args[0]['changed'])
            self.assertEqual(run_command.call_count, 1)
            self.assertEqual(run_command.call_args[0][0], ['/sbin/iptables', '-t', 'filter', '-L', 'TESTCHAIN'])
