import re
from collections.abc import Callable

# We'll import inside each probe as required per instructions
# No top-level imports beyond standard library and project modules that are guaranteed to exist


def probe_01_user_work_query_param():
    """
    O01: `q_to_solr_params` should include a parameter named `userWorkQuery` (replacing `workQuery`) whose value is exactly the user’s original query string.
    Tests that the original query string is preserved verbatim in `userWorkQuery`.
    """
    # Import only what's needed inside the function
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    # Simulate q_to_solr_params call with a simple query
    # We need to extract the logic that builds params — but since we can't patch, we simulate via known behavior
    # The method is defined in works.py and calls luqum_parser then appends ('workQuery', str(...))
    # We want to observe whether 'workQuery' is replaced by 'userWorkQuery'
    
    # Instead, we inspect the method signature and behavior by calling it with mock inputs
    # But since it's not directly callable without full context, we use the fact that it's defined on the scheme
    # and look for the presence of 'userWorkQuery' in returned params
    
    # We'll construct minimal inputs that trigger the path
    try:
        # Try to call q_to_solr_params with minimal args
        # It expects q: str, solr_fields: set[str], cur_solr_params: list[tuple[str, str]]
        result = scheme.q_to_solr_params("title:foo", set(), [])
        # Look for userWorkQuery in result
        for key, val in result:
            if key == "userWorkQuery":
                return {"found": True, "value": val, "original_q": "title:foo"}
        # Also check if workQuery is still present (should be absent per O01)
        has_workQuery = any(key == "workQuery" for key, _ in result)
        return {"found": False, "has_workQuery": has_workQuery, "all_keys": [k for k, _ in result]}
    except Exception as e:
        return {"error": str(e), "type": "q_to_solr_params_call"}


def probe_02_user_ed_query_param():
    """
    O02: `convert_work_query_to_edition_query` (and its plumbing into `q_to_solr_params`) should include a parameter named `userEdQuery` whose value is exactly the computed edition-level query.
    Tests that `userEdQuery` appears in the params and matches expected transformation.
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        # Call q_to_solr_params with a query that triggers edition query conversion
        # We need editions enabled, so we mock or use minimal path
        # The method conditionally adds userEdQuery when has_solr_editions_enabled() and 'editions:[subquery]' in solr_fields
        # Since we can't control that flag easily, we test the helper directly if accessible
        
        # Check if convert_work_query_to_edition_query exists and is callable
        if hasattr(scheme, 'convert_work_query_to_edition_query'):
            # Try calling the method directly
            result = scheme.convert_work_query_to_edition_query("edition_key:(OL123M)")
            return {"convert_exists": True, "result": result}
        else:
            # Fall back to q_to_solr_params with editions field
            result = scheme.q_to_solr_params("edition_key:(OL123M)", {"editions:[subquery]"}, [])
            user_ed_queries = [val for key, val in result if key == "userEdQuery"]
            return {"userEdQuery_count": len(user_ed_queries), "userEdQuery_values": user_ed_queries}
    except Exception as e:
        return {"error": str(e), "type": "userEdQuery"}


def probe_03_edition_key_canonical_bare():
    """
    O03: Parsing of `edition_key` should accept bare IDs, quoted IDs, full paths, a single parenthesized ID, or a parenthesized OR list, and normalize them to a canonical filter that targets the `key` field using the book-path form, uses standard double quotes with no backslash-escaped quotes, and preserves grouping/OR semantics.
    Tests bare ID: `OL123M`
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        # We need to find where edition_key parsing happens — likely in transform_user_query or related
        # Looking at the code, edition_key appears in WORK_FIELD_TO_ED_FIELD mapping and in convert_work_query_to_edition_query
        # The requirement is about normalization in filters, so we test how edition_key terms are rewritten
        
        # Parse a query with bare edition_key and see what comes out in final_work_query or editions_fq
        # Since q_to_solr_params builds final_work_query and also handles editions, we examine its output structure
        result = scheme.q_to_solr_params("edition_key:OL123M", set(), [])
        
        # Look for any filter containing 'key:' and 'OL123M' without backslash-escaping
        # Also check for presence of backslash-escaped quotes which would violate O03
        all_vals = [val for _, val in result]
        key_filters = [v for v in all_vals if 'key:' in v and 'OL123M' in v]
        has_backslash_quote = any(r'\"' in v for v in all_vals)
        
        return {
            "key_filters": key_filters,
            "has_backslash_quote": has_backslash_quote,
            "bare_input": "OL123M"
        }
    except Exception as e:
        return {"error": str(e), "type": "edition_key_bare"}


def probe_04_edition_key_canonical_quoted():
    """
    O03: Tests quoted ID: `"OL123M"`
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params('edition_key:"OL123M"', set(), [])
        all_vals = [val for _, val in result]
        key_filters = [v for v in all_vals if 'key:' in v and 'OL123M' in v]
        has_backslash_quote = any(r'\"' in v for v in all_vals)
        has_standard_double_quote = any('"' in v and r'\"' not in v for v in all_vals)
        
        return {
            "key_filters": key_filters,
            "has_backslash_quote": has_backslash_quote,
            "has_standard_double_quote": has_standard_double_quote,
            "quoted_input": '"OL123M"'
        }
    except Exception as e:
        return {"error": str(e), "type": "edition_key_quoted"}


def probe_05_edition_key_canonical_full_path():
    """
    O03: Tests full path: `/books/OL123M`
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("edition_key:/books/OL123M", set(), [])
        all_vals = [val for _, val in result]
        key_filters = [v for v in all_vals if 'key:' in v and 'OL123M' in v]
        # Should normalize to book-path form: key:"/books/OL123M" or similar
        normalized_to_books_path = any('/books/OL123M' in v for v in all_vals)
        
        return {
            "key_filters": key_filters,
            "normalized_to_books_path": normalized_to_books_path,
            "full_path_input": "/books/OL123M"
        }
    except Exception as e:
        return {"error": str(e), "type": "edition_key_full_path"}


def probe_06_edition_key_canonical_paren_single():
    """
    O03: Tests single parenthesized ID: `(OL123M)`
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("edition_key:(OL123M)", set(), [])
        all_vals = [val for _, val in result]
        key_filters = [v for v in all_vals if 'key:' in v and 'OL123M' in v]
        has_paren_grouping = any('(' in v and ')' in v for v in all_vals)
        
        return {
            "key_filters": key_filters,
            "has_paren_grouping": has_paren_grouping,
            "paren_single_input": "(OL123M)"
        }
    except Exception as e:
        return {"error": str(e), "type": "edition_key_paren_single"}


def probe_07_edition_key_canonical_paren_or_list():
    """
    O03: Tests parenthesized OR list: `(OL123M OR OL456M)`
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("edition_key:(OL123M OR OL456M)", set(), [])
        all_vals = [val for _, val in result]
        key_filters = [v for v in all_vals if 'key:' in v and ('OL123M' in v or 'OL456M' in v)]
        has_or_semantics = any('OR' in v for v in all_vals)
        
        return {
            "key_filters": key_filters,
            "has_or_semantics": has_or_semantics,
            "paren_or_input": "(OL123M OR OL456M)"
        }
    except Exception as e:
        return {"error": str(e), "type": "edition_key_paren_or_list"}


def probe_08_user_work_query_empty():
    """
    O01: Tests empty string input for userWorkQuery preservation
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("", set(), [])
        user_work_queries = [val for key, val in result if key == "userWorkQuery"]
        work_queries = [val for key, val in result if key == "workQuery"]
        
        return {
            "userWorkQuery_values": user_work_queries,
            "workQuery_values": work_queries,
            "empty_input": ""
        }
    except Exception as e:
        return {"error": str(e), "type": "user_work_query_empty"}


def probe_09_user_ed_query_complex():
    """
    O02: Tests complex work query that should produce non-trivial edition query
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        # Use a query with multiple fields including edition_key
        result = scheme.q_to_solr_params("title:foo AND edition_key:OL123M", {"editions:[subquery]"}, [])
        user_ed_queries = [val for key, val in result if key == "userEdQuery"]
        
        return {
            "userEdQuery_count": len(user_ed_queries),
            "userEdQuery_values": user_ed_queries,
            "complex_input": "title:foo AND edition_key:OL123M"
        }
    except Exception as e:
        return {"error": str(e), "type": "user_ed_query_complex"}


def probe_10_edition_key_no_backslash_quotes():
    """
    O03: Confirms absence of backslash-escaped quotes in all generated Solr parameters
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        queries_to_test = [
            'edition_key:"OL123M"',
            "edition_key:OL123M",
            "edition_key:(OL123M)",
            'edition_key:"OL123M" OR edition_key:"OL456M"',
        ]
        
        results = []
        for q in queries_to_test:
            params = scheme.q_to_solr_params(q, set(), [])
            all_vals = [val for _, val in params]
            has_backslash_quote = any(r'\"' in v for v in all_vals)
            results.append({"query": q, "has_backslash_quote": has_backslash_quote})
            
        return {"results": results}
    except Exception as e:
        return {"error": str(e), "type": "no_backslash_quotes"}


def probe_11_user_work_query_special_chars():
    """
    O01: Tests userWorkQuery with special characters to ensure exact preservation
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        test_input = 'title:"Harry Potter" AND author:"J.K. Rowling"'
        result = scheme.q_to_solr_params(test_input, set(), [])
        user_work_queries = [val for key, val in result if key == "userWorkQuery"]
        
        return {
            "input": test_input,
            "userWorkQuery_values": user_work_queries,
            "exact_match": user_work_queries[0] == test_input if user_work_queries else False
        }
    except Exception as e:
        return {"error": str(e), "type": "user_work_query_special_chars"}


def probe_12_preserve_work_query_removal():
    """
    PRESERVE: Confirm that `workQuery` parameter is removed when `userWorkQuery` is present
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("test", set(), [])
        has_workQuery = any(key == "workQuery" for key, _ in result)
        has_userWorkQuery = any(key == "userWorkQuery" for key, _ in result)
        
        return {
            "has_workQuery": has_workQuery,
            "has_userWorkQuery": has_userWorkQuery,
            "workQuery_removed": has_userWorkQuery and not has_workQuery
        }
    except Exception as e:
        return {"error": str(e), "type": "preserve_work_query_removal"}


def probe_13_preserve_universe_field():
    """
    PRESERVE: Confirm that `universe` field remains unchanged (not part of change request)
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        return {"universe": scheme.universe}
    except Exception as e:
        return {"error": str(e), "type": "preserve_universe_field"}


def probe_14_preserve_all_fields_set():
    """
    PRESERVE: Confirm that `all_fields` set remains intact
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        return {"all_fields_count": len(scheme.all_fields), "all_fields_sample": list(scheme.all_fields)[:3]}
    except Exception as e:
        return {"error": str(e), "type": "preserve_all_fields_set"}


def probe_15_preserve_sorts_mapping():
    """
    PRESERVE: Confirm that `sorts` mapping remains unchanged
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        return {"sorts_keys": list(scheme.sorts.keys())[:5], "sorts_count": len(scheme.sorts)}
    except Exception as e:
        return {"error": str(e), "type": "preserve_sorts_mapping"}


def probe_16_user_work_query_none_input():
    """
    O01: Tests None input handling (if applicable)
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        # Try passing None — though q_to_solr_params expects str, so this may raise
        result = scheme.q_to_solr_params(None, set(), [])
        return {"result": result, "input": None}
    except Exception as e:
        return {"error": str(e), "type": "user_work_query_none_input", "expected_exception": True}


def probe_17_edition_key_malformed():
    """
    O03: Tests malformed edition_key input to see normalization behavior
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        # Malformed: missing quote, unbalanced parens, etc.
        result = scheme.q_to_solr_params("edition_key:(OL123M", set(), [])
        all_vals = [val for _, val in result]
        return {"malformed_input": "edition_key:(OL123M", "output_values": all_vals}
    except Exception as e:
        return {"error": str(e), "type": "edition_key_malformed"}


def probe_18_user_ed_query_absent_without_editions():
    """
    O02: Confirm userEdQuery is absent when editions are not enabled
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("edition_key:OL123M", set(), [])
        user_ed_queries = [val for key, val in result if key == "userEdQuery"]
        
        return {
            "userEdQuery_count": len(user_ed_queries),
            "editions_disabled": True,
            "input": "edition_key:OL123M"
        }
    except Exception as e:
        return {"error": str(e), "type": "user_ed_query_absent_without_editions"}


def probe_19_user_work_query_unicode():
    """
    O01: Tests Unicode preservation in userWorkQuery
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        test_input = 'title:"café" AND author:" naïve"'
        result = scheme.q_to_solr_params(test_input, set(), [])
        user_work_queries = [val for key, val in result if key == "userWorkQuery"]
        
        return {
            "input": test_input,
            "userWorkQuery_values": user_work_queries,
            "unicode_preserved": user_work_queries[0] == test_input if user_work_queries else False
        }
    except Exception as e:
        return {"error": str(e), "type": "user_work_query_unicode"}


def probe_20_edition_key_multiple_values():
    """
    O03: Tests edition_key with multiple values to confirm canonical grouping
    """
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    scheme = WorkSearchScheme()
    
    try:
        result = scheme.q_to_solr_params("edition_key:(OL123M OL456M)", set(), [])
        all_vals = [val for _, val in result]
        key_filters = [v for v in all_vals if 'key:' in v]
        
        return {
            "key_filters": key_filters,
            "multiple_values_input": "edition_key:(OL123M OL456M)",
            "filter_count": len(key_filters)
        }
    except Exception as e:
        return {"error": str(e), "type": "edition_key_multiple_values"}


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
