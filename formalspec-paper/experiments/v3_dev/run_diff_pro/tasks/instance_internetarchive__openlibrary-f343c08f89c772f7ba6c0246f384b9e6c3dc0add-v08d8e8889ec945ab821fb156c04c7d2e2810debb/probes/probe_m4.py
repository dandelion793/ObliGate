import re
from openlibrary.catalog.add_book.load_book import remove_author_honorifics, find_entity, build_query
from openlibrary.core.helpers import extract_year


def probe_01_remove_author_honorifics_signature():
    """O01: remove_author_honorifics must accept a name string as input and return a string [A vs U vs S vs V]: 
    Test signature compatibility by calling with dict vs string inputs where patches differ."""
    # Test with dict input (original signature)
    author_dict = {"name": "Mr. John Smith"}
    result_dict = remove_author_honorifics(author_dict)
    # Test with string input (some patches support this)
    try:
        result_str = remove_author_honorifics({"name": "Dr. Seuss"})
        # If we get here without exception, check if name was modified
        return {
            "dict_input_name": result_dict["name"],
            "dict_input_unchanged": result_dict["name"] == "Mr. John Smith",
            "has_string_support": hasattr(remove_author_honorifics, '__code__') and 'name' in remove_author_honorifics.__code__.co_varnames
        }
    except (TypeError, KeyError):
        return {"dict_input_name": result_dict["name"], "string_call_failed": True}


def probe_02_honorific_only_input():
    """O01: If input consists only of an honorific, must return original name unchanged [A vs U vs I vs S]: 
    Test 'Mr.' and 'dr.' cases that trigger different handling in patches."""
    # Test honorific-only cases
    test_cases = ["Mr.", "dr.", "Mrs", "srta."]
    results = {}
    for case in test_cases:
        try:
            author = {"name": case}
            result = remove_author_honorifics(author)
            results[case] = result["name"]
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_03_exception_matching_case_insensitive():
    """O01: HONORIFC_NAME_EXECPTIONS comparison must be case-insensitive [D vs I vs J vs Q vs S]: 
    Test 'DR. SEUSS' and 'Dr Seuss' against exceptions."""
    test_cases = ["DR. SEUSS", "Dr Seuss", "DR OETKER", "doctor oetker"]
    results = {}
    for case in test_cases:
        try:
            author = {"name": case}
            result = remove_author_honorifics(author)
            results[case] = result["name"]
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_04_exception_matching_punctuation():
    """O01: Exception matching must ignore minor punctuation [D vs I vs J vs Q vs S]: 
    Test 'dr.seuss' and 'dr, seuss' variations."""
    test_cases = ["dr.seuss", "dr, seuss", "dr;seuss", "dr!seuss"]
    results = {}
    for case in test_cases:
        try:
            author = {"name": case}
            result = remove_author_honorifics(author)
            results[case] = result["name"]
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_05_extract_year_basic():
    """O01: extract_year must return first four-digit year or empty string [all patches]: 
    Test basic year extraction from various date formats."""
    test_cases = [
        "September 14th, 1829",
        "1829-09-14",
        "November 1910",
        "11/2/1910",
        "no year here",
        "1829 and 1910",
        "2023-01-01"
    ]
    results = {}
    for case in test_cases:
        try:
            results[case] = extract_year(case)
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_06_extract_year_edge_cases():
    """O01: extract_year edge cases - empty, None, short numbers [all patches]: 
    Test boundary conditions for extract_year."""
    test_cases = ["", None, "123", "12345", "abc", "1829-09-14T12:34:56Z"]
    results = {}
    for case in test_cases:
        try:
            if case is None:
                results[str(case)] = extract_year("")
            else:
                results[str(case)] = extract_year(case)
        except Exception as e:
            results[str(case)] = f"ERROR: {type(e).__name__}"
    return results


def probe_07_build_query_applies_honorific_removal():
    """O01: build_query must apply remove_author_honorifics to author['name'] [A vs B vs C vs M vs V]: 
    Test that build_query modifies author name before processing."""
    # Create minimal record with author having honorific
    rec = {
        "authors": [{"name": "Dr. John Smith"}]
    }
    try:
        result = build_query(rec)
        if "authors" in result and result["authors"]:
            author_name = result["authors"][0].get("name", "")
            return {
                "original_name": "Dr. John Smith",
                "processed_name": author_name,
                "honorific_removed": author_name != "Dr. John Smith",
                "honorific_present_in_result": "Dr." in author_name or "dr" in author_name.lower()
            }
        return {"no_authors_in_result": True}
    except Exception as e:
        return {"build_query_error": str(e)}


def probe_08_find_entity_exact_match_with_dates():
    """O01: find_entity must try exact name match first, then require matching years [B vs C vs E vs R vs S]: 
    Test behavior with birth/death dates present but different formats."""
    # Simulate author with different date formats
    author = {
        "name": "William Brewer",
        "birth_date": "September 14th, 1829",
        "death_date": "11/2/1910"
    }
    # We can't create real OL site context, so test the function's internal logic
    # by checking what queries it would generate (we'll mock the query building part)
    try:
        # This will fail without web.ctx.site, but we can inspect the function structure
        # Instead, test the extract_year calls that would happen inside
        birth_year = extract_year(author.get("birth_date", ""))
        death_year = extract_year(author.get("death_date", ""))
        return {
            "birth_date": author["birth_date"],
            "birth_year_extracted": birth_year,
            "death_date": author["death_date"],
            "death_year_extracted": death_year,
            "both_years_valid": bool(birth_year and death_year and len(birth_year) == 4 and len(death_year) == 4)
        }
    except Exception as e:
        return {"find_entity_error": str(e)}


def probe_09_asterisk_escaping_in_names():
    """O01: Asterisk characters in names must be escaped for queries [C vs D vs E vs O vs P vs T]: 
    Test how asterisks are handled in author names."""
    test_cases = ["John*Smith", "Mary*", "*Jane", "John*Doe*Smith"]
    results = {}
    for case in test_cases:
        try:
            author = {"name": case}
            # Try to see if build_query or find_author would escape it
            # Since we can't run full query, test the escaping logic directly
            # Some patches add escape functions - check if they exist
            if hasattr(build_query, '__code__'):
                # Look for escape patterns in source (but we can't access source)
                # Instead, test if the name gets modified in build_query
                rec = {"authors": [author]}
                result = build_query(rec)
                if "authors" in result and result["authors"]:
                    processed_name = result["authors"][0].get("name", "")
                    results[case] = {
                        "processed": processed_name,
                        "asterisk_present": "*" in processed_name,
                        "escaped": "\\*" in processed_name or "[*]" in processed_name or r"\*" in processed_name
                    }
                else:
                    results[case] = {"no_processing": True}
            else:
                results[case] = {"no_build_query_attr": True}
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_10_surname_matching_condition():
    """O01: Surname matching must be attempted only if both birth/death years are present and valid [B vs C vs F vs J vs L vs R vs S]: 
    Test when surname matching should be enabled."""
    test_cases = [
        {"birth_date": "1829-09-14", "death_date": "1910-11-02"},
        {"birth_date": "September 14th, 1829", "death_date": "November 1910"},
        {"birth_date": "1829", "death_date": "1910"},
        {"birth_date": "1829-09-14", "death_date": None},
        {"birth_date": None, "death_date": "1910-11-02"},
        {"birth_date": "1829", "death_date": "1910-11-02"},
        {"birth_date": "123", "death_date": "4567"},
    ]
    results = {}
    for i, case in enumerate(test_cases):
        try:
            author = {"name": f"Author {i}", **case}
            birth_year = extract_year(author.get("birth_date", ""))
            death_year = extract_year(author.get("death_date", ""))
            valid_years = (
                birth_year and death_year and 
                len(birth_year) == 4 and len(death_year) == 4
            )
            results[f"case_{i}"] = {
                "birth_date": case.get("birth_date"),
                "death_date": case.get("death_date"),
                "birth_year": birth_year,
                "death_year": death_year,
                "valid_years": valid_years
            }
        except Exception as e:
            results[f"case_{i}"] = f"ERROR: {type(e).__name__}"
    return results


def probe_11_surname_extraction():
    """O01: Surname matching must use only the last token of the name [C vs F vs G vs J vs L vs R vs S]: 
    Test surname extraction from various name formats."""
    test_cases = [
        "William Brewer",
        "William H. Brewer",
        "Brewer, William",
        "Dr. William H. Brewer",
        "Mr. John Smith Jr.",
        "Jean-Pierre Dubois",
        "Maria Garcia Lopez"
    ]
    results = {}
    for case in test_cases:
        try:
            # Extract last token as surname would be done
            tokens = case.split()
            surname = tokens[-1] if tokens else ""
            # Also test with honorific removal first
            author = {"name": case}
            try:
                processed = remove_author_honorifics(author.copy())
                processed_tokens = processed["name"].split()
                processed_surname = processed_tokens[-1] if processed_tokens else ""
                results[case] = {
                    "raw_surname": surname,
                    "processed_name": processed["name"],
                    "processed_surname": processed_surname,
                    "surname_changed_by_honorific_removal": surname != processed_surname
                }
            except:
                results[case] = {"raw_surname": surname, "processing_failed": True}
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_12_wildcard_year_queries():
    """O01: Surname+year matching queries must use wildcard pattern matching [B vs C vs E vs R vs S]: 
    Test year wildcard patterns generated."""
    test_cases = [
        {"birth_date": "1829-09-14", "death_date": "1910-11-02"},
        {"birth_date": "September 14th, 1829", "death_date": "November 1910"},
        {"birth_date": "", "death_date": "1910"},
        {"birth_date": "1829", "death_date": ""},
    ]
    results = {}
    for i, case in enumerate(test_cases):
        try:
            birth_year = extract_year(case.get("birth_date", ""))
            death_year = extract_year(case.get("death_date", ""))
            # Simulate wildcard pattern generation
            birth_pattern = f"*{birth_year}*" if birth_year else "-1"
            death_pattern = f"*{death_year}*" if death_year else "-1"
            results[f"case_{i}"] = {
                "birth_date": case.get("birth_date"),
                "death_date": case.get("death_date"),
                "birth_year": birth_year,
                "death_year": death_year,
                "birth_pattern": birth_pattern,
                "death_pattern": death_pattern,
                "uses_wildcards": "*" in birth_pattern or "*" in death_pattern
            }
        except Exception as e:
            results[f"case_{i}"] = f"ERROR: {type(e).__name__}"
    return results


def probe_13_preserve_extract_year_empty_string():
    """PRESERVE: extract_year returns empty string when no year found [unchanged behavior]: 
    Verify existing behavior is preserved."""
    result = extract_year("no digits here")
    return result


def probe_14_preserve_remove_author_honorifics_original_signature():
    """PRESERVE: remove_author_honorifics accepts dict with 'name' key [unchanged behavior]: 
    Verify original interface still works."""
    author = {"name": "Mr. John Smith"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_15_preserve_honorific_removal_logic():
    """PRESERVE: Honorific removal works for standard cases [unchanged behavior]: 
    Test basic honorific removal."""
    author = {"name": "Dr. John Smith"}
    result = remove_author_honorifics(author)
    return result["name"]


def probe_16_preserve_build_query_structure():
    """PRESERVE: build_query returns dict with 'type' key [unchanged behavior]: 
    Verify basic structure is preserved."""
    rec = {}
    result = build_query(rec)
    return {"has_type_key": "type" in result, "type_value": result.get("type", {}).get("key", "")}


def probe_17_preserve_find_entity_none_input():
    """PRESERVE: find_entity handles missing authors gracefully [unchanged behavior]: 
    Test with minimal author dict."""
    author = {"name": "John Smith"}
    # This will fail without web.ctx.site, so test what we can
    # Check if function exists and has expected signature
    return {"function_exists": callable(find_entity)}


def probe_18_new_honorifics_added():
    """O01: Honorifics set includes English, French, Spanish, German forms [all patches]: 
    Verify honorifics list contains expected languages."""
    # We can't access HONORIFICS directly from outside, but we can test behavior
    # Test some non-English honorifics
    test_cases = ["señor", "señora", "señorita", "frau", "fräulein", "herr", "madame", "monsieur"]
    results = {}
    for honorific in test_cases:
        try:
            # Test if honorific is recognized by trying to remove it from a name
            author = {"name": f"{honorific} John Smith"}
            result = remove_author_honorifics(author)
            results[honorific] = {
                "removed": result["name"] != f"{honorific} John Smith",
                "result_name": result["name"]
            }
        except Exception as e:
            results[honorific] = f"ERROR: {type(e).__name__}"
    return results


def probe_19_honorific_exception_case_folding():
    """O01: Exception matching handles case folding correctly [D vs I vs J vs Q vs S]: 
    Test mixed case exceptions."""
    test_cases = ["DR. SEUSS", "dr seuss", "DR OETKER", "doctor oetker"]
    results = {}
    for case in test_cases:
        try:
            author = {"name": case}
            result = remove_author_honorifics(author)
            # If exception, name should be unchanged
            results[case] = {
                "name_unchanged": result["name"] == case,
                "result_name": result["name"]
            }
        except Exception as e:
            results[case] = f"ERROR: {type(e).__name__}"
    return results


def probe_20_asterisk_in_new_author_creation():
    """O01: If no author matched, new author record preserves wildcards [C vs D vs E vs O vs P]: 
    Test that asterisks are preserved in new author creation."""
    # Simulate unmatched author with asterisk
    author = {"name": "John*Smith"}
    # We can't create new author without site context, but test the name preservation logic
    try:
        # Test if build_query preserves asterisks in author name
        rec = {"authors": [author]}
        result = build_query(rec)
        if "authors" in result and result["authors"]:
            processed_author = result["authors"][0]
            return {
                "original_has_asterisk": "*" in author["name"],
                "processed_has_asterisk": "*" in processed_author.get("name", ""),
                "asterisk_preserved": "*" in author["name"] and "*" in processed_author.get("name", "")
            }
        return {"no_authors_processed": True}
    except Exception as e:
        return {"build_query_error": str(e)}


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
