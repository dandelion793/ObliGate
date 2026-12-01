# test/units/plugins/action/test_obligate_m4.py
import pytest
from unittest.mock import MagicMock, patch

from ansible.module_utils.facts.hardware.freebsd import FreeBSDHardware
from ansible.module_utils.facts.hardware.openbsd import OpenBSDHardware
from ansible.module_utils.facts.sysctl import get_sysctl


class TestUptimeSecondsBSDFacts:
    """Tests for BSD uptime_seconds fact collection as specified in the change request."""

    @pytest.fixture
    def mock_module(self):
        """Create a mock module with run_command that can be configured."""
        module = MagicMock()
        module.get_bin_path.return_value = '/sbin/sysctl'
        module.run_command = MagicMock()
        return module

    def test_freebsd_hardware_populate_includes_uptime_seconds_when_sysctl_available(self, mock_module):
        """O01: The fact-gathering logic for BSD-based systems must provide an `uptime_seconds` fact."""
        # Setup mock to return kern.boottime from sysctl
        mock_module.run_command.return_value = (0, '1609459200\n', '')
        
        # Create FreeBSDHardware instance with mock module
        hardware = FreeBSDHardware()
        hardware.module = mock_module
        
        # Mock time.time() to return a known value for deterministic calculation
        with patch('ansible.module_utils.facts.hardware.freebsd.time.time') as mock_time:
            mock_time.return_value = 1609459200 + 3600  # 1 hour later
            
            # Call populate - this should now include uptime_seconds if implemented correctly
            facts = hardware.populate()
            
            # The current code doesn't implement uptime_seconds for FreeBSD, so this should fail initially
            # After fix, it should be present
            assert 'uptime_seconds' in facts
            assert facts['uptime_seconds'] == 3600

    def test_openbsd_hardware_populate_includes_uptime_seconds(self, mock_module):
        """O01: The main OpenBSD hardware facts population logic must incorporate the `uptime_seconds` fact."""
        # Setup mock to return kern.boottime from sysctl
        mock_module.run_command.return_value = (0, 'hw.ncpu: 4\nkern.boottime: 1609459200\n', '')
        
        # Create OpenBSDHardware instance with mock module
        hardware = OpenBSDHardware()
        hardware.module = mock_module
        
        # Mock time.time() to return a known value for deterministic calculation
        with patch('ansible.module_utils.facts.hardware.openbsd.time.time') as mock_time:
            mock_time.return_value = 1609459200 + 7200  # 2 hours later
            
            # Call populate
            facts = hardware.populate()
            
            # The current code already has get_uptime_facts but it may not be properly integrated
            # or may have issues with sysctl parsing
            assert 'uptime_seconds' in facts
            assert facts['uptime_seconds'] == 7200

    def test_get_sysctl_parses_kern_boottime_correctly(self, mock_module):
        """O01: The boot time must be retrieved by running the command `sysctl -n kern.boottime`."""
        # Test that get_sysctl can parse kern.boottime output correctly
        # Simulate sysctl -n kern.boottime output
        mock_module.run_command.return_value = (0, '1609459200\n', '')
        
        # Call get_sysctl with kern prefix
        result = get_sysctl(mock_module, ['kern.boottime'])
        
        # Should contain kern.boottime key with numeric value
        assert 'kern.boottime' in result
        assert result['kern.boottime'] == '1609459200'

    def test_get_sysctl_handles_multiline_sysctl_output(self, mock_module):
        """O01: The function for collecting sysctl facts must parse both single-line and multiline sysctl outputs."""
        # Simulate multiline output where continuation lines start with whitespace
        mock_module.run_command.return_value = (
            0, 
            'kern.boottime: { sec = 1609459200, usec = 123456 }\n'
            '  sec = 1609459200, usec = 123456\n'
            'hw.model: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz\n', 
            ''
        )
        
        result = get_sysctl(mock_module, ['kern', 'hw'])
        
        # Should parse both lines and preserve the multiline value
        assert 'kern.boottime' in result
        assert 'hw.model' in result
        assert result['kern.boottime'] == '{ sec = 1609459200, usec = 123456 }\n  sec = 1609459200, usec = 123456'

    def test_get_sysctl_handles_different_delimiters(self, mock_module):
        """O01: The sysctl facts collection must support splitting on `=`, `:`, or space delimiters."""
        # Test with different delimiter formats
        test_cases = [
            ('kern.boottime = 1609459200', 'kern.boottime', '1609459200'),
            ('kern.boottime: 1609459200', 'kern.boottime', '1609459200'),
            ('kern.boottime 1609459200', 'kern.boottime', '1609459200'),
        ]
        
        for output, expected_key, expected_value in test_cases:
            mock_module.run_command.return_value = (0, output + '\n', '')
            result = get_sysctl(mock_module, ['kern.boottime'])
            assert expected_key in result
            assert result[expected_key] == expected_value

    def test_get_sysctl_logs_warning_for_unparseable_line(self, mock_module, caplog):
        """O01: If a line cannot be parsed, a warning must be logged."""
        # Simulate unparseable line
        mock_module.run_command.return_value = (0, 'invalid line format\nkern.boottime: 1609459200\n', '')
        
        result = get_sysctl(mock_module, ['kern.boottime'])
        
        # Should contain the valid key
        assert 'kern.boottime' in result
        assert result['kern.boottime'] == '1609459200'
        
        # Should log warning for invalid line
        assert "Unable to split sysctl line (invalid line format)" in caplog.text

    def test_get_sysctl_returns_empty_dict_on_sysctl_failure(self, mock_module, caplog):
        """O01: If sysctl command fails, return empty dict and log warning."""
        # Simulate sysctl command failure
        mock_module.run_command.return_value = (1, '', 'sysctl: unknown oid')
        
        result = get_sysctl(mock_module, ['kern.boottime'])
        
        # Should return empty dict
        assert result == {}
        
        # Should log warning
        assert "Unable to read sysctl:" in caplog.text

    def test_get_sysctl_raises_value_error_when_sysctl_binary_missing(self, mock_module):
        """O01: If sysctl command cannot be found, a ValueError must be raised."""
        # Simulate sysctl binary not found
        mock_module.get_bin_path.return_value = None
        
        with pytest.raises(ValueError) as exc_info:
            get_sysctl(mock_module, ['kern.boottime'])
        
        assert "sysctl" in str(exc_info.value)
