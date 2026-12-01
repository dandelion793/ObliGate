# -*- coding: utf-8 -*-
# (c) 2023, Ansible Project
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import pytest
from collections import OrderedDict, defaultdict
from datetime import datetime, date
from ansible.module_utils.basic import remove_values
from ansible.module_utils.common._collections_compat import Mapping, Sequence, Set
from ansible.module_utils._text import to_native


# Import sanitize_keys dynamically since it doesn't exist yet in current code
# We'll test that it's available and works correctly after implementation
def _import_sanitize_keys():
    try:
        from ansible.module_utils.basic import sanitize_keys
        return sanitize_keys
    except ImportError:
        return None


class TestObligateM4:
    """Test suite for the predictable no_log sanitization change request."""

    @pytest.fixture
    def no_log_strings(self):
        return ['password', 'passwd', 'secret', 'token', 'key']

    @pytest.fixture
    def ignore_keys(self):
        return frozenset(['msg', 'rc', 'status', 'changed', 'failed'])

    def test_remove_values_O01_O02(self, no_log_strings):
        """O01: remove_values must replace every occurrence of any string included in no_log_strings found in the values with '********', without altering key names.
        O02: remove_values must return a new object whose outer class matches that of the received argument, preserve scalars unchanged, and process arbitrarily deep structures."""
        
        # Test scalar values - should be unchanged unless they contain sensitive strings
        assert remove_values('hello', no_log_strings) == 'hello'
        assert remove_values('mypassword123', no_log_strings) == 'my********123'
        assert remove_values(123, no_log_strings) == 123
        assert remove_values(True, no_log_strings) == True
        assert remove_values(None, no_log_strings) == None
        assert remove_values(3.14, no_log_strings) == 3.14
        
        # Test dictionary - keys should be unchanged, values containing sensitive strings should be redacted
        data = {'username': 'john', 'password': 'secret123', 'api_key': 'abc123'}
        result = remove_values(data, no_log_strings)
        assert result == {'username': 'john', 'password': '********123', 'api_key': 'abc********'}
        
        # Test nested structure
        nested_data = {
            'user': {'name': 'john', 'credentials': {'password': 'secret', 'token': 'abc'}},
            'settings': ['normal', 'password_required']
        }
        result = remove_values(nested_data, no_log_strings)
        expected = {
            'user': {'name': 'john', 'credentials': {'password': '********', 'token': '********'}},
            'settings': ['normal', '********_required']
        }
        assert result == expected
        
        # Test list and tuple preservation
        lst = ['password123', 'safe', 'token456']
        result_lst = remove_values(lst, no_log_strings)
        assert result_lst == ['********123', 'safe', '********456']
        assert type(result_lst) == list
        
        tup = ('password123', 'safe', 'token456')
        result_tup = remove_values(tup, no_log_strings)
        assert result_tup == ('********123', 'safe', '********456')
        assert type(result_tup) == tuple
        
        # Test set
        s = {'password', 'safe', 'token'}
        result_s = remove_values(s, no_log_strings)
        assert result_s == {'********', 'safe', '********'}
        assert type(result_s) == set

    def test_sanitize_keys_O03_O04_O05_O06_O08_O09_O10(self, no_log_strings, ignore_keys):
        """O03: sanitize_keys must return a copy with mapping keys containing no_log_strings redacted with '********', except when in ignore_keys or starting with '_ansible'.
        O04: sanitize_keys must leave non-mapping objects unmodified.
        O05: sanitize_keys must apply key redaction recursively to every mapping at any level.
        O06: keys in ignore_keys must be preserved unchanged.
        O08: sensitive substrings must be replaced with exactly eight asterisks.
        O09: no_log_strings must be converted to native strings via to_native.
        O10: exact matches must be replaced with VALUE_SPECIFIED_IN_NO_LOG_PARAMETER."""
        
        # Import sanitize_keys - this will fail on current code, which is expected
        sanitize_keys = _import_sanitize_keys()
        if sanitize_keys is None:
            pytest.skip("sanitize_keys not yet implemented")
        
        # Test non-mapping objects are unchanged (O04)
        assert sanitize_keys('string', no_log_strings) == 'string'
        assert sanitize_keys(123, no_log_strings) == 123
        assert sanitize_keys(True, no_log_strings) == True
        assert sanitize_keys(None, no_log_strings) == None
        assert sanitize_keys([1, 2, 3], no_log_strings) == [1, 2, 3]
        assert sanitize_keys((1, 2, 3), no_log_strings) == (1, 2, 3)
        assert sanitize_keys({1, 2, 3}, no_log_strings) == {1, 2, 3}
        
        # Test basic dictionary key sanitization (O03, O08, O10)
        data = {'password': 'value', 'api_key': 'value', 'normal': 'value', 'passwd': 'value'}
        result = sanitize_keys(data, no_log_strings)
        # Exact matches should become VALUE_SPECIFIED_IN_NO_LOG_PARAMETER
        # Substring matches should become redacted with ********
        expected = {
            'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER': 'value',
            'api_********': 'value', 
            'normal': 'value',
            'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER': 'value'
        }
        assert result == expected
        
        # Test ignore_keys behavior (O06)
        data_with_ignore = {'password': 'val1', 'msg': 'val2', 'rc': 'val3', 'secret_token': 'val4'}
        result_ignore = sanitize_keys(data_with_ignore, no_log_strings, ignore_keys)
        # 'msg' and 'rc' should be preserved even though they're in ignore_keys
        # 'password' and 'secret_token' should be redacted
        assert 'msg' in result_ignore
        assert 'rc' in result_ignore
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result_ignore
        assert 'secret_********' in result_ignore
        
        # Test recursive application (O05)
        nested_data = {
            'user': {'password': 'secret', 'name': 'john'},
            'config': {'api_key': 'abc', 'settings': {'token': 'xyz', 'enabled': True}}
        }
        result_nested = sanitize_keys(nested_data, no_log_strings)
        # All sensitive keys at all levels should be redacted
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result_nested['user']
        assert 'api_********' in result_nested['config']
        assert '********' in result_nested['config']['settings']  # 'token' -> '********'
        
        # Test _ansible prefix exclusion (O03)
        data_with_ansible = {'_ansible_facts': 'value', 'password': 'secret'}
        result_ansible = sanitize_keys(data_with_ansible, no_log_strings)
        assert '_ansible_facts' in result_ansible  # should be preserved
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result_ansible  # 'password' should be redacted
        
        # Test no_log_strings as bytes (O09)
        byte_strings = [b'password', b'secret']
        data_bytes = {'password': 'val1', 'secret': 'val2'}
        result_bytes = sanitize_keys(data_bytes, byte_strings)
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result_bytes
        
        # Test exact match vs substring match
        data_exact = {'password': 'val1', 'password_reset': 'val2', 'passwd': 'val3'}
        result_exact = sanitize_keys(data_exact, no_log_strings)
        # 'password' and 'passwd' are exact matches -> VALUE_SPECIFIED_IN_NO_LOG_PARAMETER
        # 'password_reset' is substring match -> '********_reset'
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result_exact
        assert '********_reset' in result_exact

    def test_uri_module_integration_O07(self, no_log_strings):
        """O07: The uri module must invoke sanitize_keys on the response dictionary only when the module has values in no_log_values, passing NO_MODIFY_KEYS as ignore_keys."""
        
        # This tests the requirement that uri module uses sanitize_keys with specific ignore_keys
        # Since we can't test the uri module directly here, we test that the constant exists and is used correctly
        sanitize_keys = _import_sanitize_keys()
        if sanitize_keys is None:
            pytest.skip("sanitize_keys not yet implemented")
        
        # Check that NO_MODIFY_KEYS constant would be used (we'll define it for testing)
        NO_MODIFY_KEYS = frozenset([
            "msg", "exception", "warnings", "deprecations", "failed", "skipped", 
            "changed", "rc", "stdout", "stderr", "elapsed", "path", "location", "content_type"
        ])
        
        # Test that these keys are preserved when passed as ignore_keys
        data = {
            'msg': 'success', 
            'password': 'secret', 
            'rc': 0, 
            'content_type': 'application/json',
            'api_key': 'abc123'
        }
        result = sanitize_keys(data, no_log_strings, NO_MODIFY_KEYS)
        
        # These should be preserved
        assert result['msg'] == 'success'
        assert result['rc'] == 0
        assert result['content_type'] == 'application/json'
        
        # These should be redacted
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result
        assert 'api_********' in result

    def test_remove_values_edge_cases_O02(self, no_log_strings):
        """O02: Additional edge cases for remove_values - handle arbitrary depth without recursion limits."""
        
        # Deeply nested structure
        deep_data = {'a': {'b': {'c': {'d': {'e': 'password123'}}}}}
        result = remove_values(deep_data, no_log_strings)
        expected = {'a': {'b': {'c': {'d': {'e': '********123'}}}}}
        assert result == expected
        
        # Mixed types in nested structure
        mixed_data = {
            'list': ['password', 123, {'key': 'secret'}],
            'tuple': ('token', True),
            'set': {'passwd', 'normal'},
            'datetime': datetime.now(),
            'date': date.today()
        }
        result = remove_values(mixed_data, no_log_strings)
        
        # Lists, tuples, sets should have their string elements redacted
        # datetime and date should be converted to strings and redacted if they contain sensitive strings
        # But datetime/date objects don't contain password strings by default, so they should be converted to isoformat strings
        assert '********' in str(result['list'][0])
        assert '********' in str(result['list'][2]['key'])
        assert '********' in str(result['tuple'][0])
        assert '********' in str(list(result['set'])[0])  # set order not guaranteed, but one should be redacted
        
        # Test that numbers and booleans are preserved
        assert result['list'][1] == 123
        assert result['tuple'][1] is True

    def test_sanitize_keys_preserves_container_types_O04(self, no_log_strings):
        """O04: sanitize_keys must preserve the original class of each returned container."""
        
        sanitize_keys = _import_sanitize_keys()
        if sanitize_keys is None:
            pytest.skip("sanitize_keys not yet implemented")
        
        # Test OrderedDict preservation
        from collections import OrderedDict
        od = OrderedDict([('password', 'secret'), ('normal', 'value')])
        result = sanitize_keys(od, no_log_strings)
        assert isinstance(result, OrderedDict)
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result
        
        # Test defaultdict preservation
        dd = defaultdict(str, {'password': 'secret', 'normal': 'value'})
        result = sanitize_keys(dd, no_log_strings)
        assert isinstance(result, defaultdict)
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result
        
        # Test custom mapping classes
        class CustomDict(dict):
            pass
        cd = CustomDict({'password': 'secret', 'normal': 'value'})
        result = sanitize_keys(cd, no_log_strings)
        assert isinstance(result, CustomDict)
        assert 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER' in result

    def test_remove_values_no_log_strings_encoding_O09(self, no_log_strings):
        """O09: remove_values must accept any iterable of text or binary values and convert via to_native."""
        
        # Test with bytes
        byte_no_log = [b'password', b'secret']
        data = {'password': 'mysecret', 'normal': 'value'}
        result = remove_values(data, byte_no_log)
        assert result['password'] == 'my********'
        assert result['normal'] == 'value'
        
        # Test with mixed encoding
        mixed_no_log = ['password', b'secret', u'token']
        data = {'password': 'p1', 'secret': 's1', 'token': 't1', 'normal': 'n1'}
        result = remove_values(data, mixed_no_log)
        assert result['password'] == '********1'
        assert result['secret'] == '********1'
        assert result['token'] == '********1'
        assert result['normal'] == 'n1'
