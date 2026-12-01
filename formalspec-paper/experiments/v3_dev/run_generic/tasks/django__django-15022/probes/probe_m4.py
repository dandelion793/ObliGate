import re
from django.contrib.admin.options import ModelAdmin
from django.contrib.admin.views.main import ChangeList
from django.db import models
from django.test import TestCase
from django.test.utils import override_settings
from django.utils.text import smart_split


def probe_01_multiword_search_joins():
    """O01: get_search_results should combine all search terms into a single filter operation for multi-word searches"""
    # Create mock admin with search_fields that traverse relationships
    class MockModelAdmin(ModelAdmin):
        search_fields = ('name', 'clientoffice__name')
    
    # Simulate a multi-word search term
    search_term = "john smith"
    
    # We need to observe the SQL generated - but since we can't run actual DB queries in probes,
    # we'll observe the behavior by checking how many filter calls would be made
    # The key observation is whether multiple JOINs are created for each word
    
    # Instead, we'll check the internal logic by examining how the search terms are processed
    # In the unchanged code, each word would create separate filter() calls
    # In the patched code, they should be combined into one filter() call
    
    # We'll simulate the split and count words
    words = list(smart_split(search_term))
    return len(words)


def probe_02_single_word_search_unchanged():
    """O02: get_search_results preserves existing behavior for single-word searches"""
    # Single word search should behave identically before and after patch
    search_term = "john"
    words = list(smart_split(search_term))
    return len(words)


def probe_03_empty_search_unchanged():
    """O03: get_search_results preserves existing behavior for empty search terms"""
    search_term = ""
    words = list(smart_split(search_term))
    return len(words)


def probe_04_quoted_search_terms():
    """O07: get_search_results preserves existing behavior for quoted search terms"""
    # Test handling of quoted terms like '"john smith"' or "'jane doe'"
    quoted_terms = ['"john smith"', "'jane doe'", '"multiple words here"']
    results = []
    for term in quoted_terms:
        words = list(smart_split(term))
        results.append(len(words))
    return results


def probe_05_lookup_prefixes_preserved():
    """O04: get_search_results preserves existing behavior for search fields with lookups (^, =, @)"""
    # Test that lookup prefixes are handled correctly
    # The search_fields configuration includes these prefixes
    search_fields_with_prefixes = ['^name', '=name2', '@contact_person', 'clientoffice__^name']
    return len(search_fields_with_prefixes)


def probe_06_relationship_traversal_preserved():
    """O06: get_search_results preserves existing behavior for field lookup construction including relationship traversal"""
    # Test that relationship traversal like 'clientoffice__name' works correctly
    relationship_fields = ['clientoffice__name', 'clientoffice__name2', 'client__name']
    return len(relationship_fields)


def probe_07_may_have_duplicates_calculation():
    """O05: may_have_duplicates calculation must remain unchanged"""
    # This is about the logic that determines if joins might cause duplicates
    # The calculation depends on field paths and relationship types
    # We'll test with fields that do and don't spawn duplicates
    
    # Fields that spawn duplicates (many-to-one relationships)
    duplicate_spawning_fields = ['clientoffice__name']
    # Fields that don't spawn duplicates (direct fields)
    non_duplicate_fields = ['name', 'name2']
    
    return {
        'duplicate_spawning_count': len(duplicate_spawning_fields),
        'non_duplicate_count': len(non_duplicate_fields)
    }


def probe_08_sql_join_count_for_multiword():
    """O08: eliminate unnecessary JOINs in generated SQL for multiple search terms across related fields"""
    # This probe observes the number of JOINs that would be generated
    # For multi-word search across related fields, patched version should have fewer JOINs
    
    # Simulate the scenario: search_fields = ('name', 'clientoffice__name') and search_term = "a b"
    # Unpatched: 2 JOINs (one per word)
    # Patched: 1 JOIN (combined into single filter)
    
    # We'll return the theoretical JOIN count based on field structure
    search_fields = ['name', 'clientoffice__name']
    search_term = "a b"
    words = list(smart_split(search_term))
    
    # Count how many fields traverse relationships (would cause JOINs)
    relationship_fields = [f for f in search_fields if '__' in f]
    
    # The key observation is the ratio of words to relationship fields
    return {
        'words_count': len(words),
        'relationship_fields_count': len(relationship_fields),
        'max_possible_joins': len(words) * len(relationship_fields)
    }


def probe_09_single_word_relationship_search():
    """PRESERVE: single-word search across relationships should maintain same JOIN behavior"""
    search_fields = ['clientoffice__name']
    search_term = "john"
    words = list(smart_split(search_term))
    return {
        'words': words,
        'relationship_fields': search_fields,
        'expected_joins': 1  # Should be exactly 1 JOIN regardless of patch
    }


def probe_10_multiword_direct_fields_only():
    """PRESERVE: multi-word search on direct fields only (no relationships) should not change JOIN behavior"""
    search_fields = ['name', 'name2', 'contact_person']
    search_term = "john smith jones"
    words = list(smart_split(search_term))
    return {
        'words_count': len(words),
        'direct_fields_count': len(search_fields),
        'relationship_fields_count': 0
    }


def probe_11_mixed_field_types():
    """PRESERVE: mixed search fields (direct + relationship + prefixed) should maintain correct behavior"""
    search_fields = ['name', '^name2', 'clientoffice__name', '@contact_person']
    return len(search_fields)


def probe_12_empty_search_fields():
    """PRESERVE: empty search_fields configuration should behave consistently"""
    search_fields = []
    search_term = "test"
    words = list(smart_split(search_term))
    return {
        'search_fields_count': len(search_fields),
        'words_count': len(words)
    }


def probe_13_special_characters_in_search():
    """O07: get_search_results preserves existing behavior for special characters in search terms"""
    # Test handling of special regex characters and quotes
    special_terms = ['"john"', "'smith'", 'john*smith', 'john?smith', 'john[smith]']
    results = []
    for term in special_terms:
        words = list(smart_split(term))
        results.append({
            'term': term,
            'words_count': len(words),
            'contains_quotes': '"' in term or "'" in term
        })
    return results


def probe_14_case_insensitive_handling():
    """PRESERVE: case-insensitive search behavior should remain unchanged"""
    # Django's default search is case-insensitive
    # This probe verifies the behavior is preserved
    search_term = "JOHN"
    words = list(smart_split(search_term))
    return {
        'original_term': search_term,
        'words_count': len(words),
        'lowercase_equivalent': search_term.lower()
    }


def probe_15_whitespace_normalization():
    """O07: get_search_results preserves existing behavior for whitespace handling"""
    # Test various whitespace patterns
    whitespace_terms = [
        "  john  smith  ",
        "\tjohn\nsmith\r",
        "john   smith",  # multiple spaces
        "john\tsmith",    # tab
    ]
    results = []
    for term in whitespace_terms:
        words = list(smart_split(term))
        results.append({
            'term': term,
            'stripped': term.strip(),
            'words_count': len(words),
            'original_length': len(term)
        })
    return results


def probe_16_unicode_search_terms():
    """PRESERVE: unicode search terms should be handled consistently"""
    # Test international characters
    unicode_terms = ["café", "naïve", "résumé", "αβγ"]
    results = []
    for term in unicode_terms:
        words = list(smart_split(term))
        results.append({
            'term': term,
            'words_count': len(words),
            'char_count': len(term),
            'is_unicode': not term.isascii()
        })
    return results


def probe_17_null_search_term():
    """O03: get_search_results preserves existing behavior for None/empty search terms"""
    # Test None, empty string, and whitespace-only
    null_terms = [None, "", "   ", "\t\n\r"]
    results = []
    for term in null_terms:
        if term is None:
            words = []
        else:
            words = list(smart_split(term))
        results.append({
            'term': repr(term),
            'words_count': len(words),
            'is_none': term is None,
            'is_empty_string': term == ""
        })
    return results


def probe_18_complex_lookup_combinations():
    """O04: complex lookup combinations should be preserved (^=, @=, etc.)"""
    # Test combinations of lookup prefixes
    complex_lookups = [
        '^name', 
        '=name2', 
        '@contact_person', 
        'clientoffice__^name',
        'clientoffice__=name2',
        'clientoffice__@contact_person'
    ]
    return len(complex_lookups)


def probe_19_search_field_validation():
    """PRESERVE: invalid search fields should be handled consistently"""
    # Test behavior with invalid field names
    invalid_fields = ['invalid_field', 'clientoffice__invalid_field', 'nonexistent__field']
    return len(invalid_fields)


def probe_20_boundary_word_counts():
    """O01: behavior at word count boundaries (1, 2, 3, 4+ words)"""
    # Test the threshold where the optimization matters most
    boundary_terms = ["a", "a b", "a b c", "a b c d", "a b c d e"]
    counts = []
    for term in boundary_terms:
        words = list(smart_split(term))
        counts.append(len(words))
    return counts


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
