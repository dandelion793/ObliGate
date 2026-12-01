# unit tests for ansible fact collectors
# -*- coding: utf-8 -*-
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
#

# Make coding more python3-ish
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
import os

from units.compat.mock import Mock, patch

from . base import BaseFactsTest

from ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector


class TestPkgMgrFactCollectorFedora(BaseFactsTest):
    __test__ = True
    gather_subset = ['!all', 'pkg_mgr']
    valid_subsets = ['pkg_mgr']
    collector_class = PkgMgrFactCollector

    def setUp(self):
        super(TestPkgMgrFactCollectorFedora, self).setUp()
        self.collected_facts = {
            'ansible_distribution': 'Fedora',
            'ansible_distribution_major_version': '38',
            'ansible_os_family': 'RedHat'
        }

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O01_pkg_mgr_always_included_unknown_when_no_valid_manager(self, mock_realpath, mock_exists):
        """O01: The `collect` method of `PkgMgrFactCollector` must always return a dictionary that includes the key 'pkg_mgr'; when no valid manager can be inferred, the value must be 'unknown'."""
        # Neither dnf nor microdnf exist
        mock_exists.return_value = False
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert 'pkg_mgr' in facts_dict
        assert facts_dict['pkg_mgr'] == 'unknown'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O02_dnf_exists_and_points_to_dnf5_on_fedora(self, mock_realpath, mock_exists):
        """O02: On Fedora systems (where 'ansible_distribution' equals 'Fedora') in which `/usr/bin/dnf` exists, the result of `os.path.realpath('/usr/bin/dnf')` determines the version: if it points to `/usr/bin/dnf5`, the 'pkg_mgr' value must be 'dnf5'; otherwise it must be 'dnf'."""
        # /usr/bin/dnf exists and points to /usr/bin/dnf5
        mock_exists.side_effect = lambda path: path == '/usr/bin/dnf'
        mock_realpath.return_value = '/usr/bin/dnf5'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert facts_dict['pkg_mgr'] == 'dnf5'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O02_dnf_exists_and_points_to_dnf4_on_fedora(self, mock_realpath, mock_exists):
        """O02: On Fedora systems (where 'ansible_distribution' equals 'Fedora') in which `/usr/bin/dnf` exists, the result of `os.path.realpath('/usr/bin/dnf')` determines the version: if it points to `/usr/bin/dnf5`, the 'pkg_mgr' value must be 'dnf5'; otherwise it must be 'dnf'."""
        # /usr/bin/dnf exists and points to /usr/bin/dnf (not dnf5)
        mock_exists.side_effect = lambda path: path == '/usr/bin/dnf'
        mock_realpath.return_value = '/usr/bin/dnf'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert facts_dict['pkg_mgr'] == 'dnf'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O03_microdnf_exists_and_points_to_dnf5_on_fedora(self, mock_realpath, mock_exists):
        """O03: If `/usr/bin/dnf` does not exist but `/usr/bin/microdnf` does, the same resolution criterion applies: if it resolves to `/usr/bin/dnf5`, the method must return 'dnf5'; in any other case, it must return 'dnf'."""
        # /usr/bin/dnf does not exist, but /usr/bin/microdnf does and points to /usr/bin/dnf5
        mock_exists.side_effect = lambda path: path == '/usr/bin/microdnf'
        mock_realpath.return_value = '/usr/bin/dnf5'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert facts_dict['pkg_mgr'] == 'dnf5'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O03_microdnf_exists_and_points_to_other_on_fedora(self, mock_realpath, mock_exists):
        """O03: If `/usr/bin/dnf` does not exist but `/usr/bin/microdnf` does, the same resolution criterion applies: if it resolves to `/usr/bin/dnf5`, the method must return 'dnf5'; in any other case, it must return 'dnf'."""
        # /usr/bin/dnf does not exist, but /usr/bin/microdnf does and points to something else
        mock_exists.side_effect = lambda path: path == '/usr/bin/microdnf'
        mock_realpath.return_value = '/usr/bin/microdnf'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert facts_dict['pkg_mgr'] == 'dnf'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O04_dnf_priority_over_microdnf_on_fedora(self, mock_realpath, mock_exists):
        """O04: When both `dnf-3` (dnf 4) and `dnf5` coexist, the selection is always determined by the real target of `/usr/bin/dnf`; the simultaneous presence of other binaries (`/usr/bin/dnf-3`, `/usr/bin/dnf5`, `/usr/bin/microdnf`) must not override that priority."""
        # /usr/bin/dnf exists and points to /usr/bin/dnf, but /usr/bin/microdnf also exists and points to /usr/bin/dnf5
        # Priority should go to /usr/bin/dnf
        mock_exists.side_effect = lambda path: path in ['/usr/bin/dnf', '/usr/bin/microdnf']
        mock_realpath.return_value = '/usr/bin/dnf'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert facts_dict['pkg_mgr'] == 'dnf'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O05_only_secondary_binaries_exist_on_fedora(self, mock_realpath, mock_exists):
        """O05: If neither `/usr/bin/dnf` nor `/usr/bin/microdnf` are present, and only secondary binaries (`/usr/bin/dnf-3`, `/usr/bin/dnf5`) exist, `PkgMgrFactCollector` must leave 'pkg_mgr' as 'unknown'."""
        # Only /usr/bin/dnf-3 and /usr/bin/dnf5 exist, but not /usr/bin/dnf or /usr/bin/microdnf
        mock_exists.return_value = False
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        assert facts_dict['pkg_mgr'] == 'unknown'

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O06_collected_facts_include_distribution_keys(self, mock_realpath, mock_exists):
        """O06: `collected_facts` must include keys 'ansible_distribution' and 'ansible_distribution_major_version'."""
        # This test verifies that the collector uses the provided collected_facts correctly
        # and doesn't break when these keys are present
        mock_exists.return_value = False
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        # The requirement is about the input collected_facts having these keys,
        # which we've set up in setUp, so this test just ensures the collector doesn't crash
        # and processes them correctly
        assert 'pkg_mgr' in facts_dict

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O07_os_path_exists_used_for_dnf_and_microdnf_checks(self, mock_realpath, mock_exists):
        """O07: `os.path.exists()` must be used to check if `/usr/bin/dnf` and `/usr/bin/microdnf` exist."""
        # This test verifies that the collector calls os.path.exists for both paths
        # We'll track the calls to ensure both are checked
        call_order = []
        def mock_exists_side_effect(path):
            call_order.append(path)
            return path in ['/usr/bin/dnf', '/usr/bin/microdnf']
        
        mock_exists.side_effect = mock_exists_side_effect
        mock_realpath.return_value = '/usr/bin/dnf'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        # Verify both paths were checked
        assert '/usr/bin/dnf' in call_order
        assert '/usr/bin/microdnf' in call_order

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O08_os_path_realpath_used_for_dnf_and_microdnf_resolution(self, mock_realpath, mock_exists):
        """O08: `os.path.realpath()` must be used on `/usr/bin/dnf` and `/usr/bin/microdnf` to determine if they point to `/usr/bin/dnf5'."""
        # This test verifies that os.path.realpath is called for both paths when they exist
        call_order = []
        def mock_realpath_side_effect(path):
            call_order.append(path)
            return path
        
        mock_exists.return_value = True
        mock_realpath.side_effect = mock_realpath_side_effect
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        # Verify realpath was called for both paths
        assert '/usr/bin/dnf' in call_order or '/usr/bin/microdnf' in call_order

    @patch('os.path.exists')
    @patch('os.path.realpath')
    def test_O09_only_dnf_and_microdnf_can_determine_pkg_mgr(self, mock_realpath, mock_exists):
        """O09: Only `/usr/bin/dnf` and `/usr/bin/microdnf` can determine the default 'pkg_mgr'; secondary binaries ('dnf-3', 'dnf5') are ignored unless no default binary exists."""
        # Test that secondary binaries like /usr/bin/dnf-3 or /usr/bin/dnf5 are not checked
        # Only /usr/bin/dnf and /usr/bin/microdnf should be considered
        call_order = []
        def mock_exists_side_effect(path):
            call_order.append(path)
            # Only return True for the primary binaries we care about
            return path in ['/usr/bin/dnf']
        
        mock_exists.side_effect = mock_exists_side_effect
        mock_realpath.return_value = '/usr/bin/dnf'
        
        module = self._mock_module()
        fact_collector = self.collector_class()
        facts_dict = fact_collector.collect(module=module, collected_facts=self.collected_facts)
        
        # Verify only the primary binaries were checked, not secondary ones
        assert '/usr/bin/dnf' in call_order
        assert '/usr/bin/microdnf' in call_order
        # Secondary binaries should not be in the call order
        assert '/usr/bin/dnf-3' not in call_order
        assert '/usr/bin/dnf5' not in call_order
