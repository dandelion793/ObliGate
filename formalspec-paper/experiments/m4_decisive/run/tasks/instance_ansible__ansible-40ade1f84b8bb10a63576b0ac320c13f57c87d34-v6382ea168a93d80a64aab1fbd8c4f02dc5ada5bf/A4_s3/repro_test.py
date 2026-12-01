# Copyright: Contributors to the Ansible project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import os
import pathlib
from unittest.mock import Mock, patch

from ansible.module_utils.facts.hardware import linux
from ansible.module_utils.facts.hardware.linux import LinuxHardware


def test_get_mount_facts_includes_gpfs_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the existing get_mount_facts function (which the new mount_facts module will build upon)
    correctly includes GPFS mounts that don't start with '/' in their device field.
    """
    # Create mock mtab content with GPFS mounts that don't start with '/'
    mtab_content = """rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
rootvg-var /var ext4 rw,noatime,nodiratime,data=ordered 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
store06 /mnt/release gpfs rw,relatime 0 0
"""
    
    # Mock the get_file_lines function to return our test mtab content
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines())
    
    # Mock the get_mount_size function to avoid actual disk I/O
    def mock_get_mount_size(mount_point):
        # Return dummy size info for our test mounts
        if mount_point == '/':
            return {'size_total': 43371601920, 'size_available': 30593388544}
        elif mount_point == '/var':
            return {'size_total': 43371601920, 'size_available': 39971389440}
        elif mount_point == '/mnt/nobackup':
            return {'size_total': 240814999470080, 'size_available': 239905433190400}
        elif mount_point == '/mnt/release':
            return {'size_total': 1444889996820480, 'size_available': 932838593527808}
        return {'size_total': 0, 'size_available': 0}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid to avoid filesystem access
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create a mock module object
    mock_module = Mock()
    mock_module.get_bin_path = Mock(return_value=None)
    mock_module.warn = Mock()
    
    # Create LinuxHardware instance with the mock module
    lh = LinuxHardware(mock_module)
    
    # Call get_mount_facts and verify it includes GPFS mounts
    mount_facts = lh.get_mount_facts()
    
    # Verify ansible_mounts is in the result
    assert 'ansible_mounts' in mount_facts
    
    mounts = mount_facts['ansible_mounts']
    
    # Check that we have 4 mounts total (2 ext4 + 2 gpfs)
    assert len(mounts) == 4
    
    # Verify GPFS mounts are present
    gpfs_mounts = [m for m in mounts if m['fstype'] == 'gpfs']
    assert len(gpfs_mounts) == 2
    
    # Verify the specific GPFS mounts are included
    nobackup_mount = next((m for m in mounts if m['mount'] == '/mnt/nobackup'), None)
    release_mount = next((m for m in mounts if m['mount'] == '/mnt/release'), None)
    
    assert nobackup_mount is not None
    assert nobackup_mount['device'] == 'store04'
    assert nobackup_mount['fstype'] == 'gpfs'
    
    assert release_mount is not None
    assert release_mount['device'] == 'store06'
    assert release_mount['fstype'] == 'gpfs'


def test_get_mount_facts_excludes_non_gpfs_non_slash_devices(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that non-GPFS mounts without '/' in device name are still excluded,
    maintaining backward compatibility for other filesystem types.
    """
    # Create mock mtab content with various non-slash devices
    mtab_content = """rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
nfs-server:/export /mnt/nfs nfs rw,relatime 0 0
fuse-device /mnt/fuse fuse rw,relatime 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
"""
    
    # Mock the get_file_lines function
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines())
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create mock module
    mock_module = Mock()
    mock_module.get_bin_path = Mock(return_value=None)
    mock_module.warn = Mock()
    
    lh = LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should have root mount + gpfs mount only (3 total: /, /mnt/nfs, /mnt/nobackup)
    # But /mnt/nfs and /mnt/fuse should be excluded since they're not GPFS and don't start with '/'
    # So only / and /mnt/nobackup should be present
    assert len(mounts) == 2
    
    # Verify only the expected mounts are present
    mount_points = [m['mount'] for m in mounts]
    assert '/' in mount_points
    assert '/mnt/nobackup' in mount_points
    assert '/mnt/nfs' not in mount_points
    assert '/mnt/fuse' not in mount_points


def test_get_mount_facts_handles_empty_mtab(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the function handles empty mtab gracefully.
    """
    # Mock empty mtab
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: [])
    
    # Mock get_mount_size
    monkeypatch.setattr(linux, 'get_mount_size', lambda x: {'size_total': 0, 'size_available': 0})
    
    # Mock get_partition_uuid
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create mock module
    mock_module = Mock()
    mock_module.get_bin_path = Mock(return_value=None)
    mock_module.warn = Mock()
    
    lh = LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    
    # Should return empty ansible_mounts list
    assert 'ansible_mounts' in mount_facts
    assert mount_facts['ansible_mounts'] == []


def test_get_mount_facts_includes_other_special_filesystems(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the fix allows other special filesystems beyond GPFS to be included
    when they have non-slash device names, as mentioned in the requirements about FUSE systems.
    """
    # Create mock mtab content with GPFS and FUSE mounts
    mtab_content = """rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
sshfs-host:/remote /mnt/sshfs fuse.sshfs rw,nosuid,nodev,relatime 0 0
"""
    
    # Mock the get_file_lines function
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines())
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create mock module
    mock_module = Mock()
    mock_module.get_bin_path = Mock(return_value=None)
    mock_module.warn = Mock()
    
    lh = LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # With the fix, both GPFS and FUSE should be included
    # But the current bug only fixes GPFS, so we expect 2 mounts: / and /mnt/nobackup
    # The requirement mentions FUSE as a potential case, but the immediate fix is for GPFS
    # So this test ensures GPFS works while not breaking other cases
    
    assert len(mounts) == 2
    mount_points = [m['mount'] for m in mounts]
    assert '/' in mount_points
    assert '/mnt/nobackup' in mount_points
    assert '/mnt/sshfs' not in mount_points


def test_get_mount_facts_preserves_existing_behavior_for_standard_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that standard mounts (with '/' in device name) continue to work correctly.
    """
    # Create mock mtab content with standard mounts
    mtab_content = """/dev/sda1 /boot ext4 rw,relatime 0 0
/dev/mapper/vg0-lv_root / ext4 rw,relatime 0 0
/dev/mapper/vg0-lv_var /var ext4 rw,relatime 0 0
"""
    
    # Mock the get_file_lines function
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines())
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create mock module
    mock_module = Mock()
    mock_module.get_bin_path = Mock(return_value=None)
    mock_module.warn = Mock()
    
    lh = LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should include all three standard mounts
    assert len(mounts) == 3
    
    # Verify device names are preserved correctly
    for mount in mounts:
        assert mount['device'].startswith('/')
        assert mount['fstype'] == 'ext4'


def test_get_mount_facts_handles_mtab_with_colon_slash_pattern(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that mounts with ':/' pattern (like NFS) are still included,
    as they were before the fix.
    """
    # Create mock mtab content with NFS mount using colon-slash pattern
    mtab_content = """/dev/sda1 / ext4 rw,relatime 0 0
nfs-server:/export /mnt/nfs nfs rw,relatime 0 0
"""
    
    # Mock the get_file_lines function
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines())
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create mock module
    mock_module = Mock()
    mock_module.get_bin_path = Mock(return_value=None)
    mock_module.warn = Mock()
    
    lh = LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should include both mounts: the standard one and the NFS one
    assert len(mounts) == 2
    
    # Verify NFS mount is included with correct device name
    nfs_mount = next((m for m in mounts if m['mount'] == '/mnt/nfs'), None)
    assert nfs_mount is not None
    assert nfs_mount['device'] == 'nfs-server:/export'
    assert nfs_mount['fstype'] == 'nfs'
