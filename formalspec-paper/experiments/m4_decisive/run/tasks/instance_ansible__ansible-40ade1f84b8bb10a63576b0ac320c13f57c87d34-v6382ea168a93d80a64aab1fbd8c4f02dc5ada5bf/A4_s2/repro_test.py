# Copyright: Contributors to the Ansible project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import os
import pathlib
from unittest.mock import Mock, patch

from ansible.module_utils.facts.hardware import linux


def test_get_mount_facts_includes_gpfs_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the existing get_mount_facts function (which will be replaced by mount_facts)
    correctly includes GPFS mounts when the fix is applied. The current buggy behavior skips GPFS mounts
    because their device names don't start with '/' and don't contain ':/', so this test ensures the fix
    allows GPFS mounts to be included.
    """
    # Mock the mtab content to include GPFS mounts
    mtab_content = """rootfs / rootfs rw 0 0
/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
/dev/mapper/rootvg-var /var ext4 rw,noatime,nodiratime,data=ordered 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
store06 /mnt/release gpfs rw,relatime 0 0
"""
    
    # Mock the necessary functions
    monkeypatch.setattr(os.path, 'exists', lambda x: x == '/etc/mtab')
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else None)
    
    # Mock get_mount_size to return some dummy values for the GPFS mounts
    def mock_get_mount_size(mount_point):
        if mount_point == '/mnt/nobackup':
            return {'size_total': 240814999470080, 'size_available': 239905433190400}
        elif mount_point == '/mnt/release':
            return {'size_total': 1444889996820480, 'size_available': 932838593527808}
        else:
            return {'size_total': 43371601920, 'size_available': 30593388544}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    
    # Mock get_partition_uuid to return None for non-standard devices
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create a mock module object
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    
    # Create LinuxHardware instance
    lh = linux.LinuxHardware(mock_module)
    
    # Call get_mount_facts
    mount_facts = lh.get_mount_facts()
    
    # Verify that GPFS mounts are included in the results
    mounts = mount_facts.get('ansible_mounts', [])
    
    # Check that we have 4 mounts total (2 standard + 2 GPFS)
    assert len(mounts) == 4
    
    # Find the GPFS mounts
    gpfs_mounts = [m for m in mounts if m.get('fstype') == 'gpfs']
    assert len(gpfs_mounts) == 2
    
    # Verify the specific GPFS mounts are present
    nobackup_mount = next((m for m in mounts if m.get('mount') == '/mnt/nobackup'), None)
    release_mount = next((m for m in mounts if m.get('mount') == '/mnt/release'), None)
    
    assert nobackup_mount is not None
    assert nobackup_mount['device'] == 'store04'
    assert nobackup_mount['fstype'] == 'gpfs'
    assert nobackup_mount['mount'] == '/mnt/nobackup'
    assert nobackup_mount['options'] == 'rw,relatime'
    
    assert release_mount is not None
    assert release_mount['device'] == 'store06'
    assert release_mount['fstype'] == 'gpfs'
    assert release_mount['mount'] == '/mnt/release'
    assert release_mount['options'] == 'rw,relatime'


def test_get_mount_facts_excludes_non_gpfs_non_standard_devices(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the fix doesn't accidentally include other non-standard devices that shouldn't be included.
    Only GPFS (and potentially other explicitly allowed filesystem types) should be included when the device doesn't
    start with '/' and doesn't contain ':/'.
    """
    # Mock mtab content with GPFS and other non-standard filesystems
    mtab_content = """rootfs / rootfs rw 0 0
/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
fuse_device /mnt/fuse fuse rw,relatime 0 0
nfs_server:/export /mnt/nfs nfs rw,relatime 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x == '/etc/mtab')
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else None)
    
    # Mock get_mount_size
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts.get('ansible_mounts', [])
    
    # Should include the GPFS mount
    gpfs_mounts = [m for m in mounts if m.get('fstype') == 'gpfs']
    assert len(gpfs_mounts) == 1
    
    # Should NOT include the fuse mount (since it's not explicitly allowed in the fix)
    fuse_mounts = [m for m in mounts if m.get('fstype') == 'fuse']
    assert len(fuse_mounts) == 0
    
    # Should include the NFS mount (since it has ':/' pattern)
    nfs_mounts = [m for m in mounts if m.get('fstype') == 'nfs']
    assert len(nfs_mounts) == 1


def test_get_mount_facts_handles_empty_mtab(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the function handles empty mtab gracefully without crashing.
    """
    monkeypatch.setattr(os.path, 'exists', lambda x: x == '/etc/mtab')
    monkeypatch.setattr(linux, 'get_file_content', lambda x: '' if x == '/etc/mtab' else None)
    
    monkeypatch.setattr(linux, 'get_mount_size', lambda x: {'size_total': 0, 'size_available': 0})
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts.get('ansible_mounts', [])
    
    # Should return empty list for mounts when mtab is empty
    assert len(mounts) == 0


def test_get_mount_facts_includes_uuid_for_standard_devices(monkeypatch):
    """O04: The module must enrich the gathered mount data by attempting to resolve device UUIDs to device paths and by fetching disk usage statistics.
    
    This test verifies that standard devices (starting with '/') have their UUIDs resolved when possible.
    """
    # Mock mtab with standard device
    mtab_content = """/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x == '/etc/mtab')
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else None)
    
    # Mock get_mount_size
    monkeypatch.setattr(linux, 'get_mount_size', lambda x: {'size_total': 43371601920, 'size_available': 30593388544})
    
    # Mock get_partition_uuid to return a UUID for the device
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: '57507323-738c-4046-86f5-53bf85f8d9da')
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts.get('ansible_mounts', [])
    
    assert len(mounts) == 1
    assert mounts[0]['device'] == '/dev/mapper/rootvg-root'
    assert mounts[0]['uuid'] == '57507323-738c-4046-86f5-53bf85f8d9da'


def test_get_mount_facts_handles_missing_uuid(monkeypatch):
    """O04: The module must enrich the gathered mount data by attempting to resolve device UUIDs to device paths and by fetching disk usage statistics.
    
    This test verifies that when UUID resolution fails, the function still works and sets uuid to 'N/A'.
    """
    # Mock mtab with standard device
    mtab_content = """/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x == '/etc/mtab')
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else None)
    
    # Mock get_mount_size
    monkeypatch.setattr(linux, 'get_mount_size', lambda x: {'size_total': 43371601920, 'size_available': 30593388544})
    
    # Mock get_partition_uuid to return None
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts.get('ansible_mounts', [])
    
    assert len(mounts) == 1
    assert mounts[0]['device'] == '/dev/mapper/rootvg-root'
    assert mounts[0]['uuid'] == 'N/A'
