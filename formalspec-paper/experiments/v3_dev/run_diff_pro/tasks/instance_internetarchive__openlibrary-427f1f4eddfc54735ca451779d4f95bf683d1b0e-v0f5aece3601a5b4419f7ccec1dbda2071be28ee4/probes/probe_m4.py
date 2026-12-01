import re
from unittest.mock import patch

def probe_01_user_work_query_exact():
    """O01: q_to_solr_params returns userWorkQuery parameter with exact original query string.
    Tests that the parameter value matches the input q exactly, not a transformed version.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Test with various query forms that should be preserved verbatim
    test_queries = [
        'edition_key:OL123M',
        'title:"Harry Potter" AND author:Rowling',
        'subject:(fantasy OR science-fiction)',
        'isbn:9780545010221',
        '',
        '*:*',
        'q=work_title:"The Great Gatsby"',
    ]
    
    results = []
    for q in test_queries:
        # Mock dependencies to avoid external calls
        with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
            mock_enabled.return_value = False
            params = s.q_to_solr_params(q, set(), [])
            params_dict = dict(params)
            results.append({
                'query': q,
                'userWorkQuery': params_dict.get('userWorkQuery', None),
                'workQuery_present': 'workQuery' in params_dict,
            })
    
    return results

def probe_02_user_ed_query_exact():
    """O02: q_to_solr_params returns userEdQuery parameter with exact computed edition query.
    Tests that userEdQuery contains the edition-level query string before Solr variable substitution.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Test queries that trigger edition query conversion
    test_queries = [
        'edition_key:OL123M',
        'edition_key:"OL456M"',
        'edition_key:(OL123M OR OL456M)',
        'title:foo AND edition_key:OL789M',
        'author:smith',
    ]
    
    results = []
    for q in test_queries:
        with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
            mock_enabled.return_value = True
            with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
                mock_convert.return_value = 'eng'
                params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
                params_dict = dict(params)
                results.append({
                    'query': q,
                    'userEdQuery': params_dict.get('userEdQuery', None),
                    'edQuery_present': 'edQuery' in params_dict,
                })
    
    return results

def probe_03_edition_key_canonical_form():
    """O03: edition_key parsing produces canonical filter targeting key field with standard double quotes.
    Tests various edition_key input forms produce consistent +key:"/books/..." format without backslash escaping.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Test cases covering all required forms from O03
    test_cases = [
        'edition_key:OL123M',           # bare ID
        'edition_key:"OL456M"',         # quoted ID
        'edition_key:"/books/OL789M"',  # full path
        'edition_key:(OL101M)',         # single parenthesized ID
        'edition_key:(OL101M OR OL102M)',  # parenthesized OR list
        'edition_key:OL123M OR edition_key:OL456M',  # separate OR terms
    ]
    
    results = []
    for q in test_cases:
        with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
            mock_enabled.return_value = True
            with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
                mock_convert.return_value = 'eng'
                params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
                params_dict = dict(params)
                user_ed_query = params_dict.get('userEdQuery', '')
                
                # Extract key filters from the userEdQuery
                key_filters = []
                if user_ed_query:
                    # Look for +key:"/books/..." patterns
                    key_matches = re.findall(r'\+key:"(/books/[^"]+)"', user_ed_query)
                    key_filters.extend(key_matches)
                
                results.append({
                    'query': q,
                    'userEdQuery': user_ed_query,
                    'key_filters': key_filters,
                    'has_backslash_quotes': '\\"' in user_ed_query,
                    'has_standard_quotes': '"' in user_ed_query and '\\"' not in user_ed_query,
                })
    
    return results

def probe_04_work_query_replaced():
    """PRESERVE: workQuery parameter is still present for backward compatibility.
    The change request says 'replacing workQuery' but doesn't say to remove it entirely.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = False
        params = s.q_to_solr_params('test', set(), [])
        params_dict = dict(params)
    
    return {
        'workQuery_present': 'workQuery' in params_dict,
        'userWorkQuery_present': 'userWorkQuery' in params_dict,
        'both_present': 'workQuery' in params_dict and 'userWorkQuery' in params_dict,
    }

def probe_05_edismax_variable_reference():
    """PRESERVE: edismax v parameter references the correct variable name.
    The v parameter in the full_work_query must reference the variable that's actually provided.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = False
        params = s.q_to_solr_params('test', set(), [])
        params_dict = dict(params)
    
    # Extract the v parameter from the full_work_query
    full_work_query = params_dict.get('q', '')
    v_match = re.search(r'v=\$([a-zA-Z0-9_]+)', full_work_query)
    
    return {
        'full_work_query': full_work_query,
        'v_reference': v_match.group(1) if v_match else None,
        'userWorkQuery_in_v': v_match and v_match.group(1) == 'userWorkQuery',
        'workQuery_in_v': v_match and v_match.group(1) == 'workQuery',
    }

def probe_06_empty_query_handling():
    """O01/O02/O03: Behavior with empty query string.
    Tests edge case where q is empty or whitespace-only.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    test_inputs = ['', '   ', None]
    results = []
    
    for q in test_inputs:
        try:
            with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
                mock_enabled.return_value = True
                with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
                    mock_convert.return_value = 'eng'
                    if q is None:
                        # Handle None case specially since q_to_solr_params expects str
                        params = s.q_to_solr_params('', {'editions:[subquery]'}, [])
                    else:
                        params = s.q_to_solr_params(q if isinstance(q, str) else '', {'editions:[subquery]'}, [])
                    params_dict = dict(params)
                    results.append({
                        'input': repr(q),
                        'userWorkQuery': params_dict.get('userWorkQuery', None),
                        'userEdQuery': params_dict.get('userEdQuery', None),
                    })
        except Exception as e:
            results.append({'input': repr(q), 'error': str(e)})
    
    return results

def probe_07_multiple_edition_keys():
    """O03 [A vs B vs G vs M]: Canonical form for multiple edition keys in OR expression.
    Different patches handle parenthesized OR lists differently - some preserve grouping, others flatten.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Test query with multiple edition keys
    q = 'edition_key:(OL123M OR OL456M OR OL789M)'
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = True
        with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
            mock_convert.return_value = 'eng'
            params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
            params_dict = dict(params)
            user_ed_query = params_dict.get('userEdQuery', '')
    
    # Count occurrences of key patterns and check structure
    key_matches = re.findall(r'\+key:"(/books/[^"]+)"', user_ed_query)
    or_count = user_ed_query.count(' OR ')
    
    return {
        'query': q,
        'userEdQuery': user_ed_query,
        'key_matches': key_matches,
        'or_count': or_count,
        'has_parentheses': '(' in user_ed_query and ')' in user_ed_query,
        'has_plus_prefix': user_ed_query.startswith('+'),
    }

def probe_08_quoted_vs_bare_id():
    """O03 [A vs D vs H vs R]: Handling of quoted vs bare edition_key values.
    Some patches may treat quoted and bare IDs identically, others may preserve quote differences.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    test_queries = [
        'edition_key:OL123M',
        'edition_key:"OL123M"',
        'edition_key:\\"OL123M\\"',  # escaped quotes
    ]
    
    results = []
    for q in test_queries:
        with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
            mock_enabled.return_value = True
            with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
                mock_convert.return_value = 'eng'
                params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
                params_dict = dict(params)
                user_ed_query = params_dict.get('userEdQuery', '')
                
                # Check if the output has standard quotes and proper book paths
                key_matches = re.findall(r'\+key:"(/books/[^"]+)"', user_ed_query)
                results.append({
                    'input_query': q,
                    'userEdQuery': user_ed_query,
                    'key_paths': key_matches,
                    'standard_quotes': '"' in user_ed_query and '\\"' not in user_ed_query,
                })
    
    return results

def probe_09_full_path_handling():
    """O03 [B vs G vs P]: Handling of full path edition_key values like "/books/OL123M".
    Some patches may normalize paths, others may preserve them as-is.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    test_queries = [
        'edition_key:/books/OL123M',
        'edition_key:"/books/OL123M"',
        'edition_key:(/books/OL123M)',
    ]
    
    results = []
    for q in test_queries:
        with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
            mock_enabled.return_value = True
            with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
                mock_convert.return_value = 'eng'
                params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
                params_dict = dict(params)
                user_ed_query = params_dict.get('userEdQuery', '')
                
                key_matches = re.findall(r'\+key:"(/books/[^"]+)"', user_ed_query)
                results.append({
                    'input_query': q,
                    'userEdQuery': user_ed_query,
                    'key_paths': key_matches,
                    'path_normalized': all('/books/' in p for p in key_matches),
                })
    
    return results

def probe_10_no_editions_enabled():
    """PRESERVE: Behavior when editions are not enabled.
    Should not attempt edition query conversion when editions are disabled.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = False
        params = s.q_to_solr_params('edition_key:OL123M', set(), [])
        params_dict = dict(params)
    
    return {
        'userEdQuery_present': 'userEdQuery' in params_dict,
        'edQuery_present': 'edQuery' in params_dict,
        'workQuery': params_dict.get('workQuery', ''),
        'userWorkQuery': params_dict.get('userWorkQuery', ''),
    }

def probe_11_complex_nested_query():
    """O03 [B vs T vs V]: Handling of complex nested edition_key expressions.
    Tests parenthesized groups within larger queries.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Complex query with nested edition_key
    q = '(edition_key:(OL123M OR OL456M)) AND title:foo'
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = True
        with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
            mock_convert.return_value = 'eng'
            params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
            params_dict = dict(params)
            user_ed_query = params_dict.get('userEdQuery', '')
    
    # Check if the OR structure is preserved in the output
    key_matches = re.findall(r'\+key:"(/books/[^"]+)"', user_ed_query)
    or_count = user_ed_query.count(' OR ')
    
    return {
        'query': q,
        'userEdQuery': user_ed_query,
        'key_matches': key_matches,
        'or_count': or_count,
        'has_parentheses': '(' in user_ed_query and ')' in user_ed_query,
        'contains_title': 'title' in user_ed_query,
    }

def probe_12_error_case_handling():
    """PRESERVE: Error handling behavior remains consistent.
    Tests that invalid queries don't crash and produce reasonable fallbacks.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Invalid lucene syntax that should trigger error handling
    invalid_queries = [
        'edition_key:(OL123M',
        'title:"unclosed quote',
        'author:smith AND (',
    ]
    
    results = []
    for q in invalid_queries:
        try:
            with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
                mock_enabled.return_value = True
                with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
                    mock_convert.return_value = 'eng'
                    params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
                    params_dict = dict(params)
                    results.append({
                        'query': q,
                        'success': True,
                        'userWorkQuery': params_dict.get('userWorkQuery', None),
                        'userEdQuery': params_dict.get('userEdQuery', None),
                    })
        except Exception as e:
            results.append({
                'query': q,
                'success': False,
                'error_type': type(e).__name__,
                'error_message': str(e),
            })
    
    return results

def probe_13_work_query_transformation():
    """O01 [A vs D vs F vs G vs K vs O vs U vs V]: Whether workQuery parameter contains original or transformed query.
    Some patches store q, others store str(final_work_query) which may be transformed.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    # Query that would be transformed by luqum_parser (e.g., adding parentheses)
    q = 'title:foo author:bar'
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = False
        params = s.q_to_solr_params(q, set(), [])
        params_dict = dict(params)
    
    return {
        'original_query': q,
        'userWorkQuery': params_dict.get('userWorkQuery', None),
        'workQuery': params_dict.get('workQuery', None),
        'userWorkQuery_equals_original': params_dict.get('userWorkQuery') == q,
        'workQuery_equals_original': params_dict.get('workQuery') == q,
    }

def probe_14_edition_key_field_mapping():
    """O03 [A vs L vs M vs R]: Whether edition_key is mapped to +key or just key.
    Some patches add mandatory prefix (+), others don't.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    q = 'edition_key:OL123M'
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = True
        with patch('openlibrary.plugins.worksearch.schemes.works.convert_iso_to_marc') as mock_convert:
            mock_convert.return_value = 'eng'
            params = s.q_to_solr_params(q, {'editions:[subquery]'}, [])
            params_dict = dict(params)
            user_ed_query = params_dict.get('userEdQuery', '')
    
    # Check for +key vs key pattern
    plus_key_count = len(re.findall(r'\+key:', user_ed_query))
    plain_key_count = len(re.findall(r'\bkey:', user_ed_query)) - plus_key_count
    
    return {
        'query': q,
        'userEdQuery': user_ed_query,
        'plus_key_count': plus_key_count,
        'plain_key_count': plain_key_count,
        'starts_with_plus': user_ed_query.strip().startswith('+'),
    }

def probe_15_solr_variable_substitution():
    """O01 [A vs G vs K vs R]: Whether the edismax v parameter correctly references the new variable.
    Critical for functionality - if v references workQuery but only userWorkQuery is provided, it fails.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    s = WorkSearchScheme()
    
    with patch('openlibrary.plugins.worksearch.schemes.works.has_solr_editions_enabled') as mock_enabled:
        mock_enabled.return_value = False
        params = s.q_to_solr_params('test', set(), [])
        params_dict = dict(params)
    
    full_work_query = params_dict.get('q', '')
    v_ref = None
    if 'v=$' in full_work_query:
        # Extract variable name after v=$
        v_match = re.search(r'v=\$([a-zA-Z0-9_]+)', full_work_query)
        if v_match:
            v_ref = v_match.group(1)
    
    return {
        'full_work_query': full_work_query,
        'v_reference': v_ref,
        'variable_exists_as_param': v_ref in params_dict if v_ref else False,
        'userWorkQuery_provided': 'userWorkQuery' in params_dict,
        'workQuery_provided': 'workQuery' in params_dict,
    }


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
