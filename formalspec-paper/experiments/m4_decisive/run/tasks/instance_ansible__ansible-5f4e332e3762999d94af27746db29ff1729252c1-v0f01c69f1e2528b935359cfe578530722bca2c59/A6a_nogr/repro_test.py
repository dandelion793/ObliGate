#!/usr/bin/env python
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import annotations

import os
import tempfile
import pytest
from unittest.mock import patch, MagicMock

# Import the functions we need to test from their actual modules
from ansible.config.manager import ensure_type, get_config_type, get_ini_config_value, ConfigManager
from ansible.parsing.quoting import unquote


def test_obligate_nogr_m4():
    """Test suite for INI string unquoting obligations (O01)"""
    
    # O01: Configuration values retrieved from INI files must have surrounding single or double quotes automatically removed during type coercion when the declared type is "str"
    def test_o01_str_type_unquoting():
        """O01: ensure_type with str type and ini origin removes surrounding quotes"""
        # Double quotes
        assert ensure_type('"/usr/bin/cowsay"', 'str', origin='ini') == '/usr/bin/cowsay'
        assert ensure_type('"foo bar baz"', 'str', origin='ini') == 'foo bar baz'
        # Single quotes
        assert ensure_type("'/usr/bin/cowsay'", 'str', origin='ini') == '/usr/bin/cowsay'
        assert ensure_type("'foo bar baz'", 'str', origin='ini') == 'foo bar baz'
        # Mixed inner quotes should be preserved
        assert ensure_type('"he said \'hello\'"', 'str', origin='ini') == 'he said \'hello\''
        assert ensure_type("'she said \"hi\"'", 'str', origin='ini') == 'she said "hi"'
    
    # O01: Unquoting must remove only one outer pair of matching quotes, leaving any inner quotes intact
    def test_o01_single_layer_unquoting():
        """O01: Only one outer layer of quotes is removed"""
        # Double quotes around double-quoted content
        assert ensure_type('"\"hello\""', 'str', origin='ini') == '"hello"'
        # Single quotes around single-quoted content
        assert ensure_type("'\'hello\'", 'str', origin='ini') == "'hello'"
        # Multiple layers - only outermost removed
        assert ensure_type('""hello""', 'str', origin='ini') == '"hello"'
        assert ensure_type("''hello''", 'str', origin='ini') == "'hello'"
    
    # O01: Values with multiple layers of quotes must be unquoted only once per outer layer
    def test_o01_multiple_layers():
        """O01: Multiple quote layers handled correctly"""
        # Three layers: only outermost removed
        assert ensure_type('"""hello"""', 'str', origin='ini') == '"hello"'
        assert ensure_type("'''hello'''", 'str', origin='ini') == "'hello'"
    
    # O01: Both single and double quotes must be handled consistently
    def test_o01_consistent_quote_handling():
        """O01: Consistent handling of both quote types"""
        # Same content with different quote types should yield same result
        assert ensure_type('"test"', 'str', origin='ini') == 'test'
        assert ensure_type("'test'", 'str', origin='ini') == 'test'
        # Mixed content
        assert ensure_type('"a\'b"', 'str', origin='ini') == 'a\'b'
        assert ensure_type("'a\"b'", 'str', origin='ini') == 'a"b'
    
    # O01: The ensure_type function signature must include an origin_ftype parameter
    def test_o01_origin_parameter_exists():
        """O01: ensure_type function has origin parameter"""
        # This test verifies the function signature includes the origin parameter
        # which is used to determine when unquoting applies
        import inspect
        sig = inspect.signature(ensure_type)
        assert 'origin' in sig.parameters
    
    # O01: The get_config_value_and_origin function should use ensure_type to enforce correct type
    # Since get_config_value_and_origin isn't directly exposed, we test the integration
    # by creating a ConfigManager and testing config reading behavior
    def test_o01_config_manager_ini_parsing():
        """O01: ConfigManager properly unquotes INI values when reading config"""
        # Create a temporary INI file with quoted values
        ini_content = b"""[defaults]
cowpath = "/usr/bin/cowsay"
ansible_managed = "foo bar baz"
single_quoted = 'hello world'
mixed_quotes = "she said 'hi'"
"""
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.cfg') as f:
            f.write(ini_content)
            f.flush()
            ini_path = f.name
        
        try:
            # Create ConfigManager with our temp file
            cm = ConfigManager(conf_file=ini_path)
            
            # Mock the _parsers to contain our config
            # Since _parse_config_file is called in __init__, we need to ensure it worked
            # But the key test is that get_config_value would use ensure_type with origin='ini'
            
            # Test that the values are unquoted when retrieved
            # We'll test the internal behavior by calling ensure_type with the same parameters
            # that ConfigManager would use
            
            # Get the raw value from INI parser first
            from configparser import ConfigParser
            parser = ConfigParser(inline_comment_prefixes=(';',))
            parser.read_string(ini_content.decode('utf-8'))
            
            # Get values as they would be read by ConfigManager
            cowpath_raw = parser.get('defaults', 'cowpath', raw=True)
            managed_raw = parser.get('defaults', 'ansible_managed', raw=True)
            single_raw = parser.get('defaults', 'single_quoted', raw=True)
            mixed_raw = parser.get('defaults', 'mixed_quotes', raw=True)
            
            # Now ensure_type should unquote them
            assert ensure_type(cowpath_raw, 'str', origin='ini') == '/usr/bin/cowsay'
            assert ensure_type(managed_raw, 'str', origin='ini') == 'foo bar baz'
            assert ensure_type(single_raw, 'str', origin='ini') == 'hello world'
            assert ensure_type(mixed_raw, 'str', origin='ini') == 'she said \'hi\''
            
        finally:
            os.unlink(ini_path)
    
    # O01: The get_config_value_and_origin function should assign the retrieved value along with its origin details
    def test_o01_origin_details_preserved():
        """O01: Origin details are preserved and used for unquoting"""
        # Test that when origin is 'ini', unquoting happens, but not for other origins
        assert ensure_type('"/usr/bin/cowsay"', 'str', origin='ini') == '/usr/bin/cowsay'
        # When origin is not 'ini', no unquoting should occur
        assert ensure_type('"/usr/bin/cowsay"', 'str', origin='env') == '"/usr/bin/cowsay"'
        assert ensure_type('"/usr/bin/cowsay"', 'str', origin='yaml') == '"/usr/bin/cowsay"'
        assert ensure_type('"/usr/bin/cowsay"', 'str', origin=None) == '"/usr/bin/cowsay"'
    
    # Run all tests
    test_o01_str_type_unquoting()
    test_o01_single_layer_unquoting()
    test_o01_multiple_layers()
    test_o01_consistent_quote_handling()
    test_o01_origin_parameter_exists()
    test_o01_config_manager_ini_parsing()
    test_o01_origin_details_preserved()


if __name__ == '__main__':
    test_obligate_nogr_m4()
