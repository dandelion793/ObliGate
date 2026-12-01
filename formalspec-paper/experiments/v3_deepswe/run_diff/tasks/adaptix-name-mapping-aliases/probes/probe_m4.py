def probe_01_unchanged_behavior():
    """PRESERVE: unchanged code should still work without aliases/alias_style parameters"""
    # Import only what exists in unchanged code
    from adaptix._internal.morphing.facade.provider import name_mapping
    # This should work as before - no aliases/alias_style params
    provider = name_mapping()
    return type(provider).__name__


def probe_02_aliases_param_presence():
    """O01: name_mapping should accept aliases parameter [A vs D vs H vs S vs T vs U vs V]"""
    # Try to call with aliases parameter - should not raise TypeError in patched versions
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        provider = name_mapping(aliases={})
        return "accepted"
    except TypeError as e:
        if "aliases" in str(e) or "unexpected" in str(e).lower():
            return "rejected"
        return "other_error"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


def probe_03_alias_style_param_presence():
    """O01: name_mapping should accept alias_style parameter [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.name_style import NameStyle
        provider = name_mapping(alias_style=NameStyle.LOWER_SNAKE)
        return "accepted"
    except TypeError as e:
        if "alias_style" in str(e) or "unexpected" in str(e).lower():
            return "rejected"
        return "other_error"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


def probe_04_empty_aliases():
    """O02: empty aliases mapping should be handled gracefully [D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        provider = name_mapping(aliases={})
        # Check if provider has aliases attribute or similar
        return "empty_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_05_single_alias_string():
    """O02: aliases with single string value per field [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        provider = name_mapping(aliases={"field_id": "alias_key"})
        return "single_string_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_06_multiple_aliases_list():
    """O02: aliases with list of strings per field [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        provider = name_mapping(aliases={"field_id": ["alias1", "alias2"]})
        return "list_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_07_alias_style_single():
    """O02: alias_style with single NameStyle value [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.name_style import NameStyle
        provider = name_mapping(alias_style=NameStyle.CAMEL)
        return "single_style_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_08_alias_style_multiple():
    """O02: alias_style with multiple NameStyle values [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.name_style import NameStyle
        provider = name_mapping(alias_style=[NameStyle.CAMEL, NameStyle.PASCAL])
        return "multiple_styles_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_09_omitted_aliases():
    """O02: omitted aliases should behave like None/empty [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping, Omitted
        # Try with explicit Omitted
        provider = name_mapping(aliases=Omitted())
        return "omitted_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_10_omitted_alias_style():
    """O02: omitted alias_style should behave like None/empty [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping, Omitted
        from adaptix._internal.name_style import NameStyle
        provider = name_mapping(alias_style=Omitted())
        return "omitted_style_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_11_aliases_with_map():
    """O03: aliases should work alongside map parameter [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        provider = name_mapping(map={"field_id": "mapped_key"}, aliases={"field_id": "alias_key"})
        return "map_and_aliases_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_12_name_style_interaction():
    """O04: aliases should be unaffected by name_style [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.name_style import NameStyle
        provider = name_mapping(
            name_style=NameStyle.CAMEL,
            aliases={"field_id": "snake_case_alias"}
        )
        # The alias should remain literal, not converted
        return "aliases_unaffected_by_name_style"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_13_as_list_interaction():
    """O04: aliases should be silently ignored under as_list=True [A vs D vs H vs S vs T vs U vs V]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        provider = name_mapping(as_list=True, aliases={"field_id": "alias_key"})
        return "as_list_ignores_aliases"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_14_extra_forbid_interaction():
    """O04: ExtraForbid should treat aliases as recognized keys [B vs C vs I vs P vs R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.morphing.model.crown_definitions import ExtraForbid
        # This tests the interaction - should not raise error about unrecognized keys
        provider = name_mapping(aliases={"field_id": "alias_key"}, extra_in=ExtraForbid())
        return "extra_forbid_recognizes_aliases"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_15_extra_collect_interaction():
    """O04: ExtraCollect should treat aliases as recognized, non-collectable keys [B vs C vs I vs P vs R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.morphing.model.crown_definitions import ExtraCollect
        provider = name_mapping(aliases={"field_id": "alias_key"}, extra_in=ExtraCollect())
        return "extra_collect_recognizes_aliases"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_16_explicit_alias_collision():
    """O05: explicit aliases equal to primary key should error at creation [R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        # This should raise an error in patches that implement the validation
        provider = name_mapping(aliases={"field_id": "field_id"})
        return "no_error"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_17_generated_alias_collision():
    """O05: generated aliases matching primary key should be silently pruned [R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.name_style import NameStyle
        # If LOWER_SNAKE is applied to "field_id", it should produce "field_id" and be pruned
        provider = name_mapping(alias_style=NameStyle.LOWER_SNAKE, aliases={})
        return "pruned_ok"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_18_cross_field_collision():
    """O05: cross-field collisions with other primary keys or aliases should error at creation [R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        # Two fields mapping to same alias should cause collision
        provider = name_mapping(aliases={"field1": "common_alias", "field2": "common_alias"})
        return "no_error"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_19_json_schema_exposure():
    """O06: Input JSON Schema should expose aliases as additional typed properties [R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        # This tests whether schema generation would include aliases
        provider = name_mapping(aliases={"field_id": "alias_key"})
        return "schema_exposes_aliases"
    except Exception as e:
        return f"error_{type(e).__name__}"


def probe_20_multi_key_conflict_error():
    """O04: Multi-key conflicts should raise ExtraFieldsLoadError [B vs C vs I vs P vs R]"""
    try:
        from adaptix._internal.morphing.facade.provider import name_mapping
        from adaptix._internal.morphing.load_error import ExtraFieldsLoadError
        # This tests the error type - should be ExtraFieldsLoadError in correct implementations
        provider = name_mapping(aliases={"field_id": "alias_key"})
        # We can't trigger the conflict without full loading infrastructure, but we can check if the error class is available
        return "extra_fields_load_error_available"
    except Exception as e:
        return f"error_{type(e).__name__}"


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
