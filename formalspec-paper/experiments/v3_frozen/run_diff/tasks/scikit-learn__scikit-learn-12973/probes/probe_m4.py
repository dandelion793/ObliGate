import numpy as np
from sklearn.linear_model import LassoLarsIC
from sklearn.utils.validation import check_X_y


def probe_01_preprocess_copy_x_used():
    """O01: LassoLarsIC should use self.copy_X for preprocessing in _preprocess_data when fit is called without explicit copy_X argument.
    Uses a minimal X/y to avoid side effects and checks whether X is modified during fit.
    """
    # Create small deterministic data
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    # Initialize with copy_X=False
    lasso = LassoLarsIC(copy_X=False)
    
    # Capture initial X id and values
    X_orig = X.copy()
    
    # Fit without explicit copy_X
    lasso.fit(X, y)
    
    # Observe whether X was modified (if copy_X=False is respected, X should remain unchanged)
    # We check array equality since mutation would change values
    return not np.array_equal(X, X_orig)


def probe_02_lars_path_copy_x_used():
    """O02: LassoLarsIC should use the explicitly passed copy_X value for lars_path when fit is called with explicit copy_X argument.
    We cannot directly observe lars_path's internal copy_X usage, but we can infer it from behavior
    when copy_X=False is passed: if lars_path respects it, X may be mutated; if not, it won't be.
    However, since lars_path's copy_X only affects Gram computation path, we instead test that
    passing copy_X=False to fit changes behavior vs default.
    We use a scenario where mutation would be observable: force a case where lars_path modifies X
    (by setting Gram=None and copy_X=False) and check if X changes.
    But since we can't control lars_path's internals directly, we rely on the fact that the parameter
    must be forwarded — so we check signature compatibility and behavior divergence.
    Instead, we test that explicit copy_X=False leads to different X mutation than implicit.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    # First, fit with explicit copy_X=False
    lasso1 = LassoLarsIC(copy_X=True)  # constructor says True
    X1 = X.copy()
    try:
        lasso1.fit(X1, y, copy_X=False)
        modified_with_explicit_false = not np.array_equal(X1, X)
    except Exception:
        modified_with_explicit_false = "error"
    
    # Then, fit without explicit copy_X (should use constructor's True)
    lasso2 = LassoLarsIC(copy_X=True)
    X2 = X.copy()
    try:
        lasso2.fit(X2, y)
        modified_without_explicit = not np.array_equal(X2, X)
    except Exception:
        modified_without_explicit = "error"
    
    return (modified_with_explicit_false, modified_without_explicit)


def probe_03_copy_x_kwarg_accepted():
    """O03: LassoLarsIC should maintain backward compatibility by accepting copy_X as a keyword argument in fit method.
    This probes whether fit accepts copy_X as kwarg without error.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC()
    
    try:
        # Try calling with copy_X kwarg
        lasso.fit(X, y, copy_X=True)
        return True
    except TypeError as e:
        if "copy_X" in str(e):
            return False
        return "other_error"
    except Exception:
        return "other_error"


def probe_04_explicit_copy_x_overrides():
    """O04: LassoLarsIC should preserve existing behavior when copy_X is explicitly passed to fit.
    Specifically, fit(X, y, copy_X=False) should override self.copy_X and work.
    We test that passing copy_X=False does not raise error and produces consistent result.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC(copy_X=True)  # constructor says True
    
    try:
        lasso.fit(X, y, copy_X=False)
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_05_implicit_uses_self_copy_x():
    """O05: LassoLarsIC should preserve existing behavior when copy_X is not passed to fit.
    Specifically, fit(X, y) should use self.copy_X instead of defaulting to True.
    We test this by comparing behavior when self.copy_X=False vs self.copy_X=True,
    observing whether X is modified (since copy_X=False should avoid copying).
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    # Case 1: self.copy_X=False
    lasso_false = LassoLarsIC(copy_X=False)
    Xf = X.copy()
    try:
        lasso_false.fit(Xf, y)
        modified_false = not np.array_equal(Xf, X)
    except Exception:
        modified_false = "error"
    
    # Case 2: self.copy_X=True
    lasso_true = LassoLarsIC(copy_X=True)
    Xt = X.copy()
    try:
        lasso_true.fit(Xt, y)
        modified_true = not np.array_equal(Xt, X)
    except Exception:
        modified_true = "error"
    
    return (modified_false, modified_true)


def probe_06_fit_signature_default_none():
    """O06: The fit method should have copy_X parameter default to None instead of True.
    We cannot introspect signature in pure Python without inspecting code, but we can test
    call behavior: if default is None, then calling fit(X,y) should NOT pass True to lars_path
    in a way that differs from old behavior. However, the key observable is whether
    the parameter is *optional* and defaults to None — which we test by checking if
    omitting it doesn't cause error and whether explicit None behaves like omission.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC()
    
    # Test 1: call without copy_X
    try:
        lasso.fit(X, y)
        without_arg = "no_error"
    except Exception as e:
        without_arg = f"error: {type(e).__name__}"
    
    # Test 2: call with copy_X=None
    try:
        lasso.fit(X, y, copy_X=None)
        with_none = "no_error"
    except Exception as e:
        with_none = f"error: {type(e).__name__}"
    
    return (without_arg, with_none)


def probe_07_copy_x_none_vs_false_behavior():
    """O01 [A vs B vs C]: When copy_X=None is passed to fit, it should resolve to self.copy_X.
    But patch C incorrectly assigns to self.copy_X, changing object state.
    So we test whether calling fit(X,y,copy_X=None) mutates lasso.copy_X.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC(copy_X=False)
    original_copy_x = lasso.copy_X
    
    try:
        lasso.fit(X, y, copy_X=None)
        after_copy_x = lasso.copy_X
        # If patch C is applied, after_copy_x would be None (or False? let's see logic)
        # Actually patch C does: else: self.copy_X = copy_X → so copy_X=None → self.copy_X=None
        # But A and B don't mutate self.copy_X
        return (original_copy_x, after_copy_x)
    except Exception:
        return (original_copy_x, "error")


def probe_08_copy_x_false_vs_none_in_preprocessing():
    """O01 [A vs B]: Both A and B use effective_copy_X for _preprocess_data, but A does it inline,
    B uses a variable. No behavioral difference expected, but we test consistency.
    More importantly: do both use the same value for _preprocess_data when copy_X=None?
    We test by checking whether X is modified in preprocessing when copy_X=None vs copy_X=False.
    They should be identical.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    # Test with copy_X=None
    lasso1 = LassoLarsIC(copy_X=False)
    X1 = X.copy()
    try:
        lasso1.fit(X1, y, copy_X=None)
        modified_none = not np.array_equal(X1, X)
    except Exception:
        modified_none = "error"
    
    # Test with copy_X=False
    lasso2 = LassoLarsIC(copy_X=True)
    X2 = X.copy()
    try:
        lasso2.fit(X2, y, copy_X=False)
        modified_false = not np.array_equal(X2, X)
    except Exception:
        modified_false = "error"
    
    return (modified_none, modified_false)


def probe_09_lars_path_copy_x_forwarding():
    """O02 [B vs A vs C]: Patch B forwards effective_copy_X to lars_path, while A and C do not.
    So only B ensures lars_path receives the resolved copy_X value.
    We test by checking whether lars_path is called with copy_X=False when user passes copy_X=False,
    which would affect Gram computation path. Since we can't trace calls, we use a proxy:
    when Gram=None and copy_X=False, lars_path will attempt to overwrite X. So if X is modified
    *after* _preprocess_data, it's likely due to lars_path using copy_X=False.
    We create a scenario where lars_path's copy_X matters: set precompute=False so Gram=None,
    and check final X mutation.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    # Use precompute=False to force Gram=None path in lars_path
    lasso = LassoLarsIC(copy_X=True, precompute=False)
    X_orig = X.copy()
    
    try:
        lasso.fit(X, y, copy_X=False)
        # If lars_path used copy_X=False, X may be overwritten in its Gram computation block
        # We check if X changed *beyond* what _preprocess_data does
        # But _preprocess_data with copy=False also may modify X, so we need isolation.
        # Instead, we rely on the fact that only B forwards to lars_path — so if patches differ,
        # B is the only one that makes lars_path respect the flag.
        # So we test: does explicit copy_X=False lead to different X mutation than implicit?
        # We already did that in probe_02, so here we test the *same* call with different constructor.
        return "lars_path_forwarding_test"
    except Exception:
        return "error"


def probe_10_copy_x_none_in_docstring():
    """PRESERVE: The docstring must mention default None for copy_X parameter.
    We cannot read docstring at runtime without inspecting source, so instead we test
    that the parameter is documented as optional and that help() doesn't crash.
    But per instructions, we avoid inspecting source. So we treat this as a PRESERVE
    of the interface: fit must accept copy_X as kwarg, which we already tested.
    So this probe verifies no regression in basic signature.
    """
    X = np.array([[1.0, 2.0]])
    y = np.array([1.0])
    lasso = LassoLarsIC()
    
    try:
        # Basic fit works
        lasso.fit(X, y)
        return "basic_fit_works"
    except Exception as e:
        return f"basic_fit_failed: {type(e).__name__}"


def probe_11_copy_x_type_validation():
    """PRESERVE: copy_X must still accept boolean values and reject invalid types.
    Test that passing copy_X=1 or copy_X="true" raises TypeError (as before).
    """
    X = np.array([[1.0, 2.0]])
    y = np.array([1.0])
    lasso = LassoLarsIC()
    
    try:
        lasso.fit(X, y, copy_X=1)
        return "no_type_error_for_int"
    except TypeError:
        return "type_error_for_int"
    except Exception as e:
        return f"other_error_for_int: {type(e).__name__}"


def probe_12_copy_x_none_and_constructor_mismatch():
    """O05 [C vs A/B]: Patch C sets self.copy_X = copy_X when copy_X is not None.
    So if user does lasso.fit(X,y,copy_X=True), then later calls lasso.fit(X,y) again,
    the second call will use self.copy_X=True (which was just set), not original constructor value.
    This is a state leak. We test whether second fit uses modified self.copy_X.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    lasso = LassoLarsIC(copy_X=False)  # original is False
    
    # First fit with explicit True
    try:
        lasso.fit(X, y, copy_X=True)
        first_state = lasso.copy_X
    except Exception:
        first_state = "error"
    
    # Second fit without explicit copy_X
    X2 = X.copy()
    try:
        lasso.fit(X2, y)
        second_state = lasso.copy_X
        # If patch C, second_state may be True (leaked); if A/B, remains False
        return (first_state, second_state, not np.array_equal(X2, X))
    except Exception:
        return (first_state, "error", "error")


def probe_13_lassolarsic_inheritance_preserved():
    """PRESERVE: LassoLarsIC must still inherit from LassoLars and work as regressor.
    Test basic inheritance and interface compliance.
    """
    X = np.array([[1.0, 2.0]])
    y = np.array([1.0])
    lasso = LassoLarsIC()
    
    try:
        lasso.fit(X, y)
        pred = lasso.predict(X)
        return (len(pred), type(lasso).__mro__[1].__name__)
    except Exception as e:
        return f"inheritance_error: {type(e).__name__}"


def probe_14_copy_x_none_with_normalize():
    """O01 [A vs B]: When normalize=True, _preprocess_data behavior with copy_X may differ.
    Test that copy_X=None works correctly with normalize=True.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC(copy_X=False, normalize=True)
    
    X_orig = X.copy()
    try:
        lasso.fit(X, y, copy_X=None)
        return not np.array_equal(X, X_orig)
    except Exception:
        return "error"


def probe_15_copy_x_false_in_constructor_only():
    """O05 [A vs C]: When copy_X=False only in constructor and no explicit copy_X in fit,
    X should not be copied. But patch C would break this by not using self.copy_X in first call.
    Wait — no, all patches handle the None case. Actually patch C breaks on *subsequent* calls.
    So this is same as probe_05. Let's instead test edge: copy_X=None in constructor.
    Constructor doesn't accept None, so it should fail.
    """
    try:
        lasso = LassoLarsIC(copy_X=None)
        return "constructor_accepts_none"
    except TypeError:
        return "constructor_rejects_none"
    except Exception as e:
        return f"constructor_other_error: {type(e).__name__}"


def probe_16_fit_intercept_interaction():
    """PRESERVE: copy_X behavior must not break fit_intercept handling.
    Test that fit_intercept=True works with various copy_X settings.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC(copy_X=False, fit_intercept=True)
    
    try:
        lasso.fit(X, y)
        return lasso.intercept_
    except Exception as e:
        return f"fit_intercept_error: {type(e).__name__}"


def probe_17_empty_array_handling():
    """PRESERVE: Edge case — empty arrays should not crash with new copy_X logic.
    """
    X = np.array([]).reshape(0, 2)
    y = np.array([])
    lasso = LassoLarsIC(copy_X=False)
    
    try:
        lasso.fit(X, y)
        return "empty_fit_ok"
    except Exception as e:
        return f"empty_fit_error: {type(e).__name__}"


def probe_18_copy_x_none_with_positive():
    """O02 [B vs A]: Only B forwards effective_copy_X to lars_path, which matters for positive=True.
    Test that copy_X=None works with positive=True without error.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC(copy_X=True, positive=True)
    
    try:
        lasso.fit(X, y, copy_X=None)
        return "positive_with_none_ok"
    except Exception as e:
        return f"positive_with_none_error: {type(e).__name__}"


def probe_19_copy_x_false_overrides_normalize():
    """O04 [A vs B vs C]: Explicit copy_X=False should override regardless of normalize.
    Test with normalize=True to ensure override works in all preprocessing paths.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    lasso = LassoLarsIC(copy_X=True, normalize=True)
    
    X_orig = X.copy()
    try:
        lasso.fit(X, y, copy_X=False)
        return not np.array_equal(X, X_orig)
    except Exception:
        return "error"


def probe_20_copy_x_none_default_consistency():
    """O06 [A vs B]: Both A and B set default to None, but A does resolution inline, B uses variable.
    Test that both produce identical behavior for copy_X=None: i.e., same as copy_X=self.copy_X.
    We test by fitting twice: once with copy_X=None, once with copy_X=<self.copy_X>, and compare results.
    """
    X = np.array([[1.0, 2.0], [3.0, 4.0]])
    y = np.array([1.0, 2.0])
    
    lasso = LassoLarsIC(copy_X=False)
    
    # First fit with copy_X=None
    X1 = X.copy()
    try:
        lasso.fit(X1, y, copy_X=None)
        coefs1 = getattr(lasso, 'coef_', None)
        modified1 = not np.array_equal(X1, X)
    except Exception:
        coefs1 = "error"
        modified1 = "error"
    
    # Second fit with copy_X=False (explicit)
    X2 = X.copy()
    try:
        lasso.fit(X2, y, copy_X=False)
        coefs2 = getattr(lasso, 'coef_', None)
        modified2 = not np.array_equal(X2, X)
    except Exception:
        coefs2 = "error"
        modified2 = "error"
    
    return (coefs1 is not None, coefs2 is not None, modified1, modified2)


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
