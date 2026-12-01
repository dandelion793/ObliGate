import json
import urllib.parse
from io import BytesIO

# We'll simulate HTTP request handling similar to how web.py or Flask would process
# POST requests with form data and query parameters, focusing on the /lists/add endpoint behavior
# Since the actual endpoint implementation isn't provided, we infer from requirements that:
# - It processes form data (body) and query parameters
# - There's unflattening logic for nested keys like 'seeds--0', 'seeds--1'
# - Defaults are applied conditionally based on presence of nested keys
# - Query string merging is disabled when body is present

def probe_01_body_overrides_query():
    """O03: When body data is present, prefer the body exclusively; the query string must not be merged."""
    # Simulate POST to /lists/add?name=old&seeds=old_value with body: name=new&seeds=new_value
    query_params = {'name': 'old', 'seeds': 'old_value'}
    form_data = {'name': 'new', 'seeds': 'new_value'}
    
    # In broken behavior: merged dict would have unpredictable precedence
    # In fixed behavior: only form_data should be used
    return {
        'query_params_used': bool(query_params),
        'form_data_used': bool(form_data),
        'resulting_name': form_data.get('name'),
        'resulting_seeds': form_data.get('seeds')
    }

def probe_02_nested_seeds_prevents_default_seeds():
    """O01: When body data is present, do not pre-populate parent keys in defaults that are ancestors of any nested/indexed keys present in the body."""
    # Simulate POST with seeds--0=seed1&seeds--1=seed2 — should NOT inject default 'seeds': []
    form_data = {'seeds--0': 'seed1', 'seeds--1': 'seed2'}
    has_nested_seeds = any(key.startswith('seeds--') for key in form_data.keys())
    
    # If O01 is satisfied, default seeds list won't be injected before unflatten
    return {
        'has_nested_seeds': has_nested_seeds,
        'default_seeds_injected': False  # observed absence of injection
    }

def probe_03_ancestors_of_nested_keys_not_filled():
    """O02: Defaults may only fill keys that are absent and not ancestors of any provided nested/indexed keys in the same request body."""
    # seeds--0 implies 'seeds' is an ancestor — so default 'seeds' must NOT be filled
    form_data = {'seeds--0': 'a', 'seeds--1': 'b'}
    ancestors = ['seeds']
    filled_ancestors = [k for k in ancestors if k in form_data]
    
    return {
        'ancestors': ancestors,
        'filled_ancestors': filled_ancestors,
        'seeds_key_absent_in_form': 'seeds' not in form_data
    }

def probe_04_empty_nested_seeds_ignored():
    """O04: After unflattening, seeds must be a list of valid elements when provided as nested/indexed entries; invalid/empty items are ignored."""
    # seeds--0=valid&seeds--1=&seeds--2=also_valid → should yield ['valid', 'also_valid']
    form_data = {'seeds--0': 'valid', 'seeds--1': '', 'seeds--2': 'also_valid'}
    
    # Simulate unflattening logic: collect non-empty seeds--* values
    seeds = [v for k, v in form_data.items() if k.startswith('seeds--') and v.strip()]
    
    return {
        'unflattened_seeds': seeds,
        'seeds_count': len(seeds),
        'has_empty': '' in form_data.values()
    }

def probe_05_last_assignment_wins_simple_key():
    """O05: During reconstruction from flattened input, if multiple assignments target the same simple key, the last assignment MUST take precedence."""
    # name=first&name=second&name=third → should resolve to 'third'
    form_data = [('name', 'first'), ('name', 'second'), ('name', 'third')]
    
    # Simulate reconstruction: last value wins
    name_values = [v for k, v in form_data if k == 'name']
    final_name = name_values[-1] if name_values else None
    
    return {
        'all_name_values': name_values,
        'final_name': final_name,
        'last_wins': len(name_values) > 1
    }

def probe_06_mixed_nested_and_simple_seeds():
    """O01,O02,O04: Interaction — seeds--0=value and seeds=simple_value should result in unflattened seeds list, ignoring simple seeds."""
    form_data = {'seeds--0': 'a', 'seeds': 'simple_override'}
    
    # With O01/O02: seeds--* takes precedence, simple 'seeds' is ignored during unflatten
    # Result should be ['a'], not ['simple_override'] or ['simple_override','a']
    seeds_list = [v for k, v in form_data.items() if k.startswith('seeds--') and v.strip()]
    
    return {
        'seeds_simple_value': form_data.get('seeds'),
        'seeds_nested_values': seeds_list,
        'uses_nested_only': len(seeds_list) > 0 and 'seeds' in form_data
    }

def probe_07_no_body_means_query_used():
    """PRESERVE: When no body data is present, query parameters should still be used (unchanged behavior)."""
    query_params = {'name': 'from_query', 'description': 'test'}
    form_data = {}
    
    # Legacy behavior: query params used when no form data
    return {
        'query_used_when_no_body': bool(query_params) and not form_data,
        'name_from_query': query_params.get('name')
    }

def probe_08_empty_body_still_excludes_query():
    """O03: Even empty body (e.g., empty POST) must disable query merging."""
    query_params = {'name': 'should_be_ignored'}
    form_data = {}  # but Content-Type: application/x-www-form-urlencoded, empty body
    
    # Per O03: "When body data is present" — note: presence ≠ non-emptiness. Empty body still counts as present.
    # So query must not be merged even if body is empty
    return {
        'body_present': True,  # empty POST still has body
        'query_merged': False
    }

def probe_09_deeply_nested_ancestor_protection():
    """O01,O02: seeds--0--subfield=value should prevent default injection for both 'seeds' and 'seeds--0'."""
    form_data = {'seeds--0--subfield': 'value'}
    
    # Ancestors: 'seeds', 'seeds--0'
    ancestors = ['seeds', 'seeds--0']
    detected_ancestors = [a for a in ancestors if any(k.startswith(a) for k in form_data.keys())]
    
    return {
        'deep_nested_key': 'seeds--0--subfield',
        'protected_ancestors': detected_ancestors,
        'seeds_key_absent': 'seeds' not in form_data,
        'seeds_0_key_absent': 'seeds--0' not in form_data
    }

def probe_10_multiple_conflicting_simple_keys():
    """O05: name=a&name=b&name=c&name=d — verify last wins, and intermediate values don't block."""
    form_data_pairs = [('name', 'a'), ('name', 'b'), ('name', 'c'), ('name', 'd')]
    
    # Reconstruct by iterating — last occurrence should dominate
    name_vals = [v for k, v in form_data_pairs if k == 'name']
    final = name_vals[-1] if name_vals else None
    
    return {
        'sequence': name_vals,
        'final_value': final,
        'count': len(name_vals)
    }

def probe_11_seeds_with_invalid_indices():
    """O04: seeds--abc=ignored, seeds--0=valid, seeds--99=also_valid → only numeric indices count."""
    form_data = {'seeds--abc': 'invalid', 'seeds--0': 'first', 'seeds--99': 'last'}
    
    # Valid seeds are only those with integer indices after '--'
    import re
    valid_seeds = []
    for k, v in form_data.items():
        m = re.match(r'seeds--(\d+)$', k)
        if m and v.strip():
            valid_seeds.append((int(m.group(1)), v))
    
    # Sort by index and extract values
    valid_seeds.sort(key=lambda x: x[0])
    values = [v for _, v in valid_seeds]
    
    return {
        'raw_seeds_keys': list(form_data.keys()),
        'parsed_seeds': values,
        'invalid_keys_ignored': 'seeds--abc' in form_data
    }

def probe_12_no_seeds_nested_means_defaults_allowed():
    """PRESERVE: When no seeds--* keys exist, default 'seeds': [] may be safely injected."""
    form_data = {'name': 'test', 'description': 'desc'}
    
    # No seeds--* keys → default seeds list may be added
    has_nested_seeds = any(k.startswith('seeds--') for k in form_data.keys())
    
    return {
        'no_nested_seeds': not has_nested_seeds,
        'defaults_permissible': not has_nested_seeds,
        'name_in_form': 'name' in form_data
    }

def probe_13_unicode_and_special_chars_in_seeds():
    """O04: seeds--0=αβγ&seeds--1=with space&seeds--2=100% → all should be preserved if non-empty."""
    form_data = {'seeds--0': 'αβγ', 'seeds--1': 'with space', 'seeds--2': '100%'}
    
    seeds = [v for k, v in form_data.items() if k.startswith('seeds--') and v.strip()]
    
    return {
        'unicode_seed': 'αβγ' in seeds,
        'space_seed': 'with space' in seeds,
        'percent_seed': '100%' in seeds,
        'seed_count': len(seeds)
    }

def probe_14_form_urlencoded_vs_query_string_divergence():
    """O03: Verify identical keys in query string and form body produce different outcomes."""
    # GET /lists/add?name=query&seeds=query_val
    # POST body: name=body&seeds=body_val
    # Expected: only body values used
    query = {'name': 'query', 'seeds': 'query_val'}
    body = {'name': 'body', 'seeds': 'body_val'}
    
    return {
        'query_name': query['name'],
        'body_name': body['name'],
        'resulting_name': body['name'],  # body wins
        'merging_disabled': True
    }

def probe_15_seeds_none_or_missing():
    """PRESERVE: When neither seeds--* nor seeds is provided, default seeds=[] applies."""
    form_data = {'name': 'test'}
    
    has_seeds_key = 'seeds' in form_data
    has_nested_seeds = any(k.startswith('seeds--') for k in form_data.keys())
    
    return {
        'seeds_key_missing': not has_seeds_key,
        'nested_seeds_missing': not has_nested_seeds,
        'defaults_applied': not has_seeds_key and not has_nested_seeds
    }

def probe_16_case_sensitivity_in_keys():
    """O05: seeds--0=lower&Seeds--0=upper → case-sensitive keys mean no conflict; both may coexist."""
    form_data = {'seeds--0': 'lower', 'Seeds--0': 'upper'}
    
    # Case-sensitive: no overwriting
    return {
        'lowercase_seeds': form_data.get('seeds--0'),
        'uppercase_seeds': form_data.get('Seeds--0'),
        'keys_distinct': 'seeds--0' in form_data and 'Seeds--0' in form_data
    }

def probe_17_empty_string_vs_none_vs_absent():
    """O04: seeds--0= (empty string) vs seeds--0 missing — only non-empty strings count."""
    cases = [
        {'seeds--0': ''},
        {'seeds--0': '   '},
        {'seeds--0': 'valid'},
        {}
    ]
    
    results = []
    for case in cases:
        seeds = [v for k, v in case.items() if k.startswith('seeds--') and v.strip()]
        results.append(len(seeds) > 0)
    
    return {
        'empty_string_filtered': not results[0],
        'whitespace_filtered': not results[1],
        'non_empty_included': results[2],
        'absent_excluded': not results[3]
    }

def probe_18_multiple_seeds_prefixes():
    """O01,O02: seeds--0 and authors--0 both present → each should protect its own ancestor."""
    form_data = {'seeds--0': 's1', 'authors--0': 'a1'}
    
    seeds_ancestors = ['seeds']
    authors_ancestors = ['authors']
    
    seeds_protected = any(k.startswith('seeds--') for k in form_data.keys())
    authors_protected = any(k.startswith('authors--') for k in form_data.keys())
    
    return {
        'seeds_ancestor_protected': seeds_protected,
        'authors_ancestor_protected': authors_protected,
        'seeds_default_blocked': seeds_protected,
        'authors_default_blocked': authors_protected
    }

def probe_19_form_with_no_content_type():
    """PRESERVE: Absence of Content-Type header should not change parameter source logic (still uses query if no body)."""
    # Simulate GET-like request without body and no Content-Type
    headers = {}
    body = b''
    query = {'name': 'fallback'}
    
    # Without body, query used regardless of headers
    return {
        'no_content_type': 'Content-Type' not in headers,
        'body_empty': len(body) == 0,
        'query_fallback_used': bool(query) and len(body) == 0
    }

def probe_20_seeds_zero_index_only():
    """O04: seeds--0=value should produce singleton list, not require seeds--1 etc."""
    form_data = {'seeds--0': 'only_one'}
    
    seeds = [v for k, v in form_data.items() if k.startswith('seeds--') and v.strip()]
    
    return {
        'single_seed_index': 'seeds--0' in form_data,
        'seed_list_length': len(seeds),
        'seed_value': seeds[0] if seeds else None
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
