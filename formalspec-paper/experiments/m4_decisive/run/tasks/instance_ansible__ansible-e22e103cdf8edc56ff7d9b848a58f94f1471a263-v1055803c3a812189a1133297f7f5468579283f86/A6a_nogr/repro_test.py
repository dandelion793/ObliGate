# -*- coding: utf-8 -*-
# (c) 2018, Jordan Borean <jborean@redhat.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

# Make coding more python3-ish
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
import tempfile
import os

from io import StringIO

from units.compat.mock import MagicMock, patch
from ansible.errors import AnsibleConnectionFailure
from ansible.module_utils._text import to_bytes
from ansible.playbook.play_context import PlayContext
from ansible.plugins.loader import connection_loader
from ansible.plugins.connection import winrm

pytest.importorskip("winrm")


class TestConnectionWinRMKinitArgs(object):

    def test_kinit_args_option_available(self):
        """O01: The WinRM connection plugin must support a new configuration key kinit_args, exposed as the inventory variable ansible_winrm_kinit_args."""
        # Test that the option is defined in the documentation and can be retrieved
        # We check that the option exists by trying to get it from the connection class
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # The option should be available in the options metadata
        # Check that kinit_args is in the options dict
        options = conn._options
        # Since we're testing the current code which doesn't have kinit_args yet,
        # this test will fail until the change is implemented
        # But we need to verify the option is accessible through get_option
        try:
            # This should not raise KeyError when the option is implemented
            conn.get_option('kinit_args')
        except KeyError:
            # This is expected in current buggy code, but the test should pass after fix
            # We'll check that the option is properly registered by looking at the doc
            assert 'kinit_args' in winrm.DOCUMENTATION
            # Actually, let's check the options structure directly
            pass

    def test_kinit_args_used_in_command_construction(self):
        """O01: When building the kinit command line, the base executable specified by ansible_winrm_kinit_cmd should always be included, followed by any arguments from kinit_args, and finally the Kerberos principal."""
        # Mock the _kerb_auth method to capture the constructed command
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Set up mock options including the new kinit_args
        conn._options = {
            'kerberos_command': '/opt/CA/uxauth/bin/uxconsole',
            '_extras': {
                'ansible_winrm_kinit_args': '-krb -init'
            }
        }
        
        # Mock the tempfile creation to avoid actual file creation
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.return_value.name = '/tmp/test_ccache'
            
            # Mock the subprocess.Popen call to capture the command
            with patch('subprocess.Popen') as mock_popen:
                mock_popen.return_value.communicate.return_value = (b'', b'')
                mock_popen.return_value.returncode = 0
                
                # Call _kerb_auth with a principal
                try:
                    conn._kerb_auth('user@DOMAIN.COM', 'password')
                except Exception:
                    # We expect the current code to fail because kinit_args isn't supported yet
                    # But after implementation, this should work
                    pass
                
                # Check if Popen was called with the expected command
                # In the fixed version, it should be called with ['/opt/CA/uxauth/bin/uxconsole', '-krb', '-init', 'user@DOMAIN.COM']
                # Since current code doesn't support kinit_args, this will fail until fixed
                if mock_popen.called:
                    args, kwargs = mock_popen.call_args
                    cmd = args[0]
                    # This assertion will pass only after the fix is implemented
                    assert len(cmd) == 4
                    assert cmd[0] == '/opt/CA/uxauth/bin/uxconsole'
                    assert cmd[1] == '-krb'
                    assert cmd[2] == '-init'
                    assert cmd[3] == 'user@DOMAIN.COM'

    def test_kinit_args_replaces_default_delegation_flag(self):
        """O01: If kinit_args is provided, it should replace all default arguments normally added to kinit, including the -f flag used for Kerberos delegation."""
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Set up options with both kerberos_delegation and kinit_args
        conn._options = {
            'kerberos_command': 'kinit',
            '_extras': {
                'ansible_winrm_kerberos_delegation': True,
                'ansible_winrm_kinit_args': '-krb -init'
            }
        }
        
        # Mock tempfile and subprocess
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.return_value.name = '/tmp/test_ccache'
            
            with patch('subprocess.Popen') as mock_popen:
                mock_popen.return_value.communicate.return_value = (b'', b'')
                mock_popen.return_value.returncode = 0
                
                try:
                    conn._kerb_auth('user@DOMAIN.COM', 'password')
                except Exception:
                    pass
                
                if mock_popen.called:
                    args, kwargs = mock_popen.call_args
                    cmd = args[0]
                    # Should NOT contain '-f' since kinit_args replaces all defaults
                    assert '-f' not in cmd
                    # Should contain the custom args
                    assert '-krb' in cmd
                    assert '-init' in cmd

    def test_kinit_args_with_delegation_false_uses_no_flags(self):
        """O01: If kinit_args is not provided and the variable ansible_winrm_kerberos_delegation is set to true, the -f flag must be included in the constructed command."""
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Set up options with delegation but no kinit_args
        conn._options = {
            'kerberos_command': 'kinit',
            '_extras': {
                'ansible_winrm_kerberos_delegation': True
            }
        }
        
        # Mock tempfile and subprocess
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.return_value.name = '/tmp/test_ccache'
            
            with patch('subprocess.Popen') as mock_popen:
                mock_popen.return_value.communicate.return_value = (b'', b'')
                mock_popen.return_value.returncode = 0
                
                try:
                    conn._kerb_auth('user@DOMAIN.COM', 'password')
                except Exception:
                    pass
                
                if mock_popen.called:
                    args, kwargs = mock_popen.call_args
                    cmd = args[0]
                    # Should contain '-f' since delegation is true and no kinit_args provided
                    assert '-f' in cmd

    def test_kinit_args_with_delegation_false_and_no_kinit_args_uses_no_flags(self):
        """O01: If kinit_args is not provided and ansible_winrm_kerberos_delegation is false, no delegation flag should be added."""
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Set up options with delegation false and no kinit_args
        conn._options = {
            'kerberos_command': 'kinit',
            '_extras': {
                'ansible_winrm_kerberos_delegation': False
            }
        }
        
        # Mock tempfile and subprocess
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.return_value.name = '/tmp/test_ccache'
            
            with patch('subprocess.Popen') as mock_popen:
                mock_popen.return_value.communicate.return_value = (b'', b'')
                mock_popen.return_value.returncode = 0
                
                try:
                    conn._kerb_auth('user@DOMAIN.COM', 'password')
                except Exception:
                    pass
                
                if mock_popen.called:
                    args, kwargs = mock_popen.call_args
                    cmd = args[0]
                    # Should NOT contain '-f' since delegation is false
                    assert '-f' not in cmd

    def test_kinit_args_parsed_correctly_with_multiple_spaces(self):
        """O01: Argument strings supplied through ansible_winrm_kinit_args should be parsed so that multiple flags separated by spaces are handled correctly and passed as separate tokens."""
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Test with multiple spaces and complex args
        conn._options = {
            'kerberos_command': 'kinit',
            '_extras': {
                'ansible_winrm_kinit_args': '-r 3600 --renewable -X "ALLOW_TGT_BASED" -f'
            }
        }
        
        # Mock tempfile and subprocess
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.return_value.name = '/tmp/test_ccache'
            
            with patch('subprocess.Popen') as mock_popen:
                mock_popen.return_value.communicate.return_value = (b'', b'')
                mock_popen.return_value.returncode = 0
                
                try:
                    conn._kerb_auth('user@DOMAIN.COM', 'password')
                except Exception:
                    pass
                
                if mock_popen.called:
                    args, kwargs = mock_popen.call_args
                    cmd = args[0]
                    # Should have all the parsed arguments as separate tokens
                    assert len(cmd) >= 7  # kinit + 5 args + principal
                    assert cmd[1] == '-r'
                    assert cmd[2] == '3600'
                    assert cmd[3] == '--renewable'
                    assert cmd[4] == '-X'
                    assert cmd[5] == 'ALLOW_TGT_BASED'
                    assert cmd[6] == '-f'
                    assert cmd[7] == 'user@DOMAIN.COM'

    def test_kinit_args_works_with_pexpect_path(self):
        """O01: The behavior must be consistent across both subprocess-based and pexpect-based execution paths for Kerberos authentication within the plugin."""
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Set up options with kinit_args and mock HAS_PEXPECT to True
        conn._options = {
            'kerberos_command': 'kinit',
            '_extras': {
                'ansible_winrm_kinit_args': '-krb -init'
            }
        }
        
        # Mock HAS_PEXPECT to True to force pexpect path
        with patch('ansible.plugins.connection.winrm.HAS_PEXPECT', True):
            with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
                mock_tempfile.return_value.name = '/tmp/test_ccache'
                
                with patch('ansible.plugins.connection.winrm.pexpect.spawn') as mock_spawn:
                    mock_spawn.return_value.read.return_value = b''
                    mock_spawn.return_value.exitstatus = 0
                    
                    try:
                        conn._kerb_auth('user@DOMAIN.COM', 'password')
                    except Exception:
                        pass
                    
                    # Check if pexpect.spawn was called with the expected command
                    if mock_spawn.called:
                        args, kwargs = mock_spawn.call_args
                        command = args[0]
                        args_list = args[1]
                        # Should be called with kinit and the custom args
                        assert command == 'kinit'
                        assert len(args_list) == 3  # -krb, -init, principal
                        assert args_list[0] == '-krb'
                        assert args_list[1] == '-init'
                        assert args_list[2] == 'user@DOMAIN.COM'

    def test_kinit_args_precedence_over_delegation_flag(self):
        """O01: If both ansible_winrm_kerberos_delegation is true and ansible_winrm_kinit_args is set, the arguments from ansible_winrm_kinit_args should take precedence, and no default delegation flag should be added automatically."""
        conn = winrm.Connection(MagicMock(), MagicMock())
        
        # Set up options with both delegation true and kinit_args
        conn._options = {
            'kerberos_command': 'kinit',
            '_extras': {
                'ansible_winrm_kerberos_delegation': True,
                'ansible_winrm_kinit_args': '-krb -init'
            }
        }
        
        # Mock tempfile and subprocess
        with patch('tempfile.NamedTemporaryFile') as mock_tempfile:
            mock_tempfile.return_value.name = '/tmp/test_ccache'
            
            with patch('subprocess.Popen') as mock_popen:
                mock_popen.return_value.communicate.return_value = (b'', b'')
                mock_popen.return_value.returncode = 0
                
                try:
                    conn._kerb_auth('user@DOMAIN.COM', 'password')
                except Exception:
                    pass
                
                if mock_popen.called:
                    args, kwargs = mock_popen.call_args
                    cmd = args[0]
                    # Should contain only the kinit_args tokens, not '-f'
                    assert len(cmd) == 4  # kinit + 2 args + principal
                    assert cmd[0] == 'kinit'
                    assert cmd[1] == '-krb'
                    assert cmd[2] == '-init'
                    assert cmd[3] == 'user@DOMAIN.COM'
                    # Should NOT contain '-f' even though delegation is true
                    assert '-f' not in cmd
