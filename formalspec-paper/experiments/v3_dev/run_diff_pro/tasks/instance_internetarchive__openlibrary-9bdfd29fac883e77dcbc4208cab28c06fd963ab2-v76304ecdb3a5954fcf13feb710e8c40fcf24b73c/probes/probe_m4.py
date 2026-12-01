import re

def probe_01_process_user_query_exists():
    """O01: Check that process_user_query function exists and is callable."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        return callable(process_user_query)
    except ImportError:
        return False

def probe_02_field_alias_case_insensitive():
    """O02: Field aliases should be mapped case-insensitively: 'title' to 'alternative_title' and 'author'/etc to 'author_name'."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # Test case-insensitive field alias mapping
        result = process_user_query("TITLE:foo")
        return "alternative_title:foo" in result or "alternative_title:" in result
    except Exception:
        return None

def probe_03_greedy_field_binding_simple():
    """O03: Field binding should be greedy, where a field applies to all subsequent terms until another field is encountered [A vs C vs E vs K vs M vs N vs O]."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "title:foo bar" should bind both "foo" and "bar" to title field
        result = process_user_query("title:foo bar")
        # Look for evidence that both terms are in the same field
        return "alternative_title:foo bar" in result or "alternative_title:(foo bar)" in result or "alternative_title:foo" in result and "alternative_title:bar" in result
    except Exception:
        return None

def probe_04_lcc_normalization_basic():
    """O04: LCC classification codes should be normalized to zero-padded sortable format when possible [B vs F vs I vs O]."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # Simple LCC code that should normalize (e.g., "QA76" -> "QA0000000076")
        result = process_user_query("lcc:QA76")
        # Check if normalization occurred (look for zero-padding pattern)
        return "QA0000000076" in result or "QA76" in result and "QA" in result and "0000000076" in result
    except Exception:
        return None

def probe_05_boolean_preservation_or():
    """O05: Boolean operators like 'OR' should be preserved between fielded clauses [A vs E vs K vs M vs N vs O]."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "author:foo OR author:bar" should preserve the OR
        result = process_user_query("author:foo OR author:bar")
        return "OR" in result and "author_name:foo" in result and "author_name:bar" in result
    except Exception:
        return None

def probe_06_multi_word_grouping():
    """O06: Multi-word field values should be properly grouped to maintain search intent [A vs C vs E vs K vs M vs N vs O]."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "title:the great gatsby" should keep as single unit, not split
        result = process_user_query("title:the great gatsby")
        # Should appear as one value, not three separate terms
        return "alternative_title:the great gatsby" in result or 'alternative_title:"the great gatsby"' in result or "alternative_title:(the great gatsby)" in result
    except Exception:
        return None

def probe_07_empty_query_handling():
    """PRESERVE: Empty query should not crash and should produce reasonable output."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query("")
        return isinstance(result, str)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_08_unknown_field_handling():
    """PRESERVE: Unknown fields should be handled gracefully (not crash)."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query("unknownfield:test")
        return isinstance(result, str)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_09_colon_in_value():
    """PRESERVE: Colons in field values should be escaped or handled correctly."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query('title:flatland:a romance')
        return "flatland\\:a" in result or 'flatland:a' in result or "flatland:" in result
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_10_boolean_without_fields():
    """O05 [A vs E vs K vs M vs N vs O]: Boolean operators without fields should be preserved in text context."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "foo OR bar" should preserve OR in output
        result = process_user_query("foo OR bar")
        return "foo" in result and "bar" in result and "OR" in result
    except Exception:
        return None

def probe_11_mixed_case_aliases():
    """O02 [B vs E vs K vs M vs N vs O]: Mixed-case field aliases should map correctly."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "BY:author" and "AUTHORS:smith" should map to author_name
        result1 = process_user_query("BY:author")
        result2 = process_user_query("AUTHORS:smith")
        return ("author_name:author" in result1 or "author_name:" in result1) and ("author_name:smith" in result2 or "author_name:" in result2)
    except Exception:
        return None

def probe_12_lcc_range_normalization():
    """O04 [B vs F vs I vs O]: LCC range queries should be normalized correctly."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "[QA76 TO QA77]" should have both endpoints normalized
        result = process_user_query("[QA76 TO QA77]")
        return "QA0000000076" in result and "QA0000000077" in result
    except Exception:
        return None

def probe_13_field_binding_after_operator():
    """O03 [A vs E vs K vs M vs N vs O]: Field binding should reset after boolean operator."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "title:foo OR author:bar" should have foo bound to title and bar to author
        result = process_user_query("title:foo OR author:bar")
        return ("alternative_title:foo" in result or "title:foo" in result) and ("author_name:bar" in result or "author:bar" in result) and "OR" in result
    except Exception:
        return None

def probe_14_quoted_values():
    """O06 [A vs C vs E vs K vs M vs N vs O]: Quoted multi-word values should be preserved."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "title:\"the great gatsby\"" should keep quotes
        result = process_user_query('title:"the great gatsby"')
        return '"the great gatsby"' in result or "the great gatsby" in result
    except Exception:
        return None

def probe_15_negated_fields():
    """O02 [K vs O]: Negated field prefixes (e.g., "-author:") should be handled."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query("-author:smith")
        return "-author_name:smith" in result or "-author:" in result or "author_name:smith" in result
    except Exception:
        return None

def probe_16_lcc_with_wildcard():
    """O04 [H vs O]: LCC with wildcard should be normalized appropriately."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query("lcc:QA76*")
        return "QA0000000076*" in result or "QA76*" in result
    except Exception:
        return None

def probe_17_multiple_fields_same_type():
    """O03 [A vs E vs K vs M vs N vs O]: Multiple consecutive fields of same type should bind correctly."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "author:foo author:bar" should produce two author_name fields
        result = process_user_query("author:foo author:bar")
        return result.count("author_name:") == 2
    except Exception:
        return None

def probe_18_field_alias_collision():
    """O02 [B vs E vs K vs M vs N vs O]: Field alias that is also a canonical field should not double-map."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "alternative_title:foo" should remain unchanged (not become alternative_title:foo twice)
        result = process_user_query("alternative_title:foo")
        return "alternative_title:foo" in result and result.count("alternative_title:") == 1
    except Exception:
        return None

def probe_19_boolean_precedence():
    """O05 [A vs E vs K vs M vs N vs O]: Boolean precedence should be maintained in complex expressions."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        # "author:foo OR author:bar AND title:baz" should preserve structure
        result = process_user_query("author:foo OR author:bar AND title:baz")
        return "author_name:foo" in result and "author_name:bar" in result and "alternative_title:baz" in result and "OR" in result and "AND" in result
    except Exception:
        return None

def probe_20_lcc_phrase_normalization():
    """O04 [B vs F vs I vs O]: LCC phrases should be normalized correctly."""
    try:
        from openlibrary.plugins.worksearch.code import process_user_query
        result = process_user_query('lcc:"QA 76.5"')
        return "QA0000000076.5" in result or '"QA 76.5"' in result
    except Exception:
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
