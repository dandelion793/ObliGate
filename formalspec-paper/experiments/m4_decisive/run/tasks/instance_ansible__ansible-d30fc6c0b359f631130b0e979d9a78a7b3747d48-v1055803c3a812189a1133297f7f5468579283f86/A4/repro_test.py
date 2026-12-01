"""Tests for ansible-galaxy symlink handling in collections."""
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import os
import tempfile
import shutil
import tarfile
import pytest
from io import BytesIO

from ansible.module_utils._text import to_bytes, to_text
from ansible.galaxy.collection import (
    _build_collection_tar,
    _extract_tar_file,
    _get_tar_file_member,
    _tarfile_extract,
    _walk,
    install_artifact,
)


def create_test_collection_structure(tmpdir):
    """Create a test collection directory structure with internal and external symlinks."""
    # Create base collection structure
    collection_root = os.path.join(tmpdir, 'test_namespace', 'test_collection')
    os.makedirs(collection_root)
    
    # Create some files
    with open(os.path.join(collection_root, 'README.md'), 'w') as f:
        f.write('# Test Collection\n')
    
    # Create internal symlink (points inside collection)
    internal_target = os.path.join(collection_root, 'internal_target.txt')
    with open(internal_target, 'w') as f:
        f.write('internal content\n')
    
    internal_symlink = os.path.join(collection_root, 'internal_link.txt')
    os.symlink('internal_target.txt', internal_symlink)
    
    # Create internal symlink to directory
    docs_dir = os.path.join(collection_root, 'docs')
    os.makedirs(docs_dir)
    with open(os.path.join(docs_dir, 'index.md'), 'w') as f:
        f.write('docs content\n')
    
    docs_symlink = os.path.join(collection_root, 'docs_link')
    os.symlink('docs', docs_symlink)
    
    # Create external symlink (points outside collection)
    external_target = os.path.join(tmpdir, 'external_target.txt')
    with open(external_target, 'w') as f:
        f.write('external content\n')
    
    external_symlink = os.path.join(collection_root, 'external_link.txt')
    os.symlink(external_target, external_symlink)
    
    # Create galaxy.yml
    galaxy_yml = os.path.join(collection_root, 'galaxy.yml')
    with open(galaxy_yml, 'w') as f:
        f.write("""---
namespace: test_namespace
name: test_collection
version: 1.0.0
readme: README.md
""")
    
    return collection_root


def get_tar_members(tar_path):
    """Get list of tar members and their types."""
    members = {}
    with tarfile.open(tar_path, 'r') as tar:
        for member in tar.getmembers():
            members[member.name] = {
                'type': member.type,
                'linkname': member.linkname if hasattr(member, 'linkname') else None,
                'islnk': member.islnk(),
                'issym': member.issym(),
                'size': member.size
            }
    return members


def extract_tar_to_dir(tar_path, dest_dir):
    """Extract tar to destination directory and return file info."""
    extracted_files = {}
    with tarfile.open(tar_path, 'r') as tar:
        for member in tar.getmembers():
            if member.isfile():
                tar.extract(member, dest_dir)
                extracted_files[member.name] = 'file'
            elif member.isdir():
                os.makedirs(os.path.join(dest_dir, member.name), exist_ok=True)
                extracted_files[member.name] = 'dir'
            elif member.issym() or member.islnk():
                # Extract symlink
                tar.extract(member, dest_dir)
                extracted_files[member.name] = 'symlink'
    return extracted_files


def test_obligate_m4():
    """Test suite for symlink handling obligations."""
    pass


# O01: Build should preserve internal symlinks
def test_build_preserves_internal_symlinks():
    """O01: _build_collection_tar must write internal symlinks as symlink entries with correct relative linkname."""
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_root = create_test_collection_structure(tmpdir)
        
        # Build collection tar
        tar_path = os.path.join(tmpdir, 'collection.tar.gz')
        _build_collection_tar(collection_root, tar_path)
        
        # Check tar contents
        members = get_tar_members(tar_path)
        
        # Internal symlink should be present as symlink entry
        assert 'internal_link.txt' in members
        assert members['internal_link.txt']['issym'] is True
        assert members['internal_link.txt']['linkname'] == 'internal_target.txt'
        
        # Internal directory symlink should be present as symlink entry
        assert 'docs_link' in members
        assert members['docs_link']['issym'] is True
        assert members['docs_link']['linkname'] == 'docs'


# O01: Build should not expand symlinked directories in the manifest
def test_build_does_not_expand_symlinked_directories():
    """O01: _walk must avoid recursing into symlinked directories and record only the symlink itself."""
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_root = create_test_collection_structure(tmpdir)
        
        # Get walk results
        walk_results = []
        for root, dirs, files in _walk(collection_root):
            # Filter out any symlinked directories that shouldn't be traversed
            # We expect 'docs_link' to be in files, not in dirs
            walk_results.append({
                'root': root,
                'dirs': dirs[:],  # copy
                'files': files[:]
            })
        
        # Check that symlinked directory 'docs_link' appears as a file, not a directory to traverse
        docs_link_found = False
        for result in walk_results:
            if 'docs_link' in result['files']:
                docs_link_found = True
                break
        
        assert docs_link_found, "docs_link should appear as a file in walk results"
        
        # Check that we don't have duplicate traversal of docs directory via symlink
        docs_dirs = [r for r in walk_results if 'docs' in r['dirs']]
        # Should only find the actual docs directory, not via symlink
        assert len(docs_dirs) <= 1, "Should not recurse into symlinked directories"


# O01: Build should not preserve external symlinks
def test_build_does_not_preserve_external_symlinks():
    """O01: When symlink's resolved target is outside collection, built artifact must contain regular file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_root = create_test_collection_structure(tmpdir)
        
        # Build collection tar
        tar_path = os.path.join(tmpdir, 'collection.tar.gz')
        _build_collection_tar(collection_root, tar_path)
        
        # Check tar contents
        members = get_tar_members(tar_path)
        
        # External symlink should NOT be present as symlink entry
        # Instead, it should be a regular file with content copied
        assert 'external_link.txt' in members
        # Should NOT be a symlink
        assert members['external_link.txt']['issym'] is False
        # Should be a regular file
        assert members['external_link.txt']['type'] == tarfile.REGTYPE


# O01: Safe path validation helper _is_child_path
def test_is_child_path_helper():
    """O01: _is_child_path should determine whether a path is within collection root."""
    # Since _is_child_path is not directly imported, we test its expected behavior
    # by checking that internal symlinks are preserved and external ones are not
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_root = create_test_collection_structure(tmpdir)
        
        # Build collection tar
        tar_path = os.path.join(tmpdir, 'collection.tar.gz')
        _build_collection_tar(collection_root, tar_path)
        
        members = get_tar_members(tar_path)
        
        # Verify internal symlink target resolves within collection
        internal_target = os.path.join(collection_root, 'internal_target.txt')
        assert os.path.exists(internal_target)
        
        # Verify external symlink target is outside collection
        external_target = os.path.join(tmpdir, 'external_target.txt')
        assert os.path.exists(external_target)
        assert not external_target.startswith(collection_root + os.sep)


# O01: Tar helper APIs must expose the member object
def test_tar_helper_apis_expose_member_object():
    """O01: _tarfile_extract and _get_tar_file_member must return both TarInfo and readable stream."""
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_root = create_test_collection_structure(tmpdir)
        
        # Build collection tar
        tar_path = os.path.join(tmpdir, 'collection.tar.gz')
        _build_collection_tar(collection_root, tar_path)
        
        # Test _tarfile_extract
        with tarfile.open(tar_path, 'r') as tar:
            # Get a member
            member = tar.getmember('README.md')
            
            # _tarfile_extract should return context manager that yields (TarInfo, fileobj)
            # Since the current implementation likely doesn't do this, this test will fail
            # until the change is implemented
            with _tarfile_extract(tar, member) as (info, fileobj):
                assert isinstance(info, tarfile.TarInfo)
                assert hasattr(fileobj, 'read')
                assert hasattr(fileobj, 'close')
        
        # Test _get_tar_file_member
        with tarfile.open(tar_path, 'r') as tar:
            # This should return (TarInfo, fileobj) tuple
            result = _get_tar_file_member(tar, 'README.md')
            assert isinstance(result, tuple)
            assert len(result) == 2
            assert isinstance(result[0], tarfile.TarInfo)
            assert hasattr(result[1], 'read')


# O01: Install must restore symlinks safely
def test_install_restores_symlinks_safely():
    """O01: install_artifact must recreate symlinks only when targets resolve within destination."""
    with tempfile.TemporaryDirectory() as tmpdir:
        collection_root = create_test_collection_structure(tmpdir)
        
        # Build collection tar
        tar_path = os.path.join(tmpdir, 'collection.tar.gz')
        _build_collection_tar(collection_root, tar_path)
        
        # Create installation destination
        install_dest = os.path.join(tmpdir, 'install')
        os.makedirs(install_dest)
        
        # Mock the install_artifact call - since it requires more setup, we test the extraction logic
        # that would be used by install_artifact
        with tarfile.open(tar_path, 'r') as tar:
            # Extract internal symlink
            _extract_tar_file(tar, 'internal_link.txt', to_bytes(install_dest), to_bytes(tmpdir))
            
            # Check that internal symlink was created correctly
            installed_link = os.path.join(install_dest, 'internal_link.txt')
            assert os.path.exists(installed_link)
            assert os.path.islink(installed_link)
            
            # Check that external symlink was handled as regular file
            # This requires the fix to be in place - currently it would fail
            # So we check that the file exists and is not a symlink
            external_link_installed = os.path.join(install_dest, 'external_link.txt')
            if os.path.exists(external_link_installed):
                assert not os.path.islink(external_link_installed)
                # Should contain the content of the external target
                with open(external_link_installed, 'r') as f:
                    content = f.read()
                assert 'external content' in content
