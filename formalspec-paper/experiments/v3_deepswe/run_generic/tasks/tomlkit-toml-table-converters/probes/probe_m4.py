def probe_01_conversion_error_exists():
    """PRESERVE: ConversionError is defined as a TOMLKitError subclass in tomlkit.exceptions"""
    from tomlkit.exceptions import ConversionError, TOMLKitError
    return {
        "exists": hasattr(ConversionError, "__bases__"),
        "is_subclass_of_tomlkiterror": issubclass(ConversionError, TOMLKitError),
        "has_key_path_attr": hasattr(ConversionError(), "key_path")
    }


def probe_02_to_inline_table_function_exists():
    """O01: to_inline_table lives in tomlkit.convert and is re-exported from top-level tomlkit"""
    try:
        from tomlkit import to_inline_table
        return {"exists": True, "callable": callable(to_inline_table)}
    except ImportError:
        return {"exists": False}


def probe_03_to_standard_table_function_exists():
    """O01: to_standard_table lives in tomlkit.convert and is re-exported from top-level tomlkit"""
    try:
        from tomlkit import to_standard_table
        return {"exists": True, "callable": callable(to_standard_table)}
    except ImportError:
        return {"exists": False}


def probe_04_to_dotted_keys_function_exists():
    """O01: to_dotted_keys lives in tomlkit.convert and is re-exported from top-level tomlkit"""
    try:
        from tomlkit import to_dotted_keys
        return {"exists": True, "callable": callable(to_dotted_keys)}
    except ImportError:
        return {"exists": False}


def probe_05_to_super_table_function_exists():
    """O01: to_super_table lives in tomlkit.convert and is re-exported from top-level tomlkit"""
    try:
        from tomlkit import to_super_table
        return {"exists": True, "callable": callable(to_super_table)}
    except ImportError:
        return {"exists": False}


def probe_06_conversion_functions_mutate_in_place():
    """O02: All conversion functions mutate doc in place and return the same document instance"""
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("a = 1")
        original_id = id(doc)
        result = to_inline_table("a", doc)
        return {
            "returns_same_instance": result is doc,
            "instance_id_unchanged": id(result) == original_id
        }
    except ImportError:
        return {"error": "import_failed"}


def probe_07_round_trip_integrity_preserved():
    """O02: Results satisfy parse(dumps(doc)) round-trip integrity"""
    try:
        import tomlkit
        from tomlkit import parse, dumps
        doc = parse("a = 1")
        # Apply some conversion (if available)
        try:
            tomlkit.to_inline_table("a", doc)
            round_tripped = parse(dumps(doc))
            return {
                "round_trip_works": True,
                "original_type": type(doc).__name__,
                "round_tripped_type": type(round_tripped).__name__
            }
        except (AttributeError, Exception):
            return {"round_trip_works": False, "reason": "conversion_not_available"}
    except ImportError:
        return {"error": "import_failed"}


def probe_08_conversion_error_has_key_path_attribute():
    """O03: ConversionError carries a key_path attribute set to the requested dotted key path string"""
    try:
        from tomlkit.exceptions import ConversionError
        exc = ConversionError("test.key.path")
        # Try to access key_path - if it exists, we can get its value
        if hasattr(exc, "key_path"):
            return {"has_key_path": True, "key_path_value": getattr(exc, "key_path", None)}
        else:
            return {"has_key_path": False}
    except ImportError:
        return {"error": "import_failed"}


def probe_09_to_inline_table_nonexistent_key_raises():
    """O04: Nonexistent keys in key_path raise ConversionError"""
    try:
        from tomlkit import parse, to_inline_table
        doc = parse("a = 1")
        try:
            to_inline_table("nonexistent", doc)
            return {"raised": False}
        except Exception as e:
            return {"raised": True, "exception_type": type(e).__name__}
    except ImportError:
        return {"error": "import_failed"}


def probe_10_to_inline_table_non_table_raises():
    """O05: to_inline_table raises ConversionError if not a Table"""
    try:
        from tomlkit import parse, to_inline_table, item
        doc = parse("a = 1")
        try:
            to_inline_table("a", doc)
            return {"raised": False}
        except Exception as e:
            return {"raised": True, "exception_type": type(e).__name__}
    except ImportError:
        return {"error": "import_failed"}


def probe_11_to_standard_table_non_inline_raises():
    """O05: to_standard_table raises ConversionError if not an InlineTable"""
    try:
        from tomlkit import parse, to_standard_table
        doc = parse("[table]\na = 1")
        try:
            to_standard_table("table", doc)
            return {"raised": False}
        except Exception as e:
            return {"raised": True, "exception_type": type(e).__name__}
    except ImportError:
        return {"error": "import_failed"}


def probe_12_to_dotted_keys_non_table_or_inline_raises():
    """O05: to_dotted_keys raises ConversionError if target is neither Table nor InlineTable"""
    try:
        from tomlkit import parse, to_dotted_keys
        doc = parse("a = 1")
        try:
            to_dotted_keys("a", doc)
            return {"raised": False}
        except Exception as e:
            return {"raised": True, "exception_type": type(e).__name__}
    except ImportError:
        return {"error": "import_failed"}


def probe_13_to_super_table_no_matching_entries_raises():
    """O05: to_super_table raises ConversionError if no matching entries found"""
    try:
        from tomlkit import parse, to_super_table
        doc = parse("a = 1")
        try:
            to_super_table("nonexistent", doc)
            return {"raised": False}
        except Exception as e:
            return {"raised": True, "exception_type": type(e).__name__}
    except ImportError:
        return {"error": "import_failed"}


def probe_14_to_inline_table_noop_on_inline_table():
    """O06: to_inline_table is no-op if already InlineTable"""
    try:
        from tomlkit import parse, to_inline_table, item, dumps
        # Create inline table
        doc = parse("a = {b = 1}")
        original_dump = dumps(doc)
        to_inline_table("a", doc)
        after_dump = dumps(doc)
        return {
            "no_op": original_dump == after_dump,
            "original_type": type(doc.get("a")).__name__
        }
    except ImportError:
        return {"error": "import_failed"}


def probe_15_to_standard_table_header_comment_migration():
    """O07: to_standard_table moves InlineTable key's comment to Table header's comment"""
    try:
        from tomlkit import parse, to_standard_table, dumps
        # Parse with inline table having key comment
        doc = parse("# comment\na = {b = 1}")
        # This is tricky without knowing exact API, but check if conversion preserves comments
        try:
            to_standard_table("a", doc)
            return {"conversion_attempted": True}
        except Exception:
            return {"conversion_failed": True}
    except ImportError:
        return {"error": "import_failed"}


def probe_16_to_dotted_keys_header_comment_migration():
    """O08: to_dotted_keys moves Table header's comment to standalone Comment before first dotted key"""
    try:
        from tomlkit import parse, to_dotted_keys, dumps
        doc = parse("# header comment\n[table]\na = 1")
        try:
            to_dotted_keys("table", doc)
            return {"conversion_attempted": True}
        except Exception:
            return {"conversion_failed": True}
    except ImportError:
        return {"error": "import_failed"}


def probe_17_to_super_table_prefix_comment_migration():
    """O09: to_super_table moves standalone Comment before first match to Table header's comment"""
    try:
        from tomlkit import parse, to_super_table, dumps
        doc = parse("# comment\na.b = 1\na.c = 2")
        try:
            to_super_table("a", doc)
            return {"conversion_attempted": True}
        except Exception:
            return {"conversion_failed": True}
    except ImportError:
        return {"error": "import_failed"}


def probe_18_to_dotted_keys_max_depth_none_unlimited():
    """O10: to_dotted_keys max_depth=None means unlimited flattening"""
    try:
        from tomlkit import parse, to_dotted_keys
        doc = parse("[a.b.c]\nd = 1")
        try:
            to_dotted_keys("a", doc, max_depth=None)
            return {"max_depth_none_supported": True}
        except TypeError:
            return {"max_depth_none_supported": False, "reason": "unexpected_arg"}
        except Exception:
            return {"max_depth_none_supported": False, "reason": "other_error"}
    except ImportError:
        return {"error": "import_failed"}


def probe_19_to_dotted_keys_max_depth_1_immediate_only():
    """O10: to_dotted_keys max_depth=1 means immediate children only"""
    try:
        from tomlkit import parse, to_dotted_keys
        doc = parse("[a.b.c]\nd = 1")
        try:
            to_dotted_keys("a", doc, max_depth=1)
            return {"max_depth_1_supported": True}
        except TypeError:
            return {"max_depth_1_supported": False, "reason": "unexpected_arg"}
        except Exception:
            return {"max_depth_1_supported": False, "reason": "other_error"}
    except ImportError:
        return {"error": "import_failed"}


def probe_20_nested_conversions_recursively_applied():
    """O11: Nested sub-Tables are recursively converted to nested InlineTables (and vice versa)"""
    try:
        from tomlkit import parse, to_inline_table, to_standard_table
        doc = parse("[a]\n  [a.b]\n    c = 1")
        try:
            to_inline_table("a", doc)
            # Check if nested structure changed
            return {"conversion_attempted": True}
        except Exception:
            return {"conversion_failed": True}
    except ImportError:
        return {"error": "import_failed"}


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
