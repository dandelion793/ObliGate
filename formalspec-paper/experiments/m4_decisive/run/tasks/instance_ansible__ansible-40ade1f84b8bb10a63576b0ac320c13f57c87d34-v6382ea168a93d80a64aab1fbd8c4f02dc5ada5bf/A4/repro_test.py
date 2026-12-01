# Copyright: Contributors to the Ansible project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import os
import pathlib
from unittest.mock import Mock, patch

from ansible.module_utils.facts.hardware.linux import LinuxHardware, get_mount_facts
from ansible.module_utils.facts.utils import get_file_lines
from ansible.module_utils.common.warnings import warn


def test_get_mount_facts_includes_gpfs_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the existing get_mount_facts function (which is used by the setup module)
    correctly includes GPFS mounts that don't start with '/' in their device field.
    The bug report shows GPFS mounts like 'store04' and 'store06' were being filtered out.
    """
    # Mock the mtab content to include GPFS mounts without leading '/'
    mtab_content = [
        '/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0',
        '/dev/mapper/rootvg-var /var ext4 rw,noatime,nodiratime,data=ordered 0 0',
        'store04 /mnt/nobackup gpfs rw,relatime 0 0',
        'store06 /mnt/release gpfs rw,relatime 0 0',
        'nfs-server:/export /mnt/nfs nfs rw,relatime 0 0',
    ]
    
    # Mock get_file_lines to return our test mtab content
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_file_lines', lambda x: mtab_content if x == '/etc/mtab' else [])
    
    # Mock os.path.exists to make /etc/mtab exist
    monkeypatch.setattr('os.path.exists', lambda x: True if x == '/etc/mtab' else False)
    
    # Mock get_mount_size to return some size values for our test mounts
    def mock_get_mount_size(mount_point):
        if mount_point == '/':
            return {'size_total': 43371601920, 'size_available': 30593388544}
        elif mount_point == '/var':
            return {'size_total': 43371601920, 'size_available': 39971389440}
        elif mount_point == '/mnt/nobackup':
            return {'size_total': 240814999470080, 'size_available': 239905433190400}
        elif mount_point == '/mnt/release':
            return {'size_total': 1444889996820480, 'size_available': 932838593527808}
        elif mount_point == '/mnt/nfs':
            return {'size_total': 107374182400, 'size_available': 53687091200}
        return {'size_total': 0, 'size_available': 0}
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid to return None for simplicity
    monkeypatch.setattr('ansible.module_utils.facts.hardware.linux.get_partition_uuid', lambda x: None)
    
    # Create a mock module object
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    
    # Test the get_mount_facts function directly
    result = get_mount_facts(mock_module)
    
    # Verify that we have 5 mounts in the result (including the two GPFS ones)
    assert 'ansible_mounts' in result
    mounts = result['ansible_mounts']
    
    # Check that all expected mounts are present
    device_names = [m['device'] for m in mounts]
    
    # The bug was that GPFS mounts were being filtered out, so they should be present now
    assert '/dev/mapper/rootvg-root' in device_names
    assert '/dev/mapper/rootvg-var' in device_names
    assert 'store04' in device_names
    assert 'store06' in device_names
    assert 'nfs-server:/export' in device_names
    
    # Verify GPFS mounts have correct properties
    gpfs_mounts = [m for m in mounts if m['fstype'] == 'gpfs']
    assert len(gpfs_mounts) == 2
    
    nobackup_mount = next((m for m in gpfs_mounts if m['mount'] == '/mnt/nobackup'), None)
    release_mount = next((m for m in gpfs_mounts if m['mount'] == '/mnt/release'), None)
    
    assert nobackup_mount is not None
    assert release_mount is not None
    assert nobackup_mount['device'] == 'store04'
    assert release_mount['device'] == 'store06'
    assert nobackup_mount['options'] == 'rw,relatime'
    assert release_mount['options'] == 'rw,relatime'


def test_linux_hardware_populate_includes_gpfs_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the LinuxHardware.populate method correctly includes GPFS mounts
    when gathering mount facts through the hardware collector.
    """
    # Mock mtab content with GPFS mounts
    mtab_content = [
        '/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0',
        'store04 /mnt/nobackup gpfs rw,relatime 0 0',
    ]
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_file_lines', lambda x: mtab_content if x == '/etc/mtab' else [])
    monkeypatch.setattr('os.path.exists', lambda x: True if x == '/etc/mtab' else False)
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        if mount_point == '/':
            return {'size_total': 43371601920, 'size_available': 30593388544}
        elif mount_point == '/mnt/nobackup':
            return {'size_total': 240814999470080, 'size_available': 239905433190400}
        return {'size_total': 0, 'size_available': 0}
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_mount_size', mock_get_mount_size)
    monkeypatch.setattr('ansible.module_utils.facts.hardware.linux.get_partition_uuid', lambda x: None)
    
    # Create mock module
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    mock_module.warn = Mock()  # Mock warn method
    
    # Create LinuxHardware instance
    lh = LinuxHardware(mock_module)
    
    # Call populate and get mount facts
    facts = lh.populate()
    
    # Verify mount facts are included and contain GPFS mounts
    assert 'ansible_mounts' in facts
    mounts = facts['ansible_mounts']
    
    # Should have both the ext4 and GPFS mounts
    assert len(mounts) == 2
    assert mounts[0]['device'] == '/dev/mapper/rootvg-root'
    assert mounts[1]['device'] == 'store04'
    assert mounts[1]['fstype'] == 'gpfs'
    assert mounts[1]['mount'] == '/mnt/nobackup'


def test_get_mount_facts_excludes_non_gpfs_non_slash_devices(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that non-GPFS devices without leading '/' are still excluded,
    but GPFS devices without leading '/' are included (the fix).
    """
    # Mock mtab content with various non-slash devices
    mtab_content = [
        '/dev/sda1 / ext4 rw 0 0',
        'store04 /mnt/nobackup gpfs rw,relatime 0 0',  # Should be included
        'fuse_device /mnt/fuse fuse rw 0 0',  # Should be excluded (not GPFS)
        'cifs_server:/share /mnt/cifs cifs rw 0 0',  # Should be excluded (not GPFS)
        'nfs-server:/export /mnt/nfs nfs rw 0 0',  # Should be excluded (not GPFS)
    ]
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_file_lines', lambda x: mtab_content if x == '/etc/mtab' else [])
    monkeypatch.setattr('os.path.exists', lambda x: True if x == '/etc/mtab' else False)
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_mount_size', mock_get_mount_size)
    monkeypatch.setattr('ansible.module_utils.facts.hardware.linux.get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    
    result = get_mount_facts(mock_module)
    
    mounts = result['ansible_mounts']
    device_names = [m['device'] for m in mounts]
    
    # Only the ext4 and GPFS mounts should be present
    assert '/dev/sda1' in device_names
    assert 'store04' in device_names
    assert 'fuse_device' not in device_names
    assert 'cifs_server:/share' not in device_names
    assert 'nfs-server:/export' not in device_names


def test_get_mount_facts_handles_empty_mtab(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that get_mount_facts handles empty mtab gracefully.
    """
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_file_lines', lambda x: [] if x == '/etc/mtab' else [])
    monkeypatch.setattr('os.path.exists', lambda x: True if x == '/etc/mtab' else False)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    
    result = get_mount_facts(mock_module)
    
    assert 'ansible_mounts' in result
    assert isinstance(result['ansible_mounts'], list)
    assert len(result['ansible_mounts']) == 0


def test_get_mount_facts_includes_uuid_for_valid_devices(monkeypatch):
    """O04: The module must enrich the gathered mount data by attempting to resolve device UUIDs to device paths...
    
    This test verifies that when get_partition_uuid returns a UUID, it's included in the mount facts.
    """
    # Mock mtab with a device that has a UUID
    mtab_content = [
        '/dev/sda1 / ext4 rw 0 0',
    ]
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_file_lines', lambda x: mtab_content if x == '/etc/mtab' else [])
    monkeypatch.setattr('os.path.exists', lambda x: True if x == '/etc/mtab' else False)
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid to return a UUID for sda1
    monkeypatch.setattr('ansible.module_utils.facts.hardware.linux.get_partition_uuid', lambda x: '12345678-1234-1234-1234-123456789012' if x == 'sda1' else None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    
    result = get_mount_facts(mock_module)
    
    mounts = result['ansible_mounts']
    assert len(mounts) == 1
    assert mounts[0]['device'] == '/dev/sda1'
    assert mounts[0]['uuid'] == '12345678-1234-1234-1234-123456789012'


def test_get_mount_facts_warning_on_timeout(monkeypatch):
    """O06: The information gathering process must be configurable with a `timeout` parameter...
    
    This test verifies that when a timeout occurs during mount facts gathering, a warning is issued.
    """
    # Mock get_file_lines to raise a TimeoutError
    def mock_get_file_lines(path):
        if path == '/etc/mtab':
            from ansible.module_utils.facts.timeout import TimeoutError
            raise TimeoutError('Timer expired after 10 seconds')
        return []
    
    monkeypatch.setattr('ansible.module_utils.facts.utils.get_file_lines', mock_get_file_lines)
    monkeypatch.setattr('os.path.exists', lambda x: True if x == '/etc/mtab' else False)
    
    # Mock warn function
    warn_calls = []
    def mock_warn(msg):
        warn_calls.append(msg)
    
    monkeypatch.setattr('ansible.module_utils.common.warnings.warn', mock_warn)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    mock_module.warn = Mock()  # For the module's own warn method
    
    # Call get_mount_facts - should handle timeout and issue warning
    result = get_mount_facts(mock_module)
    
    # Should return empty mounts list
    assert 'ansible_mounts' in result
    assert len(result['ansible_mounts']) == 0
    
    # Should have issued a warning
    assert len(warn_calls) > 0
    assert any('No mount facts were gathered due to timeout.' in msg for msg in warn_calls)
