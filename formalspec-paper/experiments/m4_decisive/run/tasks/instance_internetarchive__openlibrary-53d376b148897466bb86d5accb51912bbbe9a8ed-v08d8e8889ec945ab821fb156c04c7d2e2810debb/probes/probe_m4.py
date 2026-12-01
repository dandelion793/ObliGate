import web
from openlibrary.catalog.add_book.load_book import find_entity, find_author, import_author, do_flip, pick_from_matches, remove_author_honorifics
from openlibrary.catalog.add_book.match_names import flip_name
from openlibrary.catalog.add_book.match import normalize
import datetime
import json
from typing import Any, Dict, List, Optional

def probe_01_name_with_dates_priority():
    """O01: Test that find_entity attempts name+dates first, then alternate_names+dates, then surname+dates"""
    # Setup mock site with authors having name, alternate_names, and surname patterns
    site = web.ctx.site
    # Clear existing authors
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with matching name+dates
    site.quicksave('/authors/OL1A', '/type/author', name='John Smith', birth_date='1920', death_date='1999')
    
    # Input with same name and dates
    author_input = {'name': 'John Smith', 'birth_date': '1920', 'death_date': '1999'}
    
    result = find_entity(author_input)
    return {'found': result is not None, 'key': result['key'] if result else None, 'name': result['name'] if result else None}

def probe_02_alternate_names_with_dates():
    """O01: Test match via alternate_names with exact birth/death year match"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with alternate_names and dates
    site.quicksave('/authors/OL1A', '/type/author', 
                   name='J. Smith', 
                   alternate_names=['John Smith', 'Jonathan Smith'], 
                   birth_date='1920', 
                   death_date='1999')
    
    # Input matches alternate_names and dates
    author_input = {'name': 'Not Matching', 'birth_date': '1920', 'death_date': '1999'}
    
    result = find_entity(author_input)
    return {'found': result is not None, 'key': result['key'] if result else None, 'alternate_names': result.get('alternate_names', []) if result else []}

def probe_03_surname_with_dates():
    """O01: Test match via surname with exact birth/death year match"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with surname and dates
    site.quicksave('/authors/OL1A', '/type/author', 
                   name='John Smith', 
                   birth_date='1920', 
                   death_date='1999')
    
    # Input has only surname and matching dates
    author_input = {'name': 'Smith', 'birth_date': '1920', 'death_date': '1999'}
    
    result = find_entity(author_input)
    return {'found': result is not None, 'key': result['key'] if result else None, 'name': result['name'] if result else None}

def probe_04_birth_or_death_missing_fallback():
    """O01: When either birth_date or death_date is absent, fall back to case-insensitive name matching"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with name only
    site.quicksave('/authors/OL1A', '/type/author', name='John Smith')
    
    # Input has name and birth_date only (no death_date)
    author_input = {'name': 'john smith', 'birth_date': '1920'}
    
    result = find_entity(author_input)
    return {'found': result is not None, 'key': result['key'] if result else None, 'name': result['name'] if result else None}

def probe_05_case_insensitive_matching():
    """O01: Different casings of the same name resolve to the same underlying author record"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with lowercase name
    site.quicksave('/authors/OL1A', '/type/author', name='john smith')
    
    # Test various casings
    inputs = ['John Smith', 'JOHN SMITH', 'john smith', 'John smith']
    results = []
    for name in inputs:
        result = find_entity({'name': name})
        results.append({'name': name, 'found': result is not None, 'key': result['key'] if result else None})
    
    return results

def probe_06_wildcard_matching():
    """O01: Inputs such as "John*" must return first candidate by numeric key ordering"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create multiple authors with names starting with John
    site.quicksave('/authors/OL1A', '/type/author', name='John Smith')
    site.quicksave('/authors/OL2A', '/type/author', name='Johnny Doe')
    site.quicksave('/authors/OL3A', '/type/author', name='Johnathan Brown')
    
    # Input with wildcard
    author_input = {'name': 'John*'}
    
    # Since find_author returns list, we need to see what find_entity does
    # But find_entity calls find_author which uses site.things with pattern
    # Mock the behavior by calling find_author directly
    matches = find_author('John*')
    
    return {
        'match_count': len(matches),
        'keys': [m['key'] for m in matches],
        'names': [m['name'] for m in matches] if matches else []
    }

def probe_07_alternate_names_dates_required():
    """O01: Match via alternate_names requires both birth_date and death_date to be present and match exactly"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with alternate_names and dates
    site.quicksave('/authors/OL1A', '/type/author', 
                   name='J. Smith', 
                   alternate_names=['John Smith'], 
                   birth_date='1920', 
                   death_date='1999')
    
    # Input has alternate_names match but missing death_date
    author_input_missing_death = {'name': 'Not Matching', 'birth_date': '1920'}
    
    # Input has alternate_names match but wrong death_date
    author_input_wrong_death = {'name': 'Not Matching', 'birth_date': '1920', 'death_date': '2000'}
    
    result1 = find_entity(author_input_missing_death)
    result2 = find_entity(author_input_wrong_death)
    
    return {
        'missing_death_found': result1 is not None,
        'wrong_death_found': result2 is not None,
        'both_dates_required': not result1 and not result2
    }

def probe_08_surname_dates_required():
    """O01: Match via surname requires both birth_date and death_date to be present and match exactly"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with surname and dates
    site.quicksave('/authors/OL1A', '/type/author', 
                   name='John Smith', 
                   birth_date='1920', 
                   death_date='1999')
    
    # Input has surname but missing birth_date
    author_input_missing_birth = {'name': 'Smith', 'death_date': '1999'}
    
    # Input has surname but wrong birth_date
    author_input_wrong_birth = {'name': 'Smith', 'birth_date': '1921', 'death_date': '1999'}
    
    result1 = find_entity(author_input_missing_birth)
    result2 = find_entity(author_input_wrong_birth)
    
    return {
        'missing_birth_found': result1 is not None,
        'wrong_birth_found': result2 is not None,
        'both_dates_required': not result1 and not result2
    }

def probe_09_comma_name_flipping():
    """O01: Inputs where name contains a comma are evaluated with flipped name order"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with flipped name
    site.quicksave('/authors/OL1A', '/type/author', name='John Smith')
    
    # Input with comma (should be flipped to 'John Smith')
    author_input = {'name': 'Smith, John'}
    
    result = find_entity(author_input)
    return {'found': result is not None, 'key': result['key'] if result else None, 'input_name': author_input['name'], 'flipped_name': flip_name(author_input['name'])}

def probe_10_year_comparison_only():
    """O01: Year comparison for birth_date and death_date considers only the year component"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author with full date strings
    site.quicksave('/authors/OL1A', '/type/author', 
                   name='John Smith', 
                   birth_date='1920-05-15', 
                   death_date='1999-12-01')
    
    # Input with same years but different months/days
    author_input = {'name': 'John Smith', 'birth_date': '1920-01-01', 'death_date': '1999-06-15'}
    
    result = find_entity(author_input)
    return {'found': result is not None, 'key': result['key'] if result else None, 'years_match': result is not None}

def probe_11_find_author_returns_list():
    """O01: find_author must accept author import dict and return list of candidate author records"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create some authors
    site.quicksave('/authors/OL1A', '/type/author', name='John Smith')
    site.quicksave('/authors/OL2A', '/type/author', name='Jane Doe')
    
    # Call find_author with name string
    matches = find_author('John Smith')
    
    return {
        'count': len(matches),
        'keys': [m['key'] for m in matches],
        'names': [m['name'] for m in matches]
    }

def probe_12_find_entity_delegates():
    """O01: find_entity must delegate to find_author and return either existing record or None"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Create author
    site.quicksave('/authors/OL1A', '/type/author', name='John Smith')
    
    # Input that should match
    author_input = {'name': 'John Smith'}
    
    result = find_entity(author_input)
    
    # Check it's either None or a dict with key
    if result is None:
        return {'result': None}
    else:
        return {'result_type': type(result).__name__, 'has_key': 'key' in result, 'key': result['key']}

def probe_13_regex_ilike_exists():
    """PRESERVE: regex_ilike function exists and can be imported (new interface)"""
    try:
        from openlibrary.mocks.mock_infobase import regex_ilike
        return {'exists': True, 'callable': callable(regex_ilike)}
    except ImportError:
        return {'exists': False}

def probe_14_import_author_preserves_fields():
    """PRESERVE: import_author preserves input fields when no match found"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Input with various fields
    author_input = {
        'name': 'New Author',
        'birth_date': '1980',
        'death_date': '2020',
        'title': 'Dr.'
    }
    
    result = import_author(author_input)
    
    return {
        'has_name': 'name' in result,
        'has_birth_date': 'birth_date' in result,
        'has_death_date': 'death_date' in result,
        'has_title': 'title' in result,
        'name_value': result.get('name'),
        'birth_date_value': result.get('birth_date'),
        'death_date_value': result.get('death_date')
    }

def probe_15_do_flip_comma_handling():
    """PRESERVE: do_flip handles comma-separated names correctly"""
    # Test the flip_name utility
    name1 = 'Smith, John'
    name2 = 'Doe, Jane Mary'
    
    flipped1 = flip_name(name1)
    flipped2 = flip_name(name2)
    
    return {
        'smith_john_flipped': flipped1,
        'doe_jane_flipped': flipped2,
        'smith_john_roundtrip': flip_name(flipped1) == name1 if flipped1 else False
    }

def probe_16_pick_from_matches_date_filtering():
    """PRESERVE: pick_from_matches filters by birth/death dates when present"""
    # Create mock author objects
    author1 = {'key': '/authors/OL1A', 'name': 'John Smith', 'birth_date': '1920', 'death_date': '1999'}
    author2 = {'key': '/authors/OL2A', 'name': 'Jane Doe', 'birth_date': '1930', 'death_date': '2010'}
    author3 = {'key': '/authors/OL3A', 'name': 'Bob Johnson'}  # no dates
    
    # Input with dates
    input_with_dates = {'birth_date': '1920', 'death_date': '1999'}
    
    # Simulate the filtering logic
    maybe = [m for m in [author1, author2, author3] if 'birth_date' in m and 'death_date' in m]
    
    return {
        'filtered_count': len(maybe),
        'filtered_keys': [m['key'] for m in maybe],
        'input_has_dates': 'birth_date' in input_with_dates and 'death_date' in input_with_dates
    }

def probe_17_remove_author_honorifics():
    """PRESERVE: remove_author_honorifics removes honorifics from name"""
    # Test with various honorifics
    test_cases = [
        {'name': 'Dr. John Smith', 'expected_start': 'John Smith'},
        {'name': 'Mr. Jane Doe', 'expected_start': 'Jane Doe'},
        {'name': 'Dr. Seuss', 'expected_start': 'Dr. Seuss'},  # exception
    ]
    
    results = []
    for case in test_cases:
        author = {'name': case['name']}
        result = remove_author_honorifics(author.copy())
        results.append({
            'input': case['name'],
            'output_name': result['name'],
            'starts_with_expected': result['name'].startswith(case['expected_start'])
        })
    
    return results

def probe_18_author_dates_match_utility():
    """PRESERVE: author_dates_match utility function behavior"""
    try:
        from openlibrary.catalog.add_book.load_book import author_dates_match
        # Test cases for author_dates_match
        author1 = {'birth_date': '1920', 'death_date': '1999'}
        author2 = {'birth_date': '1920-05-15', 'death_date': '1999-12-01'}
        author3 = {'birth_date': '1921', 'death_date': '1999'}
        
        match1 = author_dates_match(author1, author2)
        match2 = author_dates_match(author1, author3)
        
        return {
            'same_years_match': match1,
            'different_years_no_match': not match2,
            'function_exists': True
        }
    except ImportError:
        return {'function_exists': False}

def probe_19_update_work_with_rec_data_dict_access():
    """PRESERVE: update_work_with_rec_data uses dictionary access a.get("key")"""
    # This is structural - check if the function exists and has the pattern
    try:
        from openlibrary.catalog.add_book import update_work_with_rec_data
        # We can't easily inspect the source here, but we can check if function exists
        return {'function_exists': callable(update_work_with_rec_data)}
    except ImportError:
        return {'function_exists': False}

def probe_20_new_author_candidate_preservation():
    """O01: When no match found, new author candidate preserves input fields unchanged"""
    site = web.ctx.site
    keys = [k for k in site.docs if k.startswith('/authors/')]
    for k in keys:
        del site.docs[k]
    
    # Input with various fields
    author_input = {
        'name': 'Unknown Author*',
        'birth_date': '1950',
        'death_date': '2020',
        'personal_name': 'U. Author'
    }
    
    result = find_entity(author_input)
    
    # Since no match, should return new candidate preserving fields
    return {
        'has_name': 'name' in result,
        'has_birth_date': 'birth_date' in result,
        'has_death_date': 'death_date' in result,
        'has_personal_name': 'personal_name' in result,
        'name_unchanged': result.get('name') == author_input['name'],
        'birth_date_unchanged': result.get('birth_date') == author_input['birth_date'],
        'death_date_unchanged': result.get('death_date') == author_input['death_date']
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
