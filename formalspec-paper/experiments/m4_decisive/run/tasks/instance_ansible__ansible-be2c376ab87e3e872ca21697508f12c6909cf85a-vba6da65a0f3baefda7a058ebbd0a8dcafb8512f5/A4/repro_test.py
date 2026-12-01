"""Sanity test for RoleMixin._build_doc method extraction."""
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest

from lib.ansible.cli.doc import RoleMixin


class TestRoleMixinBuildDoc:
    """Test cases for the _build_doc method extraction requirement."""

    def test_build_doc_returns_tuple_with_fqcn_and_doc(self):
        """O01: This method must return a structured `(fqcn, doc)` tuple based on input arguments, rather than mutating shared state."""
        mixin = RoleMixin()
        argspec = {'main': {'short_description': 'Main entry point'}}
        
        # This should work once _build_doc is implemented
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', argspec)
        
        assert isinstance(fqcn, str)
        assert isinstance(doc, dict) or doc is None

    def test_build_doc_returns_fqcn_without_collection_when_collection_empty(self):
        """O01: The returned `fqcn` must equal `<role>` when a collection name is provided as empty string."""
        mixin = RoleMixin()
        argspec = {'main': {'short_description': 'Main entry point'}}
        
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', argspec)
        
        assert fqcn == 'myrole'
        assert doc is not None

    def test_build_doc_returns_fqcn_with_collection_when_collection_provided(self):
        """O01: The returned `fqcn` must equal `<collection>.<role>` when a collection name is provided."""
        mixin = RoleMixin()
        argspec = {'main': {'short_description': 'Main entry point'}}
        
        fqcn, doc = mixin._build_doc('myrole', '/path/to/collection', 'mycollection', argspec)
        
        assert fqcn == 'mycollection.myrole'
        assert doc is not None

    def test_build_doc_filters_by_entry_point(self):
        """O01: It should support filtering by a specific `entry_point`; if the input contains no entry points or none match the filter, omit the documentation object by returning `(fqcn, None)`."""
        mixin = RoleMixin()
        argspec = {'main': {'short_description': 'Main entry point'}, 'alternate': {'short_description': 'Alternate entry point'}}
        
        # Filter for 'main' - should return doc
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', argspec, entry_point='main')
        assert fqcn == 'myrole'
        assert doc is not None
        assert 'main' in doc['entry_points']
        assert 'alternate' not in doc['entry_points']
        
        # Filter for 'nonexistent' - should return None
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', argspec, entry_point='nonexistent')
        assert fqcn == 'myrole'
        assert doc is None

    def test_build_doc_returns_none_when_no_matching_entry_points(self):
        """O01: If the input contains no entry points or none match the filter, omit the documentation object by returning `(fqcn, None)`."""
        mixin = RoleMixin()
        argspec = {'main': {'short_description': 'Main entry point'}}
        
        # Filter for non-existent entry point
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', argspec, entry_point='missing')
        assert fqcn == 'myrole'
        assert doc is None
        
        # Empty argspec with filter
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', {}, entry_point='main')
        assert fqcn == 'myrole'
        assert doc is None

    def test_build_doc_entry_points_contains_full_spec_objects(self):
        """O01: The returned `doc['entry_points']` must map each included entry point name to its full specification object from the input."""
        mixin = RoleMixin()
        argspec = {
            'main': {'short_description': 'Main entry point', 'options': {'param1': {'type': 'str'}}},
            'alternate': {'short_description': 'Alternate entry point', 'options': {'param2': {'type': 'int'}}}
        }
        
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', argspec, entry_point='main')
        assert fqcn == 'myrole'
        assert doc is not None
        assert 'main' in doc['entry_points']
        assert doc['entry_points']['main'] == argspec['main']
        assert 'options' in doc['entry_points']['main']
        assert doc['entry_points']['main']['short_description'] == 'Main entry point'

    def test_build_doc_preserves_path_and_collection_unchanged(self):
        """O01: The returned `doc` must carry through the provided `path` and `collection` values unchanged."""
        mixin = RoleMixin()
        argspec = {'main': {'short_description': 'Main entry point'}}
        
        fqcn, doc = mixin._build_doc('myrole', '/custom/path/to/role', 'mycollection', argspec)
        assert fqcn == 'mycollection.myrole'
        assert doc is not None
        assert doc['path'] == '/custom/path/to/role'
        assert doc['collection'] == 'mycollection'
        assert 'entry_points' in doc

    def test_build_doc_returns_none_for_empty_argspec(self):
        """O01: If the input contains no entry points, omit the documentation object by returning `(fqcn, None)`."""
        mixin = RoleMixin()
        
        fqcn, doc = mixin._build_doc('myrole', '/path/to/role', '', {})
        assert fqcn == 'myrole'
        assert doc is None
        
        fqcn, doc = mixin._build_doc('myrole', '/path/to/collection', 'mycollection', {})
        assert fqcn == 'mycollection.myrole'
        assert doc is None
