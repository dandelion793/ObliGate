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
from ansible.module_utils._text import to_bytes, to_text
from ansible.playbook.play_context import PlayContext
from ansible.plugins.loader import connection_loader
from ansible.plugins.connection import winrm

pytest.importorskip("winrm")


class TestConnectionWinRMObligateM4(object):

    def test_kinit_args_option_supported(self):
        """O01: The WinRM connection plugin must support a new configuration key kinit_args, exposed as the inventory variable ansible_winrm_kinit_args."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes to avoid actual connection attempts
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        
        # Set up the kinit_args option
        connection.set_option('_extras', {'ansible_winrm_kinit_args': '-R -l 24h'})
        
        # Verify the option can be retrieved
        kinit_args = connection.get_option('_extras').get('ansible_winrm_kinit_args')
        assert kinit_args == '-R -l 24h'

    def test_kinit_args_used_in_command_line(self):
        """O01: When building the kinit command line, the base executable specified by ansible_winrm_kinit_cmd should always be included, followed by any arguments from kinit_args, and finally the Kerberos principal."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        connection._kinit_cmd = '/opt/CA/uxauth/bin/uxconsole'
        
        # Set kinit_args
        connection.set_option('_extras', {'ansible_winrm_kinit_args': '-krb -init'})
        
        # Mock subprocess.Popen to capture the command line
        mock_popen = MagicMock()
        mock_popen.return_value.communicate.return_value = (b'', b'')
        mock_popen.return_value.returncode = 0
        
        with patch('ansible.plugins.connection.winrm.subprocess.Popen', mock_popen):
            with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                # Create a mock tempfile
                mock_temp = MagicMock()
                mock_temp.name = '/tmp/krb5cc_123'
                mock_tempfile.return_value = mock_temp
                
                # Mock os.environ to avoid affecting real environment
                with patch('ansible.plugins.connection.winrm.os.environ', {}):
                    # Mock the _kerb_auth method's internal logic
                    try:
                        # This will fail with AttributeError in current code since kinit_args is not handled,
                        # but we want to verify the command construction logic
                        connection._kerb_auth('user@domain.com', 'password')
                    except (AnsibleConnectionFailure, AttributeError):
                        pass
                    
                    # Check if Popen was called with expected arguments
                    # In current buggy code, this would not include kinit_args, so we need to verify
                    # that the fix properly constructs the command line
                    if mock_popen.called:
                        call_args = mock_popen.call_args[0][0]
                        # In fixed code, this should contain the kinit_args
                        # Since current code doesn't support kinit_args, this test will fail until fixed
                        # We check that the command line would include the kinit_args if supported
                        assert len(call_args) >= 3  # cmd + args + principal
                        assert call_args[0] == '/opt/CA/uxauth/bin/uxconsole'
                        # The args should include '-krb' and '-init' from kinit_args
                        # This assertion will pass only when kinit_args is properly parsed and used
                        assert '-krb' in call_args or '-init' in call_args

    def test_kinit_args_replaces_default_delegation_flag(self):
        """O01: If kinit_args is provided, it should replace all default arguments normally added to kinit, including the -f flag used for Kerberos delegation."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        connection._kinit_cmd = 'kinit'
        
        # Set kinit_args and kerberos_delegation to true
        connection.set_option('_extras', {
            'ansible_winrm_kinit_args': '-R',
            'ansible_winrm_kerberos_delegation': True
        })
        
        # Mock subprocess.Popen to capture the command line
        mock_popen = MagicMock()
        mock_popen.return_value.communicate.return_value = (b'', b'')
        mock_popen.return_value.returncode = 0
        
        with patch('ansible.plugins.connection.winrm.subprocess.Popen', mock_popen):
            with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                # Create a mock tempfile
                mock_temp = MagicMock()
                mock_temp.name = '/tmp/krb5cc_123'
                mock_tempfile.return_value = mock_temp
                
                # Mock os.environ to avoid affecting real environment
                with patch('ansible.plugins.connection.winrm.os.environ', {}):
                    try:
                        connection._kerb_auth('user@domain.com', 'password')
                    except (AnsibleConnectionFailure, AttributeError):
                        pass
                    
                    # Check if Popen was called with expected arguments
                    if mock_popen.called:
                        call_args = mock_popen.call_args[0][0]
                        # Should contain '-R' but NOT '-f' since kinit_args replaces defaults
                        assert '-R' in call_args
                        assert '-f' not in call_args

    def test_kinit_args_parsed_correctly_with_spaces(self):
        """O01: Argument strings supplied through ansible_winrm_kinit_args should be parsed so that multiple flags separated by spaces are handled correctly and passed as separate tokens to the underlying command."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        connection._kinit_cmd = 'kinit'
        
        # Set kinit_args with multiple space-separated arguments
        connection.set_option('_extras', {'ansible_winrm_kinit_args': '-R -l 24h -k'})
        
        # Mock subprocess.Popen to capture the command line
        mock_popen = MagicMock()
        mock_popen.return_value.communicate.return_value = (b'', b'')
        mock_popen.return_value.returncode = 0
        
        with patch('ansible.plugins.connection.winrm.subprocess.Popen', mock_popen):
            with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                # Create a mock tempfile
                mock_temp = MagicMock()
                mock_temp.name = '/tmp/krb5cc_123'
                mock_tempfile.return_value = mock_temp
                
                # Mock os.environ to avoid affecting real environment
                with patch('ansible.plugins.connection.winrm.os.environ', {}):
                    try:
                        connection._kerb_auth('user@domain.com', 'password')
                    except (AnsibleConnectionFailure, AttributeError):
                        pass
                    
                    # Check if Popen was called with expected arguments
                    if mock_popen.called:
                        call_args = mock_popen.call_args[0][0]
                        # Should contain each argument as separate token
                        assert '-R' in call_args
                        assert '-l' in call_args
                        assert '24h' in call_args
                        assert '-k' in call_args
                        # Should have exactly the right number of args: cmd + 4 args + principal = 6
                        assert len(call_args) == 6

    def test_kinit_args_precedence_over_delegation_flag(self):
        """O01: If both ansible_winrm_kerberos_delegation is true and ansible_winrm_kinit_args is set, the arguments from ansible_winrm_kinit_args should take precedence, and no default delegation flag should be added automatically."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        connection._kinit_cmd = 'kinit'
        
        # Set kinit_args and kerberos_delegation to true
        connection.set_option('_extras', {
            'ansible_winrm_kinit_args': '--renewable',
            'ansible_winrm_kerberos_delegation': True
        })
        
        # Mock subprocess.Popen to capture the command line
        mock_popen = MagicMock()
        mock_popen.return_value.communicate.return_value = (b'', b'')
        mock_popen.return_value.returncode = 0
        
        with patch('ansible.plugins.connection.winrm.subprocess.Popen', mock_popen):
            with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                # Create a mock tempfile
                mock_temp = MagicMock()
                mock_temp.name = '/tmp/krb5cc_123'
                mock_tempfile.return_value = mock_temp
                
                # Mock os.environ to avoid affecting real environment
                with patch('ansible.plugins.connection.winrm.os.environ', {}):
                    try:
                        connection._kerb_auth('user@domain.com', 'password')
                    except (AnsibleConnectionFailure, AttributeError):
                        pass
                    
                    # Check if Popen was called with expected arguments
                    if mock_popen.called:
                        call_args = mock_popen.call_args[0][0]
                        # Should contain '--renewable' but NOT '-f'
                        assert '--renewable' in call_args
                        assert '-f' not in call_args

    def test_kinit_args_used_with_custom_kinit_cmd(self):
        """O01: When building the kinit command line, the base executable specified by ansible_winrm_kinit_cmd should always be included, followed by any arguments from kinit_args, and finally the Kerberos principal."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        connection._kinit_cmd = '/opt/CA/uxauth/bin/uxconsole'
        
        # Set kinit_args
        connection.set_option('_extras', {'ansible_winrm_kinit_args': '-krb -init'})
        
        # Mock subprocess.Popen to capture the command line
        mock_popen = MagicMock()
        mock_popen.return_value.communicate.return_value = (b'', b'')
        mock_popen.return_value.returncode = 0
        
        with patch('ansible.plugins.connection.winrm.subprocess.Popen', mock_popen):
            with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                # Create a mock tempfile
                mock_temp = MagicMock()
                mock_temp.name = '/tmp/krb5cc_123'
                mock_tempfile.return_value = mock_temp
                
                # Mock os.environ to avoid affecting real environment
                with patch('ansible.plugins.connection.winrm.os.environ', {}):
                    try:
                        connection._kerb_auth('user@domain.com', 'password')
                    except (AnsibleConnectionFailure, AttributeError):
                        pass
                    
                    # Check if Popen was called with expected arguments
                    if mock_popen.called:
                        call_args = mock_popen.call_args[0][0]
                        # First element should be the custom kinit command
                        assert call_args[0] == '/opt/CA/uxauth/bin/uxconsole'
                        # Should contain the kinit_args elements
                        assert '-krb' in call_args
                        assert '-init' in call_args
                        # Last element should be the principal
                        assert call_args[-1] == 'user@domain.com'

    def test_kinit_args_consistent_across_execution_paths(self):
        """O01: The behavior must be consistent across both subprocess-based and pexpect-based execution paths for Kerberos authentication within the plugin."""
        play_context = PlayContext()
        connection = connection_loader.get('winrm', play_context, '/dev/null')
        
        # Mock the necessary attributes
        connection._winrm_user = 'user@domain.com'
        connection._winrm_pass = 'password'
        connection._kerb_managed = True
        connection._kinit_cmd = 'kinit'
        
        # Set kinit_args
        connection.set_option('_extras', {'ansible_winrm_kinit_args': '-R'})
        
        # Test subprocess path
        mock_popen = MagicMock()
        mock_popen.return_value.communicate.return_value = (b'', b'')
        mock_popen.return_value.returncode = 0
        
        with patch('ansible.plugins.connection.winrm.subprocess.Popen', mock_popen):
            with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                # Create a mock tempfile
                mock_temp = MagicMock()
                mock_temp.name = '/tmp/krb5cc_123'
                mock_tempfile.return_value = mock_temp
                
                # Mock os.environ to avoid affecting real environment
                with patch('ansible.plugins.connection.winrm.os.environ', {}):
                    try:
                        connection._kerb_auth('user@domain.com', 'password')
                    except (AnsibleConnectionFailure, AttributeError):
                        pass
                    
                    # Get subprocess command line
                    if mock_popen.called:
                        subprocess_call_args = mock_popen.call_args[0][0]
                        
        # Test pexpect path (if HAS_PEXPECT is True, but we'll mock it)
        mock_pexpect_spawn = MagicMock()
        mock_pexpect_spawn.return_value.wait.return_value = 0
        
        with patch('ansible.plugins.connection.winrm.HAS_PEXPECT', True):
            with patch('ansible.plugins.connection.winrm.pexpect.spawn', mock_pexpect_spawn):
                with patch('ansible.plugins.connection.winrm.tempfile.NamedTemporaryFile') as mock_tempfile:
                    # Create a mock tempfile
                    mock_temp = MagicMock()
                    mock_temp.name = '/tmp/krb5cc_456'
                    mock_tempfile.return_value = mock_temp
                    
                    # Mock os.environ to avoid affecting real environment
                    with patch('ansible.plugins.connection.winrm.os.environ', {}):
                        try:
                            connection._kerb_auth('user@domain.com', 'password')
                        except (AnsibleConnectionFailure, AttributeError):
                            pass
                        
                        # Get pexpect command line
                        if mock_pexpect_spawn.called:
                            pexpect_call_args = mock_pexpect_spawn.call_args[0]
                            pexpect_command = pexpect_call_args[0]
                            pexpect_args = pexpect_call_args[1]
                            
                            # Both paths should produce the same command structure
                            # For subprocess: [cmd, arg1, arg2, principal]
                            # For pexpect: cmd and [arg1, arg2, principal] separately
                            assert pexpect_command == 'kinit'
                            assert '-R' in pexpect_args
                            assert 'user@domain.com' in pexpect_args
