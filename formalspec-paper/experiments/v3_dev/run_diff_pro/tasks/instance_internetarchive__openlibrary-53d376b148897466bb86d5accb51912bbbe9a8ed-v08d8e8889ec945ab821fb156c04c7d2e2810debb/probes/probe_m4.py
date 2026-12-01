import web
from openlibrary.catalog.add_book.load_book import find_entity, find_author, import_author
from openlibrary.catalog.utils import flip_name


def probe_01_name_with_dates():
    """O01: Match on name combined with birth and death dates.
    Test that when both dates are present, they are used for disambiguation.
    """
    # Simulate mock site with authors having same name but different dates
    # We'll use the public API to observe behavior
    author = {"name": "John Smith", "birth_date": "1900", "death_date": "1980"}
    result = find_entity(author)
    # Return observable characteristics: whether result exists and its key if present
    if result is None:
        return {"exists": False}
    return {"exists": True, "key": result.get("key"), "birth_date": result.get("birth_date"), "death_date": result.get("death_date")}


def probe_02_alternate_names_with_dates():
    """O01: Match on alternate_names combined with birth and death dates.
    Test that alternate_names matching requires both dates to be present.
    """
    author = {"name": "J. Smith", "alternate_names": ["John Smith"], "birth_date": "1900", "death_date": "1980"}
    result = find_entity(author)
    if result is None:
        return {"exists": False}
    return {"exists": True, "key": result.get("key"), "name": result.get("name"), "alternate_names": result.get("alternate_names")}


def probe_03_surname_with_dates():
    """O01: Match on surname combined with birth and death dates.
    Test that surname matching requires both dates to be present.
    """
    author = {"name": "John Smith", "birth_date": "1900", "death_date": "1980"}
    result = find_entity(author)
    if result is None:
        return {"exists": False}
    return {"exists": True, "key": result.get("key"), "name": result.get("name")}


def probe_04_fallback_to_name_only():
    """O01: When either birth_date or death_date is absent, fall back to case-insensitive name matching.
    """
    author = {"name": "john smith"}  # lowercase to test case-insensitivity
    result = find_entity(author)
    if result is None:
        return {"exists": False}
    return {"exists": True, "key": result.get("key"), "name": result.get("name")}


def probe_05_case_insensitive_matching():
    """O01: Different casings of the same name must resolve to the same underlying author record.
    """
    # Test same name with different cases
    author1 = {"name": "JOHN SMITH"}
    author2 = {"name": "john smith"}
    result1 = find_entity(author1)
    result2 = find_entity(author2)
    keys = []
    if result1 is not None:
        keys.append(result1.get("key"))
    if result2 is not None:
        keys.append(result2.get("key"))
    return {"keys": keys, "count": len(set(keys))}


def probe_06_wildcard_matching():
    """O01: Matching must support wildcards in name patterns, e.g., "John*" must return first candidate.
    """
    author = {"name": "John*"}
    # find_author is the function that handles pattern matching
    candidates = find_author(author)
    if not candidates:
        return {"count": 0}
    # Return first candidate's key and name to observe matching behavior
    first = candidates[0]
    return {"count": len(candidates), "first_key": first.get("key"), "first_name": first.get("name")}


def probe_07_comma_name_flipping():
    """O01: Inputs where name contains a comma must be evaluated with flipped name order.
    """
    author = {"name": "Smith, John"}
    result = find_entity(author)
    if result is None:
        return {"exists": False, "flipped_name": flip_name("Smith, John")}
    return {"exists": True, "key": result.get("key"), "name": result.get("name"), "flipped_name": flip_name("Smith, John")}


def probe_08_year_only_comparison():
    """O01: Year comparison for birth_date and death_date must consider only year component.
    """
    author = {"name": "John Smith", "birth_date": "1900-01-01", "death_date": "1980-12-31"}
    result = find_entity(author)
    if result is None:
        return {"exists": False}
    return {
        "exists": True,
        "key": result.get("key"),
        "birth_date": result.get("birth_date"),
        "death_date": result.get("death_date"),
        "author_birth_year": str(result.get("birth_date", "")).split("-")[0] if result.get("birth_date") else "",
        "author_death_year": str(result.get("death_date", "")).split("-")[0] if result.get("death_date") else ""
    }


def probe_09_missing_date_fallback():
    """O01: When either birth_date or death_date is absent, resolution falls back to name matching alone.
    """
    author1 = {"name": "John Smith", "birth_date": "1900"}  # missing death_date
    author2 = {"name": "John Smith", "death_date": "1980"}  # missing birth_date
    result1 = find_entity(author1)
    result2 = find_entity(author2)
    return {
        "result1_exists": result1 is not None,
        "result2_exists": result2 is not None,
        "result1_key": result1.get("key") if result1 else None,
        "result2_key": result2.get("key") if result2 else None
    }


def probe_10_new_author_candidate():
    """O01: If no valid match is found, a new author candidate dictionary must be returned with input fields preserved.
    """
    # Use a unique name unlikely to exist
    author = {"name": "ZzzTestAuthor123", "birth_date": "2000", "death_date": "2099"}
    result = find_entity(author)
    if result is None:
        return {"result": None}
    # Check if it's a new candidate (no key means new)
    is_new = "key" not in result
    return {
        "is_new_candidate": is_new,
        "name": result.get("name"),
        "birth_date": result.get("birth_date"),
        "death_date": result.get("death_date")
    }


def probe_11_import_author_behavior():
    """PRESERVE: When authors are added to a work through update_work_with_rec_data, each entry must use a.get("key").
    This tests the import_author function which should preserve existing behavior.
    """
    author = {"name": "Test Author"}
    result = import_author(author)
    return {
        "has_key": "key" in result,
        "type_key": result.get("type", {}).get("key"),
        "name": result.get("name")
    }


def probe_12_find_author_signature():
    """PRESERVE: The function find_author(author: dict) must accept the author import dictionary.
    Tests that find_author accepts a dict and doesn't crash.
    """
    try:
        result = find_author({"name": "Test"})
        return {"type": type(result).__name__, "length": len(result) if hasattr(result, '__len__') else None}
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_13_find_entity_delegation():
    """PRESERVE: find_entity must delegate to find_author and return either an existing record or None.
    """
    author = {"name": "Test"}
    result = find_entity(author)
    return {"result_type": type(result).__name__, "has_key": hasattr(result, 'get') and result.get('key') is not None if result else False}


def probe_14_alternate_names_require_both_dates():
    """O01: A match via alternate_names requires both birth_date and death_date to be present in the input.
    """
    author1 = {"name": "J. Smith", "alternate_names": ["John Smith"], "birth_date": "1900"}  # missing death_date
    author2 = {"name": "J. Smith", "alternate_names": ["John Smith"], "death_date": "1980"}  # missing birth_date
    author3 = {"name": "J. Smith", "alternate_names": ["John Smith"], "birth_date": "1900", "death_date": "1980"}  # both present
    result1 = find_entity(author1)
    result2 = find_entity(author2)
    result3 = find_entity(author3)
    return {
        "missing_death_date": result1 is not None,
        "missing_birth_date": result2 is not None,
        "both_dates_present": result3 is not None
    }


def probe_15_surname_require_both_dates():
    """O01: A match via surname requires both birth_date and death_date to be present and to exactly match.
    """
    author1 = {"name": "John Smith", "birth_date": "1900"}  # missing death_date
    author2 = {"name": "John Smith", "death_date": "1980"}  # missing birth_date
    author3 = {"name": "John Smith", "birth_date": "1900", "death_date": "1980"}  # both present
    result1 = find_entity(author1)
    result2 = find_entity(author2)
    result3 = find_entity(author3)
    return {
        "surname_missing_death_date": result1 is not None,
        "surname_missing_birth_date": result2 is not None,
        "surname_both_dates_present": result3 is not None
    }


def probe_16_regex_ilike_exists():
    """O01: Mock query behavior must replicate production ILIKE semantics.
    Test that regex_ilike can be imported and called (if it exists).
    """
    try:
        from openlibrary.mocks.mock_infobase import regex_ilike
        # Try a simple call
        result = regex_ilike("John*", "John Smith")
        return {"exists": True, "call_result": result}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"exists": True, "error": str(type(e).__name__)}


def probe_17_priority_order_enforcement():
    """O01: Priority order must be name -> alternate_names -> surname.
    Test that when multiple matches are possible, the highest priority is chosen.
    """
    # This probes the priority logic by constructing scenarios where different
    # matching paths could succeed, observing which one wins
    author = {"name": "John Smith", "alternate_names": ["Johnny Smith"], "birth_date": "1900", "death_date": "1980"}
    result = find_entity(author)
    if result is None:
        return {"priority_winner": "none"}
    
    # Check what field was matched - we can infer from the result's properties
    # Since we don't have access to internal matching logic, observe the result
    return {
        "key": result.get("key"),
        "name": result.get("name"),
        "alternate_names": result.get("alternate_names"),
        "has_alternate_names_in_result": result.get("alternate_names") is not None
    }


def probe_18_empty_name_handling():
    """O01: Edge case - empty name handling.
    """
    author = {"name": "", "birth_date": "1900", "death_date": "1980"}
    result = find_entity(author)
    return {
        "result_exists": result is not None,
        "result_has_key": result.get("key") if result else None,
        "result_name": result.get("name") if result else None
    }


def probe_19_none_date_handling():
    """O01: Edge case - None date handling.
    """
    author = {"name": "John Smith", "birth_date": None, "death_date": None}
    result = find_entity(author)
    return {
        "result_exists": result is not None,
        "result_has_key": result.get("key") if result else None,
        "result_name": result.get("name") if result else None
    }


def probe_20_wildcard_with_comma():
    """O01: Wildcard matching combined with comma name format.
    """
    author = {"name": "Sm*, John"}  # wildcard in surname part
    result = find_entity(author)
    return {
        "result_exists": result is not None,
        "result_key": result.get("key") if result else None,
        "result_name": result.get("name") if result else None,
        "flipped": flip_name("Sm*, John") if "Sm*, John" else None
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
