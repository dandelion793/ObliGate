import re
from openlibrary.catalog.utils import expand_record, add_db_name
from openlibrary.catalog.merge.merge_marc import editions_match, level1_merge, level2_merge, compare_isbn10, compare_authors, compare_title
from openlibrary.catalog.add_book.match import editions_match as match_candidate_existing


def probe_01_editions_match_raw_input():
    """
    O01: editions_match must accept raw import record without pre-expansion.
    Tests with minimal raw record and existing edition dict (not Thing).
    """
    # Raw import record (no expansion)
    rec = {
        'title': 'The Great Gatsby',
        'isbn': ['9780743273565'],
        'publish_date': '1925'
    }
    # Existing edition (simulated dict, not Thing object)
    existing = {
        'title': 'The Great Gatsby',
        'isbn': ['0743273567'],
        'publish_date': '1925'
    }
    # Call editions_match directly with raw inputs (as required by O01)
    # Note: original editions_match signature is (e1, e2, threshold, debug=False)
    try:
        result = editions_match(rec, existing, 875, debug=False)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_02_add_db_name_none_authors():
    """
    O02: add_db_name handles authors=None without error.
    """
    rec = {'authors': None}
    add_db_name(rec)
    return rec.get('authors')


def probe_03_add_db_name_empty_authors():
    """
    O02: add_db_name handles empty authors list without error.
    """
    rec = {'authors': []}
    add_db_name(rec)
    return rec.get('authors')


def probe_04_add_db_name_author_with_date():
    """
    O02: add_db_name constructs db_name from name + date when date present.
    """
    rec = {'authors': [{'name': 'F. Scott Fitzgerald', 'date': '1896-1940'}]}
    add_db_name(rec)
    return [a.get('db_name') for a in rec['authors']]


def probe_05_add_db_name_author_with_birth_death():
    """
    O02: add_db_name constructs db_name from name + birth_date-death_date when date absent.
    """
    rec = {'authors': [{'name': 'Ernest Hemingway', 'birth_date': '1899', 'death_date': '1961'}]}
    add_db_name(rec)
    return [a.get('db_name') for a in rec['authors']]


def probe_06_expand_record_full_title_and_subtitles():
    """
    O03: expand_record generates full_title from title + subtitle.
    """
    rec = {'title': 'Dune', 'subtitle': 'A Novel'}
    expanded = expand_record(rec)
    return expanded.get('full_title')


def probe_07_expand_record_titles_variants():
    """
    O03: expand_record generates titles list with normalized and short variants.
    """
    rec = {'title': 'The Lord of the Rings'}
    expanded = expand_record(rec)
    titles = expanded.get('titles', [])
    normalized_title = expanded.get('normalized_title')
    short_title = expanded.get('short_title')
    return {'titles': sorted(titles), 'normalized_title': normalized_title, 'short_title': short_title}


def probe_08_expand_record_isbn_consolidation():
    """
    O03: expand_record consolidates isbn, isbn_10, isbn_13 into single isbn list.
    """
    rec = {
        'isbn': ['1234567890'],
        'isbn_10': ['0987654321'],
        'isbn_13': ['9780987654321']
    }
    expanded = expand_record(rec)
    return sorted(expanded.get('isbn', []))


def probe_09_expand_record_publish_country_filter():
    """
    O03: expand_record only includes publish_country when valid (not '   ' or '|||').
    """
    rec1 = {'publish_country': '   '}
    rec2 = {'publish_country': '|||'}
    rec3 = {'publish_country': 'us '}
    expanded1 = expand_record(rec1)
    expanded2 = expand_record(rec2)
    expanded3 = expand_record(rec3)
    return {
        'blank': 'publish_country' in expanded1,
        'pipe': 'publish_country' in expanded2,
        'valid': expanded3.get('publish_country')
    }


def probe_10_threshold_match_875_boundary():
    """
    O04: threshold_match returns consistent boolean for threshold 875.
    Uses two identical records to ensure high score.
    """
    e1 = {
        'title': 'Pride and Prejudice',
        'isbn': ['9780141439518'],
        'publish_date': '1813',
        'short_title': 'pride and prejudice'
    }
    e2 = {
        'title': 'Pride and Prejudice',
        'isbn': ['0141439513'],
        'publish_date': '1813',
        'short_title': 'pride and prejudice'
    }
    # Import threshold_match from merge_marc (as per New Interfaces)
    from openlibrary.catalog.merge.merge_marc import editions_match as threshold_match
    try:
        result = threshold_match(e1, e2, 875, debug=False)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_11_threshold_match_515_boundary():
    """
    O04: threshold_match returns consistent boolean for threshold 515.
    Uses same records as probe_10 but lower threshold.
    """
    e1 = {
        'title': 'Pride and Prejudice',
        'isbn': ['9780141439518'],
        'publish_date': '1813',
        'short_title': 'pride and prejudice'
    }
    e2 = {
        'title': 'Pride and Prejudice',
        'isbn': ['0141439513'],
        'publish_date': '1813',
        'short_title': 'pride and prejudice'
    }
    from openlibrary.catalog.merge.merge_marc import editions_match as threshold_match
    try:
        result = threshold_match(e1, e2, 515, debug=False)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_compare_authors_db_name_match():
    """
    O05: Author comparison detects exact match when db_name values are present.
    """
    # Build two author lists with matching db_name
    e1 = {
        'authors': [{'name': 'Jane Austen', 'date': '1759-1817'}]
    }
    e2 = {
        'authors': [{'name': 'Jane Austen', 'date': '1759-1817'}]
    }
    # Add db_name to both
    add_db_name(e1)
    add_db_name(e2)
    # Compare
    result = compare_authors(e1, e2)
    return result


def probe_13_compare_authors_contribs_fallback():
    """
    O05: Author comparison recognizes equivalence across authors and contribs roles.
    """
    e1 = {
        'authors': [{'name': 'Mark Twain', 'date': '1835-1910'}]
    }
    e2 = {
        'contribs': [{'name': 'Mark Twain', 'date': '1835-1910'}]
    }
    add_db_name(e1)
    add_db_name(e2)
    result = compare_authors(e1, e2)
    return result


def probe_14_compare_title_no_isbn():
    """
    O06: Title matching succeeds even when no ISBNs are present.
    """
    e1 = {
        'full_title': 'To Kill a Mockingbird',
        'normalized_title': 'to kill a mockingbird',
        'titles': ['To Kill a Mockingbird', 'to kill a mockingbird']
    }
    e2 = {
        'full_title': 'To Kill a Mockingbird',
        'normalized_title': 'to kill a mockingbird',
        'titles': ['To Kill a Mockingbird', 'to kill a mockingbird']
    }
    result = compare_title(e1, e2)
    return result


def probe_15_level1_merge_short_title_match():
    """
    PRESERVE: level1_merge uses short_title field for scoring (existing behavior).
    """
    e1 = {'short_title': 'the great gatsby'}
    e2 = {'short_title': 'the great gatsby'}
    score = level1_merge(e1, e2)
    return [s for s in score if s[0] == 'short-title']


def probe_16_compare_isbn10_missing_isbn():
    """
    PRESERVE: compare_isbn10 returns 0 score when either isbn list is empty.
    """
    e1 = {'isbn': []}
    e2 = {'isbn': ['123']}
    result = compare_isbn10(e1, e2)
    return result


def probe_17_editions_match_falls_back_to_level2():
    """
    PRESERVE: editions_match falls back to level2_merge when level1 fails threshold.
    """
    # Craft records that fail level1 (short-title mismatch) but pass level2
    e1 = {
        'short_title': 'different',
        'publish_date': '1925',
        'isbn': ['9780743273565'],
        'lccn': '2004045432'
    }
    e2 = {
        'short_title': 'also-different',
        'publish_date': '1925',
        'isbn': ['0743273567'],
        'lccn': '2004045432'
    }
    # Level1 will fail on short-title (0 points), but lccn+isbn+date give 405 points < 875
    # Level2 adds country, publisher, title, etc. — we test that it's called by checking total
    try:
        # We can't easily capture internal logic, so observe that it returns True/False
        # with known inputs that should trigger level2 path
        result = editions_match(e1, e2, 875, debug=False)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_18_expand_record_authors_enriched():
    """
    PRESERVE: expand_record calls add_db_name on the expanded record.
    """
    rec = {
        'title': 'Moby Dick',
        'authors': [{'name': 'Herman Melville'}]
    }
    expanded = expand_record(rec)
    # Check if authors have db_name
    authors = expanded.get('authors', [])
    if authors:
        return [a.get('db_name') for a in authors]
    return None


def probe_19_match_candidate_existing_no_authors():
    """
    PRESERVE: editions_match in add_book/match handles missing authors gracefully.
    """
    candidate = {'title': 'Ulysses', 'isbn': ['9780141187611']}
    existing = {'title': 'Ulysses', 'isbn': ['014118761X']}
    # This simulates the call path in match.py which calls expand_record on both
    try:
        # We'll call the function as used in match.py
        from openlibrary.catalog.add_book.match import editions_match as match_func
        # But note: match_func expects candidate (expanded) and existing (Thing-like dict)
        # So we simulate the expansion step manually for candidate
        from openlibrary.catalog.utils import expand_record
        cand_exp = expand_record(candidate)
        # For existing, we mimic what match.py does (but simplified)
        existing_dict = {
            'title': existing['title'],
            'isbn': existing['isbn']
        }
        existing_exp = expand_record(existing_dict)
        # Now call threshold_match (which is editions_match in merge_marc)
        from openlibrary.catalog.merge.merge_marc import editions_match as threshold_match
        result = threshold_match(cand_exp, existing_exp, 875, debug=False)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_20_add_db_name_author_no_name_key():
    """
    O02: add_db_name handles author without 'name' key (edge case).
    """
    rec = {'authors': [{}]}
    try:
        add_db_name(rec)
        return [a.get('db_name') for a in rec['authors']]
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
