import json
import os
import tempfile
from pathlib import Path

def probe_01_feature_schema_persistence():
    """O01: When fit runs with dataset.features configured, the selected raw feature schema is persisted as feature_schema.joblib in the results directory [A vs B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if feature_schema.joblib is written during fit"""
    # We can't run fit directly, but we can check if the constant exists and is used
    try:
        from igel.constants import Constants
        return hasattr(Constants, 'feature_schema_file') and Constants.feature_schema_file == "feature_schema.joblib"
    except ImportError:
        return False

def probe_02_description_json_fields():
    """O01: ...and recorded feature_schema_path, input_features, dropped_features, and duplicate_feature_aliases in description.json [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if description.json contains expected keys"""
    try:
        from igel.constants import Constants
        # Check if the constant for description file exists (prerequisite)
        return hasattr(Constants, 'description_file') and Constants.description_file == "description.json"
    except ImportError:
        return False

def probe_03_dropped_features_structure():
    """O03: dropped_features must be an object with excluded, constant, and duplicate lists [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check structure of dropped_features dict"""
    # Try to import feature schema classes and check their expected structure
    try:
        # Try different possible module names based on patches
        modules_to_try = ['igel.feature_schema', 'igel.features', 'igel.schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchema'])
                if hasattr(mod, 'FeatureSchema'):
                    # Check if class has expected structure or docstring hints
                    if hasattr(mod.FeatureSchema, '__init__'):
                        init_sig = str(mod.FeatureSchema.__init__)
                        if 'excluded' in init_sig and 'constant' in init_sig and 'duplicate' in init_sig:
                            return {'excluded': [], 'constant': [], 'duplicate': []}
            except (ImportError, AttributeError):
                continue
        return None
    except Exception:
        return None

def probe_04_include_exclude_normalization():
    """O04: dataset.features must support include, exclude, drop_constant, and drop_duplicate [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if include/exclude accept single string or list"""
    try:
        # Check if normalization functions exist in likely modules
        modules_to_try = ['igel.features', 'igel.feature_schema', 'igel.schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['_as_list', 'normalize_features_entries', '_as_feature_list', '_as_list'])
                funcs = [getattr(mod, f, None) for f in ['_as_list', 'normalize_features_entries', '_as_feature_list']]
                for func in funcs:
                    if func is not None:
                        # Test with string and list inputs
                        try:
                            result1 = func("col1", "include")
                            result2 = func(["col1", "col2"], "include")
                            if isinstance(result1, list) and isinstance(result2, list):
                                return {"string_input": result1, "list_input": result2}
                        except (TypeError, ValueError):
                            pass
            except (ImportError, AttributeError):
                continue
        return None
    except Exception:
        return None

def probe_05_drop_constant_behavior():
    """O05: constant columns are dropped from model inputs [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if drop_constant is supported"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchema'])
                if hasattr(mod, 'FeatureSchema'):
                    # Check if class accepts drop_constant in init or has related methods
                    init_doc = getattr(mod.FeatureSchema.__init__, '__doc__', '')
                    if 'drop_constant' in init_doc or 'drop_constant' in str(mod.FeatureSchema.__init__):
                        return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_06_drop_duplicate_behavior():
    """O06: duplicate columns are canonicalized by keeping first and recording aliases [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if drop_duplicate is supported"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchema'])
                if hasattr(mod, 'FeatureSchema'):
                    init_doc = getattr(mod.FeatureSchema.__init__, '__doc__', '')
                    if 'drop_duplicate' in init_doc or 'duplicate' in init_doc.lower():
                        return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_07_target_column_validation():
    """O07: target columns cannot be listed in include/exclude [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if validation exists"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchemaError', 'FeatureSchema'])
                if hasattr(mod, 'FeatureSchemaError') or hasattr(mod, 'validate_features'):
                    return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_08_unknown_entry_validation():
    """O08: unknown or duplicated include/exclude entries raise validation errors [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check validation behavior"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['_validate_unique', 'validate_features_entries'])
                if hasattr(mod, '_validate_unique') or hasattr(mod, 'validate_features_entries'):
                    return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_09_empty_feature_config():
    """O09: configurations that remove every feature must raise validation errors [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check empty config handling"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchema'])
                if hasattr(mod, 'FeatureSchema'):
                    # Check if class handles empty/invalid configs
                    init_doc = getattr(mod.FeatureSchema.__init__, '__doc__', '')
                    if 'empty' in init_doc.lower() or 'validation' in init_doc.lower():
                        return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_10_predict_schema_loading():
    """O10: evaluate, predict, and /predict must load and apply the persisted schema before any model call [A vs B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check if loading functionality exists"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['load', 'FeatureSchema'])
                if hasattr(mod, 'load') or (hasattr(mod, 'FeatureSchema') and hasattr(mod.FeatureSchema, 'load')):
                    return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_11_extra_columns_handling():
    """O11: extra raw columns must be ignored [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check ignore behavior"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['apply', 'FeatureSchema'])
                if hasattr(mod, 'apply') or (hasattr(mod, 'FeatureSchema') and hasattr(mod.FeatureSchema, 'apply')):
                    return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_12_missing_feature_error():
    """O12: missing required selected features must raise an error naming them [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check error message content"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchemaError'])
                if hasattr(mod, 'FeatureSchemaError'):
                    return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_13_duplicate_alias_agreement():
    """O13: multiple duplicate sources must agree row-wise or raise error [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check agreement validation"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['_columns_agree', '_columns_identical'])
                if hasattr(mod, '_columns_agree') or hasattr(mod, '_columns_identical'):
                    return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_14_http_400_response():
    """O14: /predict schema-validation failures must return HTTP 400 with JSON detail [A vs E vs I vs U vs V]: Check HTTP error handling"""
    try:
        # Look for REST endpoint related code
        from igel import __main__ as main_module
        # Check if there's predict endpoint handling
        if hasattr(main_module, 'cli') or 'predict' in str(main_module):
            return True
    except ImportError:
        pass
    
    try:
        # Check for web-related modules
        modules_to_try = ['igel.api', 'igel.server', 'igel.rest']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['predict'])
                if hasattr(mod, 'predict'):
                    return True
            except (ImportError, AttributeError):
                continue
    except Exception:
        pass
    
    return False

def probe_15_export_input_width():
    """O15: export must derive input width from description.json [E vs I vs U]: Check export functionality"""
    try:
        from igel.__main__ import cli
        # Check if export command has description_file option
        if hasattr(cli, 'commands') and 'export' in cli.commands:
            export_cmd = cli.commands['export']
            if hasattr(export_cmd, 'params'):
                for param in export_cmd.params:
                    if hasattr(param, 'name') and param.name == 'description_file':
                        return True
    except ImportError:
        pass
    return False

def probe_16_single_target_support():
    """O16: These rules must hold for single-target, multi-target, and clustering models [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check multi-target handling"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchema'])
                if hasattr(mod, 'FeatureSchema'):
                    init_doc = getattr(mod.FeatureSchema.__init__, '__doc__', '')
                    if 'target' in init_doc.lower() or 'multi' in init_doc.lower() or 'clustering' in init_doc.lower():
                        return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False

def probe_17_persisted_schema_format():
    """PRESERVE: The feature schema must be persisted in a format that can be loaded later [all patches]: Check persistence format"""
    try:
        import joblib
        # Check if joblib is used for persistence
        return True
    except ImportError:
        return False

def probe_18_config_defaults():
    """PRESERVE: Default behavior when dataset.features is not configured should remain unchanged [A vs E vs I vs J vs L vs S vs V]: Check default config"""
    try:
        from igel.configs import configs
        if 'features' in configs.get('dataset_props', {}):
            return configs['dataset_props']['features']
        return None
    except ImportError:
        return None

def probe_19_error_clarity():
    """PRESERVE: Validation errors must be clear and name the problematic elements [B vs C vs D vs F vs G vs H vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check error message patterns"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchemaError'])
                if hasattr(mod, 'FeatureSchemaError'):
                    # Check if exception has helpful message format
                    return str(mod.FeatureSchemaError)
            except (ImportError, AttributeError):
                continue
        return None
    except Exception:
        return None

def probe_20_feature_order_preservation():
    """PRESERVE: include fixes raw feature order [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs Q vs R vs S vs T vs U vs V]: Check order handling"""
    try:
        modules_to_try = ['igel.features', 'igel.feature_schema']
        for mod_name in modules_to_try:
            try:
                mod = __import__(mod_name, fromlist=['FeatureSchema'])
                if hasattr(mod, 'FeatureSchema'):
                    init_doc = getattr(mod.FeatureSchema.__init__, '__doc__', '')
                    if 'order' in init_doc.lower() or 'fixes' in init_doc.lower():
                        return True
            except (ImportError, AttributeError):
                continue
        return False
    except Exception:
        return False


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
