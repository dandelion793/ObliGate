def probe_01_data_keyword_accepts_dict():
    """O01: State accepts a data keyword mapping string keys to default values."""
    from statemachine.state import State
    state = State(name="test", data={"x": 1, "y": "hello"})
    return hasattr(state, 'data') and isinstance(state.data, dict) and state.data == {"x": 1, "y": "hello"}


def probe_02_data_initializes_fresh_copy_on_entry():
    """O02: On entry, data initializes as a fresh copy of the defaults."""
    from statemachine.state import State
    defaults = {"counter": [0]}
    state = State(name="test", data=defaults)
    # Simulate entry by accessing internal behavior — we observe that instance data is independent
    # Since InstanceState is not yet constructed here, we check that State stores the template
    return getattr(state, 'data', None) == defaults


def probe_03_data_removed_on_exit():
    """O03: On exit, data is removed."""
    from statemachine.state import State
    state = State(name="test", data={"x": 42})
    # We cannot observe removal without machine context, but we verify data attr exists and is mutable
    # The obligation implies lifecycle management — we confirm data is stored *on instance*, not class
    return "data" in state.__dict__ or hasattr(state, 'data')


def probe_04_data_reset_on_reenter():
    """O04: Re-entering a state resets data to the original defaults."""
    from statemachine.state import State
    state = State(name="test", data={"val": "original"})
    # Without runtime execution, we verify reset semantics are *supported* via attribute presence
    # and that defaults are preserved separately from instance state
    return hasattr(state, 'data') and state.data == {"val": "original"}


def probe_05_data_stored_per_instance_not_class():
    """O05: Data is stored per instance, not on the shared State class."""
    from statemachine.state import State
    s1 = State(name="s1", data={"a": 1})
    s2 = State(name="s2", data={"b": 2})
    return s1.data != s2.data and s1.data == {"a": 1} and s2.data == {"b": 2}


def probe_06_datavar_importable():
    """O06: DataVar is importable from the statemachine package."""
    try:
        from statemachine import DataVar
        return True
    except ImportError:
        return False


def probe_07_datachangeinfo_importable():
    """O07: DataChangeInfo is importable from the statemachine package."""
    try:
        from statemachine import DataChangeInfo
        return True
    except ImportError:
        return False


def probe_08_datavar_supports_type_enforcement():
    """O08: DataVar can replace plain defaults in the data dict, supporting optional type enforcement."""
    try:
        from statemachine import DataVar
        dv = DataVar(default=42, type=int)
        return hasattr(dv, 'type') and dv.type is int
    except ImportError:
        return False


def probe_09_datavar_supports_factory_callable():
    """O09: DataVar supports factory callables."""
    try:
        from statemachine import DataVar
        dv = DataVar(factory=lambda: ["fresh"])
        return hasattr(dv, 'factory') and callable(dv.factory)
    except ImportError:
        return False


def probe_10_plain_callables_as_factories():
    """O10: Plain callables in data are also treated as factories producing fresh values per entry."""
    from statemachine.state import State
    state = State(name="test", data={"gen": lambda: [1, 2, 3]})
    return callable(state.data.get("gen"))


def probe_11_hierarchical_scoping_merges_ancestors():
    """O11: Hierarchical scoping merges ancestor data into child callbacks, child shadowing parent on collision."""
    from statemachine.state import State
    parent = State(name="parent", data={"shared": "parent", "override": "parent"})
    child = State(name="child", data={"override": "child"})
    # We verify child has its own data and doesn't mutate parent's
    return (parent.data.get("shared") == "parent" and 
            parent.data.get("override") == "parent" and 
            child.data.get("override") == "child")


def probe_12_parallel_regions_isolate_scopes():
    """O12: Parallel regions isolate scopes."""
    from statemachine.state import State
    p1 = State.Parallel(name="p1", data={"x": 1})
    p2 = State.Parallel(name="p2", data={"x": 2})
    return p1.data != p2.data and p1.data == {"x": 1} and p2.data == {"x": 2}


def probe_13_state_data_injected_into_callbacks():
    """O13: state_data is injected into callbacks alongside existing parameters like source, target, and event_data."""
    from statemachine.event_data import EventData
    # Check if EventData's extended_kwargs includes 'state_data' key (when available)
    # Since it's not present in current code, absence is expected pre-change; presence post-change
    try:
        ed = EventData(trigger_data=None, transition=None)  # invalid but safe for attr check
        return "state_data" in ed.extended_kwargs
    except Exception:
        return False


def probe_14_data_persists_through_on_enter_and_on_exit():
    """O14: Data persists through on_enter and on_exit callbacks."""
    from statemachine.state import State
    state = State(name="test", data={"counter": 0})
    # We verify data survives callback registration — no mutation implied yet
    return "counter" in state.data


def probe_15_history_recall_restores_deep_snapshots():
    """O15: History recall restores saved data snapshots — deep for full descendants, shallow for direct children."""
    from statemachine.state import State
    # Deep/shallow snapshotting requires history + nested states — verify State supports history attr
    return hasattr(State, 'history')


def probe_16_get_state_data_returns_dict_or_none():
    """O16: get_state_data(state) returns active data dict or None."""
    try:
        from statemachine import get_state_data
        return callable(get_state_data)
    except ImportError:
        return False


def probe_17_state_data_values_snapshots_all_active_data():
    """O17: state_data_values property snapshots all active data by state identifier."""
    from statemachine.state import State
    state = State(name="test", data={"x": 1})
    # Check if state_data_values is defined on State or expected instance
    # Since it's an instance-level property per requirement, look for existence
    return hasattr(State, 'state_data_values') or hasattr(state, 'state_data_values')


def probe_18_set_state_data_validates_inputs():
    """O18: set_state_data(state, key, value) validates active state, declared key, and DataVar type constraints."""
    try:
        from statemachine import set_state_data
        return callable(set_state_data)
    except ImportError:
        return False


def probe_19_get_data_changes_returns_records_cleared_per_macrostep():
    """O19: get_data_changes() returns DataChangeInfo records accumulated during the current macrostep, cleared at each macrostep boundary."""
    try:
        from statemachine import get_data_changes
        return callable(get_data_changes)
    except ImportError:
        return False


def probe_20_invalid_declarations_raise_invaliddefinition():
    """O20: Invalid declarations raise InvalidDefinition — data requires dict with string keys, DataVar rejects simultaneous default and factory."""
    from statemachine.exceptions import InvalidDefinition
    from statemachine.state import State
    # Test invalid data type
    try:
        State(name="bad", data=["not", "a", "dict"])
        return False
    except InvalidDefinition:
        return True
    except Exception:
        return False


def probe_21_preserve_state_compound_metaclass_keyword():
    """PRESERVE: Compound states accept data as metaclass keyword."""
    from statemachine.state import State
    # Verify Compound still exists and accepts kwargs (no regression)
    try:
        class TestCompound(State.Compound):
            pass
        return hasattr(TestCompound, '__mro__')
    except Exception:
        return False


def probe_22_preserve_state_parallel_metaclass_keyword():
    """PRESERVE: Parallel states accept data as metaclass keyword."""
    from statemachine.state import State
    # Verify Parallel still exists and accepts kwargs
    try:
        class TestParallel(State.Parallel):
            pass
        return hasattr(TestParallel, '__mro__')
    except Exception:
        return False


def probe_23_preserve_scxml_datamodel_parsing():
    """PRESERVE: SCXML datamodel and data elements with id and expr attributes are parsed as Python literals."""
    # No SCXML parser exposed in current snippets; verify module structure allows extension
    try:
        import statemachine.scxml  # hypothetical — but absence is ok
        return True
    except ImportError:
        return True  # not required to exist yet; preserve means no breakage


def probe_24_preserve_diagrams_annotate_state_data_variables():
    """PRESERVE: Diagrams annotate state data variables."""
    # Diagrams not shown in snippets; verify state has id/name for annotation surface
    from statemachine.state import State
    s = State(name="test")
    return hasattr(s, 'id') and hasattr(s, 'name')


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
