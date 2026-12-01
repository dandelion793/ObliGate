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


class TestObligateNogrM4(ModuleTestCase):

    def setUp(self):
        super(TestObligateNogrM4, self).setUp()
        self.mock_get_bin_path = patch.object(basic.AnsibleModule, 'get_bin_path', get_bin_path)
        self.mock_get_bin_path.start()
        self.addCleanup(self.mock_get_bin_path.stop)  # ensure that the patching is 'undone'
        self.mock_get_iptables_version = patch.object(iptables, 'get_iptables_version', get_iptables_version)
        self.mock_get_iptables_version.start()
        self.addCleanup(self.mock_get_iptables_version.stop)  # ensure that the patching is 'undone'

    def test_chain_creation_empty_when_no_rule_args(self):
        """O01: When state: present, chain_management: true, and no rule arguments are provided, the module must create an empty chain without any default rules."""
        set_module_args({
            'chain': 'TESTCHAIN',
            'state': 'present',
            'chain_management': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist initially
            run_command.side_effect = [
                (1, '', ''),  # First call: iptables -t filter -L TESTCHAIN -> fails (chain doesn't exist)
                (0, '', ''),  # Second call: iptables -t filter -N TESTCHAIN -> success
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            self.assertTrue(result.exception.args[0]['changed'])

        # Verify only chain creation command was executed, no rule insertion
        self.assertEqual(run_command.call_count, 2)
        # First call checks existence
        self.assertEqual(run_command.call_args_list[0][0][0][:4], ['/sbin/iptables', '-t', 'filter', '-L'])
        self.assertEqual(run_command.call_args_list[0][0][0][4], 'TESTCHAIN')
        # Second call creates chain
        self.assertEqual(run_command.call_args_list[1][0][0][:4], ['/sbin/iptables', '-t', 'filter', '-N'])
        self.assertEqual(run_command.call_args_list[1][0][0][4], 'TESTCHAIN')

    def test_chain_creation_idempotent_when_exists(self):
        """O01: The operation must be idempotent: if the chain already exists, no commands beyond a presence check should be executed, and changed must be False."""
        set_module_args({
            'chain': 'TESTCHAIN',
            'state': 'present',
            'chain_management': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain already exists
            run_command.return_value = (0, '', '')
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            self.assertFalse(result.exception.args[0]['changed'])

        # Only one command should be executed: the existence check
        self.assertEqual(run_command.call_count, 1)
        self.assertEqual(run_command.call_args[0][0][:4], ['/sbin/iptables', '-t', 'filter', '-L'])
        self.assertEqual(run_command.call_args[0][0][4], 'TESTCHAIN')

    def test_chain_management_false_fails_on_nonexistent_chain(self):
        """O01: When chain_management: false, the module must not create new chains. Any operation on non-existent chains should fail appropriately."""
        set_module_args({
            'chain': 'NONEXISTENT',
            'state': 'present',
            'chain_management': False,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist
            run_command.return_value = (1, '', '')
            with self.assertRaises(AnsibleFailJson) as result:
                iptables.main()

        # Should fail with clear error about chain not existing
        self.assertIn('does not exist', result.exception.args[0]['msg'])
        self.assertIn('NONEXISTENT', result.exception.args[0]['msg'])

    def test_chain_creation_with_rule_args_still_creates_chain(self):
        """O01: When rule arguments are provided, chain creation should occur as a side-effect if required for rule management."""
        set_module_args({
            'chain': 'TESTCHAIN',
            'state': 'present',
            'chain_management': True,
            'source': '192.168.1.0/24',
            'jump': 'ACCEPT',
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist initially
            run_command.side_effect = [
                (1, '', ''),  # Check if chain exists -> fails
                (0, '', ''),  # Create chain -> success
                (0, '', ''),  # Add rule -> success
            ]
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            self.assertTrue(result.exception.args[0]['changed'])

        # Should execute 3 commands: check existence, create chain, add rule
        self.assertEqual(run_command.call_count, 3)
        # First: check existence
        self.assertEqual(run_command.call_args_list[0][0][0][:4], ['/sbin/iptables', '-t', 'filter', '-L'])
        self.assertEqual(run_command.call_args_list[0][0][0][4], 'TESTCHAIN')
        # Second: create chain
        self.assertEqual(run_command.call_args_list[1][0][0][:4], ['/sbin/iptables', '-t', 'filter', '-N'])
        self.assertEqual(run_command.call_args_list[1][0][0][4], 'TESTCHAIN')
        # Third: add rule (should not have default rule added)
        self.assertEqual(run_command.call_args_list[2][0][0][:4], ['/sbin/iptables', '-t', 'filter', '-A'])
        self.assertEqual(run_command.call_args_list[2][0][0][4], 'TESTCHAIN')

    def test_check_mode_reports_accurate_changed_status(self):
        """O01: In check mode, the module must report an accurate changed status without modifying the system."""
        set_module_args({
            'chain': 'TESTCHAIN',
            'state': 'present',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain doesn't exist
            run_command.return_value = (1, '', '')
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            self.assertTrue(result.exception.args[0]['changed'])

        # In check mode, should only do existence check, no chain creation
        self.assertEqual(run_command.call_count, 1)
        self.assertEqual(run_command.call_args[0][0][:4], ['/sbin/iptables', '-t', 'filter', '-L'])
        self.assertEqual(run_command.call_args[0][0][4], 'TESTCHAIN')

    def test_check_mode_idempotent_when_chain_exists(self):
        """O01: In check mode, when chain already exists, changed must be False."""
        set_module_args({
            'chain': 'TESTCHAIN',
            'state': 'present',
            'chain_management': True,
            '_ansible_check_mode': True,
        })

        with patch.object(basic.AnsibleModule, 'run_command') as run_command:
            # Simulate chain exists
            run_command.return_value = (0, '', '')
            with self.assertRaises(AnsibleExitJson) as result:
                iptables.main()
            self.assertFalse(result.exception.args[0]['changed'])

        # Should only do existence check
        self.assertEqual(run_command.call_count, 1)
        self.assertEqual(run_command.call_args[0][0][:4], ['/sbin/iptables', '-t', 'filter', '-L'])
        self.assertEqual(run_command.call_args[0][0][4], 'TESTCHAIN')
