import re
from typing import Any, Dict, List, Optional

def probe_01_basic_100_with_subfield_6():
    """O01: Author data parsed from field 100 with subfield 6 linkage to 880"""
    # Simulate MARC record with 100 and linked 880
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        from openlibrary.catalog.marc.marc_base import MarcBinary
        from io import BytesIO
    except ImportError:
        return None
    
    # Build minimal MARC binary with 100 and 880 fields
    # Leader + directory + 100 field + 880 field
    # Using simplified mock since full MARC construction is complex
    # Instead, test the function signature and behavior expectations
    # We'll check if read_author_person accepts tag parameter and handles 6 linkage
    import inspect
    sig = inspect.signature(read_author_person)
    params = list(sig.parameters.keys())
    # Check if tag parameter exists (required for 880 resolution)
    has_tag_param = 'tag' in params or len(params) > 1
    return {'has_tag_parameter': has_tag_param, 'param_count': len(params)}

def probe_02_700_field_parsing():
    """O01: Author data parsed from field 700 (repeatable)"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        # Check if function can handle 700 field context
        # Since we can't construct full MARC here, observe signature and known behavior
        import inspect
        sig = inspect.signature(read_author_person)
        # Function should be callable and not crash on basic input
        # We'll simulate what a 700 field parsing would require
        return {'function_exists': True, 'callable': callable(read_author_person)}
    except ImportError:
        return None

def probe_03_720_field_parsing():
    """O01: Author data parsed from field 720 (repeatable)"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        # Same as above - verify function exists and signature supports tag
        import inspect
        sig = inspect.signature(read_author_person)
        params = list(sig.parameters.keys())
        return {'function_exists': True, 'parameters': params}
    except ImportError:
        return None

def probe_04_name_construction_from_abc():
    """O01: name value constructed from subfields a,b,c with trimming and separator removal"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        # Check if name construction logic exists by examining current implementation
        # Look for patterns in current code that handle a,b,c subfields
        import inspect
        source = inspect.getsource(read_author_person)
        # Check for presence of subfield handling logic
        has_abc_handling = 'a' in source and 'b' in source and 'c' in source and 'get_subfield_values' in source
        return {'has_abc_logic': has_abc_handling}
    except (ImportError, OSError):
        return None

def probe_05_personal_name_from_subfield_a():
    """O01: personal_name value recorded when subfield a present, normalized"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_personal_name = 'personal_name' in source and 'a' in source
        return {'has_personal_name_logic': has_personal_name}
    except (ImportError, OSError):
        return None

def probe_06_birth_death_date_from_subfield_d():
    """O01: Subfield d parsed for birth/death years, trailing period removed"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_d_parsing = 'd' in source and ('birth_date' in source or 'death_date' in source)
        return {'has_d_parsing': has_d_parsing}
    except (ImportError, OSError):
        return None

def probe_07_entity_type_person_for_100_700_720():
    """O01: entity_type set to 'person' for 100, 700, 720 entries"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_entity_type = "'person'" in source or 'entity_type' in source
        return {'has_entity_type_person': has_entity_type}
    except (ImportError, OSError):
        return None

def probe_08_subfield_6_linkage_to_880():
    """O01: When subfield 6 present, used to resolve linkage to corresponding 880 field"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_subfield_6 = '6' in source and '880' in source and 'linkage' in source.lower()
        return {'has_subfield_6_linkage': has_subfield_6}
    except (ImportError, OSError):
        return None

def probe_09_alternate_names_array_in_output():
    """O01: alternate_names array included in author entry when alternate-script data found"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_alternate_names = 'alternate_names' in source or 'alternate' in source.lower()
        return {'has_alternate_names_array': has_alternate_names}
    except (ImportError, OSError):
        return None

def probe_10_no_duplicates_in_alternate_names():
    """O01: Multiple alternate-script names included without duplicates"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_duplicate_removal = 'remove_duplicates' in source or 'set(' in source or 'not in' in source
        return {'has_duplicate_removal': has_duplicate_removal}
    except (ImportError, OSError):
        return None

def probe_11_organizations_unaffected_110():
    """PRESERVE: Parsing of organizations (110) is unaffected"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        # Check if 110 handling exists separately or is excluded
        import inspect
        source = inspect.getsource(read_author_person)
        # 110 should not be handled by read_author_person (it's for persons only)
        handles_110 = '110' in source
        return {'handles_110': handles_110}
    except (ImportError, OSError):
        return None

def probe_12_events_unaffected_111():
    """PRESERVE: Parsing of events (111) is unaffected"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        handles_111 = '111' in source
        return {'handles_111': handles_111}
    except (ImportError, OSError):
        return None

def probe_13_name_from_list_function_exists():
    """New Interfaces: name_from_list function exists and has expected signature"""
    try:
        from openlibrary.catalog.marc.parse import name_from_list
        import inspect
        sig = inspect.signature(name_from_list)
        params = list(sig.parameters.keys())
        returns_str = sig.return_annotation == str or sig.return_annotation == 'str'
        return {
            'exists': True,
            'parameters': params,
            'returns_str': returns_str,
            'has_name_parts_param': 'name_parts' in params
        }
    except ImportError:
        return {'exists': False}

def probe_14_name_from_list_normalization():
    """O01: name_from_list normalizes by trimming whitespace and removing separators"""
    try:
        from openlibrary.catalog.marc.parse import name_from_list
        # Test with sample input if function exists
        test_input = ['Zhang', 'San', 'Jr.']
        result = name_from_list(test_input)
        # Check if result is string and contains expected normalization
        return {
            'result_type': type(result).__name__,
            'is_string': isinstance(result, str),
            'has_trimming': result == 'Zhang San Jr.'
        }
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def probe_15_read_author_person_signature_change():
    """O01: read_author_person adjusted to receive tag parameter with default '100'"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        sig = inspect.signature(read_author_person)
        params = list(sig.parameters.keys())
        # Check if first parameter has default '100' or if tag parameter exists
        has_tag_default = any(
            param.default == '100' or 
            (hasattr(param, 'default') and param.default == '100')
            for param in sig.parameters.values()
        )
        return {
            'parameters': params,
            'has_tag_default_100': has_tag_default,
            'signature': str(sig)
        }
    except ImportError:
        return {'exists': False}

def probe_16_alternate_names_included_in_output():
    """O01: Output author entry retains primary fields alongside alternate_names array"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        # Check if output structure includes both primary fields and alternate_names
        has_primary_fields = all(f in source for f in ['name', 'personal_name', 'birth_date', 'death_date', 'entity_type'])
        has_alternate_structure = 'alternate_names' in source and 'dict' in source
        return {
            'has_primary_fields': has_primary_fields,
            'has_alternate_structure': has_alternate_structure
        }
    except (ImportError, OSError):
        return None

def probe_17_empty_subfield_6_handling():
    """O01: Edge case - subfield 6 present but empty or malformed"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_error_handling = 'try' in source or 'except' in source or 'if' in source and '6' in source
        return {'has_error_handling_for_6': has_error_handling}
    except (ImportError, OSError):
        return None

def probe_18_multiple_880_linkages():
    """O01: Multiple alternate-script names from linked 880 fields all included"""
    try:
        from openlibrary.catalog.marc.parse import read_author_person
        import inspect
        source = inspect.getsource(read_author_person)
        has_multiple_handling = 'for' in source and '880' in source and 'loop' in source.lower()
        return {'has_multiple_880_handling': has_multiple_handling}
    except (ImportError, OSError):
        return None

def probe_19_name_from_list_separator_removal():
    """O01: name_from_list removes separators /,;:[] from each part"""
    try:
        from openlibrary.catalog.marc.parse import name_from_list
        test_input = ['Zhang, San/', 'Jr.:', '[III]']
        result = name_from_list(test_input)
        return {
            'input': test_input,
            'output': result,
            'contains_separators': any(c in result for c in '/,;:[]'),
            'clean_output': result.replace(' ', '') != ''.join(test_input).replace(' ', '')
        }
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}

def probe_20_trailing_period_removal():
    """O01: Trailing period removed from date values and name_from_list output"""
    try:
        from openlibrary.catalog.marc.parse import name_from_list
        test_input = ['Zhang San.']
        result = name_from_list(test_input)
        has_trailing_period = result.endswith('.')
        return {
            'input': test_input,
            'output': result,
            'trailing_period_removed': not has_trailing_period
        }
    except ImportError:
        return {'exists': False}
    except Exception as e:
        return {'error': str(e)}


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
