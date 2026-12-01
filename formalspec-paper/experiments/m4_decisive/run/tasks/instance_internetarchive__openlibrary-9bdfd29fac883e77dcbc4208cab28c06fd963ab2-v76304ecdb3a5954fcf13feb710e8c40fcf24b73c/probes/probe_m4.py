import re

def probe_01_process_user_query_exists():
    """O01: Check that process_user_query function exists and is callable"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        return callable(process_user_query)
    except ImportError:
        return False

def probe_02_process_user_query_basic_title():
    """O02: Field alias 'title' maps to 'alternative_title' in basic case"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:foo")
        return result
    except ImportError:
        return None

def probe_03_process_user_query_case_insensitive_title():
    """O02: Field alias 'TITLE' maps to 'alternative_title' case-insensitively"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("TITLE:foo")
        return result
    except ImportError:
        return None

def probe_04_process_user_query_author_aliases():
    """O02: Field aliases 'author', 'authors', 'by' all map to 'author_name'"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        results = []
        for alias in ["author:smith", "authors:smith", "by:smith"]:
            result = process_user_query(alias)
            results.append(result)
        return results
    except ImportError:
        return None

def probe_05_process_user_query_greedy_binding():
    """O03: Greedy field binding - 'title:foo bar' applies title to both foo and bar"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:foo bar")
        return result
    except ImportError:
        return None

def probe_06_process_user_query_greedy_binding_multiple_terms():
    """O03: Greedy field binding with multiple terms - 'author:john doe smith' applies author to all"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("author:john doe smith")
        return result
    except ImportError:
        return None

def probe_07_process_user_query_greedy_binding_field_switch():
    """O03: Greedy binding stops at next field - 'title:foo bar author:smith'"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:foo bar author:smith")
        return result
    except ImportError:
        return None

def probe_08_process_user_query_lcc_normalization():
    """O04: LCC classification codes are normalized to zero-padded sortable format"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        # Test common LCC patterns that should be normalized
        results = []
        for lcc in ["QA76", "TK5102", "PS3563", "B123"]:
            result = process_user_query(f"lcc:{lcc}")
            results.append(result)
        return results
    except ImportError:
        return None

def probe_09_process_user_query_lcc_normalization_complex():
    """O04: LCC normalization with sub-classifications and spaces"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        results = []
        for lcc in ["QA 76.73", "TK 5102 .S63", "PS 3563 .A75"]:
            result = process_user_query(f"lcc:{lcc}")
            results.append(result)
        return results
    except ImportError:
        return None

def probe_10_process_user_query_boolean_preservation():
    """O05: Boolean operators like 'OR' are preserved between fielded clauses"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:foo OR author:bar")
        return result
    except ImportError:
        return None

def probe_11_process_user_query_boolean_preservation_multiple():
    """O05: Multiple boolean operators preserved in complex query"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:foo AND author:bar OR subject:baz")
        return result
    except ImportError:
        return None

def probe_12_process_user_query_multiword_grouping():
    """O06: Multi-word field values are properly grouped with quotes or parentheses"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        results = []
        # Test quoted multi-word values
        results.append(process_user_query('title:"foo bar"'))
        # Test unquoted but should be grouped by parser logic
        results.append(process_user_query('title:foo bar'))
        # Test with boolean operator in middle
        results.append(process_user_query('title:foo OR bar'))
        return results
    except ImportError:
        return None

def probe_13_process_user_query_empty_input():
    """PRESERVE: Empty string input behavior"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("")
        return result
    except ImportError:
        return None

def probe_14_process_user_query_whitespace_only():
    """PRESERVE: Whitespace-only input behavior"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("   \t\n  ")
        return result
    except ImportError:
        return None

def probe_15_process_user_query_no_colon():
    """PRESERVE: Input without field specifiers"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("foo bar baz")
        return result
    except ImportError:
        return None

def probe_16_process_user_query_malformed_field():
    """PRESERVE: Malformed field syntax (no value after colon)"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:")
        return result
    except ImportError:
        return None

def probe_17_process_user_query_special_characters():
    """PRESERVE: Input with special characters and punctuation"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query('title:"C++ Programming" AND author:"O\'Reilly"')
        return result
    except ImportError:
        return None

def probe_18_process_user_query_unicode():
    """PRESERVE: Unicode input handling"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("title:café author: naïve")
        return result
    except ImportError:
        return None

def probe_19_process_user_query_nested_parentheses():
    """O06: Multi-word grouping with nested parentheses"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query('title:(foo bar) author:(smith jones)')
        return result
    except ImportError:
        return None

def probe_20_process_user_query_mixed_case_aliases():
    """O02: Mixed case field aliases like 'AuThOr'"""
    try:
        from openlibrary.catalog.add_book import process_user_query
        result = process_user_query("AuThOr:smith")
        return result
    except ImportError:
        return None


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
