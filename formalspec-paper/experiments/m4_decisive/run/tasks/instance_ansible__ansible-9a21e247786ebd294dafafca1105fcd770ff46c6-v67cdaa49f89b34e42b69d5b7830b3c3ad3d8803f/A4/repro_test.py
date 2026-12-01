# -*- coding: utf-8 -*-
# (c) 2012-2014, Michael DeHaan <michael.dehaan@gmail.com>
# (c) 2016 Toshio Kuratomi <tkuratomi@ansible.com>
# (c) 2017-2018 Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest

from units.compat.mock import patch

from ansible.module_utils.six.moves import builtins

# Functions being tested
from ansible.module_utils.common.sys_info import get_distribution
from ansible.module_utils.common.sys_info import get_distribution_version


realimport = builtins.__import__


@pytest.fixture
def platform_darwin(mocker):
    mocker.patch('platform.system', return_value='Darwin')


@pytest.fixture
def platform_sunos(mocker):
    mocker.patch('platform.system', return_value='SunOS')


@pytest.fixture
def platform_freebsd(mocker):
    mocker.patch('platform.system', return_value='FreeBSD')


#
# Obligation O01: get_distribution must return non-None distribution name on non-Linux platforms
#

def test_get_distribution_darwin():
    """O01: get_distribution returns 'Darwin' on Darwin platform"""
    with patch('platform.system', return_value='Darwin'):
        assert get_distribution() == "Darwin"


def test_get_distribution_sunos():
    """O01: get_distribution returns 'Solaris' on SunOS platform"""
    with patch('platform.system', return_value='SunOS'):
        assert get_distribution() == "Solaris"


def test_get_distribution_freebsd():
    """O01: get_distribution returns 'Freebsd' on FreeBSD platform"""
    with patch('platform.system', return_value='FreeBSD'):
        assert get_distribution() == "Freebsd"


#
# Obligation O02: get_distribution_version must return non-None version string on non-Linux platforms
#

def test_get_distribution_version_darwin():
    """O02: get_distribution_version returns '19.6.0' on Darwin platform"""
    with patch('platform.system', return_value='Darwin'):
        assert get_distribution_version() == "19.6.0"


def test_get_distribution_version_sunos():
    """O02: get_distribution_version returns '11.4' on SunOS platform"""
    with patch('platform.system', return_value='SunOS'):
        assert get_distribution_version() == "11.4"


def test_get_distribution_version_freebsd():
    """O02: get_distribution_version returns '12.1' on FreeBSD platform"""
    with patch('platform.system', return_value='FreeBSD'):
        assert get_distribution_version() == "12.1"


#
# Obligation O03: returned values must match expected strings
#

def test_get_distribution_and_version_match_requirements():
    """O03: get_distribution and get_distribution_version return matching expected strings for each platform"""
    # Test Darwin
    with patch('platform.system', return_value='Darwin'):
        assert get_distribution() == "Darwin"
        assert get_distribution_version() == "19.6.0"
    
    # Test SunOS
    with patch('platform.system', return_value='SunOS'):
        assert get_distribution() == "Solaris"
        assert get_distribution_version() == "11.4"
    
    # Test FreeBSD
    with patch('platform.system', return_value='FreeBSD'):
        assert get_distribution() == "Freebsd"
        assert get_distribution_version() == "12.1"
