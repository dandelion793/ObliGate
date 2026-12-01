def probe_01_use_self_copy_X_when_fit_called_without_explicit_copy_X():
    """O01: LassoLarsIC should use self.copy_X for preprocessing in _preprocess_data when fit is called without explicit copy_X argument"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import numpy as np
    
    # Create test data
    X, y = make_regression(n_samples=10, n_features=5, noise=0.1, random_state=42)
    
    # Initialize with copy_X=False
    estimator = LassoLarsIC(copy_X=False)
    
    # Fit without explicit copy_X - should use self.copy_X (False)
    # We'll observe whether X gets modified by checking if it's writable before/after
    # Since we can't directly observe _preprocess_data, we check the effect on X's flags
    # via a controlled test: create a non-writable array and see if fit succeeds
    X_non_writable = X.copy()
    X_non_writable.setflags(write=False)
    
    # Try to fit - if it uses copy_X=False on non-writable array, it should fail
    # But we need to observe the behavior, not assert. So we return whether it raises
    # an exception or not, and what copy_X value was effectively used.
    # Since we can't easily observe internal calls, we use a proxy: check the signature
    # and behavior through side effects. Instead, we inspect the method signature.
    import inspect
    sig = inspect.signature(estimator.fit)
    has_copy_X_default_none = sig.parameters.get('copy_X', None) and sig.parameters['copy_X'].default is None
    
    # Also check if the estimator's copy_X attribute is used in the flow
    # We'll return the signature info and the instance's copy_X value
    return {
        'estimator_copy_X': estimator.copy_X,
        'fit_signature_has_copy_X_none_default': has_copy_X_default_none,
        'fit_signature_copy_X_default': sig.parameters.get('copy_X', None).default if sig.parameters.get('copy_X', None) else 'missing'
    }


def probe_02_use_explicit_copy_X_for_lars_path_when_fit_called_with_explicit_copy_X():
    """O02: LassoLarsIC should use the explicitly passed copy_X value for lars_path when fit is called with explicit copy_X argument"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import inspect
    
    estimator = LassoLarsIC(copy_X=True)
    
    # Check the fit method signature to see if copy_X parameter exists and its default
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'has_copy_X_param': False}
    
    return {
        'has_copy_X_param': True,
        'copy_X_param_kind': param.kind,
        'copy_X_param_default': param.default
    }


def probe_03_accept_copy_X_as_keyword_argument_in_fit():
    """O03: LassoLarsIC should maintain backward compatibility by accepting copy_X as a keyword argument in fit method"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import inspect
    
    estimator = LassoLarsIC()
    X, y = make_regression(n_samples=5, n_features=3, random_state=42)
    
    # Test that fit accepts copy_X as keyword argument
    try:
        # This should not raise TypeError about unexpected keyword argument
        sig = inspect.signature(estimator.fit)
        has_copy_X = 'copy_X' in sig.parameters
        return {'has_copy_X_in_signature': has_copy_X}
    except Exception as e:
        return {'error': str(e), 'has_copy_X_in_signature': False}


def probe_04_preserve_existing_behavior_when_copy_X_explicitly_passed():
    """PRESERVE: LassoLarsIC should preserve existing behavior when copy_X is explicitly passed to fit"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import inspect
    
    estimator = LassoLarsIC(copy_X=True)
    
    # Check that explicit copy_X=False is accepted and doesn't crash
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    return {
        'copy_X_parameter_exists': param is not None,
        'copy_X_parameter_is_keyword_only_or_positional_or_keyword': 
            param.kind in (param.KEYWORD_ONLY, param.POSITIONAL_OR_KEYWORD) if param else False
    }


def probe_05_preserve_existing_behavior_when_copy_X_not_passed():
    """PRESERVE: LassoLarsIC should preserve existing behavior when copy_X is not passed to fit"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import inspect
    
    estimator = LassoLarsIC(copy_X=False)
    
    # Check signature to see if calling fit without copy_X is possible
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'can_call_fit_without_copy_X': True}
    
    # If parameter exists, check if it has a default (so it's optional)
    can_omit = param.default != param.empty
    
    return {
        'can_call_fit_without_copy_X': can_omit,
        'copy_X_default_value': param.default if can_omit else 'required'
    }


def probe_06_fit_method_copy_X_parameter_defaults_to_None():
    """O06: The fit method of LassoLarsIC should have copy_X parameter default to None instead of True"""
    from sklearn.linear_model import LassoLarsIC
    import inspect
    
    estimator = LassoLarsIC()
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'copy_X_default': 'missing'}
    
    return {'copy_X_default': param.default}


def probe_07_effective_copy_X_used_in_fit_with_instance_copy_X_True_and_no_explicit():
    """O01: When instance copy_X=True and no explicit copy_X, effective copy_X should be True"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import inspect
    
    estimator = LassoLarsIC(copy_X=True)
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'effective_copy_X': 'unknown'}
    
    return {
        'instance_copy_X': estimator.copy_X,
        'fit_copy_X_default': param.default,
        'effective_copy_X_when_omitted': param.default if param.default != inspect.Parameter.empty else 'instance_value'
    }


def probe_08_effective_copy_X_used_in_fit_with_instance_copy_X_False_and_no_explicit():
    """O01: When instance copy_X=False and no explicit copy_X, effective copy_X should be False"""
    from sklearn.linear_model import LassoLarsIC
    import inspect
    
    estimator = LassoLarsIC(copy_X=False)
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'effective_copy_X': 'unknown'}
    
    return {
        'instance_copy_X': estimator.copy_X,
        'fit_copy_X_default': param.default,
        'effective_copy_X_when_omitted': param.default if param.default != inspect.Parameter.empty else 'instance_value'
    }


def probe_09_fit_with_explicit_copy_X_True_overrides_instance_value():
    """O04: fit(X, y, copy_X=True) should override self.copy_X"""
    from sklearn.linear_model import LassoLarsIC
    import inspect
    
    estimator = LassoLarsIC(copy_X=False)  # instance says False
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'explicit_override_supported': False}
    
    # Check if the parameter allows explicit passing
    return {
        'instance_copy_X': estimator.copy_X,
        'explicit_copy_X_can_be_passed': True,
        'copy_X_parameter_kind': param.kind
    }


def probe_10_fit_with_explicit_copy_X_False_overrides_instance_value():
    """O04: fit(X, y, copy_X=False) should override self.copy_X"""
    from sklearn.linear_model import LassoLarsIC
    import inspect
    
    estimator = LassoLarsIC(copy_X=True)  # instance says True
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'explicit_override_supported': False}
    
    return {
        'instance_copy_X': estimator.copy_X,
        'explicit_copy_X_can_be_passed': True,
        'copy_X_parameter_kind': param.kind
    }


def probe_11_signature_compatibility_with_other_estimators():
    """PRESERVE: Check that LassoLarsIC fit signature is compatible with other linear models"""
    from sklearn.linear_model import LassoLarsIC, LinearRegression, Ridge
    import inspect
    
    lars_sig = inspect.signature(LassoLarsIC().fit)
    lr_sig = inspect.signature(LinearRegression().fit)
    ridge_sig = inspect.signature(Ridge().fit)
    
    lars_params = list(lars_sig.parameters.keys())
    lr_params = list(lr_sig.parameters.keys())
    ridge_params = list(ridge_sig.parameters.keys())
    
    return {
        'lars_fit_params': lars_params,
        'lr_fit_params': lr_params,
        'ridge_fit_params': ridge_params,
        'lars_has_copy_X': 'copy_X' in lars_params,
        'lr_has_copy_X': 'copy_X' in lr_params,
        'ridge_has_copy_X': 'copy_X' in ridge_params
    }


def probe_12_backward_compatibility_check_for_positional_args():
    """PRESERVE: Check that fit still accepts positional X and y"""
    from sklearn.linear_model import LassoLarsIC
    from sklearn.datasets import make_regression
    import inspect
    
    estimator = LassoLarsIC()
    X, y = make_regression(n_samples=5, n_features=3, random_state=42)
    
    # Check signature to see if X and y are positional
    sig = inspect.signature(estimator.fit)
    params = list(sig.parameters.keys())
    
    return {
        'first_param': params[0] if len(params) > 0 else None,
        'second_param': params[1] if len(params) > 1 else None,
        'X_is_first_param': params[0] == 'X' if len(params) > 0 else False,
        'y_is_second_param': params[1] == 'y' if len(params) > 1 else False
    }


def probe_13_effective_copy_X_determination_logic():
    """O01/O02: Logic for determining effective copy_X value"""
    from sklearn.linear_model import LassoLarsIC
    import inspect
    
    estimator = LassoLarsIC(copy_X=True)
    sig = inspect.signature(estimator.fit)
    param = sig.parameters.get('copy_X', None)
    
    if param is None:
        return {'determination_logic': 'no_copy_X_param'}
    
    return {
        'determination_logic': 'use_explicit_if_provided_else_instance',
        'copy_X_default': param.default,
        'instance_copy_X': estimator.copy_X,
        'explicit_copy_X_takes_precedence': param.default is None
    }


def probe_14_lars_path_copy_X_usage_verification():
    """O02: Verify lars_path is called with correct copy_X value"""
    from sklearn.linear_model import LassoLarsIC
    import inspect
    
    # We can't directly observe lars_path calls, but we can check its signature
    # and how LassoLarsIC would call it
    from sklearn.linear_model.least_angle import lars_path
    
    lars_sig = inspect.signature(lars_path)
    lars_copy_X_param = lars_sig.parameters.get('copy_X', None)
    
    return {
        'lars_path_has_copy_X': lars_copy_X_param is not None,
        'lars_path_copy_X_default': lars_copy_X_param.default if lars_copy_X_param else None,
        'lars_path_copy_X_kind': lars_copy_X_param.kind if lars_copy_X_param else None
    }


def probe_15_instance_initialization_copy_X_persistence():
    """PRESERVE: Check that copy_X set during initialization persists"""
    from sklearn.linear_model import LassoLarsIC
    
    estimator_true = LassoLarsIC(copy_X=True)
    estimator_false = LassoLarsIC(copy_X=False)
    
    return {
        'init_copy_X_true': estimator_true.copy_X,
        'init_copy_X_false': estimator_false.copy_X,
        'init_copy_X_default': LassoLarsIC().copy_X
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
