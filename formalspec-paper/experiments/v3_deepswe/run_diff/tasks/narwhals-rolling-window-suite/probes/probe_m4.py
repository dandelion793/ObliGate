import sys
from typing import Any, List, Tuple

def probe_01_rolling_min_signature() -> Tuple[str, str]:
    """O01: Check that rolling_min exists on Expr and Series with correct signature.
    All patches add the method to docs, but we need to verify it's callable with expected params.
    """
    try:
        import narwhals as nw
        # Try to access the method without calling it (getattr)
        expr_has_min = hasattr(nw.Expr, 'rolling_min')
        series_has_min = hasattr(nw.Series, 'rolling_min')
        return (str(expr_has_min), str(series_has_min))
    except Exception as e:
        return (f"ERROR: {type(e).__name__}", f"ERROR: {type(e).__name__}")

def probe_02_rolling_max_signature() -> Tuple[str, str]:
    """O02: Check that rolling_max exists on Expr and Series with correct signature."""
    try:
        import narwhals as nw
        expr_has_max = hasattr(nw.Expr, 'rolling_max')
        series_has_max = hasattr(nw.Series, 'rolling_max')
        return (str(expr_has_max), str(series_has_max))
    except Exception as e:
        return (f"ERROR: {type(e).__name__}", f"ERROR: {type(e).__name__}")

def probe_03_rolling_median_signature() -> Tuple[str, str]:
    """O03: Check that rolling_median exists on Expr and Series with correct signature."""
    try:
        import narwhals as nw
        expr_has_med = hasattr(nw.Expr, 'rolling_median')
        series_has_med = hasattr(nw.Series, 'rolling_median')
        return (str(expr_has_med), str(series_has_med))
    except Exception as e:
        return (f"ERROR: {type(e).__name__}", f"ERROR: {type(e).__name__}")

def probe_04_rolling_quantile_signature() -> Tuple[str, str]:
    """O04: Check that rolling_quantile exists on Expr and Series with correct signature."""
    try:
        import narwhals as nw
        expr_has_quant = hasattr(nw.Expr, 'rolling_quantile')
        series_has_quant = hasattr(nw.Series, 'rolling_quantile')
        return (str(expr_has_quant), str(series_has_quant))
    except Exception as e:
        return (f"ERROR: {type(e).__name__}", f"ERROR: {type(e).__name__}")

def probe_05_rolling_min_default_min_samples() -> str:
    """O05: Verify rolling_min defaults min_samples to window_size when None is passed.
    This tests the parameter handling logic - some patches may not handle None correctly.
    O05 [A vs B vs C vs E vs H vs K vs N vs P vs R vs S vs T vs U]: Different patches implement min_samples defaulting differently.
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3, 4, 5]}))
        # Try to call with min_samples=None - should not raise TypeError about missing param
        result = df.select(nw.col("a").rolling_min(3, min_samples=None))
        return "SUCCESS"
    except TypeError as e:
        if "min_samples" in str(e) or "missing" in str(e).lower():
            return "TYPE_ERROR_MISSING_PARAM"
        return f"TYPE_ERROR_OTHER: {str(e)}"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_06_rolling_quantile_quantile_validation() -> str:
    """O06: Verify rolling_quantile raises ValueError for quantile < 0.0.
    O06 [N vs P vs R vs S vs T vs U]: Different patches implement quantile validation differently.
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        # This should raise ValueError with message starting "Quantile must be between 0.0 and 1.0"
        result = df.select(nw.col("a").rolling_quantile(3, quantile=-0.1, interpolation="linear"))
        return "NO_ERROR_UNEXPECTED"
    except ValueError as e:
        msg = str(e)
        if msg.startswith("Quantile must be between 0.0 and 1.0"):
            return "VALIDATION_SUCCESS"
        else:
            return f"VALIDATION_WRONG_MESSAGE: {msg}"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_07_rolling_quantile_interpolation_validation() -> str:
    """O07: Verify rolling_quantile raises ValueError for invalid interpolation.
    O07 [N vs P vs R vs S vs T vs U]: Different patches implement interpolation validation differently.
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        # This should raise ValueError with message starting "Interpolation must be one of"
        result = df.select(nw.col("a").rolling_quantile(3, quantile=0.5, interpolation="invalid"))
        return "NO_ERROR_UNEXPECTED"
    except ValueError as e:
        msg = str(e)
        if msg.startswith("Interpolation must be one of"):
            return "VALIDATION_SUCCESS"
        else:
            return f"VALIDATION_WRONG_MESSAGE: {msg}"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_08_rolling_min_center_false_behavior() -> str:
    """O08: Verify rolling_min with center=False produces correct window alignment.
    O08 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs P vs Q vs R vs S vs T vs U vs V]: 
    Different patches implement center=False behavior differently - some use cumulative min/max, others numpy sliding windows.
    """
    try:
        import narwhals as nw
        import pandas as pd
        # Simple case: [1, 2, 3] with window=2, center=False should give [null, 1, 2]
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_min(2, center=False))
        # Convert to list for observation
        values = result.collect().to_pandas()["a"].tolist()
        return str(values)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_rolling_min_center_true_behavior() -> str:
    """O09: Verify rolling_min with center=True produces correct window alignment.
    O09 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs P vs Q vs R vs S vs T vs U vs V]: 
    Different patches implement center=True behavior differently - padding strategies vary.
    """
    try:
        import narwhals as nw
        import pandas as pd
        # Simple case: [1, 2, 3] with window=3, center=True should give [null, 2, null] 
        # (window centered on each element: [1] for first, [1,2,3] for second, [3] for third)
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_min(3, center=True))
        values = result.collect().to_pandas()["a"].tolist()
        return str(values)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_rolling_quantile_null_handling() -> str:
    """O10: Verify rolling_quantile handles null inputs correctly (excludes nulls from window).
    O10 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs P vs Q vs R vs S vs T vs U vs V]: 
    Different patches implement null exclusion differently - some use numpy nan functions, others PyArrow cum_count.
    """
    try:
        import narwhals as nw
        import pandas as pd
        # Series with null: [1, None, 3, 4] with window=3, min_samples=2 should exclude nulls
        df = nw.from_native(pd.DataFrame({"a": [1, None, 3, 4]}))
        result = df.select(nw.col("a").rolling_quantile(3, quantile=0.5, interpolation="linear", min_samples=2))
        values = result.collect().to_pandas()["a"].tolist()
        return str(values)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_duckdb_rolling_quantile_unavailable() -> str:
    """O11: Verify rolling_quantile is not available on DuckDB backend (as specified).
    O11 [N vs P vs R vs S vs T vs U]: Different patches may or may not guard against DuckDB usage.
    """
    try:
        import narwhals as nw
        import duckdb
        # Try to create a DuckDB DataFrame and use rolling_quantile
        con = duckdb.connect()
        df = con.execute("SELECT * FROM (VALUES (1), (2), (3)) t(a)").df()
        nw_df = nw.from_native(df)
        # This should either fail with NotImplementedError or similar, or work if patch doesn't guard
        result = nw_df.select(nw.col("a").rolling_quantile(2, quantile=0.5, interpolation="linear"))
        return "DUCKDB_SUPPORTED_UNEXPECTEDLY"
    except Exception as e:
        # Expected behavior is some kind of error
        return f"DUCKDB_ERROR: {type(e).__name__}"

def probe_12_lazy_backend_over_requirement() -> str:
    """O12: Verify lazy backends require .over(order_by=...) for rolling operations.
    O12 [J vs N vs P vs R vs S vs T vs U]: Different patches implement the over() requirement check differently.
    """
    try:
        import narwhals as nw
        import polars as pl
        # Create lazy Polars DataFrame
        lf = pl.LazyFrame({"a": [1, 2, 3]})
        nw_lf = nw.from_native(lf)
        # This should fail because no .over() is applied
        result = nw_lf.select(nw.col("a").rolling_min(2))
        return "OVER_NOT_REQUIRED_UNEXPECTEDLY"
    except Exception as e:
        return f"OVER_REQUIRED: {type(e).__name__}"

def probe_13_preserve_rolling_mean_exists() -> bool:
    """PRESERVE: rolling_mean still exists and works as before."""
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_mean(2))
        return True
    except Exception:
        return False

def probe_14_preserve_rolling_sum_exists() -> bool:
    """PRESERVE: rolling_sum still exists and works as before."""
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_sum(2))
        return True
    except Exception:
        return False

def probe_15_preserve_rolling_std_exists() -> bool:
    """PRESERVE: rolling_std still exists and works as before."""
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_std(2, ddof=1))
        return True
    except Exception:
        return False

def probe_16_preserve_rolling_var_exists() -> bool:
    """PRESERVE: rolling_var still exists and works as before."""
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_var(2, ddof=1))
        return True
    except Exception:
        return False

def probe_17_rolling_min_with_empty_series() -> str:
    """O17: Verify rolling_min handles empty series correctly.
    Edge case where patches may differ in handling zero-length arrays.
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": []}))
        result = df.select(nw.col("a").rolling_min(2))
        values = result.collect().to_pandas()["a"].tolist()
        return str(values)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_rolling_quantile_interpolation_values() -> List[str]:
    """O18: Verify all supported interpolation methods are accepted.
    Tests that 'linear', 'lower', 'higher', 'nearest', 'midpoint' all work.
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3, 4, 5]}))
        methods = ["linear", "lower", "higher", "nearest", "midpoint"]
        results = []
        for method in methods:
            try:
                result = df.select(nw.col("a").rolling_quantile(3, quantile=0.5, interpolation=method))
                results.append("SUCCESS")
            except Exception:
                results.append("FAILED")
        return results
    except Exception as e:
        return [f"ERROR: {type(e).__name__}"]

def probe_19_rolling_min_min_samples_zero() -> str:
    """O19: Verify rolling_min with min_samples=0 behaves correctly (should never return null for non-empty windows).
    Boundary case where patches may handle min_samples=0 differently.
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3]}))
        result = df.select(nw.col("a").rolling_min(2, min_samples=0))
        values = result.collect().to_pandas()["a"].tolist()
        return str(values)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_rolling_max_vs_min_symmetry() -> str:
    """O20: Verify rolling_max and rolling_min produce symmetric results on same data.
    For [1,2,3,4], rolling_min(2) should be [null,1,2,3] and rolling_max(2) should be [null,2,3,4].
    """
    try:
        import narwhals as nw
        import pandas as pd
        df = nw.from_native(pd.DataFrame({"a": [1, 2, 3, 4]}))
        min_result = df.select(nw.col("a").rolling_min(2))
        max_result = df.select(nw.col("a").rolling_max(2))
        min_vals = min_result.collect().to_pandas()["a"].tolist()
        max_vals = max_result.collect().to_pandas()["a"].tolist()
        return f"min={min_vals},max={max_vals}"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
