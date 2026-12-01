def probe_01_create_trait_registry_duplicates():
    """O01: createTraitRegistry throws Error on duplicate keys, duplicate traits, or duplicate relations.
    Tests duplicate key detection."""
    try:
        from koota import createTraitRegistry
        # Try to create registry with duplicate key
        createTraitRegistry(['Health', object()], ['Health', object()])
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_02_create_trait_registry_duplicate_traits():
    """O01: createTraitRegistry throws Error on duplicate keys, duplicate traits, or duplicate relations.
    Tests duplicate trait detection."""
    try:
        from koota import createTraitRegistry
        trait1 = object()
        createTraitRegistry(['Health', trait1], ['Shield', trait1])
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_03_snapshot_entity_destroyed():
    """O03: snapshotEntity throws Error for destroyed entities or unregistered traits/relations.
    Tests destroyed entity handling."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity
        world = createWorld()
        entity = world.createEntity()
        world.destroyEntity(entity)
        registry = createTraitRegistry()
        snapshotEntity(world, entity, registry)
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_04_snapshot_entity_unregistered_trait():
    """O03: snapshotEntity throws Error for destroyed entities or unregistered traits/relations.
    Tests unregistered trait handling."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, trait
        world = createWorld()
        entity = world.createEntity()
        Health = trait({'value': 0})
        world.set(entity, Health, {'value': 100})
        registry = createTraitRegistry()  # Empty registry, no Health
        snapshotEntity(world, entity, registry)
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_05_snapshot_entity_tag_trait():
    """O04: snapshotEntity stores tag traits as `true`, data traits as deep copies.
    Tests tag trait representation."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, trait
        world = createWorld()
        entity = world.createEntity()
        IsPlayer = trait()  # tag trait
        world.set(entity, IsPlayer)
        registry = createTraitRegistry(['IsPlayer', IsPlayer])
        snapshot = snapshotEntity(world, entity, registry)
        return snapshot.get('traits', {}).get('IsPlayer') == True
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_06_snapshot_entity_data_trait():
    """O04: snapshotEntity stores tag traits as `true`, data traits as deep copies.
    Tests data trait deep copy (mutation isolation)."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, trait
        import copy
        world = createWorld()
        entity = world.createEntity()
        Health = trait({'value': 0})
        initial_data = {'value': 100}
        world.set(entity, Health, initial_data)
        registry = createTraitRegistry(['Health', Health])
        snapshot = snapshotEntity(world, entity, registry)
        # Modify original data
        initial_data['value'] = 200
        # Snapshot should retain original value
        return snapshot.get('traits', {}).get('Health', {}).get('value') == 100
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_07_snapshot_entity_no_relations():
    """O04: snapshotEntity omits `relations` property when entity has no relations.
    Tests relations property omission."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, trait
        world = createWorld()
        entity = world.createEntity()
        Health = trait({'value': 0})
        world.set(entity, Health, {'value': 100})
        registry = createTraitRegistry(['Health', Health])
        snapshot = snapshotEntity(world, entity, registry)
        return 'relations' not in snapshot
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_snapshot_world_excludes_internal():
    """O05: snapshotWorld returns { entities: EntitySnapshot[] }, excluding the internal world entity.
    Tests internal world entity exclusion."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotWorld
        world = createWorld()
        # Create some regular entities
        e1 = world.createEntity()
        e2 = world.createEntity()
        registry = createTraitRegistry()
        checkpoint = snapshotWorld(world, registry)
        return len(checkpoint.get('entities', []))
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_09_rollback_entity_removed_traits():
    """O06: rollbackEntity removes traits/relations not in snapshot, then adds/updates to match.
    Tests trait removal behavior."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, rollbackEntity, trait
        world = createWorld()
        entity = world.createEntity()
        Health = trait({'value': 0})
        Speed = trait({'value': 0})
        # Set two traits
        world.set(entity, Health, {'value': 100})
        world.set(entity, Speed, {'value': 5})
        registry = createTraitRegistry(['Health', Health], ['Speed', Speed])
        # Take snapshot with only Health
        snapshot = snapshotEntity(world, entity, registry)
        # Remove Speed from world state
        world.remove(entity, Speed)
        # Rollback should restore Speed
        rollbackEntity(world, entity, registry, snapshot)
        # Check if Speed is present after rollback
        has_speed = world.has(entity, Speed)
        return has_speed
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_10_rollback_world_recreates_ids():
    """O07: rollbackWorld fully replaces world state and recreates entities using same IDs.
    Tests ID preservation during world rollback."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotWorld, rollbackWorld, trait
        world = createWorld()
        e1 = world.createEntity()
        e2 = world.createEntity()
        Health = trait({'value': 0})
        world.set(e1, Health, {'value': 100})
        world.set(e2, Health, {'value': 200})
        registry = createTraitRegistry(['Health', Health])
        checkpoint = snapshotWorld(world, registry)
        # Destroy all entities
        world.reset()
        # Rollback should recreate e1 and e2 with same IDs
        rollbackWorld(world, registry, checkpoint)
        # Check if original IDs exist
        entities = list(world.query())
        ids = sorted([e.id() for e in entities])
        return ids == sorted([e1, e2])
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_11_diff_entity_snapshots_null():
    """O08: diffEntitySnapshots throws Error if either argument is null/undefined.
    Tests null/undefined input handling."""
    try:
        from koota import diffEntitySnapshots
        diffEntitySnapshots(None, {})
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_12_diff_world_snapshots_missing_entities():
    """O09: diffWorldSnapshots throws Error if either argument lacks an `entities` array or is null/undefined.
    Tests missing entities array."""
    try:
        from koota import diffWorldSnapshots
        diffWorldSnapshots({}, {})
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_13_entity_snapshot_method_exists():
    """PRESERVE: entity.snapshot(registry) convenience method must be added.
    Tests if entity has snapshot method."""
    try:
        from koota import createWorld, createTraitRegistry
        world = createWorld()
        entity = world.createEntity()
        # Check if snapshot method exists on entity
        return hasattr(entity, 'snapshot')
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_entity_rollback_method_exists():
    """PRESERVE: entity.rollback(registry, snapshot) convenience method must be added.
    Tests if entity has rollback method."""
    try:
        from koota import createWorld, createTraitRegistry
        world = createWorld()
        entity = world.createEntity()
        # Check if rollback method exists on entity
        return hasattr(entity, 'rollback')
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_world_snapshot_method_exists():
    """PRESERVE: world.snapshot(registry) convenience method must be added.
    Tests if world has snapshot method."""
    try:
        from koota import createWorld, createTraitRegistry
        world = createWorld()
        # Check if snapshot method exists on world
        return hasattr(world, 'snapshot')
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_16_world_rollback_method_exists():
    """PRESERVE: world.rollback(registry, checkpoint) convenience method must be added.
    Tests if world has rollback method."""
    try:
        from koota import createWorld, createTraitRegistry
        world = createWorld()
        # Check if rollback method exists on world
        return hasattr(world, 'rollback')
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_17_exported_functions():
    """PRESERVE: Export createTraitRegistry, snapshotEntity, snapshotWorld, rollbackEntity, rollbackWorld, diffEntitySnapshots, and diffWorldSnapshots from the package's public API.
    Tests if functions are available at top-level import."""
    try:
        from koota import createTraitRegistry, snapshotEntity, snapshotWorld, rollbackEntity, rollbackWorld, diffEntitySnapshots, diffWorldSnapshots
        return [
            callable(createTraitRegistry),
            callable(snapshotEntity),
            callable(snapshotWorld),
            callable(rollbackEntity),
            callable(rollbackWorld),
            callable(diffEntitySnapshots),
            callable(diffWorldSnapshots)
        ]
    except ImportError as e:
        return f"import_error: {str(e)}"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_snapshot_entity_relations_included():
    """O04: snapshotEntity includes relations with store data as deep copies, relations without store omit data.
    Tests relation data inclusion."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, relation, trait
        world = createWorld()
        parent = world.createEntity()
        child = world.createEntity()
        ChildOf = relation()  # no store
        HasItem = relation(trait({'item': ''}))  # with store
        world.add(child, ChildOf, parent)
        world.add(child, HasItem, parent, {'item': 'sword'})
        registry = createTraitRegistry(['ChildOf', ChildOf], ['HasItem', HasItem])
        snapshot = snapshotEntity(world, child, registry)
        relations = snapshot.get('relations', {})
        childof_list = relations.get('ChildOf', [])
        hasitem_list = relations.get('HasItem', [])
        # ChildOf should have targetId but no data
        # HasItem should have targetId and data
        childof_has_data = any(hasattr(r, 'data') or 'data' in r for r in childof_list)
        hasitem_has_data = any('data' in r for r in hasitem_list)
        return {
            'childof_has_data': childof_has_data,
            'hasitem_has_data': hasitem_has_data
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_diff_entity_snapshots_sorted():
    """O08: diffEntitySnapshots returns arrays sorted ascending.
    Tests sorting of returned arrays."""
    try:
        from koota import diffEntitySnapshots, createTraitRegistry
        # Create two snapshots with traits in different orders
        snap_a = {'id': 1, 'traits': {'z': {}, 'a': {}}}
        snap_b = {'id': 1, 'traits': {'a': {}, 'z': {}}}
        diff = diffEntitySnapshots(snap_a, snap_b)
        return {
            'addedTraits': diff.get('addedTraits', []),
            'removedTraits': diff.get('removedTraits', []),
            'changedTraits': diff.get('changedTraits', [])
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_rollback_entity_dangling_target():
    """O06: rollbackEntity throws Error if a relation target entity does not exist in the world.
    Tests dangling relation target handling."""
    try:
        from koota import createWorld, createTraitRegistry, snapshotEntity, rollbackEntity, relation
        world = createWorld()
        entity = world.createEntity()
        ChildOf = relation()
        # Add relation to non-existent entity (ID 999)
        world.add(entity, ChildOf, 999)
        registry = createTraitRegistry(['ChildOf', ChildOf])
        snapshot = snapshotEntity(world, entity, registry)
        # Now destroy the world or clear relations so target doesn't exist
        world.reset()
        # Attempt rollback with dangling target
        rollbackEntity(world, entity, registry, snapshot)
        return "no_error"
    except Exception as e:
        return type(e).__name__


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
