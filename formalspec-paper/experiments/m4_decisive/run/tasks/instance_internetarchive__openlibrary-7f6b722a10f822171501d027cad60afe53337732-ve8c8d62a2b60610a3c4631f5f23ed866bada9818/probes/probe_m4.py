def probe_01_trailing_dash():
    """O01: Observe processing of query ending with hyphen"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("Horror-")

def probe_02_quoted_phrase():
    """O01: Observe processing of quoted phrase containing operators"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query('"foo AND bar"')

def probe_03_reserved_operator():
    """O01: Observe processing of raw reserved operator token"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("AND")

def probe_04_isbn_like_string():
    """O01: Observe processing of ISBN-like string with dashes"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("978-0-306-40615-")

def probe_05_empty_string():
    """O01: Observe processing of empty string"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("")

def probe_06_none_input():
    """O01: Observe processing of None input (if handled gracefully)"""
    from openlibrary.plugins.worksearch.code import process_user_query
    try:
        return process_user_query(None)
    except TypeError as e:
        return f"TypeError: {str(e)}"

def probe_07_wildcard_in_field():
    """O01: Observe processing of field with wildcard that should be escaped"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("title:foo*")

def probe_08_regex_like_syntax():
    """O01: Observe processing of regex-like syntax that should be escaped"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("key:/works/OL1W/")

def probe_09_malformed_lucene():
    """O01: Observe processing of malformed lucene syntax"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("title:(foo AND")

def probe_10_star_star():
    """PRESERVE: Observe behavior of special *:* query which should be unchanged"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("*:*")

def probe_11_simple_word():
    """PRESERVE: Observe behavior of simple unqualified word query"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("harry")

def probe_12_field_alias():
    """PRESERVE: Observe behavior of field alias mapping (author -> author_name)"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("author:tolstoy")

def probe_13_isbn_normalization():
    """O02: Observe ISBN normalization in non-field context"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("0-306-40615-7")

def probe_14_lcc_prefix():
    """O02: Observe LCC prefix normalization"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("lcc:A720")

def probe_15_ddc_range():
    """O02: Observe DDC range normalization"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query("ddc:[000 TO 099]")

def probe_16_ia_collection_wildcard():
    """O02: Observe ia_collection_s wildcard handling"""
    from openlibrary.plugins.worksearch.code import process_user_query
    return process_user_query('ia_collection_s:amzn')

def probe_17_run_solr_query_exists():
    """O03: Observe that run_solr_query function is present and importable"""
    from openlibrary.plugins.worksearch.code import run_solr_query
    return callable(run_solr_query)

def probe_18_works_scheme_import():
    """O03: Observe whether WorkSearchScheme can be imported (may fail before patch)"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        return type(WorkSearchScheme).__name__
    except ImportError:
        return "ImportError"

def probe_19_process_user_query_method_exists():
    """O02: Observe whether process_user_query method exists on WorkSearchScheme"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        return hasattr(WorkSearchScheme, 'process_user_query')
    except ImportError:
        return False

def probe_20_search_scheme_abstraction_exists():
    """O01: Observe whether SearchScheme base class exists in schemes module"""
    try:
        from openlibrary.plugins.worksearch.schemes import SearchScheme
        return type(SearchScheme).__name__
    except ImportError:
        return "ImportError"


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
