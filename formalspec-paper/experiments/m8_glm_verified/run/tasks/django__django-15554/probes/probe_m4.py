"""Behaviour probes for FilteredRelation same-relation bug fix."""


def _ensure_setup():
    """Configure Django so the test models are importable."""
    from django.conf import settings
    if not settings.configured:
        import sys
        import os
        # Locate the Django tests/ directory so 'filtered_relation' app is importable
        for base in [os.getcwd(), os.path.dirname(os.path.abspath(__file__))]:
            for suffix in ["tests", os.path.join("..", "tests"), os.path.join("..", "..", "tests")]:
                candidate = os.path.normpath(os.path.join(base, suffix))
                if os.path.isdir(candidate):
                    abs_dir = os.path.abspath(candidate)
                    if abs_dir not in sys.path:
                        sys.path.insert(0, abs_dir)
                    break
        settings.configure(
            DATABASES={
                "default": {
                    "ENGINE": "django.db.backends.sqlite3",
                    "NAME": ":memory:",
                }
            },
            INSTALLED_APPS=[
                "django.contrib.contenttypes",
                "django.contrib.auth",
                "filtered_relation",
            ],
            DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
        )
        import django
        django.setup()


# ---------------------------------------------------------------------------
# O05 – single FilteredRelation still works
# ---------------------------------------------------------------------------

def probe_01_single_filtered_relation_join_count():
    """O05: Single FilteredRelation on a relation produces one filtered JOIN."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        )
    ).filter(new_reservations__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


# ---------------------------------------------------------------------------
# O01 / O02 – two FilteredRelations, same relation_name, different conditions
# ---------------------------------------------------------------------------

def probe_02_two_filtered_relations_same_relation_join_count():
    """O01: setup_joins creates a separate JOIN for each FilteredRelation on the same relation_name."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
    ).filter(new_reservations__isnull=False, stopped_reservations__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


def probe_07_both_conditions_in_sql():
    """O02: Generated SQL contains both FilteredRelation conditions in separate JOIN ON clauses."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
    ).filter(new_reservations__isnull=False, stopped_reservations__isnull=False)

    sql_lower = str(qs.query).lower()
    # The word "stopped" is distinctive; "new" could collide with SQL keywords,
    # so also look for the column name "state" appearing more than once.
    has_stopped = "stopped" in sql_lower
    state_count = sql_lower.count('"state"') + sql_lower.count(".state")
    return {"has_stopped_condition": has_stopped, "state_column_refs": state_count}


def probe_13_three_filtered_relations_same_relation_join_count():
    """O01: Three FilteredRelations on same relation_name produce three JOINs."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        fr_new=FilteredRelation("reservations", condition=Q(reservations__state="new")),
        fr_stopped=FilteredRelation("reservations", condition=Q(reservations__state="stopped")),
        fr_any=FilteredRelation("reservations", condition=Q(reservations__state__in=["new", "stopped"])),
    ).filter(fr_new__isnull=False, fr_stopped__isnull=False, fr_any__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


# ---------------------------------------------------------------------------
# O03 – _filtered_relations dict keyed by alias
# ---------------------------------------------------------------------------

def probe_03_filtered_relations_dict_keys():
    """O03: add_filtered_relation stores each FilteredRelation keyed by its alias."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
    )

    query = qs.query
    keys = sorted(query._filtered_relations.keys())
    relation_names = [
        query._filtered_relations[k].relation_name for k in keys
    ]
    return {"keys": keys, "relation_names": relation_names}


# ---------------------------------------------------------------------------
# O04 – table_alias does not reuse when filtered_relation differs
# ---------------------------------------------------------------------------

def probe_04_alias_map_reservation_aliases():
    """O04: alias_map has separate entries for each FilteredRelation on the same table."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
    ).filter(new_reservations__isnull=False, stopped_reservations__isnull=False)

    # Force query resolution
    str(qs.query)

    query = qs.query
    reservation_table = "filtered_relation_reservation"
    aliases_info = []
    for alias, join_obj in query.alias_map.items():
        tbl = getattr(join_obj, "table_name", None)
        if tbl == reservation_table:
            fr = getattr(join_obj, "filtered_relation", None)
            fr_alias = fr.alias if fr else None
            aliases_info.append({"alias": alias, "filtered_relation_alias": fr_alias})

    return {"count": len(aliases_info), "entries": aliases_info}


def probe_14_join_filtered_relation_attribute():
    """O04: Each Join for a FilteredRelation carries the correct filtered_relation alias."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
    ).filter(new_reservations__isnull=False, stopped_reservations__isnull=False)

    str(qs.query)  # force resolution

    query = qs.query
    reservation_table = "filtered_relation_reservation"
    fr_aliases = []
    for _alias, join_obj in query.alias_map.items():
        if getattr(join_obj, "table_name", None) == reservation_table:
            fr = getattr(join_obj, "filtered_relation", None)
            fr_aliases.append(fr.alias if fr else None)

    return sorted(a for a in fr_aliases if a is not None)


# ---------------------------------------------------------------------------
# O06 – different relation_names each produce their own JOINs
# ---------------------------------------------------------------------------

def probe_05_different_relation_names_join_count():
    """O06: FilteredRelations with different relation_names produce separate JOINs."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        new_rentals=FilteredRelation(
            "rental_sessions", condition=Q(rental_sessions__state="new")
        ),
    ).filter(new_reservations__isnull=False, new_rentals__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


# ---------------------------------------------------------------------------
# O07 – annotation references resolve to correct distinct JOIN aliases
# ---------------------------------------------------------------------------

def probe_06_annotation_distinct_table_refs():
    """O07: Annotations via FilteredRelation aliases resolve to distinct JOIN aliases."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q, F
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
        new_state=F("new_reservations__state"),
        stopped_state=F("stopped_reservations__state"),
    ).values("new_state", "stopped_state")

    sql = str(qs.query).lower()
    # Count how many times the reservation table name appears in FROM/JOIN
    reservation_refs = sql.count("filtered_relation_reservation")
    return reservation_refs


def probe_16_case_when_annotation():
    """O07: Case/When with FilteredRelation aliases resolves to correct JOINs."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q, F, Case, When
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        stopped_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="stopped")
        ),
        new_borrower=F("new_reservations__borrower_id"),
    ).annotate(
        final_borrower=Case(
            When(new_borrower__isnull=True, then=F("stopped_reservations__borrower_id")),
            default=F("new_borrower"),
        )
    )

    sql = str(qs.query).lower()
    reservation_refs = sql.count("filtered_relation_reservation")
    has_stopped = "stopped" in sql
    return {"reservation_table_refs": reservation_refs, "has_stopped_condition": has_stopped}


# ---------------------------------------------------------------------------
# PRESERVE – existing behaviour that must not change
# ---------------------------------------------------------------------------

def probe_08_filtered_relation_equality():
    """PRESERVE: FilteredRelation equality compares relation_name, alias, and condition."""
    from django.db.models.query_utils import FilteredRelation, Q

    fr1 = FilteredRelation("reservations", condition=Q(reservations__state="new"))
    fr1.alias = "a"
    fr2 = FilteredRelation("reservations", condition=Q(reservations__state="new"))
    fr2.alias = "a"
    fr3 = FilteredRelation("reservations", condition=Q(reservations__state="stopped"))
    fr3.alias = "b"
    return {"same_is_equal": fr1 == fr2, "diff_is_not_equal": fr1 != fr3}


def probe_09_filtered_relation_clone():
    """PRESERVE: FilteredRelation.clone() produces an equal but distinct object."""
    from django.db.models.query_utils import FilteredRelation, Q

    fr = FilteredRelation("reservations", condition=Q(reservations__state="new"))
    fr.alias = "new_res"
    fr.path = ["T1"]
    clone = fr.clone()
    return {
        "equal": fr == clone,
        "same_relation_name": fr.relation_name == clone.relation_name,
        "same_alias": fr.alias == clone.alias,
        "same_condition": fr.condition == clone.condition,
        "same_path": fr.path == clone.path,
        "different_object": fr is not clone,
    }


def probe_10_empty_relation_name_raises():
    """PRESERVE: FilteredRelation with empty relation_name raises ValueError."""
    from django.db.models.query_utils import FilteredRelation, Q
    FilteredRelation("", condition=Q())


def probe_11_non_q_condition_raises():
    """PRESERVE: FilteredRelation with non-Q condition raises ValueError."""
    from django.db.models.query_utils import FilteredRelation
    FilteredRelation("reservations", condition="not_a_q")


def probe_12_single_filtered_relation_annotation():
    """PRESERVE/O05: Single FilteredRelation used in annotation produces correct SQL."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q, F
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        new_reservations=FilteredRelation(
            "reservations", condition=Q(reservations__state="new")
        ),
        new_state=F("new_reservations__state"),
    ).values("new_state")

    sql = str(qs.query).lower()
    has_reservation = "filtered_relation_reservation" in sql
    has_state = "state" in sql
    return {"has_reservation_join": has_reservation, "has_state_column": has_state}


def probe_17_filtered_relation_default_condition():
    """PRESERVE: FilteredRelation with default Q() condition (no filter) still joins."""
    _ensure_setup()
    from django.db.models import FilteredRelation
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        all_reservations=FilteredRelation("reservations")
    ).filter(all_reservations__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


def probe_18_filtered_relation_on_forward_fk():
    """PRESERVE: FilteredRelation on a forward FK relation works correctly."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Reservation

    qs = Reservation.objects.alias(
        available_book=FilteredRelation(
            "book", condition=Q(book__state="available")
        )
    ).filter(available_book__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


def probe_15_same_condition_same_relation_join_count():
    """Edge case: Two FilteredRelations with identical condition on same relation_name."""
    _ensure_setup()
    from django.db.models import FilteredRelation, Q
    from filtered_relation.models import Book

    qs = Book.objects.alias(
        fr_a=FilteredRelation("reservations", condition=Q(reservations__state="new")),
        fr_b=FilteredRelation("reservations", condition=Q(reservations__state="new")),
    ).filter(fr_a__isnull=False, fr_b__isnull=False)

    sql = str(qs.query).upper()
    join_count = sql.count("INNER JOIN") + sql.count("LEFT OUTER JOIN")
    return join_count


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
