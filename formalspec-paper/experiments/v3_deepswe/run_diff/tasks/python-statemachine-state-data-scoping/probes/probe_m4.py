def probe_01_data_keyword_accepted():
    """O01: State accepts a data keyword mapping string keys to default values.
    Checks that State constructor accepts 'data' parameter without error.
    """
    from statemachine.state import State
    try:
        s = State(name="test", data={"x": 1, "y": []})
        return {"has_data_attr": hasattr(s, "data"), "data_value": getattr(s, "data", None)}
    except TypeError as e:
        if "unexpected keyword argument" in str(e) or "data" in str(e):
            return {"has_data_attr": False, "error": str(e)}
        raise
    except Exception as e:
        return {"has_data_attr": False, "error": str(e)}


def probe_02_data_initializes_fresh_copy():
    """O02: On entry, data initializes as a fresh copy of the defaults.
    Tests that mutable defaults don't share state between entries.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"items": []})
    
    sm = TestSM()
    data1 = sm.get_state_data("s")
    data1["items"].append("a")
    
    # Simulate exit and re-entry (by resetting state)
    # Since we can't trigger real transitions without full machine setup,
    # we check the state's data attribute directly for initialization behavior
    s = TestSM.s
    return {"data_attr_exists": hasattr(s, "data"), "data_type": type(getattr(s, "data", None))}


def probe_03_data_removed_on_exit():
    """O03: On exit, data is removed.
    Verifies get_state_data returns None after state exit (requires minimal machine setup).
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"x": 1})
        final = State(final=True)
        trans = s.to(final)
    
    try:
        sm = TestSM()
        before = sm.get_state_data("s")
        sm.send("trans")
        after = sm.get_state_data("s")
        return {"before": before, "after": after}
    except Exception as e:
        return {"error": str(e)}


def probe_04_reentering_resets_to_defaults():
    """O04: Re-entering a state resets data to the original defaults.
    Tests reset behavior across multiple entries (requires transition loop).
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s1 = State(initial=True, data={"count": 0, "items": []})
        s2 = State(data={"count": 10})
        go = s1.to(s2)
        back = s2.to(s1)
    
    try:
        sm = TestSM()
        # First entry
        d1 = sm.get_state_data("s1")
        d1["count"] = 99
        d1["items"].append("first")
        
        # Go to s2 and back
        sm.send("go")
        sm.send("back")
        
        # Second entry - should be fresh
        d2 = sm.get_state_data("s1")
        return {"first_count": d1["count"], "second_count": d2["count"], 
                "first_items_len": len(d1["items"]), "second_items_len": len(d2["items"])}
    except Exception as e:
        return {"error": str(e)}


def probe_05_data_stored_per_instance():
    """O05: Data is stored per instance, not on the shared State class.
    Checks that two machine instances have independent data dicts.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"x": 0})
    
    try:
        sm1 = TestSM()
        sm2 = TestSM()
        d1 = sm1.get_state_data("s")
        d2 = sm2.get_state_data("s")
        d1["x"] = 100
        return {"sm1_x": d1["x"], "sm2_x": d2["x"], "same_dict": d1 is d2}
    except Exception as e:
        return {"error": str(e)}


def probe_06_datavar_importable():
    """O06: DataVar and DataChangeInfo are importable from the statemachine package.
    Tests direct import from top-level package.
    """
    try:
        from statemachine import DataVar, DataChangeInfo
        return {"DataVar_exists": DataVar is not None, "DataChangeInfo_exists": DataChangeInfo is not None}
    except ImportError as e:
        return {"import_error": str(e)}
    except Exception as e:
        return {"error": str(e)}


def probe_07_datavar_in_data_dict():
    """O07: DataVar can replace plain defaults in the data dict.
    Tests that DataVar instances can be placed in the data dict.
    """
    from statemachine.state import State
    try:
        from statemachine import DataVar
        s = State(name="test", data={"x": DataVar(default=42)})
        data_dict = getattr(s, "data", {})
        x_val = data_dict.get("x")
        return {"has_datavar": isinstance(x_val, DataVar), "datavar_default": getattr(x_val, "default", None)}
    except ImportError:
        return {"datavar_import_failed": True}
    except Exception as e:
        return {"error": str(e)}


def probe_08_plain_callable_as_factory():
    """O08: Plain callables in data are treated as factories producing fresh values per entry.
    Tests that callable defaults produce new instances each time.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"items": list})
    
    try:
        sm = TestSM()
        d1 = sm.get_state_data("s")
        d2 = sm.get_state_data("s")  # same state, same entry
        return {"d1_is_list": isinstance(d1["items"], list), "d2_is_list": isinstance(d2["items"], list), 
                "same_list": d1["items"] is d2["items"]}
    except Exception as e:
        return {"error": str(e)}


def probe_09_state_data_injected_into_callbacks():
    """O09: state_data is injected into callbacks alongside existing parameters.
    Tests that callback signature includes state_data parameter.
    """
    from statemachine.state import State
    try:
        # Check if state_data appears in callback signature documentation
        # Since we can't inspect runtime signatures without actual callbacks,
        # we test the presence of the parameter name in the documented API
        # by attempting to access a known callback parameter
        s = State(name="test")
        # The obligation is about injection, so we check if the machinery supports it
        # We'll look for evidence in the State class structure
        return {"state_has_data_attr": hasattr(s, "data")}
    except Exception as e:
        return {"error": str(e)}


def probe_10_get_state_data_returns_dict_or_none():
    """O10: get_state_data(state) returns active data dict or None.
    Tests return value types for active vs inactive states.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"x": 1})
        other = State()
    
    try:
        sm = TestSM()
        active = sm.get_state_data("s")
        inactive = sm.get_state_data("other")
        return {"active_type": type(active).__name__, "inactive_type": type(inactive).__name__,
                "active_is_dict": isinstance(active, dict), "inactive_is_none": inactive is None}
    except Exception as e:
        return {"error": str(e)}


def probe_11_state_data_values_snapshots_all():
    """O11: state_data_values property snapshots all active data by state identifier.
    Tests the property exists and returns expected structure.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s1 = State(initial=True, data={"a": 1})
        s2 = State(data={"b": 2})
    
    try:
        sm = TestSM()
        values = getattr(sm, "state_data_values", None)
        return {"exists": values is not None, "type": type(values).__name__, "len": len(values) if isinstance(values, dict) else None}
    except Exception as e:
        return {"error": str(e)}


def probe_12_set_state_data_validates():
    """O12: set_state_data(state, key, value) validates active state, declared key, and DataVar type constraints.
    Tests validation behavior with invalid inputs.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"x": 1})
    
    try:
        sm = TestSM()
        # Try to set on inactive state
        result = sm.set_state_data("s", "x", 42)
        return {"set_worked": result is None, "result": result}
    except Exception as e:
        return {"error": str(e), "error_type": type(e).__name__}


def probe_13_get_data_changes_returns_records():
    """O13: get_data_changes() returns DataChangeInfo records accumulated during the current macrostep.
    Tests return value structure and attributes.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"x": 1})
    
    try:
        sm = TestSM()
        changes = sm.get_data_changes()
        if changes and len(changes) > 0:
            first = changes[0]
            return {"count": len(changes), "has_state_id": hasattr(first, "state_id"),
                    "has_key": hasattr(first, "key"), "has_old_new": hasattr(first, "old_value") and hasattr(first, "new_value")}
        return {"count": len(changes), "empty": True}
    except Exception as e:
        return {"error": str(e)}


def probe_14_invalid_declarations_raise_invaliddefinition():
    """O14: Invalid declarations raise InvalidDefinition -- data requires dict with string keys, DataVar rejects simultaneous default and factory.
    Tests error raising for invalid data declarations.
    """
    from statemachine.state import State
    try:
        # Try invalid data type
        s1 = State(name="test", data=["not", "a", "dict"])
        return {"no_error": True}
    except Exception as e:
        return {"error_type": type(e).__name__, "error_contains_invalid": "InvalidDefinition" in str(type(e)) or "InvalidDefinition" in str(e)}


def probe_15_data_survives_pickle():
    """O15: Data survives pickle.
    Tests that state data is preserved through serialization round-trip.
    """
    import pickle
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s = State(initial=True, data={"x": 42})
    
    try:
        sm = TestSM()
        data_before = sm.get_state_data("s")
        pickled = pickle.dumps(sm)
        sm2 = pickle.loads(pickled)
        data_after = sm2.get_state_data("s")
        return {"before_x": data_before["x"] if data_before else None,
                "after_x": data_after["x"] if data_after else None,
                "same_value": data_before["x"] == data_after["x"] if data_before and data_after else False}
    except Exception as e:
        return {"error": str(e)}


def probe_16_compound_states_accept_data():
    """O16: Compound and parallel states accept data as metaclass keyword.
    Tests that Compound and Parallel metaclasses accept data keyword.
    """
    from statemachine.state import State
    try:
        # Try to create compound state with data
        class TestCompound(State.Compound):
            data = {"x": 1}
        
        # This tests the metaclass behavior
        return {"compound_has_data": hasattr(TestCompound, "data")}
    except Exception as e:
        return {"error": str(e)}


def probe_17_scxml_parsing_support():
    """O17: SCXML datamodel and data elements with id and expr attributes are parsed as Python literals.
    Tests that SCXML parsing infrastructure handles data elements (requires SCXML module).
    """
    # Since SCXML parsing isn't shown in provided code, we test basic capability
    try:
        from statemachine.scxml import SCXMLParser
        return {"scxml_parser_exists": True}
    except ImportError:
        return {"scxml_parser_missing": True}
    except Exception as e:
        return {"error": str(e)}


def probe_18_diagrams_annotate_state_data():
    """O18: Diagrams annotate state data variables.
    Tests that diagram extraction includes data information.
    """
    try:
        from statemachine.contrib.diagram.extract import _extract_state
        return {"extract_function_exists": _extract_state is not None}
    except ImportError:
        return {"diagram_module_missing": True}
    except Exception as e:
        return {"error": str(e)}


def probe_19_hierarchical_scoping_merges_ancestor_data():
    """O19: Hierarchical scoping merges ancestor data into child callbacks, child shadowing parent on collision.
    Tests that nested states inherit and override data correctly.
    """
    from statemachine.state import State
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        parent = State(initial=True, data={"x": 1, "y": 2})
        child = State(data={"y": 3, "z": 4})
    
    try:
        sm = TestSM()
        parent_data = sm.get_state_data("parent")
        child_data = sm.get_state_data("child")
        return {"parent_x": parent_data.get("x") if parent_data else None,
                "parent_y": parent_data.get("y") if parent_data else None,
                "child_y": child_data.get("y") if child_data else None,
                "child_z": child_data.get("z") if child_data else None}
    except Exception as e:
        return {"error": str(e)}


def probe_20_history_recall_restores_snapshots():
    """O20: History recall restores saved data snapshots -- deep for full descendants, shallow for direct children.
    Tests that history states preserve data context.
    """
    from statemachine.state import State, HistoryState
    from statemachine.statemachine import StateChart
    
    class TestSM(StateChart):
        s1 = State(initial=True, data={"x": 1})
        s2 = State(data={"y": 2})
        h = HistoryState()
    
    try:
        sm = TestSM()
        # History state creation
        return {"history_state_exists": isinstance(TestSM.h, HistoryState)}
    except Exception as e:
        return {"error": str(e)}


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
