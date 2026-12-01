# Copyright 2014-2019 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

#
# This file is part of qutebrowser.
#
# qutebrowser is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# qutebrowser is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with qutebrowser.  If not, see <http://www.gnu.org/licenses/>.

"""Tests for qutebrowser.utils.jinja.template_config_variables."""

import pytest
from unittest.mock import patch, MagicMock

from qutebrowser.config import configexc
from qutebrowser.utils import jinja


def test_template_config_variables_O01_O02_O06():
    """O01: A new function, `template_config_variables`, must statically analyze a Jinja2 template string to identify all referenced configuration options.
    O02: It must correctly extract all unique, dot-separated configuration keys that are accessed via the `conf.` namespace.
    O06: The function must return a unique set of the identified configuration keys as strings."""
    # Import the function inside the test to avoid import errors if it doesn't exist yet
    from qutebrowser.utils.jinja import template_config_variables
    
    # Mock config data to make sure we have some valid options
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        mock_config.get_opt.return_value = MagicMock()
        template = "color: {{ conf.colors.hints.bg }}; background: {{ conf.colors.hints.fg }};"
        result = template_config_variables(template)
        assert result == frozenset(['colors.hints.bg', 'colors.hints.fg'])


def test_template_config_variables_O03_simple_attribute():
    """O03: The extraction must support simple attribute access (`conf.backend`)."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        mock_config.get_opt.return_value = MagicMock()
        template = "{{ conf.backend }}"
        result = template_config_variables(template)
        assert result == frozenset(['backend'])


def test_template_config_variables_O03_nested_dict_access():
    """O03: The extraction must support nested access with dictionary lookups (`conf.aliases['a'].propname`)."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        mock_config.get_opt.return_value = MagicMock()
        template = "{{ conf.aliases['a'].propname }}"
        result = template_config_variables(template)
        assert result == frozenset(['aliases'])


def test_template_config_variables_O03_expressions():
    """O03: The extraction must support variables used within expressions (`conf.auto_save.interval + conf.hints.min_chars`)."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        mock_config.get_opt.return_value = MagicMock()
        template = "{{ conf.auto_save.interval + conf.hints.min_chars }}"
        result = template_config_variables(template)
        assert result == frozenset(['auto_save.interval', 'hints.min_chars'])


def test_template_config_variables_O04_validation():
    """O04: For each configuration key found, the function must validate that the option exists in the global configuration. If any referenced option is not a valid configuration setting, the function must raise a `configexc.NoOptionError`."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        # Make get_opt raise NoOptionError for invalid options
        mock_config.get_opt.side_effect = lambda name: (
            MagicMock() if name in ['colors.hints.bg', 'colors.hints.fg'] 
            else configexc.NoOptionError(name)
        )
        template = "{{ conf.colors.hints.bg }} {{ conf.invalid.option }}"
        
        with pytest.raises(configexc.NoOptionError) as exc_info:
            template_config_variables(template)
        assert exc_info.value.option == 'invalid.option'


def test_template_config_variables_O05_ignore_non_conf():
    """O05: References to variables not prefixed with `conf.`, including `notconf.a.b.c`, must be ignored."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        mock_config.get_opt.return_value = MagicMock()
        template = "{{ conf.colors.hints.bg }} {{ notconf.a.b.c }} {{ other.var }}"
        result = template_config_variables(template)
        assert result == frozenset(['colors.hints.bg'])


def test_template_config_variables_O02_unique_keys():
    """O02: It must correctly extract all unique, dot-separated configuration keys that are accessed via the `conf.` namespace."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        mock_config.get_opt.return_value = MagicMock()
        template = "{{ conf.colors.hints.bg }} {{ conf.colors.hints.fg }} {{ conf.colors.hints.bg }}"
        result = template_config_variables(template)
        assert result == frozenset(['colors.hints.bg', 'colors.hints.fg'])


def test_template_config_variables_O04_multiple_invalid():
    """O04: For each configuration key found, the function must validate that the option exists in the global configuration. If any referenced option is not a valid configuration setting, the function must raise a `configexc.NoOptionError`."""
    from qutebrowser.utils.jinja import template_config_variables
    
    with patch('qutebrowser.utils.jinja.config') as mock_config:
        # Make get_opt raise NoOptionError for invalid options
        mock_config.get_opt.side_effect = lambda name: (
            MagicMock() if name == 'colors.hints.bg' 
            else configexc.NoOptionError(name)
        )
        template = "{{ conf.colors.hints.bg }} {{ conf.invalid1 }} {{ conf.invalid2 }}"
        
        with pytest.raises(configexc.NoOptionError) as exc_info:
            template_config_variables(template)
        # Should fail on the first invalid option encountered
        assert exc_info.value.option == 'invalid1'
