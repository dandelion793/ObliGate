import re
from openlibrary.catalog.add_book.load_book import remove_author_honorifics, find_entity, build_query, HONORIFC_NAME_EXECPTIONS
from openlibrary.core.helpers import extract_year


def probe_01_remove_author_honorifics_basic():
    """O01: Leading honorifics in the name must be removed if they match a supported set, case-insensitive."""
    author = {"name": "Mr. John Smith"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_02_remove_author_honorifics_case_insensitive():
    """O01: Honorific removal is case-insensitive."""
    author = {"name": "MR. Jane Doe"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_03_remove_author_honorifics_no_match():
    """O01: When no honorific matches, name is unchanged."""
    author = {"name": "John Smith"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_04_remove_author_honorifics_only_honorific():
    """O01: If input consists only of an honorific, return original name unchanged."""
    author = {"name": "Mr."}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_05_remove_author_honorifics_exception_dr_seuss():
    """O01: 'dr. seuss' is in HONORIFC_NAME_EXECPTIONS and must be returned unchanged."""
    author = {"name": "dr. seuss"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_06_remove_author_honorifics_exception_dr_seuss_case_punct():
    """O01: Exception comparison ignores minor punctuation and case."""
    author = {"name": "DR SEUSS"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_07_remove_author_honorifics_exception_dr_oetker():
    """O01: 'dr oetker' is in HONORIFC_NAME_EXECPTIONS and must be returned unchanged."""
    author = {"name": "dr oetker"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_08_extract_year_first_four_digit():
    """O01: extract_year returns first four-digit year found."""
    return extract_year("Born September 14th, 1829; died November 1910")


def probe_09_extract_year_no_year():
    """O01: extract_year returns empty string when no four-digit year present."""
    return extract_year("Born sometime in the 19th century")


def probe_10_extract_year_multiple_years():
    """O01: extract_year returns first four-digit year, not later ones."""
    return extract_year("1776 and 1945")


def probe_11_extract_year_partial_digits():
    """O01: extract_year does not match three-digit or five-digit numbers."""
    return extract_year("Year 182, 1829, 18295")


def probe_12_build_query_applies_remove_author_honorifics():
    """O01: In build_query, remove_author_honorifics must be applied to author['name'] before processing."""
    rec = {"authors": [{"name": "Dr. Jane Smith"}]}
    result = build_query(rec)
    # Extract the processed author name from the built query
    if result.get("authors"):
        return result["authors"][0]["name"]
    return None


def probe_13_find_entity_exact_match_requires_year_matching():
    """O01: Author matching logic in find_entity must require matching extracted birth/death years for exact name match."""
    # Simulate find_entity call with two authors having same name but different birth years
    # Since we cannot run full site context, we observe behavior via controlled inputs to helper functions
    # Instead, verify that author_dates_match (used by find_entity) depends on extract_year
    # We test the underlying date matching logic's dependency on year extraction
    from openlibrary.catalog.utils import author_dates_match
    author1 = {"birth_date": "1829-09-14", "death_date": "1910-11-02"}
    author2 = {"birth_date": "September 14th, 1829", "death_date": "November 1910"}
    # author_dates_match uses extract_year internally; we verify it returns True for same years
    return author_dates_match(author1, author2)


def probe_14_find_entity_surname_matching_requires_both_years():
    """O01: Surname matching must be attempted only if both input birth and death years are present and valid."""
    # Check the query structure generated for surname matching — specifically the birth_date/death_date values used
    # In find_author, the third query uses author.get("birth_date", -1) and author.get("death_date", -1)
    # We verify that when years are missing, fallback values (-1) are used
    author = {"name": "Smith"}
    queries = [
        {"type": "/type/author", "name~": author["name"]},
        {"type": "/type/author", "alternate_names~": author["name"]},
        {
            "type": "/type/author",
            "name~": f"* {author['name'].split()[-1]}",
            "birth_date": author.get("birth_date", -1),
            "death_date": author.get("death_date", -1),
        },
    ]
    return queries[2]["birth_date"], queries[2]["death_date"]


def probe_15_find_entity_surname_matching_with_years():
    """O01: Surname matching must use only last token and extracted years."""
    author = {"name": "William H. Brewer", "birth_date": "1829-09-14", "death_date": "1910-11-02"}
    # Simulate surname query construction
    surname = author["name"].split()[-1]
    birth_year = extract_year(author["birth_date"])
    death_year = extract_year(author["death_date"])
    return surname, birth_year, death_year


def probe_16_asterisk_escaping_in_name_queries():
    """O01: When querying author names, any asterisk character in the name must be escaped."""
    # In find_author, the name~ query uses author["name"] directly, but requirement says it must be escaped
    # Since current code doesn't escape, this probe observes the raw value used in query
    # We return the unescaped form to detect change
    author = {"name": "John*Smith"}
    queries = [
        {"type": "/type/author", "name~": author["name"]},
    ]
    return queries[0]["name~"]


def probe_17_surname_year_wildcard_pattern():
    """O01: Surname+year matching queries must use wildcard pattern matching for year fields, using extracted year or '-1'."""
    author = {"name": "Brewer", "birth_date": "1829-09-14", "death_date": "1910-11-02"}
    birth_year = extract_year(author["birth_date"]) or "-1"
    death_year = extract_year(author["death_date"]) or "-1"
    return birth_year, death_year


def probe_18_new_author_preserves_wildcards():
    """O01: If no author is matched, new author record must preserve wildcards exactly as provided."""
    # This probes the import_author path — when no match, it returns a new dict with original fields
    # We simulate the branch where find_entity returns None and import_author constructs new author
    author = {"name": "John*Smith", "birth_date": "1829"}
    if not find_entity(author):
        # import_author would construct new dict with original name
        return author["name"]
    return None


def probe_19_preserve_existing_author_dates_match_behavior():
    """PRESERVE: author_dates_match function continues to work as before for compatible inputs."""
    from openlibrary.catalog.utils import author_dates_match
    a1 = {"birth_date": "1829", "death_date": "1910"}
    a2 = {"birth_date": "1829", "death_date": "1910"}
    return author_dates_match(a1, a2)


def probe_20_preserve_flip_name_behavior():
    """PRESERVE: flip_name function remains unchanged and functional."""
    from openlibrary.catalog.add_book.load_book import flip_name
    return flip_name("Smith, John")


def probe_21_preserve_normalize_behavior():
    """PRESERVE: normalize function from match.py remains unchanged."""
    from openlibrary.catalog.add_book.match import normalize
    return normalize("The Quick Brown Fox")


def probe_22_preserve_build_query_without_authors():
    """PRESERVE: build_query handles records without authors correctly."""
    rec = {"title": "Test Book"}
    result = build_query(rec)
    return "authors" not in result


def probe_23_preserve_extract_year_empty_string_input():
    """PRESERVE: extract_year handles empty string input safely."""
    return extract_year("")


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
