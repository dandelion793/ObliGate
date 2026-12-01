def probe_01_search_scheme_abstraction_exists():
    """O01: SearchScheme abstraction is defined in openlibrary/plugins/worksearch/schemes/"""
    try:
        from openlibrary.plugins.worksearch.schemes import SearchScheme
        return type(SearchScheme).__name__ == 'ABCMeta'
    except ImportError:
        return False

def probe_02_process_user_query_method_exists():
    """O02: process_user_query method exists on SearchScheme implementation"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        return hasattr(scheme, 'process_user_query') and callable(getattr(scheme, 'process_user_query'))
    except ImportError:
        return False

def probe_03_run_solr_query_uses_scheme():
    """O03: run_solr_query uses SearchScheme for all search requests"""
    try:
        from openlibrary.plugins.worksearch.code import run_solr_query
        # We can't call run_solr_query without Solr setup, but we can check if the function body references scheme usage
        import inspect
        source = inspect.getsource(run_solr_query)
        return 'WorkSearchScheme' in source or 'process_user_query' in source and 'scheme' in source
    except (ImportError, OSError):
        return False

def probe_04_trailing_dash_handling():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles trailing dash safely"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("Horror-")
        # Should not raise exception and should produce valid Solr query
        return isinstance(result, str) and len(result) > 0
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_05_quoted_phrase_handling():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles quoted phrases"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query('"The Great Gatsby"')
        return isinstance(result, str) and '"' in result
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_06_operator_like_tokens():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles operator-like tokens"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("OR AND NOT")
        return isinstance(result, str) and len(result) > 0
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_07_isbn_like_strings():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles ISBN-like strings"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("0-306-40615-2")
        return isinstance(result, str) and ('isbn:' in result or '0306406152' in result)
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_08_empty_query():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles empty string"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("")
        return isinstance(result, str)
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_09_wildcard_handling():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles wildcards"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("test*")
        return isinstance(result, str) and '*' in result
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_10_special_chars_handling():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query handles special chars (/ ? ~)"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("key:/works/OL1W?test~123")
        return isinstance(result, str) and ('\\/' in result or '\\?' in result or '\\~' in result)
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_11_star_star_syntax():
    """PRESERVE: *:* syntax is preserved unchanged"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("*:*")
        return result == "*:*"
    except (ImportError, AttributeError, Exception):
        # Fall back to original function if scheme doesn't exist yet
        try:
            from openlibrary.plugins.worksearch.code import process_user_query
            result = process_user_query("*:*")
            return result == "*:*"
        except (ImportError, AttributeError):
            return "MISSING"

def probe_12_original_process_user_query_still_exists():
    """PRESERVE: original process_user_query function still exists and works"""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query("test")
        return isinstance(result, str) and len(result) > 0
    except (ImportError, AttributeError):
        return "MISSING"

def probe_13_field_name_mapping():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query applies field name mapping"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("author:tolstoy")
        return isinstance(result, str) and 'author_name:' in result
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_14_isbn_normalization():
    """O02 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: process_user_query normalizes ISBNs"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        result = scheme.process_user_query("0-306-40615-2")
        # Should normalize to 13-digit or clean format
        return isinstance(result, str) and ('0306406152' in result or '978030640615' in result)
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_15_run_solr_query_with_q_param():
    """O03 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: run_solr_query processes q param through scheme"""
    try:
        from openlibrary.plugins.worksearch.code import run_solr_query
        # We can't execute full run_solr_query without Solr, but we can check if it would use scheme
        import inspect
        source = inspect.getsource(run_solr_query)
        return ('WorkSearchScheme' in source or 'process_user_query' in source) and 'param.get(\'q\')' in source
    except (ImportError, OSError):
        return False

def probe_16_work_search_scheme_instantiation():
    """O01 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: WorkSearchScheme can be instantiated"""
    try:
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        scheme = WorkSearchScheme()
        return hasattr(scheme, '__class__')
    except (ImportError, AttributeError, Exception):
        return "ERROR"

def probe_17_scheme_module_structure():
    """O01 [A vs B vs C vs H vs I vs Q vs R vs T vs U vs V]: schemes module has proper structure"""
    try:
        from openlibrary.plugins.worksearch.schemes import SearchScheme, WorkSearchScheme
        return True
    except ImportError:
        try:
            from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
            return hasattr(WorkSearchScheme, '__mro__') and any('SearchScheme' in str(t) for t in WorkSearchScheme.__mro__)
        except (ImportError, AttributeError):
            return False

def probe_18_multiple_import_styles():
    """O03 [A vs C vs H vs I vs Q vs R vs T vs U vs V]: Different import styles for WorkSearchScheme"""
    try:
        # Test if various import patterns work
        from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
        return True
    except ImportError:
        try:
            from openlibrary.plugins.worksearch.schemes import WorkSearchScheme
            return True
        except ImportError:
            try:
                from openlibrary.plugins.worksearch.schemes import scheme
                return hasattr(scheme, 'process_user_query')
            except (ImportError, AttributeError):
                return False

def probe_19_global_scheme_instance():
    """O03 [H vs T vs V]: Global WorkSearchScheme instance exists in code.py"""
    try:
        from openlibrary.plugins.worksearch.code import work_search_scheme
        return hasattr(work_search_scheme, 'process_user_query')
    except (ImportError, AttributeError):
        return False

def probe_20_on_demand_instantiation():
    """O03 [A vs B vs C vs I vs Q vs R vs U]: WorkSearchScheme instantiated per-call"""
    try:
        from openlibrary.plugins.worksearch.code import run_solr_query
        import inspect
        source = inspect.getsource(run_solr_query)
        return 'WorkSearchScheme()' in source or 'WorkSearchScheme()' in source
    except (ImportError, OSError):
        return False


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
