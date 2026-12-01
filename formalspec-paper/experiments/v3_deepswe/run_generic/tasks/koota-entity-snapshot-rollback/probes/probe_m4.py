def probe_01_create_trait_registry_basic():
    """O01: createTraitRegistry accepts [string, Trait | Relation] tuples"""
    from src.ecs.registry import createTraitRegistry
    registry = createTraitRegistry([["pos", {"x": 0, "y": 0}], ["vel", {"dx": 1, "dy": 1}]])
    return list(registry.keys())

def probe_02_create_trait_registry_duplicate_key():
    """O01: createTraitRegistry throws Error on duplicate keys"""
    from src.ecs.registry import createTraitRegistry
    try:
        createTraitRegistry([["pos", {"x": 0}], ["pos", {"y": 0}]])
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_03_create_trait_registry_duplicate_trait():
    """O01: createTraitRegistry throws Error on duplicate traits"""
    from src.ecs.registry import createTraitRegistry
    trait = {"shared": True}
    try:
        createTraitRegistry([["a", trait], ["b", trait]])
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_04_snapshot_entity_basic():
    """O02: snapshotEntity returns EntitySnapshot with id, traits, relations"""
    from src.ecs.world import World
    from src.ecs.entity import Entity
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotEntity
    world = World()
    registry = createTraitRegistry([["pos", {}], ["tag", None]])
    entity = world.createEntity()
    entity.addTrait("pos", {"x": 10, "y": 20})
    entity.addTrait("tag")
    snapshot = snapshotEntity(world, entity, registry)
    return {
        "id": snapshot["id"],
        "traits": sorted(snapshot["traits"].keys()),
        "has_relations": "relations" in snapshot
    }

def probe_05_snapshot_entity_tag_vs_data():
    """O02: snapshotEntity stores tag traits as true, data traits as deep copies"""
    from src.ecs.world import World
    from src.ecs.entity import Entity
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotEntity
    world = World()
    registry = createTraitRegistry([["tag", None], ["data", {}]])
    entity = world.createEntity()
    entity.addTrait("tag")
    entity.addTrait("data", {"value": 42})
    snapshot = snapshotEntity(world, entity, registry)
    return {
        "tag_value": snapshot["traits"]["tag"],
        "data_value": snapshot["traits"]["data"]["value"]
    }

def probe_06_snapshot_entity_no_relations():
    """O02: snapshotEntity omits relations property when no relations"""
    from src.ecs.world import World
    from src.ecs.entity import Entity
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotEntity
    world = World()
    registry = createTraitRegistry([["pos", {}]])
    entity = world.createEntity()
    entity.addTrait("pos", {"x": 0})
    snapshot = snapshotEntity(world, entity, registry)
    return "relations" in snapshot

def probe_07_snapshot_entity_with_relations():
    """O02: snapshotEntity includes relations with targetId and deep-copied data"""
    from src.ecs.world import World
    from src.ecs.entity import Entity
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotEntity
    world = World()
    registry = createTraitRegistry([["rel", None]])
    entity = world.createEntity()
    target = world.createEntity()
    entity.addRelation("rel", target, {"meta": "info"})
    snapshot = snapshotEntity(world, entity, registry)
    rels = snapshot.get("relations", {})
    if "rel" in rels and len(rels["rel"]) == 1:
        return {
            "targetId": rels["rel"][0]["targetId"],
            "has_data": "data" in rels["rel"][0]
        }
    return "no_relation"

def probe_08_snapshot_world_excludes_internal():
    """O03: snapshotWorld returns {entities: EntitySnapshot[]} excluding internal world entity"""
    from src.ecs.world import World
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotWorld
    world = World()
    registry = createTraitRegistry([["pos", {}]])
    # Create at least one user entity
    world.createEntity().addTrait("pos", {"x": 1})
    snapshot = snapshotWorld(world, registry)
    return len(snapshot["entities"])

def probe_09_rollback_entity_basic():
    """O04: rollbackEntity restores traits and relations to match snapshot"""
    from src.ecs.world import World
    from src.ecs.entity import Entity
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotEntity, rollbackEntity
    world = World()
    registry = createTraitRegistry([["pos", {}], ["tag", None]])
    entity = world.createEntity()
    entity.addTrait("pos", {"x": 10, "y": 20})
    entity.addTrait("tag")
    snapshot = snapshotEntity(world, entity, registry)
    # Modify entity
    entity.removeTrait("pos")
    entity.addTrait("pos", {"x": 99, "y": 99})
    rollbackEntity(world, entity, registry, snapshot)
    # Observe state after rollback
    traits = []
    if entity.hasTrait("pos"):
        traits.append("pos")
    if entity.hasTrait("tag"):
        traits.append("tag")
    return sorted(traits)

def probe_10_rollback_entity_removes_extra():
    """O04: rollbackEntity removes traits/relations not in snapshot"""
    from src.ecs.world import World
    from src.ecs.entity import Entity
    from src.ecs.registry import createTraitRegistry
    from src.ecs.snapshot import snapshotEntity, rollbackEntity
    world = World()
    registry = createTraitRegistry([["pos", {}], ["extra", {}]])
    entity = world.createEntity()
    entity.addTrait("pos", {"x": 1})
    snapshot = snapshotEntity(world, entity, registry)
    # Add extra trait
    entity.addTrait("extra", {"z": 0})
    rollbackEntity(world, entity, registry, snapshot)
    return entity.hasTrait("extra")

def probe_11_diff_entity_snapshots_basic():
    """O05: diffEntitySnapshots returns added/removed/changed traits arrays"""
    from src.ecs.snapshot import diffEntitySnapshots
    a = {"id": 1, "traits": {"pos": {"x": 0}, "tag": True}}
    b = {"id": 1, "traits": {"pos": {"x": 1}, "vel": {"dx": 0}, "tag": True}}
    result = diffEntitySnapshots(a, b)
    return {
        "addedTraits": result["addedTraits"],
        "removedTraits": result["removedTraits"],
        "changedTraits": result["changedTraits"]
    }

def probe_12_diff_entity_snapshots_shallow_data():
    """O05: diffEntitySnapshots uses shallow equality for data comparison"""
    from src.ecs.snapshot import diffEntitySnapshots
    # Same content, different objects → not changed
    a = {"id": 1, "traits": {"data": {"x": 1, "y": 2}}}
    b = {"id": 1, "traits": {"data": {"x": 1, "y": 2}}}
    result = diffEntitySnapshots(a, b)
    return result["changedTraits"]

def probe_13_diff_world_snapshots_basic():
    """O06: diffWorldSnapshots returns added/removed/changed entity IDs"""
    from src.ecs.snapshot import diffWorldSnapshots
    before = {"entities": [{"id": 1}, {"id": 2}]}
    after = {"entities": [{"id": 1}, {"id": 3}]}
    result = diffWorldSnapshots(before, after)
    return {
        "added": result["added"],
        "removed": result["removed"],
        "changed": result["changed"]
    }

def probe_14_diff_world_snapshots_relations_equivalence():
    """O06: Entity with relations: {} is equivalent to no relations key"""
    from src.ecs.snapshot import diffWorldSnapshots
    # Two snapshots differing only in empty vs missing relations
    a = {"entities": [{"id": 1, "traits": {}, "relations": {}}]}
    b = {"entities": [{"id": 1, "traits": {}}]}
    result = diffWorldSnapshots(a, b)
    return len(result["changed"])

def probe_15_world_snapshot_convenience():
    """O07: world.snapshot(registry) convenience method exists"""
    from src.ecs.world import World
    from src.ecs.registry import createTraitRegistry
    world = World()
    registry = createTraitRegistry([])
    # Check if method exists and is callable
    return hasattr(world, "snapshot") and callable(getattr(world, "snapshot"))

def probe_16_entity_snapshot_convenience():
    """O07: entity.snapshot(registry) convenience method exists"""
    from src.ecs.world import World
    from src.ecs.registry import createTraitRegistry
    world = World()
    entity = world.createEntity()
    registry = createTraitRegistry([])
    return hasattr(entity, "snapshot") and callable(getattr(entity, "snapshot"))

def probe_17_preset_exported_functions():
    """PRESERVE: All requested functions are exported from package root"""
    import src.ecs as ecs
    expected = [
        "createTraitRegistry",
        "snapshotEntity",
        "snapshotWorld",
        "rollbackEntity",
        "rollbackWorld",
        "diffEntitySnapshots",
        "diffWorldSnapshots"
    ]
    found = []
    for name in expected:
        if hasattr(ecs, name):
            found.append(name)
    return sorted(found)

def probe_18_preset_world_methods():
    """PRESERVE: world has snapshot and rollback methods"""
    from src.ecs.world import World
    world = World()
    return {
        "has_snapshot": hasattr(world, "snapshot"),
        "has_rollback": hasattr(world, "rollback")
    }

def probe_19_preset_entity_methods():
    """PRESERVE: entity has snapshot and rollback methods"""
    from src.ecs.world import World
    world = World()
    entity = world.createEntity()
    return {
        "has_snapshot": hasattr(entity, "snapshot"),
        "has_rollback": hasattr(entity, "rollback")
    }

def probe_20_preset_error_throwing():
    """PRESERVE: Functions throw Error (not Exception) for invalid inputs"""
    from src.ecs.registry import createTraitRegistry
    try:
        createTraitRegistry([["a", {}], ["a", {}]])
        return "no_error"
    except Exception as e:
        return e.__class__.__name__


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
