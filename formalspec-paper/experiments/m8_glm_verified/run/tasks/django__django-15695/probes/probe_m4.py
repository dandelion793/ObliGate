import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=['django.contrib.contenttypes', 'django.contrib.auth'],
        DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}
    )
    django.setup()

from django.db.migrations.state import ProjectState, ModelState
from django.db.migrations.operations.models import RenameIndex
from django.db import models


class FakeConnection:
    alias = 'default'
    features = type('Features', (), {'can_rollback_ddl': True})()


class FakeSchemaEditor:
    def __init__(self, constraint_names=None):
        self.executed_sql = []
        self.connection = FakeConnection()
        self._constraint_names_map = constraint_names or {}

    def execute(self, sql, params=()):
        self.executed_sql.append(str(sql))

    def _constraint_names(self, model, column_names, index=True):
        key = (model._meta.db_table, tuple(column_names))
        return self._constraint_names_map.get(key, ["auto_" + "_".join(column_names)])

    def _rename_index_sql(self, model, old_name, new_name):
        return f"ALTER INDEX {old_name} RENAME TO {new_name}"

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass


def get_base_state(with_index_together=True, with_named_index=False):
    options = {}
    indexes = []
    if with_index_together:
        options["index_together"] = {("a", "b")}
    if with_named_index:
        indexes.append(models.Index(fields=["a", "b"], name="old_idx"))

    model_state = ModelState(
        "tests", "Pony",
        [("id", models.AutoField(primary_key=True)), ("a", models.IntegerField()), ("b", models.IntegerField())],
        options=options,
        indexes=indexes
    )
    return ProjectState({"tests.pony": model_state})


def probe_01_state_forwards_old_fields():
    """O05: state_forwards for RenameIndex with old_fields set should continue to add the index with the new name and remove the old index_together entry."""
    state = get_base_state(with_index_together=True)
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", state)
    model_state = state.models['tests', 'pony']
    index_together = model_state.options.get('index_together')
    index_names = sorted([idx.name for idx in model_state.indexes])
    return {"index_together": index_together, "index_names": index_names}


def probe_02_db_forwards_old_fields():
    """O04: database_forwards for RenameIndex with old_fields set should continue to look up the auto-generated index name via schema_editor._constraint_names and rename it to self.new_name."""
    from_state = get_base_state(with_index_together=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor()
    op.database_forwards("tests", editor, from_state, to_state)
    return editor.executed_sql


def probe_03_db_backwards_old_fields():
    """O01: database_backwards in RenameIndex class should rename the index from self.new_name back to the original auto-generated name when self.old_fields is set, instead of being a no-op."""
    from_state = get_base_state(with_index_together=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor()
    op.database_backwards("tests", editor, to_state, from_state)
    return editor.executed_sql


def probe_04_db_backwards_old_name():
    """O03: database_backwards for RenameIndex with old_name set should continue to swap new_name/old_name and delegate to database_forwards."""
    from_state = get_base_state(with_named_index=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_name="old_idx", new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor()
    op.database_backwards("tests", editor, to_state, from_state)
    return editor.executed_sql


def probe_05_db_forwards_backwards_forwards_old_fields():
    """O02: After database_backwards restores the original auto-generated index name, re-applying database_forwards should succeed without raising a ProgrammingError."""
    from_state = get_base_state(with_index_together=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor()
    op.database_forwards("tests", editor, from_state, to_state)
    op.database_backwards("tests", editor, to_state, from_state)
    op.database_forwards("tests", editor, from_state, to_state)
    return editor.executed_sql


def probe_06_deconstruct_old_fields():
    """PRESERVE: deconstruct for RenameIndex with old_fields should return the correct definition."""
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    return op.deconstruct()


def probe_07_deconstruct_old_name():
    """PRESERVE: deconstruct for RenameIndex with old_name should return the correct definition."""
    op = RenameIndex("Pony", old_name="old_idx", new_name="new_idx")
    return op.deconstruct()


def probe_08_init_validation_both():
    """PRESERVE: RenameIndex initialization should raise ValueError if both old_name and old_fields are provided."""
    try:
        RenameIndex("Pony", old_name="old_idx", old_fields=("a", "b"), new_name="new_idx")
        return None
    except ValueError as e:
        return str(e)


def probe_09_init_validation_neither():
    """PRESERVE: RenameIndex initialization should raise ValueError if neither old_name nor old_fields are provided."""
    try:
        RenameIndex("Pony", new_name="new_idx")
        return None
    except ValueError as e:
        return str(e)


def probe_10_state_forwards_old_name():
    """PRESERVE: state_forwards for RenameIndex with old_name should rename the index in the state."""
    state = get_base_state(with_named_index=True)
    op = RenameIndex("Pony", old_name="old_idx", new_name="new_idx")
    op.state_forwards("tests", state)
    model_state = state.models['tests', 'pony']
    index_names = [idx.name for idx in model_state.indexes]
    return index_names


def probe_11_db_forwards_old_name():
    """PRESERVE: database_forwards for RenameIndex with old_name should rename the index using schema_editor."""
    from_state = get_base_state(with_named_index=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_name="old_idx", new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor()
    op.database_forwards("tests", editor, from_state, to_state)
    return editor.executed_sql


def probe_12_describe_old_fields():
    """PRESERVE: describe for RenameIndex with old_fields should return a descriptive string."""
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    return op.describe()


def probe_13_describe_old_name():
    """PRESERVE: describe for RenameIndex with old_name should return a descriptive string."""
    op = RenameIndex("Pony", old_name="old_idx", new_name="new_idx")
    return op.describe()


def probe_14_db_backwards_old_fields_uses_auto_name():
    """O01: database_backwards with old_fields should use the auto-generated name from to_state to rename the index back."""
    from_state = get_base_state(with_index_together=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor(constraint_names={("tests_pony", ("a", "b")): ["custom_auto_idx"]})
    op.database_backwards("tests", editor, to_state, from_state)
    return editor.executed_sql


def probe_15_multiple_backwards_forwards_old_name():
    """PRESERVE: Multiple backwards and forwards applications for old_name should produce consistent SQL."""
    from_state = get_base_state(with_named_index=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_name="old_idx", new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor()
    op.database_forwards("tests", editor, from_state, to_state)
    op.database_backwards("tests", editor, to_state, from_state)
    op.database_forwards("tests", editor, from_state, to_state)
    return editor.executed_sql


def probe_16_state_forwards_preserves_other_options():
    """PRESERVE: state_forwards with old_fields should preserve other model options like verbose_name."""
    model_state = ModelState(
        "tests", "Pony",
        [("id", models.AutoField(primary_key=True)), ("a", models.IntegerField()), ("b", models.IntegerField())],
        options={"index_together": {("a", "b")}, "verbose_name": "My Pony"}
    )
    state = ProjectState({"tests.pony": model_state})
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", state)
    model_state = state.models['tests', 'pony']
    return model_state.options.get('verbose_name')


def probe_17_db_forwards_old_fields_multiple_constraints():
    """PRESERVE: database_forwards with old_fields should raise ValueError if multiple constraint names are found."""
    from_state = get_base_state(with_index_together=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor(constraint_names={("tests_pony", ("a", "b")): ["idx1", "idx2"]})
    try:
        op.database_forwards("tests", editor, from_state, to_state)
        return None
    except ValueError as e:
        return str(e)


def probe_18_db_backwards_old_fields_no_constraint():
    """O01: database_backwards with old_fields should handle the case where the constraint is not found gracefully or raise an error."""
    from_state = get_base_state(with_index_together=True)
    to_state = from_state.clone()
    op = RenameIndex("Pony", old_fields=("a", "b"), new_name="new_idx")
    op.state_forwards("tests", to_state)
    editor = FakeSchemaEditor(constraint_names={("tests_pony", ("a", "b")): []})
    try:
        op.database_backwards("tests", editor, to_state, from_state)
        return editor.executed_sql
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
