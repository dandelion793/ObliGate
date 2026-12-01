import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        INSTALLED_APPS=[],
    )
    django.setup()


def _make_cross_app_state():
    """Helper: ProjectState with M2M through model in a separate app (string ref)."""
    from django.db import models
    from django.db.migrations.state import ProjectState, ModelState

    through_state = ModelState(
        "fonte_variavel",
        "FonteVariavelModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("fonte", models.ForeignKey("fonte.FonteModel", on_delete=models.CASCADE)),
            ("variavel", models.ForeignKey("variavel.VariavelModel", on_delete=models.CASCADE)),
        ],
    )
    fonte_state = ModelState(
        "fonte",
        "FonteModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("variaveis", models.ManyToManyField(
                "variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel"
            )),
        ],
    )
    variavel_state = ModelState(
        "variavel",
        "VariavelModel",
        [("id", models.BigAutoField(primary_key=True))],
    )
    return ProjectState(
        {
            ("fonte", "fontemodel"): fonte_state,
            ("fonte_variavel", "fontevariavelmodel"): through_state,
            ("variavel", "variavelmodel"): variavel_state,
        }
    )


def _make_same_app_state():
    """Helper: ProjectState with M2M through model in the same app (string ref)."""
    from django.db import models
    from django.db.migrations.state import ProjectState, ModelState

    through_state = ModelState(
        "fonte",
        "FonteVariavelModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("fonte", models.ForeignKey("fonte.FonteModel", on_delete=models.CASCADE)),
            ("variavel", models.ForeignKey("variavel.VariavelModel", on_delete=models.CASCADE)),
        ],
    )
    fonte_state = ModelState(
        "fonte",
        "FonteModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("variaveis", models.ManyToManyField(
                "variavel.VariavelModel", through="fonte.FonteVariavelModel"
            )),
        ],
    )
    variavel_state = ModelState(
        "variavel",
        "VariavelModel",
        [("id", models.BigAutoField(primary_key=True))],
    )
    return ProjectState(
        {
            ("fonte", "fontemodel"): fonte_state,
            ("fonte", "fontevariavelmodel"): through_state,
            ("variavel", "variavelmodel"): variavel_state,
        }
    )


def probe_01_through_type_cross_app():
    """O01: When a ManyToManyField uses a through model as a cross-app string reference,
    field.remote_field.through must be resolved to a model class after rendering from
    ProjectState, not left as a str."""
    from django.db import models
    from django.db.migrations.state import ProjectState, ModelState

    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    if isinstance(through, str):
        return ("str", through)
    elif hasattr(through, "_meta"):
        return ("model", through._meta.label_lower)
    else:
        return ("other", type(through).__name__)


def probe_02_through_meta_auto_created_cross_app():
    """O02: field.remote_field.through._meta.auto_created must be accessible on a
    rendered model whose M2M through is a cross-app string reference — the path
    that schema_editor.create_model() uses at line 453."""
    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    # This will raise AttributeError in buggy code; in fixed code it returns bool
    return through._meta.auto_created


def probe_03_through_meta_db_table_cross_app():
    """O03: field.remote_field.through._meta.db_table must be accessible on a
    rendered model whose M2M through is a cross-app string reference — the path
    that schema_editor.delete_model() uses when inspecting through models."""
    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    return through._meta.db_table


def probe_04_through_type_same_app():
    """O04: Existing behaviour — when the through model is in the same app as a
    string reference, field.remote_field.through must still resolve to a model
    class after rendering."""
    ps = _make_same_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    if isinstance(through, str):
        return ("str", through)
    elif hasattr(through, "_meta"):
        return ("model", through._meta.label_lower)
    else:
        return ("other", type(through).__name__)


def probe_05_through_meta_auto_created_same_app():
    """O04: Existing behaviour — through._meta.auto_created must be accessible
    when the through model is in the same app (no regression)."""
    ps = _make_same_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    return through._meta.auto_created


def probe_06_create_model_operation_state_forwards():
    """O05: CreateModel.state_forwards must produce a ModelState whose rendered
    model has through resolved (not a str) for cross-app through references."""
    from django.db import models
    from django.db.migrations.operations.models import CreateModel
    from django.db.migrations.state import ProjectState, ModelState

    variavel_state = ModelState(
        "variavel", "VariavelModel",
        [("id", models.BigAutoField(primary_key=True))],
    )
    through_state = ModelState(
        "fonte_variavel", "FonteVariavelModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("fonte", models.ForeignKey("fonte.FonteModel", on_delete=models.CASCADE)),
            ("variavel", models.ForeignKey("variavel.VariavelModel", on_delete=models.CASCADE)),
        ],
    )
    base_state = ProjectState(
        {
            ("variavel", "variavelmodel"): variavel_state,
            ("fonte_variavel", "fontevariavelmodel"): through_state,
        }
    )
    op = CreateModel(
        name="FonteModel",
        fields=[
            ("id", models.BigAutoField(primary_key=True)),
            ("variaveis", models.ManyToManyField(
                "variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel"
            )),
        ],
    )
    op.state_forwards("fonte", base_state)
    rendered = base_state.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    if isinstance(through, str):
        return ("str", through)
    elif hasattr(through, "_meta"):
        return ("model", through._meta.label_lower)
    else:
        return ("other", type(through).__name__)


def probe_07_alter_field_through_resolution():
    """O05: After AlterField on an M2M with cross-app through string, the rendered
    model's through must be resolved to a model class, not a str."""
    from django.db import models
    from django.db.migrations.operations.fields import AlterField
    from django.db.migrations.state import ProjectState, ModelState

    ps = _make_cross_app_state()
    new_m2m = models.ManyToManyField(
        "variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel"
    )
    op = AlterField(model_name="FonteModel", name="variaveis", field=new_m2m)
    op.state_forwards("fonte", ps)
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    if isinstance(through, str):
        return ("str", through)
    elif hasattr(through, "_meta"):
        return ("model", through._meta.label_lower)
    else:
        return ("other", type(through).__name__)


def probe_08_remove_field_m2m_cross_app():
    """O05: RemoveField on an M2M with cross-app through string must complete
    state_forwards without error and the field must be gone from the model."""
    from django.db import models
    from django.db.migrations.operations.fields import RemoveField
    from django.db.migrations.state import ProjectState, ModelState

    ps = _make_cross_app_state()
    op = RemoveField(model_name="FonteModel", name="variaveis")
    op.state_forwards("fonte", ps)
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field_names = [f.name for f in rendered._meta.get_fields()]
    return "variaveis" not in field_names


def probe_09_rename_model_through_reference_update():
    """O05: After RenameModel on the model that owns the M2M, the through
    reference on the rendered model must still be resolved (not a str)."""
    from django.db import models
    from django.db.migrations.operations.models import RenameModel
    from django.db.migrations.state import ProjectState, ModelState

    ps = _make_cross_app_state()
    op = RenameModel(old_name="FonteModel", new_name="SourceModel")
    op.state_forwards("fonte", ps)
    rendered = ps.apps.get_model("fonte", "SourceModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    if isinstance(through, str):
        return ("str", through)
    elif hasattr(through, "_meta"):
        return ("model", through._meta.label_lower)
    else:
        return ("other", type(through).__name__)


def probe_10_modelstate_allows_string_through():
    """O06: ModelState sanity check must allow string references for through in
    ModelState.fields — creating a ModelState with a string through must not
    raise an error."""
    from django.db import models
    from django.db.migrations.state import ModelState

    ms = ModelState(
        "fonte",
        "FonteModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("variaveis", models.ManyToManyField(
                "variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel"
            )),
        ],
    )
    m2m_field = ms.fields["variaveis"]
    through = m2m_field.remote_field.through
    # At ModelState level, string through references must be preserved
    return isinstance(through, str)


def probe_11_modelstate_through_string_preserved_in_fields():
    """O06: The ModelState.fields dict must preserve the through value as a string
    reference when that is what was provided — the sanity check at state.py line
    ~745 must not convert or reject it."""
    from django.db import models
    from django.db.migrations.state import ModelState

    ms = ModelState(
        "myapp",
        "MyModel",
        [
            ("id", models.BigAutoField(primary_key=True)),
            ("tags", models.ManyToManyField("other.Tag", through="other.TagThrough")),
        ],
    )
    field = ms.fields["tags"]
    return field.remote_field.through


def probe_12_auto_created_m2m_no_through():
    """PRESERVE: M2M without an explicit through model must still work —
    Django auto-creates the through model and field.remote_field.through._meta
    must be accessible."""
    from django.db import models
    from django.db.migrations.state import ProjectState, ModelState

    ps = ProjectState(
        {
            ("myapp", "mymodel"): ModelState(
                "myapp",
                "MyModel",
                [
                    ("id", models.BigAutoField(primary_key=True)),
                    ("tags", models.ManyToManyField("other.Tag")),
                ],
            ),
            ("other", "tag"): ModelState(
                "other", "Tag", [("id", models.BigAutoField(primary_key=True))]
            ),
        }
    )
    rendered = ps.apps.get_model("myapp", "MyModel")
    field = rendered._meta.get_field("tags")
    through = field.remote_field.through
    return (type(through).__name__, through._meta.auto_created)


def probe_13_schema_editor_create_model_cross_app():
    """O02: schema_editor.create_model() must not raise AttributeError when the
    M2M through model is defined in a separate app. Uses collect_sql=True to
    avoid actual DDL execution but still exercise the Python-level check at
    line 453 of base/schema.py."""
    from django.db import connection

    ps = _make_cross_app_state()
    model = ps.apps.get_model("fonte", "FonteModel")
    # collect_sql=True prevents actual DDL but Python-level attribute access
    # (field.remote_field.through._meta.auto_created) still runs
    with connection.schema_editor(collect_sql=True) as editor:
        editor.create_model(model)
    return "ok"


def probe_14_schema_editor_delete_model_cross_app():
    """O03: schema_editor.delete_model() must not raise AttributeError when the
    M2M through model is defined in a separate app. Uses collect_sql=True."""
    from django.db import connection

    ps = _make_cross_app_state()
    model = ps.apps.get_model("fonte", "FonteModel")
    with connection.schema_editor(collect_sql=True) as editor:
        editor.delete_model(model)
    return "ok"


def probe_15_through_model_label_cross_app():
    """O01: After rendering, the resolved through model must have the correct
    app_label and model_name matching the original string reference."""
    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    # In buggy code this raises AttributeError; in fixed code it returns meta info
    return (through._meta.app_label, through._meta.model_name)


def probe_16_cross_app_through_not_auto_created():
    """O02/O03: An explicitly defined through model (not auto-created) must report
    auto_created=False after resolution, so schema_editor skips creating the
    implicit M2M table."""
    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    return through._meta.auto_created


def probe_17_m2m_field_many_to_many_attribute():
    """PRESERVE: The many_to_many attribute on the M2M field must remain True
    regardless of whether through is a string or resolved model class."""
    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    return field.many_to_many


def probe_18_through_model_fields_accessible():
    """PRESERVE: After resolution, the through model's local fields must be
    accessible and contain the expected FK fields."""
    ps = _make_cross_app_state()
    rendered = ps.apps.get_model("fonte", "FonteModel")
    field = rendered._meta.get_field("variaveis")
    through = field.remote_field.through
    field_names = sorted(f.name for f in through._meta.local_fields)
    return field_names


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
