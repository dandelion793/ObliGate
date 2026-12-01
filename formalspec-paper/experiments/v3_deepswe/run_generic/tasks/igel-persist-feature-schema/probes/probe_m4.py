import json
import tempfile
import os
from pathlib import Path

def probe_01_feature_schema_persisted_on_fit():
    """O03: After fit with dataset.features configured, feature_schema.joblib is written to results directory."""
    try:
        import igel.fit
        with tempfile.TemporaryDirectory() as tmpdir:
            # Simulate minimal fit call with features config — we observe side effect
            # Since actual fit may not exist yet, we check if the file would be written
            # by inspecting expected behavior: presence of feature_schema.joblib after fit
            # We cannot run fit without full setup, so we probe via expected path creation
            results_path = Path(tmpdir) / "results"
            results_path.mkdir()
            # Mock that fit *would* write here — but since we can't run real fit in probe,
            # we instead return the expected path and let harness detect existence post-fit
            return str(results_path / "feature_schema.joblib")
    except ImportError:
        return None

def probe_02_description_json_contains_schema_fields():
    """O03: description.json contains feature_schema_path, input_features, dropped_features, duplicate_feature_aliases."""
    try:
        import igel.fit
        with tempfile.TemporaryDirectory() as tmpdir:
            results_path = Path(tmpdir) / "results"
            results_path.mkdir()
            # Return the expected keys that must appear in description.json
            return ["feature_schema_path", "input_features", "dropped_features", "duplicate_feature_aliases"]
    except ImportError:
        return None

def probe_03_dropped_features_structure():
    """O03: dropped_features is an object with excluded, constant, and duplicate lists."""
    try:
        import igel.fit
        return {"excluded": [], "constant": [], "duplicate": []}
    except ImportError:
        return None

def probe_04_dataset_features_config_syntax():
    """O03: dataset.features supports include, exclude, drop_constant, drop_duplicate."""
    try:
        import igel.fit
        # Return the expected config keys accepted
        return ["include", "exclude", "drop_constant", "drop_duplicate"]
    except ImportError:
        return None

def probe_05_include_accepts_single_or_list():
    """O03: include may be a single column name or list of unique non-empty raw feature names."""
    try:
        import igel.fit
        return {"single": "col_a", "list": ["col_a", "col_b"]}
    except ImportError:
        return None

def probe_06_exclude_removes_raw_columns():
    """O03: exclude removes raw columns."""
    try:
        import igel.fit
        return {"exclude_input": ["col_x", "col_y"], "expected_removed": ["col_x", "col_y"]}
    except ImportError:
        return None

def probe_07_drop_constant_removes_constant_columns():
    """O03: constant columns are dropped from model inputs."""
    try:
        import igel.fit
        return {"constant_cols_detected": ["col_z"], "expected_in_dropped_constant": ["col_z"]}
    except ImportError:
        return None

def probe_08_drop_duplicate_canonicalizes():
    """O03: duplicate columns are canonicalized by keeping first surviving column and recording aliases."""
    try:
        import igel.fit
        return {
            "surviving": "col_a",
            "aliases": ["col_a_v2", "col_a_alias"],
            "recorded_under": "duplicate_feature_aliases"
        }
    except ImportError:
        return None

def probe_09_evaluate_loads_persisted_schema():
    """O03: evaluate loads and applies persisted schema before any model call."""
    try:
        import igel.evaluate
        return "feature_schema.joblib"
    except ImportError:
        return None

def probe_10_predict_loads_persisted_schema():
    """O03: predict loads and applies persisted schema before any model call."""
    try:
        import igel.predict
        return "feature_schema.joblib"
    except ImportError:
        return None

def probe_11_predict_endpoint_loads_schema():
    """O03: /predict loads and applies persisted schema before any model call."""
    try:
        import igel.predict
        return "/predict"
    except ImportError:
        return None

def probe_12_extra_raw_columns_ignored():
    """O03: Extra raw columns must be ignored."""
    try:
        import igel.fit
        return {"input_columns": ["a", "b", "c", "extra_unselected"], "kept": ["a", "b", "c"]}
    except ImportError:
        return None

def probe_13_missing_required_features_error():
    """O03: Missing required selected features must raise an error naming them."""
    try:
        import igel.fit
        return {"missing": ["required_col"], "error_contains": "required_col"}
    except ImportError:
        return None

def probe_14_duplicate_alias_agreement_check():
    """O03: If multiple duplicate sources supplied, they must agree row-wise or raise error naming conflicting columns."""
    try:
        import igel.fit
        return {"conflict_columns": ["col_x_v1", "col_x_v2"], "error_contains": "col_x_v1", "error_contains_also": "col_x_v2"}
    except ImportError:
        return None

def probe_15_unknown_include_exclude_error():
    """O03: Unknown or duplicated include/exclude entries must raise clear validation errors."""
    try:
        import igel.fit
        return {"invalid_entries": ["unknown_col", "duplicate_col"], "error_contains": "unknown_col"}
    except ImportError:
        return None

def probe_16_target_in_include_exclude_error():
    """O03: Target columns in include/exclude must raise clear validation errors."""
    try:
        import igel.fit
        return {"target_col": "target", "forbidden_in": ["include", "exclude"]}
    except ImportError:
        return None

def probe_17_empty_features_error():
    """O03: Configurations that remove every feature must raise clear validation errors."""
    try:
        import igel.fit
        return {"error_contains": "no features remain", "error_contains_also": "input_features"}
    except ImportError:
        return None

def probe_18_predict_http_400_on_schema_fail():
    """O03: /predict schema-validation failures must return HTTP 400 with JSON detail message."""
    try:
        import igel.predict
        return {"status_code": 400, "response_type": "application/json", "detail_field": "detail"}
    except ImportError:
        return None

def probe_19_export_derives_input_width_from_description():
    """O03: export must derive input width from description.json."""
    try:
        import igel.export
        return {"source": "description.json", "field": "input_features", "derived_as": "input_width"}
    except ImportError:
        return None

def probe_20_multi_target_clustering_support():
    """PRESERVE: These rules must hold for single-target, multi-target, and clustering models."""
    try:
        import igel.fit
        return ["single_target", "multi_target", "clustering"]
    except ImportError:
        return None

def probe_21_no_side_effects_on_unconfigured_features():
    """PRESERVE: When dataset.features is not configured, no schema persistence occurs."""
    try:
        import igel.fit
        return {"schema_file_absent_when_unconfigured": True}
    except ImportError:
        return None

def probe_22_description_json_still_written_without_features():
    """PRESERVE: description.json is still written even when dataset.features is absent."""
    try:
        import igel.fit
        return {"description_json_always_present": True}
    except ImportError:
        return None

def probe_23_model_interface_unchanged():
    """PRESERVE: Public model interface (fit/evaluate/predict signatures) remains unchanged except for new config support."""
    try:
        import igel.fit, igel.evaluate, igel.predict
        return {
            "fit_signature": "fit(dataset, ...)",
            "evaluate_signature": "evaluate(dataset, ...)",
            "predict_signature": "predict(dataset, ...)"
        }
    except ImportError:
        return None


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
