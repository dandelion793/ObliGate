import warnings


def probe_01_base_init_code():
    """O01/O02: BaseConstraint.__init__ accepts violation_error_code; default_violation_error_code class attribute is None."""
    from django.db.models.constraints import BaseConstraint
    default = BaseConstraint.default_violation_error_code
    constraint = BaseConstraint(name="test", violation_error_code="custom_code")
    return {"default_violation_error_code": default, "violation_error_code": constraint.violation_error_code}


def probe_02_base_init_code_fallback():
    """O01: BaseConstraint.__init__ with violation_error_code=None falls back to default_violation_error_code."""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code=None)
    return constraint.violation_error_code


def probe_03_base_deconstruct_code():
    """O03: BaseConstraint.deconstruct includes violation_error_code in kwargs when set and differs from default."""
    from django.db.models.constraints import BaseConstraint
    c_with = BaseConstraint(name="test", violation_error_code="my_code")
    c_without = BaseConstraint(name="test")
    _, _, kw_with = c_with.deconstruct()
    _, _, kw_without = c_without.deconstruct()
    return {
        "with_code_has_key": "violation_error_code" in kw_with,
        "with_code_value": kw_with.get("violation_error_code"),
        "without_code_has_key": "violation_error_code" in kw_without,
    }


def probe_04_check_init_code():
    """O04: CheckConstraint.__init__ accepts violation_error_code and passes to super."""
    from django.db.models.constraints import CheckConstraint
    from django.db.models.query_utils import Q
    constraint = CheckConstraint(check=Q(age__gt=0), name="test", violation_error_code="check_code")
    return constraint.violation_error_code


def probe_05_unique_init_code():
    """O05: UniqueConstraint.__init__ accepts violation_error_code and passes to super."""
    from django.db.models.constraints import UniqueConstraint
    constraint = UniqueConstraint(fields=["name"], name="test", violation_error_code="unique_code")
    return constraint.violation_error_code


def probe_06_exclusion_init_code():
    """O06: ExclusionConstraint.__init__ accepts violation_error_code and passes to super."""
    from django.contrib.postgres.constraints import ExclusionConstraint
    constraint = ExclusionConstraint(name="test", expressions=[("field", "=")], violation_error_code="excl_code")
    return constraint.violation_error_code


def probe_07_check_validate_code():
    """O07: CheckConstraint.validate passes code=self.violation_error_code to ValidationError."""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
            INSTALLED_APPS=["django.contrib.contenttypes"],
        )
    django.setup()
    from django.db import models
    from django.db.models.constraints import CheckConstraint
    from django.db.models.query_utils import Q
    from django.core.exceptions import ValidationError

    class ProbeModel7(models.Model):
        age = models.IntegerField()
        class Meta:
            app_label = "probe_test_7"

    instance = ProbeModel7(age=-1)
    constraint = CheckConstraint(check=Q(age__gt=0), name="age_gt_0", violation_error_code="invalid_age")
    try:
        constraint.validate(ProbeModel7, instance)
        return "no_error"
    except ValidationError as e:
        return e.code


def probe_08_constraint_eq_code():
    """O10/O11/O12: Constraint __eq__ compares violation_error_code."""
    from django.db.models.constraints import CheckConstraint, UniqueConstraint
    from django.db.models.query_utils import Q
    from django.contrib.postgres.constraints import ExclusionConstraint

    cc1 = CheckConstraint(check=Q(age__gt=0), name="test", violation_error_code="code_a")
    cc2 = CheckConstraint(check=Q(age__gt=0), name="test", violation_error_code="code_b")
    cc3 = CheckConstraint(check=Q(age__gt=0), name="test", violation_error_code="code_a")
    uc1 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code_a")
    uc2 = UniqueConstraint(fields=["name"], name="test", violation_error_code="code_b")
    ec1 = ExclusionConstraint(name="test", expressions=[("f", "=")], violation_error_code="code_a")
    ec2 = ExclusionConstraint(name="test", expressions=[("f", "=")], violation_error_code="code_b")
    return {
        "check_diff": cc1 == cc2,
        "check_same": cc1 == cc3,
        "unique_diff": uc1 == uc2,
        "exclusion_diff": ec1 == ec2,
    }


def probe_09_check_repr_code():
    """O13: CheckConstraint.__repr__ includes violation_error_code when set and differs from default."""
    from django.db.models.constraints import CheckConstraint
    from django.db.models.query_utils import Q
    c_with = CheckConstraint(check=Q(age__gt=0), name="test", violation_error_code="repr_code")
    c_without = CheckConstraint(check=Q(age__gt=0), name="test")
    return {
        "with_code": "violation_error_code" in repr(c_with),
        "without_code": "violation_error_code" in repr(c_without),
    }


def probe_10_unique_repr_code():
    """O14: UniqueConstraint.__repr__ includes violation_error_code when set and differs from default."""
    from django.db.models.constraints import UniqueConstraint
    c_with = UniqueConstraint(fields=["name"], name="test", violation_error_code="repr_code")
    c_without = UniqueConstraint(fields=["name"], name="test")
    return {
        "with_code": "violation_error_code" in repr(c_with),
        "without_code": "violation_error_code" in repr(c_without),
    }


def probe_11_exclusion_repr_code():
    """O15: ExclusionConstraint.__repr__ includes violation_error_code when set and differs from default."""
    from django.contrib.postgres.constraints import ExclusionConstraint
    c_with = ExclusionConstraint(name="test", expressions=[("field", "=")], violation_error_code="repr_code")
    c_without = ExclusionConstraint(name="test", expressions=[("field", "=")])
    return {
        "with_code": "violation_error_code" in repr(c_with),
        "without_code": "violation_error_code" in repr(c_without),
    }


def probe_12_deconstruct_preserve_code():
    """O16/O17/O18: Constraint deconstruct preserves violation_error_code from parent."""
    from django.db.models.constraints import CheckConstraint, UniqueConstraint
    from django.db.models.query_utils import Q
    from django.contrib.postgres.constraints import ExclusionConstraint

    cc = CheckConstraint(check=Q(age__gt=0), name="test", violation_error_code="decon_code")
    uc = UniqueConstraint(fields=["name"], name="test", violation_error_code="decon_code")
    ec = ExclusionConstraint(name="test", expressions=[("f", "=")], violation_error_code="decon_code")
    _, _, cc_kw = cc.deconstruct()
    _, _, uc_kw = uc.deconstruct()
    _, _, ec_kw = ec.deconstruct()
    return {
        "check_has_key": "violation_error_code" in cc_kw,
        "check_value": cc_kw.get("violation_error_code"),
        "unique_has_key": "violation_error_code" in uc_kw,
        "unique_value": uc_kw.get("violation_error_code"),
        "exclusion_has_key": "violation_error_code" in ec_kw,
        "exclusion_value": ec_kw.get("violation_error_code"),
    }


def probe_13_default_validate_code():
    """O19: When violation_error_code is not provided, ValidationError code is None (default preserved)."""
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
            INSTALLED_APPS=["django.contrib.contenttypes"],
        )
    django.setup()
    from django.db import models
    from django.db.models.constraints import CheckConstraint
    from django.db.models.query_utils import Q
    from django.core.exceptions import ValidationError

    class ProbeModel13(models.Model):
        age = models.IntegerField()
        class Meta:
            app_label = "probe_test_13"

    instance = ProbeModel13(age=-1)
    constraint = CheckConstraint(check=Q(age__gt=0), name="age_gt_0")
    try:
        constraint.validate(ProbeModel13, instance)
        return "no_error"
    except ValidationError as e:
        return e.code


def probe_14_positional_deprecation():
    """O20: Positional argument deprecation path maps third arg to violation_error_code."""
    from django.db.models.constraints import BaseConstraint
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        constraint = BaseConstraint("pos_name", "pos_msg", "pos_code")
    return constraint.violation_error_code


def probe_15_preserve_base_deconstruct():
    """PRESERVE: BaseConstraint.deconstruct without violation_error_code does not include it in kwargs."""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test")
    _, _, kwargs = constraint.deconstruct()
    return "violation_error_code" in kwargs


def probe_16_preserve_check_eq():
    """PRESERVE: CheckConstraint.__eq__ without violation_error_code works as before."""
    from django.db.models.constraints import CheckConstraint
    from django.db.models.query_utils import Q
    cc1 = CheckConstraint(check=Q(age__gt=0), name="test")
    cc2 = CheckConstraint(check=Q(age__gt=0), name="test")
    cc3 = CheckConstraint(check=Q(age__gt=0), name="other")
    return {"same": cc1 == cc2, "diff_name": cc1 == cc3}


def probe_17_preserve_repr_no_code():
    """PRESERVE: Constraint __repr__ without violation_error_code does not include it."""
    from django.db.models.constraints import CheckConstraint, UniqueConstraint
    from django.db.models.query_utils import Q
    cc = CheckConstraint(check=Q(age__gt=0), name="test")
    uc = UniqueConstraint(fields=["name"], name="test")
    return {
        "check": "violation_error_code" in repr(cc),
        "unique": "violation_error_code" in repr(uc),
    }


def probe_18_edge_empty_string_code():
    """O03: violation_error_code set to empty string appears in deconstruct (differs from None default)."""
    from django.db.models.constraints import BaseConstraint
    constraint = BaseConstraint(name="test", violation_error_code="")
    _, _, kwargs = constraint.deconstruct()
    return {"has_key": "violation_error_code" in kwargs, "value": kwargs.get("violation_error_code")}


def probe_19_edge_subclass_default():
    """O01/O03: Subclass with custom default_violation_error_code; None falls back, matching default excluded from deconstruct."""
    from django.db.models.constraints import BaseConstraint

    class CustomConstraint(BaseConstraint):
        default_violation_error_code = "custom_default"

    c_none = CustomConstraint(name="test", violation_error_code=None)
    c_explicit = CustomConstraint(name="test", violation_error_code="custom_default")
    c_different = CustomConstraint(name="test", violation_error_code="other")
    _, _, kw_none = c_none.deconstruct()
    _, _, kw_explicit = c_explicit.deconstruct()
    _, _, kw_different = c_different.deconstruct()
    return {
        "none_attr": c_none.violation_error_code,
        "explicit_attr": c_explicit.violation_error_code,
        "different_attr": c_different.violation_error_code,
        "none_in_deconstruct": "violation_error_code" in kw_none,
        "explicit_in_deconstruct": "violation_error_code" in kw_explicit,
        "different_in_deconstruct": "violation_error_code" in kw_different,
    }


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
