"""
PROBES for the WikidataEntity.get_statement_values change request.

These probes observe behavior differences between patches without asserting.
Each probe exercises a concrete scenario and returns observed values.
"""

def probe_01_method_exists():
    """O01: get_statement_values method is available on WikidataEntity."""
    from openlibrary.core.wikidata import WikidataEntity
    return hasattr(WikidataEntity, 'get_statement_values')

def probe_02_signature_correct():
    """O01: get_statement_values has correct signature (property_id: str) -> list[str]."""
    from openlibrary.core.wikidata import WikidataEntity
    import inspect
    sig = inspect.signature(WikidataEntity.get_statement_values)
    params = list(sig.parameters.keys())
    return_type = sig.return_annotation
    return {
        'params': params,
        'return_type': str(return_type),
        'has_property_id': len(params) == 1 and params[0] == 'property_id'
    }

def probe_03_empty_when_missing_property():
    """O03: get_statement_values returns empty list when property is absent."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Create entity with empty statements dict
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_empty_when_no_statements_for_property():
    """O03: get_statement_values returns empty list when property exists but has no statements."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Create entity with property mapping to empty list
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": []},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_returns_list_of_strings():
    """O02: get_statement_values returns list of strings (not other types)."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Create entity with one valid statement
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": {"content": "test"}}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return {
            'result': result,
            'types': [type(x).__name__ for x in result],
            'is_list_of_strings': isinstance(result, list) and all(isinstance(x, str) for x in result)
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_preserves_order():
    """PRESERVE: get_statement_values preserves original order of statements."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Create entity with statements in specific order
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [
            {"value": {"content": "first"}},
            {"value": {"content": "second"}},
            {"value": {"content": "third"}}
        ]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_skips_missing_value_key():
    """O02 [B vs C vs D vs G vs H vs M vs O vs T vs V]: handles missing 'value' key."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement without 'value' key
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_skips_missing_content_key():
    """O02 [B vs C vs D vs G vs H vs M vs O vs T vs V]: handles missing 'content' key."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with 'value' but no 'content'
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": {}}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_skips_non_string_content():
    """O02 [B vs C vs D vs G vs H vs M vs O vs T vs V]: handles non-string content."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with non-string content
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": {"content": 123}}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_skips_empty_string_content():
    """O02 [B vs C vs D vs G vs H vs M vs O vs T vs V]: handles empty string content."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with empty string content
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": {"content": ""}}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_handles_none_content():
    """O02 [B vs C vs D vs G vs H vs M vs O vs T vs V]: handles None content."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with None content
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": {"content": None}}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_handles_nested_structure_C_J_L_N_R():
    """O02 [C vs J vs L vs N vs R]: handles mainsnak->datavalue->value->content structure."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with nested structure: mainsnak -> datavalue -> value -> content
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{
            "mainsnak": {
                "datavalue": {
                    "value": {"content": "nested_value"}
                }
            }
        }]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_handles_mainsnak_value_structure_E_P():
    """O02 [E vs P]: handles mainsnak->value->content structure."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with structure: mainsnak -> value -> content
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{
            "mainsnak": {
                "value": {"content": "mainsnak_value"}
            }
        }]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_handles_direct_value_structure_Q_S_U():
    """O02 [Q vs S vs U]: handles direct value->content structure."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with direct structure: value -> content
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": {"content": "direct_value"}}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_handles_dict_vs_list_statements_B():
    """O04 [B]: handles statements that are dicts (not just lists)."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement where statements[P123] is a dict, not list
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": {"value": {"content": "dict_value"}}},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_handles_external_id_structure_F():
    """O02 [F]: handles external-id specific structure with content->value."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with external-id structure: value->entityType=='external-id'->content->value
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{
            "mainsnak": {
                "value": {
                    "entityType": "external-id",
                    "content": {"value": "external_id_value"}
                }
            }
        }]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_handles_try_except_safety_J_K_S_V():
    """O02 [J vs K vs S vs V]: uses try/except for safety."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Statement with deeply nested invalid structure that should trigger exception handling
    entity = WikidataEntity(
        id="Q1",
        type="item",
        labels={},
        descriptions={},
        aliases={},
        statements={"P123": [{"value": None}]},
        sitelinks={},
        _updated=datetime.now()
    )
    try:
        result = entity.get_statement_values("P123")
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_statements_type_annotation_O_T():
    """O04 [O vs T]: statements field type annotation changed to list[dict]."""
    from openlibrary.core.wikidata import WikidataEntity
    import typing
    # Check if statements field has list[dict] annotation
    annotations = getattr(WikidataEntity, '__annotations__', {})
    statements_type = annotations.get('statements', 'unknown')
    return str(statements_type)

def probe_19_statements_type_annotation_F_H():
    """O04 [F vs H]: statements field type annotation changed to list."""
    from openlibrary.core.wikidata import WikidataEntity
    import typing
    # Check if statements field has list annotation
    annotations = getattr(WikidataEntity, '__annotations__', {})
    statements_type = annotations.get('statements', 'unknown')
    return str(statements_type)

def probe_20_handles_max_limit_I():
    """O02 [I]: handles MAX_STATEMENT_VALUES limit."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    # Check if MAX_STATEMENT_VALUES is defined
    try:
        from openlibrary.core.wikidata import MAX_STATEMENT_VALUES
        return MAX_STATEMENT_VALUES
    except ImportError:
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
