"""
PROBES for TOMLKit structural conversion feature.

These probes observe behavior differences between candidate patches for the
bidirectional conversion between standard tables, inline tables, and dotted keys.
Each probe exercises a concrete scenario through the public API and returns
observable state (values, object attributes, or captured output).
"""

def probe_01_import_conversion_functions():
    """PRESERVE: All conversion functions must be importable from tomlkit top-level package.
    
    Checks that the four conversion functions are available at the package level
    as specified in the change request. This is required for all patches that
    implement the feature correctly.
    """
    try:
        from tomlkit import to_inline_table, to_standard_table, to_dotted_keys, to_super_table
        return [True] * 4
    except ImportError as e:
        return str(e)


def probe_02_import_conversion_error():
    """PRESERVE: ConversionError must be importable from tomlkit.exceptions.
    
    Verifies that ConversionError is available in the exceptions module as required
    by the change request specification.
    """
    try:
        from tomlkit.exceptions import ConversionError
        return True
    except ImportError:
        return False


def probe_03_roundtrip_integrity():
    """O03: Results satisfy parse(dumps(doc)) round-trip integrity.
    
    Tests that after conversion, the document can be parsed and dumped without loss.
    This is a fundamental requirement for all conversion functions.
    """
    try:
        from tomlkit import parse, dumps, to_inline_table
        doc = parse("[table]\nkey = 'value'\n")
        to_inline_table("table", doc)
        # Check round-trip: parse(dumps(doc)) should equal original doc structure
        dumped = dumps(doc)
        re_parsed = parse(dumped)
        # Return observable characteristics rather than comparing objects directly
        return {
            "original_has_table": len([k for k in doc.keys() if hasattr(doc[k], '_value')]) > 0,
            "dumped_contains_inline": " = {" in dumped,
            "re_parsed_has_same_keys": list(re_parsed.keys()) == list(doc.keys())
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_04_to_inline_table_noop():
    """O04: to_inline_table is no-op if already InlineTable.
    
    Tests that calling to_inline_table on an already-inline table returns the same document
    without modification. This behavior should be consistent across patches.
    """
    try:
        from tomlkit import parse, dumps, to_inline_table
        doc = parse("table = {key = 'value'}\n")
        original_dump = dumps(doc)
        result = to_inline_table("table", doc)
        # Check identity and content
        return {
            "is_same_object": result is doc,
            "content_unchanged": dumps(doc) == original_dump
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_05_to_standard_table_header_comment():
    """O05: to_standard_table moves InlineTable key's comment to Table header's comment.
    
    Tests whether comments from inline table assignments are properly migrated to
    the table header when converting to standard table form.
    """
    try:
        from tomlkit import parse, dumps, to_standard_table
        # Parse with comment before inline table
        doc = parse("# comment before\na = {b = 1}\n")
        to_standard_table("a", doc)
        dumped = dumps(doc)
        # Check if comment appears before [a] header
        return {
            "has_header_comment": "# comment before" in dumped and "[a]" in dumped,
            "comment_position": dumped.find("# comment before") < dumped.find("[a]")
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_06_to_dotted_keys_max_depth():
    """O06: to_dotted_keys max_depth limits flattening depth.
    
    Tests that max_depth=1 only flattens immediate children, not nested sub-tables.
    Different patches may handle max_depth differently (None vs 0 vs 1 semantics).
    """
    try:
        from tomlkit import parse, dumps, to_dotted_keys
        doc = parse("[a]\nb = 1\n[a.c]\nd = 2\n")
        # Convert with max_depth=1 should only flatten 'a' but not 'a.c'
        to_dotted_keys("a", doc, max_depth=1)
        dumped = dumps(doc)
        # Should have a.b = 1 but not a.c.d = 2 (since c is a sub-table)
        return {
            "has_a_b": "a.b = 1" in dumped,
            "has_a_c_d": "a.c.d = 2" in dumped,
            "max_depth_effective": "a.b = 1" in dumped and "a.c.d = 2" not in dumped
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_07_to_super_table_comment_migration():
    """O07: to_super_table moves standalone Comment before first match to Table header.
    
    Tests whether comments immediately preceding dotted keys are properly migrated
    to the new table header when grouping into a super table.
    """
    try:
        from tomlkit import parse, dumps, to_super_table
        doc = parse("# comment before\na.b = 1\na.c = 2\n")
        to_super_table("a", doc)
        dumped = dumps(doc)
        return {
            "has_header_comment": "# comment before" in dumped and "[a]" in dumped,
            "comment_before_header": dumped.find("# comment before") < dumped.find("[a]")
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_08_conversion_error_key_path_attribute():
    """O08: ConversionError carries key_path attribute set to requested dotted key path.
    
    Tests that when ConversionError is raised, it has the key_path attribute
    containing the exact string passed to the conversion function.
    """
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("a = 1\n")
        to_inline_table("nonexistent", doc)
        return "no_error"
    except Exception as e:
        if hasattr(e, 'key_path'):
            return e.key_path
        else:
            return "no_key_path_attr"


def probe_09_nonexistent_key_error():
    """O09: Nonexistent keys in key_path raise ConversionError.
    
    Tests that accessing a non-existent key path raises ConversionError rather
    than KeyError or other exception types.
    """
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("[a]\nb = 1\n")
        to_inline_table("a.nonexistent", doc)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_10_non_table_intermediate_error():
    """O10: Non-table intermediates in key_path raise ConversionError.
    
    Tests that when a key path contains a non-table value in the middle (e.g., "a.b.c"
    where "a" is a string), ConversionError is raised with appropriate message.
    """
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("a = 'string'\n")
        to_inline_table("a.b", doc)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_11_to_dotted_keys_table_header_comment():
    """O11: to_dotted_keys moves Table header's comment to standalone Comment before first dotted key.
    
    Tests that when converting a standard table to dotted keys, the table header
    comment becomes a standalone comment before the first dotted assignment.
    """
    try:
        from tomlkit import parse, dumps, to_dotted_keys
        doc = parse("# table comment\n[a]\nb = 1\n")
        to_dotted_keys("a", doc)
        dumped = dumps(doc)
        return {
            "has_standalone_comment": "# table comment" in dumped,
            "comment_before_first_key": "# table comment" in dumped and "a.b = 1" in dumped,
            "comment_position": dumped.find("# table comment") < dumped.find("a.b = 1")
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_12_to_inline_table_recursive():
    """O12: Nested sub-Tables are recursively converted to nested InlineTables.
    
    Tests that when converting a table with nested sub-tables, the nested tables
    are also converted to inline format.
    """
    try:
        from tomlkit import parse, dumps, to_inline_table
        doc = parse("[a]\nb = 1\n[a.c]\nd = 2\n")
        to_inline_table("a", doc)
        dumped = dumps(doc)
        # Should convert both a and a.c to inline format
        return {
            "a_is_inline": "a = {" in dumped,
            "a_c_is_inline": "a.c = {" in dumped or "c = {" in dumped,
            "nested_converted": "a = {" in dumped and ("a.c = {" in dumped or "c = {" in dumped)
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_13_to_standard_table_recursive():
    """O13: Nested InlineTables are recursively converted to nested Tables.
    
    Tests that when converting an inline table with nested inline tables, the
    nested inline tables are converted to standard table format.
    """
    try:
        from tomlkit import parse, dumps, to_standard_table
        doc = parse("a = {b = 1, c = {d = 2}}\n")
        to_standard_table("a", doc)
        dumped = dumps(doc)
        return {
            "a_is_standard": "[a]" in dumped,
            "a_c_is_standard": "[a.c]" in dumped,
            "nested_converted": "[a]" in dumped and "[a.c]" in dumped
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_14_to_super_table_no_matches():
    """O14: to_super_table raises ConversionError if no matching entries found.
    
    Tests that when to_super_table is called with a prefix that doesn't match
    any dotted keys, it raises ConversionError rather than silently succeeding.
    """
    try:
        from tomlkit import parse, to_super_table
        doc = parse("a = 1\n")
        to_super_table("nonexistent", doc)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_15_to_inline_table_aot_restriction():
    """O15: to_inline_table raises ConversionError if any descendant is an AoT.
    
    Tests that converting a table containing an Array of Tables raises ConversionError.
    """
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("[a]\n[[a.b]]\nc = 1\n")
        to_inline_table("a", doc)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_16_function_return_same_document():
    """O16: All conversion functions mutate doc in place and return the same document instance.
    
    Tests that the returned object is identical to the input document object.
    """
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("[a]\nb = 1\n")
        result = to_inline_table("a", doc)
        return {
            "is_same_object": result is doc,
            "same_id": id(result) == id(doc)
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_17_to_dotted_keys_none_max_depth():
    """O17: to_dotted_keys max_depth=None means unlimited flattening.
    
    Tests that when max_depth=None, nested structures are fully flattened.
    Some patches might treat None differently than intended.
    """
    try:
        from tomlkit import parse, dumps, to_dotted_keys
        doc = parse("[a]\nb = 1\n[a.c]\nd = 2\n[a.c.e]\nf = 3\n")
        to_dotted_keys("a", doc, max_depth=None)
        dumped = dumps(doc)
        return {
            "fully_flattened": "a.b = 1" in dumped and "a.c.d = 2" in dumped and "a.c.e.f = 3" in dumped,
            "has_a_b": "a.b = 1" in dumped,
            "has_a_c_d": "a.c.d = 2" in dumped,
            "has_a_c_e_f": "a.c.e.f = 3" in dumped
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_18_to_standard_table_noop():
    """O18: to_standard_table is no-op if already Table.
    
    Tests that calling to_standard_table on an already-standard table returns
    the same document without modification.
    """
    try:
        from tomlkit import parse, dumps, to_standard_table
        doc = parse("[a]\nb = 1\n")
        original_dump = dumps(doc)
        result = to_standard_table("a", doc)
        return {
            "is_same_object": result is doc,
            "content_unchanged": dumps(doc) == original_dump
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_19_to_super_table_multiple_prefixes():
    """O19: to_super_table groups only entries sharing the exact prefix.
    
    Tests that to_super_table with prefix "a" groups only keys starting with "a."
    and not keys like "ab" or "a_b".
    """
    try:
        from tomlkit import parse, dumps, to_super_table
        doc = parse("a.b = 1\na.c = 2\nab.d = 3\n")
        to_super_table("a", doc)
        dumped = dumps(doc)
        return {
            "has_a_table": "[a]" in dumped,
            "ab_unchanged": "ab.d = 3" in dumped,
            "a_grouped": "[a]" in dumped and "a.b = 1" not in dumped and "a.c = 2" not in dumped
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_20_conversion_error_subclass():
    """PRESERVE: ConversionError must be a TOMLKitError subclass.
    
    Verifies that ConversionError inherits from TOMLKitError as required by the
    exception hierarchy in tomlkit.exceptions.py.
    """
    try:
        from tomlkit.exceptions import ConversionError, TOMLKitError
        return issubclass(ConversionError, TOMLKitError)
    except ImportError:
        return False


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
