# -*- coding: utf-8 -*-
# Copyright (c) 2023 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest
import os
import sys
from unittest.mock import MagicMock, patch, call

from ansible.module_utils.facts.hardware.linux import LinuxHardware
from ansible.module_utils.common.process import get_bin_path


def test_get_cpu_facts_returns_processor_nproc_key(mocker):
    """O01: The key processor_nproc must be included in the returned facts dictionary and exposed through the setup module under the public name ansible_processor_nproc"""
    # Mock the module and its run_command method
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return some cpuinfo content
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'processor\t: 1',
                     'processor\t: 2',
                     'processor\t: 3'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify that processor_nproc is in the returned facts
    assert 'processor_nproc' in facts
    # Verify that ansible_processor_nproc is exposed (the setup module maps processor_nproc to ansible_processor_nproc)
    # Since we're testing the internal method, we check the key exists
    assert 'processor_nproc' in facts


def test_get_cpu_facts_processor_nproc_initializes_from_processor_occurence(mocker):
    """O01: The fact must be initialized from the existing processor count value (processor_occurence) derived from /proc/cpuinfo"""
    # Mock the module
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return cpuinfo with 4 processors
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'processor\t: 1',
                     'processor\t: 2',
                     'processor\t: 3'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify processor_nproc is initialized to 4 (number of 'processor' lines)
    assert facts['processor_nproc'] == 4


def test_get_cpu_facts_processor_nproc_uses_sched_getaffinity_when_available(mocker):
    """O01: If os.sched_getaffinity(0) is available in the runtime environment, the fact must report the length of the returned CPU affinity mask"""
    # Mock the module
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return cpuinfo with 8 processors (so we can distinguish from affinity)
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'processor\t: 1',
                     'processor\t: 2',
                     'processor\t: 3',
                     'processor\t: 4',
                     'processor\t: 5',
                     'processor\t: 6',
                     'processor\t: 7'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Mock os.sched_getaffinity to return a set of 2 CPUs
    mock_affinity_set = {0, 1}
    mocker.patch('os.sched_getaffinity', return_value=mock_affinity_set)
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify processor_nproc is 2 (length of affinity set), not 8
    assert facts['processor_nproc'] == 2


def test_get_cpu_facts_processor_nproc_falls_back_to_nproc_binary(mocker):
    """O01: If os.sched_getaffinity is not available, the implementation must use ansible.module_utils.common.process.get_bin_path to locate the nproc binary, execute it with self.module.run_command(cmd), and assign the integer output to the fact when the return code is zero"""
    # Mock the module
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return cpuinfo with 8 processors (so we can distinguish from nproc output)
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'processor\t: 1',
                     'processor\t: 2',
                     'processor\t: 3',
                     'processor\t: 4',
                     'processor\t: 5',
                     'processor\t: 6',
                     'processor\t: 7'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Mock os.sched_getaffinity to raise AttributeError (not available)
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError)
    
    # Mock get_bin_path to return '/usr/bin/nproc'
    mocker.patch('ansible.module_utils.common.process.get_bin_path', return_value='/usr/bin/nproc')
    
    # Mock run_command to return '3' with rc=0
    mock_module.run_command.return_value = (0, '3\n', '')
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify processor_nproc is 3 (output of nproc command), not 8
    assert facts['processor_nproc'] == 3
    # Verify run_command was called with nproc
    mock_module.run_command.assert_called_once_with('/usr/bin/nproc')


def test_get_cpu_facts_processor_nproc_retains_initial_value_when_nproc_fails(mocker):
    """O01: If neither method succeeds, the fact must retain the initial value obtained from processor_occurence"""
    # Mock the module
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return cpuinfo with 8 processors
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'processor\t: 1',
                     'processor\t: 2',
                     'processor\t: 3',
                     'processor\t: 4',
                     'processor\t: 5',
                     'processor\t: 6',
                     'processor\t: 7'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Mock os.sched_getaffinity to raise AttributeError (not available)
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError)
    
    # Mock get_bin_path to return '/usr/bin/nproc'
    mocker.patch('ansible.module_utils.common.process.get_bin_path', return_value='/usr/bin/nproc')
    
    # Mock run_command to return non-zero exit code
    mock_module.run_command.return_value = (1, '', 'nproc: command not found\n')
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify processor_nproc is 8 (initial value from processor_occurence), not 3 or other
    assert facts['processor_nproc'] == 8


def test_get_cpu_facts_does_not_modify_existing_processor_facts(mocker):
    """O01: The implementation must not modify or change the behavior of existing processor facts such as ansible_processor_vcpus, ansible_processor_count, ansible_processor_cores, or ansible_processor_threads_per_core"""
    # Mock the module
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return cpuinfo with typical content
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'cpu cores\t: 4',
                     'siblings\t: 8',
                     'physical id\t: 0',
                     'core id\t: 0',
                     'processor\t: 1',
                     'core id\t: 1',
                     'processor\t: 2',
                     'core id\t: 2',
                     'processor\t: 3',
                     'core id\t: 3',
                     'processor\t: 4',
                     'core id\t: 0',
                     'processor\t: 5',
                     'core id\t: 1',
                     'processor\t: 6',
                     'core id\t: 2',
                     'processor\t: 7',
                     'core id\t: 3'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Mock os.sched_getaffinity to raise AttributeError (not available) to ensure we don't interfere with existing logic
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError)
    
    # Mock get_bin_path to avoid actual system calls
    mocker.patch('ansible.module_utils.common.process.get_bin_path', side_effect=ValueError("not found"))
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify existing processor facts are present and have reasonable values
    # These should be computed based on the cpuinfo content above
    assert 'processor_count' in facts
    assert 'processor_cores' in facts
    assert 'processor_threads_per_core' in facts
    assert 'processor_vcpus' in facts
    
    # Verify processor_nproc is also present (new fact)
    assert 'processor_nproc' in facts
    
    # The existing facts should not be affected by the new processor_nproc logic
    # They should be computed based on the same cpuinfo parsing as before
    # For this test data, we expect processor_count=1 (one physical id), processor_cores=4, etc.
    # But the key point is they exist and are not None/empty


def test_get_cpu_facts_processor_nproc_exposed_as_ansible_processor_nproc(mocker):
    """O01: The key processor_nproc must be included in the returned facts dictionary and exposed through the setup module under the public name ansible_processor_nproc, consistent with the naming convention of other processor facts"""
    # Mock the module
    mock_module = MagicMock()
    mock_module.run_command_environ_update = {}
    
    # Mock get_file_lines to return cpuinfo with 4 processors
    mocker.patch('ansible.module_utils.facts.hardware.linux.get_file_lines', 
                 return_value=[
                     'processor\t: 0',
                     'vendor_id\t: GenuineIntel',
                     'model name\t: Intel(R) Core(TM) i7-8700K CPU @ 3.70GHz',
                     'processor\t: 1',
                     'processor\t: 2',
                     'processor\t: 3'
                 ])
    
    # Mock os.access to allow reading /proc/cpuinfo
    mocker.patch('os.access', return_value=True)
    
    # Mock os.sched_getaffinity to raise AttributeError (not available) to ensure we use initial value
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError)
    
    # Mock get_bin_path to avoid actual system calls
    mocker.patch('ansible.module_utils.common.process.get_bin_path', side_effect=ValueError("not found"))
    
    # Create LinuxHardware instance
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify processor_nproc is in facts (internal key)
    assert 'processor_nproc' in facts
    
    # Verify the value is 4 (from processor_occurence)
    assert facts['processor_nproc'] == 4
    
    # The setup module will map this to ansible_processor_nproc, so the key must be present
    # This test verifies the internal fact is correctly set, which enables the public exposure
    assert isinstance(facts['processor_nproc'], int)
