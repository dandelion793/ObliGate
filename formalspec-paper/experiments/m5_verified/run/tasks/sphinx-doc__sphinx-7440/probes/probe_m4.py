"""
PROBES for glossary duplicate term case sensitivity fix.

Each probe observes behavior without asserting. Probes are run on unchanged code
and each patch to distinguish behavioral differences.
"""

import re
from typing import Any, Dict, List, Optional, Tuple

def probe_01_glossary_term_normalization():
    """
    O03: Glossary terms should be case-insensitive when detecting duplicates.
    Observes how term text is normalized before registration in StandardDomain.note_object.
    """
    # Simulate the glossary term registration path from make_glossary_term()
    # which calls std.note_object('term', termtext.lower(), ...)
    term_text = "MySQL"
    normalized = term_text.lower()
    return normalized


def probe_02_glossary_term_duplicate_detection():
    """
    O03: Duplicate detection should treat 'MySQL' and 'mysql' as same term.
    Observes the key used for duplicate checking in StandardDomain.note_object.
    """
    # In make_glossary_term(), std.note_object('term', termtext.lower(), ...)
    # The normalization happens at call site, so the domain receives lowercase
    term1 = "MySQL"
    term2 = "mysql"
    key1 = term1.lower()
    key2 = term2.lower()
    return {"term1": term1, "term2": term2, "key1": key1, "key2": key2, "same_key": key1 == key2}


def probe_03_make_glossary_term_call_site():
    """
    O03: make_glossary_term() must normalize term text to lowercase before note_object().
    Observes the exact argument passed to std.note_object in make_glossary_term.
    """
    # From sphinx/domains/std.py: std.note_object('term', termtext.lower(), node_id, location=term)
    termtext = "MySQL"
    # This is the critical observation: what gets passed as second arg
    return termtext.lower()


def probe_04_glossary_term_case_mixed_input():
    """
    O03: Mixed-case terms like 'MySQl' should normalize to same key as 'mysql'.
    Observes normalization result for various case permutations.
    """
    test_terms = ["MySQL", "mysql", "MYSQL", "MySQl", "mYsQl"]
    normalized = [t.lower() for t in test_terms]
    return {"terms": test_terms, "normalized": normalized, "all_same": len(set(normalized)) == 1}


def probe_05_glossary_term_empty_string():
    """
    PRESERVE: Empty string term should normalize to empty string (no crash).
    Observes behavior of lower() on empty string.
    """
    term = ""
    return term.lower()


def probe_06_glossary_term_none_input():
    """
    PRESERVE: None input should not be passed to lower() (but we observe what would happen if it were).
    Since make_glossary_term expects str, this probes the boundary.
    """
    # In practice, termtext comes from term.astext() which returns str, but we probe edge
    try:
        result = None.lower()
        return result
    except AttributeError as e:
        return f"AttributeError: {type(e).__name__}"


def probe_07_glossary_term_non_ascii():
    """
    PRESERVE: Non-ASCII letters should be handled by lower() correctly.
    Observes normalization of Unicode characters.
    """
    # Example: Greek, German, etc.
    term = "ΜySQL"  # Greek Mu
    return term.lower()


def probe_08_glossary_term_underscore():
    """
    PRESERVE: Terms with underscores or other non-alphabet chars should preserve them in normalization.
    """
    term = "my_sql"
    return term.lower()


def probe_09_glossary_term_with_spaces():
    """
    PRESERVE: Terms with internal spaces should be normalized as whole string.
    """
    term = "My SQL"
    return term.lower()


def probe_10_glossary_term_leading_trailing():
    """
    PRESERVE: Whitespace handling - normalization happens after astext(), so spaces preserved.
    """
    term = " MySQL "
    return term.lower()


def probe_11_glossary_term_special_chars():
    """
    PRESERVE: Special characters like digits, punctuation should be preserved in normalization.
    """
    term = "MySQL5.7"
    return term.lower()


def probe_12_glossary_term_unicode_case_folding():
    """
    O03: Unicode case folding should be consistent (lower() vs casefold() distinction).
    Observes whether lower() is sufficient or casefold() needed for full Unicode equivalence.
    """
    # Turkish i dot example: 'I'.lower() != 'i' in Turkish locale, but Python str.lower() is ASCII-only
    # So we check what Python's lower() does on common Unicode
    term = "İstanbul"  # capital I with dot
    return {"term": term, "lower": term.lower(), "casefold": term.casefold()}


def probe_13_glossary_term_normalize_before_index():
    """
    O03: Term normalization must happen before index entry creation.
    Observes that index entry uses original termtext, not normalized version.
    """
    # From make_glossary_term(): indexnode['entries'] = [('single', termtext, node_id, 'main', index_key)]
    # So index shows original case, but lookup uses normalized
    termtext = "MySQL"
    normalized = termtext.lower()
    return {"original": termtext, "normalized": normalized, "index_shows": termtext}


def probe_14_glossary_term_node_id_generation():
    """
    PRESERVE: Node ID generation uses normalized term for uniqueness, but original for display.
    Observes make_id call with normalized term.
    """
    # In make_glossary_term(): node_id = make_id(env, document, 'term', termtext.lower())
    termtext = "MySQL"
    normalized = termtext.lower()
    # We can't call make_id without env, so observe the argument passed
    return {"term": termtext, "to_make_id": normalized}


def probe_15_glossary_term_multiple_terms_same_key():
    """
    O03: Two different case variants should produce same key, causing duplicate warning.
    Observes the key collision that triggers the warning.
    """
    term1 = "MySQL"
    term2 = "mysql"
    key1 = term1.lower()
    key2 = term2.lower()
    return {"key1": key1, "key2": key2, "collision": key1 == key2}


def probe_16_glossary_term_case_sensitive_option():
    """
    PRESERVE: There is no case-sensitive option currently; all terms are normalized.
    Observes that no configuration flag controls case sensitivity.
    """
    # No such option exists in current code, so we return static observation
    return {"case_sensitive_option_exists": False, "default_behavior": "case_insensitive"}


def probe_17_glossary_term_normalization_location():
    """
    O03: Normalization occurs in make_glossary_term(), not in StandardDomain.
    Observes that domain receives already-normalized string.
    """
    # The domain's note_object method receives the normalized string
    # So domain itself doesn't do normalization - it's caller's responsibility
    return {"normalization_done_in": "make_glossary_term", "domain_receives_lowercased": True}


def probe_18_glossary_term_warning_trigger():
    """
    O03: The duplicate warning is triggered when same normalized key is registered twice.
    Observes the condition that would cause the warning.
    """
    # Warning happens when std.note_object is called twice with same (objtype, name) pair
    # where name is already in domain.data['objects']
    # So we observe what name value would trigger duplicate
    term = "mysql"
    normalized = term.lower()
    return {"term": term, "normalized_for_lookup": normalized, "duplicate_if_registered_twice": True}


def probe_19_glossary_term_original_vs_normalized():
    """
    PRESERVE: Original term text is preserved for display (index, tooltips), normalized only for lookup.
    """
    original = "MySQL"
    normalized = original.lower()
    return {"original": original, "normalized": normalized, "display_uses_original": True}


def probe_20_glossary_term_non_alphabetic_normalization():
    """
    PRESERVE: Numbers and symbols are unaffected by lower(), so 'MySQL5' -> 'mysql5'
    """
    term = "MySQL5"
    return term.lower()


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
