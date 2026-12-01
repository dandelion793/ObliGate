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
    # Mock the module object that would be passed to LinuxHardware
    mock_module = MagicMock()
    mock_module.run_command.return_value = (0, '4', '')
    mock_module.get_bin_path.return_value = '/usr/bin/nproc'
    
    # Mock os.sched_getaffinity to be unavailable for this test
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError('sched_getaffinity not available'))
    
    # Mock /proc/cpuinfo to have 8 processors
    mocker.patch('ansible.module_utils.facts.utils.get_file_lines', return_value=[
        'processor\t: 0',
        'processor\t: 1',
        'processor\t: 2',
        'processor\t: 3',
        'processor\t: 4',
        'processor\t: 5',
        'processor\t: 6',
        'processor\t: 7',
        'model name\t: Intel(R) Xeon(R) CPU',
    ])
    
    # Create LinuxHardware instance with mocked module
    hardware = LinuxHardware(mock_module)
    
    # Call get_cpu_facts
    facts = hardware.get_cpu_facts()
    
    # Verify processor_nproc is in the facts dictionary
    assert 'processor_nproc' in facts
    # Verify the public fact ansible_processor_nproc is set (this is how setup module exposes it)
    # The setup module maps processor_* keys to ansible_processor_* facts
    # So we check that the key exists and has a reasonable integer value
    assert isinstance(facts['processor_nproc'], int)
    assert facts['processor_nproc'] > 0


def test_get_cpu_facts_uses_sched_getaffinity_when_available(mocker):
    """O01: If os.sched_getaffinity(0) is available in the runtime environment, the fact must report the length of the returned CPU affinity mask"""
    # Mock the module object
    mock_module = MagicMock()
    mock_module.run_command.return_value = (0, '4', '')
    mock_module.get_bin_path.return_value = '/usr/bin/nproc'
    
    # Mock os.sched_getaffinity to return a set of 2 CPUs
    mock_affinity = {0, 1}
    mocker.patch('os.sched_getaffinity', return_value=mock_affinity)
    
    # Mock /proc/cpuinfo to have 8 processors (so we can verify we're not using this value)
    mocker.patch('ansible.module_utils.facts.utils.get_file_lines', return_value=[
        'processor\t: 0',
        'processor\t: 1',
        'processor\t: 2',
        'processor\t: 3',
        'processor\t: 4',
        'processor\t: 5',
        'processor\t: 6',
        'processor\t: 7',
        'model name\t: Intel(R) Xeon(R) CPU',
    ])
    
    hardware = LinuxHardware(mock_module)
    facts = hardware.get_cpu_facts()
    
    # Should use sched_getaffinity result (2 CPUs) rather than /proc/cpuinfo count (8)
    assert facts['processor_nproc'] == 2


def test_get_cpu_facts_falls_back_to_nproc_binary_when_sched_getaffinity_unavailable(mocker):
    """O01: If os.sched_getaffinity is not available, the implementation must use ansible.module_utils.common.process.get_bin_path to locate the nproc binary, execute it with self.module.run_command(cmd), and assign the integer output to the fact when the return code is zero"""
    # Mock the module object
    mock_module = MagicMock()
    # Mock run_command to return '3' from nproc
    mock_module.run_command.return_value = (0, '3', '')
    mock_module.get_bin_path.return_value = '/usr/bin/nproc'
    
    # Mock os.sched_getaffinity to be unavailable
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError('sched_getaffinity not available'))
    
    # Mock /proc/cpuinfo to have 8 processors (so we can verify we're not using this value)
    mocker.patch('ansible.module_utils.facts.utils.get_file_lines', return_value=[
        'processor\t: 0',
        'processor\t: 1',
        'processor\t: 2',
        'processor\t: 3',
        'processor\t: 4',
        'processor\t: 5',
        'processor\t: 6',
        'processor\t: 7',
        'model name\t: Intel(R) Xeon(R) CPU',
    ])
    
    hardware = LinuxHardware(mock_module)
    facts = hardware.get_cpu_facts()
    
    # Should use nproc output (3) rather than /proc/cpuinfo count (8)
    assert facts['processor_nproc'] == 3
    # Verify get_bin_path was called with 'nproc'
    mock_module.get_bin_path.assert_called_once_with('nproc')
    # Verify run_command was called with the nproc path
    mock_module.run_command.assert_called_once_with('/usr/bin/nproc')


def test_get_cpu_facts_retains_processor_occurence_when_both_methods_fail(mocker):
    """O01: If neither method succeeds, the fact must retain the initial value obtained from processor_occurence"""
    # Mock the module object
    mock_module = MagicMock()
    # Mock run_command to fail (non-zero return code)
    mock_module.run_command.return_value = (1, '', 'command not found')
    mock_module.get_bin_path.return_value = '/usr/bin/nproc'
    
    # Mock os.sched_getaffinity to be unavailable
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError('sched_getaffinity not available'))
    
    # Mock /proc/cpuinfo to have 4 processors
    mocker.patch('ansible.module_utils.facts.utils.get_file_lines', return_value=[
        'processor\t: 0',
        'processor\t: 1',
        'processor\t: 2',
        'processor\t: 3',
        'model name\t: Intel(R) Xeon(R) CPU',
    ])
    
    hardware = LinuxHardware(mock_module)
    facts = hardware.get_cpu_facts()
    
    # Should fall back to processor_occurence count (4)
    assert facts['processor_nproc'] == 4


def test_get_cpu_facts_does_not_modify_existing_processor_facts(mocker):
    """O01: The implementation must not modify or change the behavior of existing processor facts such as ansible_processor_vcpus, ansible_processor_count, ansible_processor_cores, or ansible_processor_threads_per_core"""
    # Mock the module object
    mock_module = MagicMock()
    mock_module.run_command.return_value = (0, '4', '')
    mock_module.get_bin_path.return_value = '/usr/bin/nproc'
    
    # Mock os.sched_getaffinity to be unavailable
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError('sched_getaffinity not available'))
    
    # Mock /proc/cpuinfo with typical content that produces known values
    mocker.patch('ansible.module_utils.facts.utils.get_file_lines', return_value=[
        'processor\t: 0',
        'processor\t: 1',
        'processor\t: 2',
        'processor\t: 3',
        'vendor_id\t: GenuineIntel',
        'cpu family\t: 6',
        'model\t: 63',
        'model name\t: Intel(R) Xeon(R) CPU E5-2680 v3 @ 2.50GHz',
        'stepping\t: 2',
        'microcode\t: 0x3b',
        'cpu MHz\t: 2494.224',
        'cache size\t: 30720 KB',
        'physical id\t: 0',
        'siblings\t: 8',
        'core id\t: 0',
        'cpu cores\t: 4',
        'apicid\t: 0',
        'initial apicid\t: 0',
        'fpu\t: yes',
    ])
    
    hardware = LinuxHardware(mock_module)
    facts = hardware.get_cpu_facts()
    
    # Verify existing processor facts are present and have reasonable values
    # These should be computed from /proc/cpuinfo as before
    assert 'processor_count' in facts
    assert 'processor_cores' in facts
    assert 'processor_threads_per_core' in facts
    assert 'processor_vcpus' in facts
    
    # Verify they are integers (not None or strings)
    assert isinstance(facts['processor_count'], int)
    assert isinstance(facts['processor_cores'], int)
    assert isinstance(facts['processor_threads_per_core'], int)
    assert isinstance(facts['processor_vcpus'], int)
    
    # Verify processor_nproc is separate and doesn't interfere
    assert 'processor_nproc' in facts
    assert isinstance(facts['processor_nproc'], int)


def test_get_cpu_facts_handles_nproc_failure_gracefully(mocker):
    """O01: If neither method succeeds, the fact must retain the initial value obtained from processor_occurence"""
    # Mock the module object
    mock_module = MagicMock()
    # Mock run_command to fail with non-zero return code
    mock_module.run_command.return_value = (1, '', 'nproc: command not found')
    # Mock get_bin_path to raise ValueError (simulating nproc not found)
    mock_module.get_bin_path.side_effect = ValueError('Failed to find required executable nproc')
    
    # Mock os.sched_getaffinity to be unavailable
    mocker.patch('os.sched_getaffinity', side_effect=AttributeError('sched_getaffinity not available'))
    
    # Mock /proc/cpuinfo to have 2 processors
    mocker.patch('ansible.module_utils.facts.utils.get_file_lines', return_value=[
        'processor\t: 0',
        'processor\t: 1',
        'model name\t: Intel(R) Xeon(R) CPU',
    ])
    
    hardware = LinuxHardware(mock_module)
    facts = hardware.get_cpu_facts()
    
    # Should fall back to processor_occurence count (2)
    assert facts['processor_nproc'] == 2
