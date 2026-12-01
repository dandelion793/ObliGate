import numpy as np
from sklearn.datasets import make_multilabel_classification
from sklearn.multioutput import MultiOutputClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import cross_val_predict
from sklearn.model_selection._validation import _fit_and_predict
from sklearn.utils.validation import check_is_fitted


def probe_01_multioutput_predict_proba_works():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' should return prediction probabilities without raising AttributeError"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    # First fit to ensure classes_ exists on estimators_
    mo_lda.fit(X, Y)
    # This should not raise AttributeError
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    return type(result).__name__


def probe_02_multioutput_predict_works():
    """PRESERVE: cross_val_predict with MultiOutputClassifier and default method='predict' should work unchanged"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    result = cross_val_predict(mo_lda, X, Y, cv=2)
    return type(result).__name__


def probe_03_multioutput_decision_function_fails():
    """PRESERVE: cross_val_predict with MultiOutputClassifier and method='decision_function' should preserve existing behavior (likely raises AttributeError)"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    try:
        cross_val_predict(mo_lda, X, Y, cv=2, method='decision_function')
        return "no_error"
    except AttributeError as e:
        return "AttributeError:" + str(e).split("'")[1] if "'" in str(e) else "AttributeError"


def probe_04_non_multioutput_predict_proba_works():
    """O03: _fit_and_predict should preserve existing behavior for non-MultiOutputClassifier when accessing estimator.classes_"""
    from sklearn.ensemble import RandomForestClassifier
    X, y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=1, random_state=42)
    # Use first column only for binary classification
    y = y[:, 0]
    clf = RandomForestClassifier(n_estimators=2, random_state=42)
    clf.fit(X, y)
    # Simulate _fit_and_predict call for predict_proba
    # We'll use a minimal test - the key is that it doesn't crash accessing classes_
    try:
        result = cross_val_predict(clf, X, y, cv=2, method='predict_proba')
        return "success"
    except Exception as e:
        return type(e).__name__


def probe_05_multioutput_predict_proba_list_output():
    """O01: _fit_and_predict should access estimator.estimators_[i_label].classes_ when predictions is a list"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    # Get the actual _fit_and_predict function and call it with appropriate args
    # We need to simulate the case where predictions is a list (multi-output predict_proba returns list)
    from sklearn.model_selection._validation import _fit_and_score
    from sklearn.model_selection import KFold
    cv = KFold(n_splits=2, shuffle=True, random_state=42)
    splits = list(cv.split(X, Y))
    train, test = splits[0]
    # Clone estimator
    from sklearn.base import clone
    estimator = clone(mo_lda)
    # Fit on training data
    estimator.fit(X[train], Y[train])
    # Now call _fit_and_score with method='predict_proba' to trigger the code path
    # We need a scorer - use dummy
    def dummy_scorer(est, X, y):
        return 0.0
    try:
        _fit_and_score(estimator, X, Y, dummy_scorer, train, test, verbose=0,
                      parameters=None, fit_params=None, return_train_score=False,
                      return_parameters=False, return_n_test_samples=False,
                      return_times=False, return_estimator=False,
                      error_score=np.nan)
        return "no_error_in_fit_and_score"
    except AttributeError as e:
        if "classes_" in str(e):
            return "classes_attribute_error"
        else:
            return "other_attribute_error"
    except Exception as e:
        return type(e).__name__


def probe_06_multioutput_single_label_predict_proba():
    """O02: _fit_and_predict should access estimator.estimators_[0].classes_ when predictions is not a list"""
    # Create single-label multiclass data to force non-list output
    from sklearn.datasets import make_classification
    X, y = make_classification(n_samples=20, n_features=5, n_classes=3, n_informative=5, 
                              n_redundant=0, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    # Fit with single output (reshape y to 2D with one column)
    Y_single = y.reshape(-1, 1)
    mo_lda.fit(X, Y_single)
    # Now cross_val_predict should produce array, not list, for single output
    try:
        result = cross_val_predict(mo_lda, X, Y_single, cv=2, method='predict_proba')
        return type(result).__name__
    except AttributeError as e:
        return "AttributeError:" + str(e).split("'")[1] if "'" in str(e) else "AttributeError"


def probe_07_multioutput_predict_proba_shape():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' should return correct shape"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    # For multi-output, predict_proba returns list of arrays
    if isinstance(result, list):
        return {"type": "list", "length": len(result), "first_shape": getattr(result[0], "shape", "no_shape")}
    return {"type": type(result).__name__}


def probe_08_multioutput_predict_proba_classes_access():
    """O01: Verify that MultiOutputClassifier.estimators_[i].classes_ exists after fitting"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    # Check that each estimator has classes_
    classes_list = []
    for i, est in enumerate(mo_lda.estimators_):
        try:
            classes_list.append(len(est.classes_))
        except AttributeError:
            classes_list.append("no_classes_attr")
    return classes_list


def probe_09_multioutput_predict_proba_empty_data():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' on minimal data"""
    # Very small dataset
    X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
    Y = np.array([[0, 1], [1, 0], [1, 1], [0, 0]])
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    try:
        result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
        return {"type": type(result).__name__, "len": len(result) if hasattr(result, '__len__') else "no_len"}
    except Exception as e:
        return type(e).__name__


def probe_10_non_multioutput_predict_log_proba():
    """O04: _fit_and_predict should preserve existing behavior for method='predict_log_proba'"""
    from sklearn.ensemble import RandomForestClassifier
    X, y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=1, random_state=42)
    y = y[:, 0]
    clf = RandomForestClassifier(n_estimators=2, random_state=42)
    clf.fit(X, y)
    try:
        result = cross_val_predict(clf, X, y, cv=2, method='predict_log_proba')
        return "success"
    except AttributeError as e:
        if "predict_log_proba" in str(e):
            return "method_not_supported"
        else:
            return "classes_error"
    except Exception as e:
        return type(e).__name__


def probe_11_multioutput_predict_proba_no_fit():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' should fail appropriately when not fitted"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    try:
        cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
        return "no_error_unfitted"
    except ValueError as e:
        if "is not fitted" in str(e):
            return "not_fitted_error"
        else:
            return "other_value_error"
    except Exception as e:
        return type(e).__name__


def probe_12_multioutput_predict_proba_with_cv_splitter():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' with explicit splitter"""
    from sklearn.model_selection import StratifiedKFold
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    cv = StratifiedKFold(n_splits=2, shuffle=True, random_state=42)
    try:
        result = cross_val_predict(mo_lda, X, Y, cv=cv, method='predict_proba')
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_13_multioutput_predict_proba_binary_classification():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' for binary classification"""
    from sklearn.datasets import make_classification
    # Create binary classification problem but in multioutput format
    X, y = make_classification(n_samples=20, n_features=5, n_classes=2, n_informative=5, 
                              n_redundant=0, random_state=42)
    Y_binary = y.reshape(-1, 1)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y_binary)
    try:
        result = cross_val_predict(mo_lda, X, Y_binary, cv=2, method='predict_proba')
        return {"type": type(result).__name__, "shape": getattr(result, "shape", "no_shape")}
    except Exception as e:
        return type(e).__name__


def probe_14_multioutput_predict_proba_three_outputs():
    """O01: _fit_and_predict should handle MultiOutputClassifier with >2 outputs"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=3, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    try:
        result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
        return {"type": type(result).__name__, "length": len(result) if isinstance(result, list) else "not_list"}
    except Exception as e:
        return type(e).__name__


def probe_15_multioutput_predict_proba_invalid_method():
    """O04: _fit_and_predict should preserve existing behavior for invalid method values"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    try:
        cross_val_predict(mo_lda, X, Y, cv=2, method='invalid_method')
        return "no_error_invalid_method"
    except AttributeError as e:
        return "AttributeError"
    except ValueError as e:
        return "ValueError"
    except Exception as e:
        return type(e).__name__


def probe_16_multioutput_predict_proba_sparse_input():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' with sparse input"""
    from scipy.sparse import csr_matrix
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    X_sparse = csr_matrix(X)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X_sparse, Y)
    try:
        result = cross_val_predict(mo_lda, X_sparse, Y, cv=2, method='predict_proba')
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_17_multioutput_predict_proba_sample_weight():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' with sample_weight"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    sample_weight = np.ones(X.shape[0])
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    try:
        # Note: cross_val_predict doesn't accept sample_weight directly, so this tests the underlying logic
        # We'll test that the estimator can handle it in its predict_proba
        result = mo_lda.predict_proba(X[:5])
        return {"type": type(result).__name__, "first_shape": result[0].shape if isinstance(result, list) else "not_list"}
    except Exception as e:
        return type(e).__name__


def probe_18_multioutput_predict_proba_estimator_attributes():
    """O03: Verify that non-MultiOutputClassifier estimators have classes_ attribute accessible"""
    from sklearn.ensemble import RandomForestClassifier
    X, y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=1, random_state=42)
    y = y[:, 0]
    clf = RandomForestClassifier(n_estimators=2, random_state=42)
    clf.fit(X, y)
    try:
        classes = clf.classes_
        return {"has_classes": True, "n_classes": len(classes)}
    except AttributeError:
        return {"has_classes": False}


def probe_19_multioutput_predict_proba_method_check():
    """O04: _fit_and_predict should preserve behavior for method='predict' (non-proba)"""
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    mo_lda.fit(X, Y)
    try:
        result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict')
        return {"type": type(result).__name__, "shape": result.shape}
    except Exception as e:
        return type(e).__name__


def probe_20_multioutput_predict_proba_nested_exception():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' should not mask underlying exceptions"""
    # Force an exception in the base estimator's predict_proba
    class BrokenLDA(LinearDiscriminantAnalysis):
        def predict_proba(self, X):
            raise ValueError("Broken predict_proba")
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(BrokenLDA())
    mo_lda.fit(X, Y)
    try:
        cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
        return "no_error"
    except ValueError as e:
        return "ValueError:" + str(e)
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
