import re
from openlibrary.catalog.merge.merge_marc import editions_match, level1_merge, compare_authors, compare_title
from openlibrary.catalog.utils import expand_record, add_db_name


def probe_01_editions_match_raw_records():
    """O01: editions_match must accept raw import record without pre-expansion.
    Test with minimal raw record missing expanded fields like short_title.
    """
    # Raw record without short_title, full_title, etc.
    rec1 = {'title': 'The Great Gatsby', 'isbn': ['9780743273565']}
    rec2 = {'title': 'The Great Gatsby', 'isbn': ['9780743273565']}
    # This should not crash and should return True for identical records
    try:
        return editions_match(rec1, rec2, 875)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_02_add_db_name_empty_authors():
    """O02: add_db_name must handle empty or None authors without errors.
    O02 [K vs T]: K checks 'authors' is None, T checks 'authors' is None before iterating.
    """
    rec = {}
    add_db_name(rec)
    return 'authors' not in rec

def probe_03_add_db_name_none_authors():
    """O02: add_db_name must handle authors=None gracefully.
    O02 [K vs T]: K has 'rec.get(authors) is None', T has 'rec[authors] is None'.
    """
    rec = {'authors': None}
    add_db_name(rec)
    return 'authors' in rec and rec['authors'] is None

def probe_04_expand_record_isbn_consolidation():
    """O03: expand_record must consolidate isbn, isbn_10, isbn_13 into single isbn list.
    O03 [C vs N]: C extends rec['isbn'] with all three; N uses original values separately.
    """
    rec = {
        'title': 'Test',
        'isbn': ['123'],
        'isbn_10': ['456'],
        'isbn_13': ['789']
    }
    expanded = expand_record(rec)
    return sorted(expanded.get('isbn', []))

def probe_05_expand_record_publish_country_filter():
    """O03: expand_record must only include publish_country when valid (not '   ' or '|||').
    O03 [C vs N]: Both filter, but N explicitly pops, C conditionally assigns.
    """
    rec1 = {'title': 'Test', 'publish_country': '   '}
    rec2 = {'title': 'Test', 'publish_country': '|||'}
    rec3 = {'title': 'Test', 'publish_country': 'US '}
    expanded1 = expand_record(rec1)
    expanded2 = expand_record(rec2)
    expanded3 = expand_record(rec3)
    return {
        'blank': 'publish_country' not in expanded1,
        'pipe': 'publish_country' not in expanded2,
        'valid': 'publish_country' in expanded3 and expanded3['publish_country'] == 'US '
    }

def probe_06_expand_record_title_fields():
    """O03: expand_record must generate full_title, titles, normalized_title, short_title.
    O03 [C vs I]: C uses rec['title'], I uses rec.get('title', '') handling missing title.
    """
    rec = {'title': 'The Hobbit'}
    expanded = expand_record(rec)
    keys = ['full_title', 'titles', 'normalized_title', 'short_title']
    present = {k: k in expanded for k in keys}
    # Also check titles is non-empty list
    titles = expanded.get('titles', [])
    return {**present, 'titles_len': len(titles)}

def probe_07_threshold_match_875():
    """O04: threshold_match must return consistent bool for threshold 875.
    O04 [D vs E vs S]: D defines new threshold_match, E adds expansion to editions_match, S renames editions_match to threshold_match.
    """
    # Use minimal identical records that should match at 875
    rec1 = {'title': 'A', 'isbn': ['123'], 'publish_date': '2000'}
    rec2 = {'title': 'A', 'isbn': ['123'], 'publish_date': '2000'}
    try:
        from openlibrary.catalog.merge.merge_marc import threshold_match
        return threshold_match(rec1, rec2, 875)
    except ImportError:
        # threshold_match not defined yet
        return "MISSING"

def probe_08_threshold_match_515():
    """O04: threshold_match must return consistent bool for threshold 515.
    O04 [D vs E vs S]: Same as above but lower threshold.
    """
    rec1 = {'title': 'A', 'isbn': ['123'], 'publish_date': '2000'}
    rec2 = {'title': 'A', 'isbn': ['123'], 'publish_date': '2000'}
    try:
        from openlibrary.catalog.merge.merge_marc import threshold_match
        return threshold_match(rec1, rec2, 515)
    except ImportError:
        return "MISSING"

def probe_09_compare_authors_db_name_usage():
    """O05: Author comparisons must detect exact matches when db_name values are present.
    O05 [A vs M]: A adds flip_name comparison in compare_author_fields, M defines flip_name in same module.
    """
    # Two authors with same name but different order: "Smith, John" vs "John Smith"
    author1 = {'name': 'Smith, John'}
    author2 = {'name': 'John Smith'}
    # After add_db_name, both should get db_name, then compare_author_fields should match
    rec1 = {'authors': [author1.copy()]}
    rec2 = {'authors': [author2.copy()]}
    add_db_name(rec1)
    add_db_name(rec2)
    # Compare using the internal function
    try:
        result = compare_authors(rec1, rec2)
        # Returns tuple (field, msg, score); exact match gives positive score
        return result[2] > 0 if len(result) == 3 else False
    except Exception:
        return "ERROR"

def probe_10_compare_title_no_isbn():
    """O06: Title matching must succeed even when no ISBNs are present.
    O06 [A vs D]: A adds flip_name which helps name matching, D introduces threshold_match that handles raw records.
    """
    rec1 = {'title': 'The Lord of the Rings', 'subtitle': 'Part One'}
    rec2 = {'title': 'The Lord of the Rings Part One'}
    # Expand both
    e1 = expand_record(rec1)
    e2 = expand_record(rec2)
    # Compare titles only
    try:
        result = compare_title(e1, e2)
        return result[2] > 0 if len(result) == 3 else False
    except Exception:
        return "ERROR"

def probe_11_editions_match_with_contribs():
    """PRESERVE: editions_match must still work with existing contribs field usage.
    PRESERVE [A vs D]: Ensure existing behavior with contribs isn't broken.
    """
    rec1 = {'title': 'Test', 'contribs': [{'name': 'Author One'}]}
    rec2 = {'title': 'Test', 'authors': [{'name': 'Author One'}]}
    try:
        return editions_match(rec1, rec2, 875)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_expand_record_subtitle_handling():
    """PRESERVE: expand_record must correctly handle subtitle in full_title construction.
    PRESERVE [C vs I]: C uses rec['title'], I uses rec.get('title', ''), both handle subtitle.
    """
    rec = {'title': 'Main Title', 'subtitle': 'Sub Title'}
    expanded = expand_record(rec)
    return expanded.get('full_title') == 'Main Title Sub Title'

def probe_13_add_db_name_date_combination():
    """O02: add_db_name must correctly combine birth_date and death_date.
    O02 [K vs T]: K uses a.get('birth_date','') + '-' + a.get('death_date',''), T uses f-string with condition.
    """
    rec = {'authors': [{'name': 'Jane Doe', 'birth_date': '1900', 'death_date': '1999'}]}
    add_db_name(rec)
    author = rec['authors'][0]
    return author.get('db_name')

def probe_14_add_db_name_date_only():
    """O02: add_db_name must use 'date' field when present instead of birth/death.
    O02 [K vs T]: Both check 'date' first, but K has assert, T doesn't.
    """
    rec = {'authors': [{'name': 'John Smith', 'date': '1950-2000'}]}
    try:
        add_db_name(rec)
        author = rec['authors'][0]
        return author.get('db_name')
    except AssertionError:
        return "ASSERTION_ERROR"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_level1_merge_short_title_fallback():
    """PRESERVE: level1_merge must use short_title field and fallback appropriately.
    PRESERVE [A vs E]: A adds expansion to editions_match, E modifies editions_match directly.
    """
    rec1 = {'title': 'A Very Long Title That Should Be Truncated'}
    rec2 = {'title': 'A Very Long Title That Should Be Truncated'}
    e1 = expand_record(rec1)
    e2 = expand_record(rec2)
    try:
        score_list = level1_merge(e1, e2)
        # Look for short-title match
        for item in score_list:
            if item[0] == 'short-title':
                return item[1]  # 'match' or 'mismatch'
        return "NO_SHORT_TITLE_ENTRY"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_expand_record_authors_copy():
    """O03: expand_record must not mutate original record when adding db_name.
    O03 [C vs K]: C uses rec.copy(), K uses rec.copy() — both safe, but verify.
    """
    rec = {'title': 'Test', 'authors': [{'name': 'Author'}]}
    original_authors = rec['authors'][0].copy()
    expanded = expand_record(rec)
    # Check original wasn't mutated (db_name added to expanded, not original)
    return 'db_name' in expanded['authors'][0] and 'db_name' not in rec['authors'][0]

def probe_17_threshold_match_debug_output():
    """O04: threshold_match must support debug flag without crashing.
    O04 [D vs S]: D defines threshold_match with debug, S does too.
    """
    rec1 = {'title': 'Test', 'isbn': ['123']}
    rec2 = {'title': 'Test', 'isbn': ['123']}
    try:
        from openlibrary.catalog.merge.merge_marc import threshold_match
        # Capture print output? We can't, so just verify no exception
        result = threshold_match(rec1, rec2, 875, debug=True)
        return type(result).__name__
    except ImportError:
        return "MISSING"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_compare_authors_exact_match():
    """O05: compare_authors must detect exact matches via db_name.
    O05 [A vs M]: A enhances compare_author_fields, M adds flip_name.
    """
    rec1 = {'authors': [{'name': 'Smith, John', 'db_name': 'Smith, John'}]}
    rec2 = {'authors': [{'name': 'Smith, John', 'db_name': 'Smith, John'}]}
    try:
        result = compare_authors(rec1, rec2)
        return result[1] if len(result) >= 2 else "NO_MSG"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_editions_match_missing_fields():
    """PRESERVE: editions_match must handle missing optional fields gracefully.
    PRESERVE [A vs E]: Both patches aim to preserve existing behavior for missing fields.
    """
    rec1 = {'title': 'Test'}
    rec2 = {'title': 'Test', 'publish_date': '2000'}
    try:
        return editions_match(rec1, rec2, 875)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_add_db_name_no_authors_key():
    """O02: add_db_name must handle absence of 'authors' key without error.
    O02 [K vs T]: K checks 'authors' not in rec, T checks same.
    """
    rec = {'title': 'Test'}
    add_db_name(rec)
    return 'authors' not in rec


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
