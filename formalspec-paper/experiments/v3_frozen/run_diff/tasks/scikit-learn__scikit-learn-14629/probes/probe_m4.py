"""PROBES for MultiOutputClassifier cross_val_predict predict_proba fix"""

def probe_01_multioutput_predict_proba_success():
    """O05: cross_val_predict with MultiOutputClassifier and method='predict_proba' should return prediction probabilities without raising AttributeError"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # This should not raise AttributeError
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    # Return type and basic structure info
    return {
        'type': type(result).__name__,
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None,
        'first_shape': result[0].shape if isinstance(result, list) and len(result) > 0 else None
    }


def probe_02_multioutput_predict_success():
    """PRESERVE: cross_val_predict with MultiOutputClassifier and default method should work unchanged"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # This should work as before
    result = cross_val_predict(mo_lda, X, Y, cv=2)
    
    return {
        'type': type(result).__name__,
        'shape': result.shape if hasattr(result, 'shape') else None,
        'size': result.size if hasattr(result, 'size') else None
    }


def probe_03_regular_classifier_predict_proba():
    """O03: _fit_and_predict should preserve existing behavior for non-MultiOutputClassifier when accessing estimator.classes_"""
    from sklearn.datasets import make_classification
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, y = make_classification(n_samples=20, n_features=5, n_classes=2, random_state=42)
    lda = LinearDiscriminantAnalysis()
    
    # This should work as before with regular classifier
    result = cross_val_predict(lda, X, y, cv=2, method='predict_proba')
    
    return {
        'type': type(result).__name__,
        'shape': result.shape if hasattr(result, 'shape') else None
    }


def probe_04_multioutput_decision_function():
    """O04: _fit_and_predict should preserve existing behavior for method values other than 'predict_proba', 'decision_function', and 'predict_log_proba'"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.svm import SVC
    from sklearn.model_selection import cross_val_predict
    
    # SVC doesn't have decision_function for multioutput by default, but we test the path
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_svc = MultiOutputClassifier(SVC(probability=True))
    
    # This should work (or fail with appropriate error, not AttributeError about classes_)
    try:
        result = cross_val_predict(mo_svc, X, Y, cv=2, method='predict_proba')
        return {'success': True, 'type': type(result).__name__}
    except AttributeError as e:
        if "'MultiOutputClassifier' object has no attribute 'classes_'" in str(e):
            return {'success': False, 'error_type': 'classes_attribute_error'}
        else:
            return {'success': False, 'error_type': 'other_attribute_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': 'other_error', 'message': str(e)}


def probe_05_multioutput_predict_log_proba():
    """O04: _fit_and_predict should preserve existing behavior for 'predict_log_proba' method"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # This should work similarly to predict_proba
    try:
        result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_log_proba')
        return {'success': True, 'type': type(result).__name__}
    except AttributeError as e:
        if "'MultiOutputClassifier' object has no attribute 'classes_'" in str(e):
            return {'success': False, 'error_type': 'classes_attribute_error'}
        else:
            return {'success': False, 'error_type': 'other_attribute_error'}
    except Exception as e:
        return {'success': False, 'error_type': 'other_error', 'message': str(e)}


def probe_06_multioutput_single_output():
    """O01: _fit_and_predict should access estimator.estimators_[i_label].classes_ when estimator is MultiOutputClassifier and predictions is a list"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    # Create data with single output dimension to test the list path
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=1, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # This should produce a list of predictions (one per output)
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None,
        'first_element_type': type(result[0]).__name__ if isinstance(result, list) and len(result) > 0 else None
    }


def probe_07_multioutput_two_outputs():
    """O01 [A vs B vs C vs D]: Different patches handle multi-output with multiple labels differently"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    # Two output dimensions to trigger the list path with multiple i_label indices
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None,
        'first_shape': result[0].shape if isinstance(result, list) and len(result) > 0 else None,
        'second_shape': result[1].shape if isinstance(result, list) and len(result) > 1 else None
    }


def probe_08_regular_classifier_decision_function():
    """PRESERVE [A vs B vs C vs D]: Regular classifier decision_function should work unchanged"""
    from sklearn.datasets import make_classification
    from sklearn.svm import SVC
    from sklearn.model_selection import cross_val_predict
    
    X, y = make_classification(n_samples=20, n_features=5, n_classes=2, random_state=42)
    svc = SVC(probability=True)
    
    result = cross_val_predict(svc, X, y, cv=2, method='decision_function')
    
    return {
        'type': type(result).__name__,
        'shape': result.shape if hasattr(result, 'shape') else None
    }


def probe_09_multioutput_empty_data():
    """O01 [A vs B vs C vs D]: Edge case with minimal data"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    # Minimal dataset
    X, Y = make_multilabel_classification(n_samples=10, n_features=3, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None
    }


def probe_10_multioutput_with_none_cv():
    """O05 [A vs B vs C vs D]: Test with default cv (None)"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # Use default cv=None
    result = cross_val_predict(mo_lda, X, Y, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None
    }


def probe_11_multioutput_different_base_estimator():
    """O03 [A vs B vs C vs D]: Test with different base estimator to verify generalization"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_rf = MultiOutputClassifier(RandomForestClassifier(n_estimators=2, random_state=42))
    
    result = cross_val_predict(mo_rf, X, Y, cv=2, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None,
        'first_shape': result[0].shape if isinstance(result, list) and len(result) > 0 else None
    }


def probe_12_multioutput_predict_proba_vs_predict():
    """PRESERVE [A vs B vs C vs D]: Compare behavior between predict and predict_proba methods"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # Get both results
    pred_result = cross_val_predict(mo_lda, X, Y, cv=2)
    proba_result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    return {
        'predict_type': type(pred_result).__name__,
        'proba_type': type(proba_result).__name__,
        'predict_shape': pred_result.shape if hasattr(pred_result, 'shape') else None,
        'proba_is_list': isinstance(proba_result, list)
    }


def probe_13_multioutput_binary_indicator():
    """O02: _fit_and_predict should access estimator.estimators_[0].classes_ when estimator is MultiOutputClassifier and predictions is not a list"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    # Create binary indicator matrix format
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    # Force binary indicator by converting to dense
    Y_binary = (Y > 0).astype(int)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # This might trigger the non-list path depending on implementation
    try:
        result = cross_val_predict(mo_lda, X, Y_binary, cv=2, method='predict_proba')
        return {'success': True, 'is_list': isinstance(result, list)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'message': str(e)}


def probe_14_multioutput_single_label():
    """O02 [A vs B vs C vs D]: Test single-label multioutput (should be list but with length 1)"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    # Single label output - should still be multioutput but with one element
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=1, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None,
        'first_element_type': type(result[0]).__name__ if isinstance(result, list) and len(result) > 0 else None
    }


def probe_15_multioutput_no_classes_attribute():
    """O03 [A vs B vs C vs D]: Test with estimator that doesn't have classes_ at all"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_predict
    
    # LogisticRegression has classes_, but test the fallback behavior
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lr = MultiOutputClassifier(LogisticRegression(max_iter=10))
    
    result = cross_val_predict(mo_lr, X, Y, cv=2, method='predict_proba')
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None
    }


def probe_16_multioutput_partial_fit():
    """PRESERVE: MultiOutputClassifier partial_fit should not be affected"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    # Test partial_fit works
    mo_lda.partial_fit(X[:10], Y[:10], classes=[np.unique(Y[:, i]) for i in range(Y.shape[1])])
    
    return {
        'has_estimators_': hasattr(mo_lda, 'estimators_'),
        'n_estimators': len(mo_lda.estimators_) if hasattr(mo_lda, 'estimators_') else None,
        'estimators_have_classes': all(hasattr(est, 'classes_') for est in mo_lda.estimators_) if hasattr(mo_lda, 'estimators_') else None
    }


def probe_17_multioutput_predict_proba_shapes():
    """O01 [A vs B vs C vs D]: Check shapes of probability arrays match expectations"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba')
    
    shapes = []
    if isinstance(result, list):
        for i, pred in enumerate(result):
            shapes.append({
                'index': i,
                'shape': pred.shape,
                'n_classes': pred.shape[1] if len(pred.shape) > 1 else None
            })
    
    return {'shapes': shapes}


def probe_18_multioutput_with_sample_weight():
    """O03 [A vs B vs C vs D]: Test with sample_weight parameter"""
    from sklearn.datasets import make_multilabel_classification
    from sklearn.multioutput import MultiOutputClassifier
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.model_selection import cross_val_predict
    
    X, Y = make_multilabel_classification(n_samples=20, n_features=5, n_classes=2, n_labels=2, random_state=42)
    mo_lda = MultiOutputClassifier(LinearDiscriminantAnalysis())
    sample_weight = np.ones(len(X))
    
    # This should work with sample_weight
    result = cross_val_predict(mo_lda, X, Y, cv=2, method='predict_proba', sample_weight=sample_weight)
    
    return {
        'is_list': isinstance(result, list),
        'list_length': len(result) if isinstance(result, list) else None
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
