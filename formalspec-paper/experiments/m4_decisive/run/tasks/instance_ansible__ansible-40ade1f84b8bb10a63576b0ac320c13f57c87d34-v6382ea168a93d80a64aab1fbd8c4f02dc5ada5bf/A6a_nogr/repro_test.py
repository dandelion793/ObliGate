# Copyright: Contributors to the Ansible project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import os
import pathlib
from unittest.mock import Mock, patch

from ansible.module_utils.facts.hardware import linux


def test_get_mount_facts_includes_gpfs_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the existing get_mount_facts implementation (which the mount_facts module will build upon)
    correctly includes GPFS mounts that don't start with '/' in their device field.
    The current bug causes GPFS mounts to be filtered out, so this test should fail before the fix and pass after.
    """
    # Mock the mtab content to include GPFS mounts without leading slashes
    mtab_content = """rootfs / rootfs rw 0 0
/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
/dev/mapper/rootvg-var /var ext4 rw,noatime,nodiratime,data=ordered 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
store06 /mnt/release gpfs rw,relatime 0 0
"""
    
    # Mock the necessary file reading functions
    monkeypatch.setattr(os.path, 'exists', lambda x: x in ['/etc/mtab', '/proc/mounts'])
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else '')
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines() if x == '/etc/mtab' else [])
    
    # Mock get_mount_size to return some dummy values for size calculations
    def mock_get_mount_size(mount_point):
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
    
    # Mock get_partition_uuid to return None for simplicity
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    # Create a mock module object
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    
    # Create LinuxHardware instance
    lh = linux.LinuxHardware(mock_module)
    
    # Get mount facts
    mount_facts = lh.get_mount_facts()
    
    # Verify that GPFS mounts are included in the results
    assert 'ansible_mounts' in mount_facts
    mounts = mount_facts['ansible_mounts']
    
    # Should have 4 mounts total (2 ext4 + 2 gpfs)
    assert len(mounts) == 4
    
    # Check that GPFS mounts are present
    gpfs_mounts = [m for m in mounts if m['fstype'] == 'gpfs']
    assert len(gpfs_mounts) == 2
    
    # Verify specific GPFS mount details
    nobackup_mount = next((m for m in mounts if m['mount'] == '/mnt/nobackup'), None)
    assert nobackup_mount is not None
    assert nobackup_mount['device'] == 'store04'
    assert nobackup_mount['fstype'] == 'gpfs'
    assert nobackup_mount['options'] == 'rw,relatime'
    
    release_mount = next((m for m in mounts if m['mount'] == '/mnt/release'), None)
    assert release_mount is not None
    assert release_mount['device'] == 'store06'
    assert release_mount['fstype'] == 'gpfs'
    assert release_mount['options'] == 'rw,relatime'


def test_get_mount_facts_excludes_non_gpfs_non_slash_devices(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that non-GPFS mounts without leading slashes are still excluded,
    ensuring the fix doesn't break the original filtering logic for other filesystem types.
    """
    # Mock mtab content with various non-slash devices
    mtab_content = """rootfs / rootfs rw 0 0
/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
nfs-server:/export /mnt/nfs nfs rw,relatime 0 0
cifs-share /mnt/cifs cifs rw,relatime 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
fuse-device /mnt/fuse fuse rw,relatime 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x in ['/etc/mtab', '/proc/mounts'])
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else '')
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines() if x == '/etc/mtab' else [])
    
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should only include the GPFS mount and the regular ext4 mount
    # NFS, CIFS, and FUSE mounts without leading slashes should be excluded
    # (unless explicitly handled by the fix, but the requirement only mentions GPFS)
    assert len(mounts) == 2  # / and /mnt/nobackup
    
    # Verify GPFS mount is included
    gpfs_mounts = [m for m in mounts if m['fstype'] == 'gpfs']
    assert len(gpfs_mounts) == 1
    assert gpfs_mounts[0]['mount'] == '/mnt/nobackup'
    
    # Verify regular ext4 mount is included
    ext4_mounts = [m for m in mounts if m['fstype'] == 'ext4']
    assert len(ext4_mounts) == 1
    assert ext4_mounts[0]['mount'] == '/'


def test_get_mount_facts_handles_mtab_with_colon_slash_pattern(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that mounts with the ':/' pattern (like NFS) are still included,
    ensuring the fix doesn't break existing functionality for network filesystems.
    """
    # Mock mtab content with NFS mount using :/ pattern
    mtab_content = """rootfs / rootfs rw 0 0
/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
nfs-server:/export /mnt/nfs nfs rw,relatime 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x in ['/etc/mtab', '/proc/mounts'])
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else '')
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines() if x == '/etc/mtab' else [])
    
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should include 3 mounts: ext4, NFS, and GPFS
    assert len(mounts) == 3
    
    # Verify NFS mount is included (should match original behavior)
    nfs_mounts = [m for m in mounts if m['fstype'] == 'nfs']
    assert len(nfs_mounts) == 1
    assert nfs_mounts[0]['device'] == 'nfs-server:/export'
    assert nfs_mounts[0]['mount'] == '/mnt/nfs'
    
    # Verify GPFS mount is included
    gpfs_mounts = [m for m in mounts if m['fstype'] == 'gpfs']
    assert len(gpfs_mounts) == 1
    assert gpfs_mounts[0]['device'] == 'store04'
    assert gpfs_mounts[0]['mount'] == '/mnt/nobackup'


def test_get_mount_facts_includes_multiple_gpfs_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that multiple GPFS mounts are all included when the fix is applied.
    """
    # Mock mtab content with multiple GPFS mounts
    mtab_content = """rootfs / rootfs rw 0 0
/dev/mapper/rootvg-root / ext4 rw,noatime,nodiratime,data=ordered 0 0
gpfs-node1 /mnt/gpfs1 gpfs rw,relatime 0 0
gpfs-node2 /mnt/gpfs2 gpfs rw,relatime 0 0
gpfs-node3 /mnt/gpfs3 gpfs rw,relatime 0 0
gpfs-node4 /mnt/gpfs4 gpfs rw,relatime 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x in ['/etc/mtab', '/proc/mounts'])
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else '')
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines() if x == '/etc/mtab' else [])
    
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should include 5 mounts: 1 ext4 + 4 GPFS
    assert len(mounts) == 5
    
    # Verify all 4 GPFS mounts are present
    gpfs_mounts = [m for m in mounts if m['fstype'] == 'gpfs']
    assert len(gpfs_mounts) == 4
    
    # Check that each GPFS mount has correct device and mount point
    expected_mounts = [
        ('gpfs-node1', '/mnt/gpfs1'),
        ('gpfs-node2', '/mnt/gpfs2'),
        ('gpfs-node3', '/mnt/gpfs3'),
        ('gpfs-node4', '/mnt/gpfs4')
    ]
    
    for device, mount_point in expected_mounts:
        found = any(m['device'] == device and m['mount'] == mount_point for m in mounts)
        assert found, f"GPFS mount {device} -> {mount_point} not found"


def test_get_mount_facts_preserves_original_ext4_mounts(monkeypatch):
    """O01: A new `mount_facts` Ansible module must be provided to gather detailed information about filesystem mounts.
    
    This test verifies that the fix doesn't break the inclusion of standard ext4 mounts
    that do start with '/' in their device field.
    """
    # Mock mtab content with standard ext4 mounts
    mtab_content = """/dev/sda1 /boot ext4 rw,relatime 0 0
/dev/mapper/vg0-lv_root / ext4 rw,relatime 0 0
/dev/mapper/vg0-lv_var /var ext4 rw,relatime 0 0
store04 /mnt/nobackup gpfs rw,relatime 0 0
"""
    
    monkeypatch.setattr(os.path, 'exists', lambda x: x in ['/etc/mtab', '/proc/mounts'])
    monkeypatch.setattr(linux, 'get_file_content', lambda x: mtab_content if x == '/etc/mtab' else '')
    monkeypatch.setattr(linux, 'get_file_lines', lambda x: mtab_content.splitlines() if x == '/etc/mtab' else [])
    
    def mock_get_mount_size(mount_point):
        return {'size_total': 1000000000, 'size_available': 500000000}
    
    monkeypatch.setattr(linux, 'get_mount_size', mock_get_mount_size)
    monkeypatch.setattr(linux, 'get_partition_uuid', lambda x: None)
    
    mock_module = Mock()
    mock_module.get_bin_path.return_value = None
    lh = linux.LinuxHardware(mock_module)
    
    mount_facts = lh.get_mount_facts()
    mounts = mount_facts['ansible_mounts']
    
    # Should include 4 mounts: 3 ext4 + 1 GPFS
    assert len(mounts) == 4
    
    # Verify all ext4 mounts are present
    ext4_mounts = [m for m in mounts if m['fstype'] == 'ext4']
    assert len(ext4_mounts) == 3
    
    # Check that each ext4 mount has correct device and mount point
    expected_ext4_mounts = [
        ('/dev/sda1', '/boot'),
        ('/dev/mapper/vg0-lv_root', '/'),
        ('/dev/mapper/vg0-lv_var', '/var')
    ]
    
    for device, mount_point in expected_ext4_mounts:
        found = any(m['device'] == device and m['mount'] == mount_point for m in mounts)
        assert found, f"ext4 mount {device} -> {mount_point} not found"
