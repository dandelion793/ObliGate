# (c) 2023, Ansible Team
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

from __future__ import annotations

import pytest
from unittest.mock import MagicMock, patch, mock_open

from ansible.module_utils.facts.hardware.linux import LinuxHardware


class TestObligateM4:
    """Test cases for get_sysinfo_facts method on s390 systems."""

    @pytest.fixture
    def linux_hardware(self):
        """Create a LinuxHardware instance with mocked module."""
        module = MagicMock()
        module.get_bin_path.return_value = None
        module.run_command.return_value = (0, "", "")
        module.warn = MagicMock()
        
        # Create LinuxHardware instance
        hardware = LinuxHardware(module)
        return hardware

    def test_get_sysinfo_facts_absent_proc_sysinfo_returns_empty_dict(self, linux_hardware):
        """O01: 'LinuxHardware.get_sysinfo_facts' returns '{}' when '/proc/sysinfo' is absent"""
        # Mock os.path.exists to return False for /proc/sysinfo
        with patch('os.path.exists') as mock_exists:
            mock_exists.return_value = False
            
            # Import the method inside the test to avoid import errors if not implemented
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            assert result == {}

    def test_get_sysinfo_facts_present_proc_sysinfo_returns_expected_keys(self, linux_hardware):
        """O01: when present, returns a mapping with exactly the keys system_vendor, 'product_name', 'product_serial', 'product_version', and 'product_uuid'"""
        # Mock /proc/sysinfo content with all required fields
        sysinfo_content = """Manufacturer: IBM
Type: z15
Sequence Code: 000123456789
"""
        
        with patch('os.path.exists') as mock_exists, \
             patch('ansible.module_utils.facts.utils.get_file_content') as mock_get_content:
            mock_exists.return_value = True
            mock_get_content.return_value = sysinfo_content
            
            # Import the method inside the test
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            expected_keys = {'system_vendor', 'product_name', 'product_serial', 'product_version', 'product_uuid'}
            assert set(result.keys()) == expected_keys

    def test_get_sysinfo_facts_serial_without_leading_zeros(self, linux_hardware):
        """O01: Values come from lines beginning with 'Manufacturer:', 'Type:', and 'Sequence' Code:, with leading zeros removed from the serial"""
        # Mock /proc/sysinfo content with leading zeros in serial
        sysinfo_content = """Manufacturer: IBM Corporation
Type: z14
Sequence Code: 0000012345
"""
        
        with patch('os.path.exists') as mock_exists, \
             patch('ansible.module_utils.facts.utils.get_file_content') as mock_get_content:
            mock_exists.return_value = True
            mock_get_content.return_value = sysinfo_content
            
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            # Serial should be '12345' (leading zeros removed)
            assert result['product_serial'] == '12345'

    def test_get_sysinfo_facts_missing_fields_remain_na(self, linux_hardware):
        """O01: any key not discovered remains '\"NA\"'"""
        # Mock /proc/sysinfo content with only Manufacturer line
        sysinfo_content = """Manufacturer: IBM
"""
        
        with patch('os.path.exists') as mock_exists, \
             patch('ansible.module_utils.facts.utils.get_file_content') as mock_get_content:
            mock_exists.return_value = True
            mock_get_content.return_value = sysinfo_content
            
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            # Only system_vendor should be set, others should be 'NA'
            assert result['system_vendor'] == 'IBM'
            assert result['product_name'] == 'NA'
            assert result['product_serial'] == 'NA'
            assert result['product_version'] == 'NA'
            assert result['product_uuid'] == 'NA'

    def test_get_sysinfo_facts_all_fields_present(self, linux_hardware):
        """O01: when present, returns a mapping with exactly the keys system_vendor, 'product_name', 'product_serial', 'product_version', and 'product_uuid' with correct values"""
        # Mock /proc/sysinfo content with all fields
        sysinfo_content = """Manufacturer: IBM Corporation
Type: z15
Sequence Code: 000123456789
"""
        
        with patch('os.path.exists') as mock_exists, \
             patch('ansible.module_utils.facts.utils.get_file_content') as mock_get_content:
            mock_exists.return_value = True
            mock_get_content.return_value = sysinfo_content
            
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            assert result['system_vendor'] == 'IBM Corporation'
            assert result['product_name'] == 'z15'
            assert result['product_serial'] == '123456789'  # leading zeros removed
            assert result['product_version'] == 'NA'
            assert result['product_uuid'] == 'NA'

    def test_get_sysinfo_facts_empty_file_returns_na_values(self, linux_hardware):
        """O01: when present but empty, all keys remain 'NA'"""
        # Mock /proc/sysinfo content as empty
        sysinfo_content = ""
        
        with patch('os.path.exists') as mock_exists, \
             patch('ansible.module_utils.facts.utils.get_file_content') as mock_get_content:
            mock_exists.return_value = True
            mock_get_content.return_value = sysinfo_content
            
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            assert result['system_vendor'] == 'NA'
            assert result['product_name'] == 'NA'
            assert result['product_serial'] == 'NA'
            assert result['product_version'] == 'NA'
            assert result['product_uuid'] == 'NA'

    def test_get_sysinfo_facts_mixed_case_and_whitespace_handling(self, linux_hardware):
        """O01: handles case variations and whitespace in /proc/sysinfo parsing"""
        # Mock /proc/sysinfo content with mixed case and extra whitespace
        sysinfo_content = """  Manufacturer:   IBM Corp.   
Type:   z13  
Sequence Code:  0000456789  
"""
        
        with patch('os.path.exists') as mock_exists, \
             patch('ansible.module_utils.facts.utils.get_file_content') as mock_get_content:
            mock_exists.return_value = True
            mock_get_content.return_value = sysinfo_content
            
            from ansible.module_utils.facts.hardware.linux import LinuxHardware
            result = LinuxHardware.get_sysinfo_facts()
            
            assert result['system_vendor'] == 'IBM Corp.'
            assert result['product_name'] == 'z13'
            assert result['product_serial'] == '456789'  # leading zeros removed
            assert result['product_version'] == 'NA'
            assert result['product_uuid'] == 'NA'
