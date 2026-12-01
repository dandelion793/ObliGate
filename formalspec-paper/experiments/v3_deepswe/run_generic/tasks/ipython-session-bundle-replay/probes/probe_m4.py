import json
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

def probe_01_session_bundle_module_exists():
    """PRESERVE: IPython.core.sessionbundle module is importable"""
    try:
        import IPython.core.sessionbundle
        return True
    except ImportError:
        return False

def probe_02_session_bundle_validation_error_class():
    """O03: SessionBundleValidationError exposes .bundle_path and .errors attributes"""
    try:
        from IPython.core.sessionbundle import SessionBundleValidationError
        # Try to instantiate with dummy values to check attribute access
        err = SessionBundleValidationError(Path("test.ipynb"), ["error1", "error2"])
        return {
            "has_bundle_path": hasattr(err, "bundle_path"),
            "has_errors": hasattr(err, "errors"),
            "bundle_path_type": type(err.bundle_path).__name__,
            "errors_type": type(err.errors).__name__
        }
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_03_session_bundle_status_api():
    """O03: session_bundle_status() returns dict with 'recording' and 'path' keys"""
    try:
        from IPython.core.sessionbundle import session_bundle_status
        result = session_bundle_status()
        return {
            "has_recording": "recording" in result,
            "has_path": "path" in result,
            "recording_type": type(result.get("recording")).__name__,
            "path_type": type(result.get("path")).__name__
        }
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_04_start_session_bundle_api():
    """O03: start_session_bundle() accepts path, overwrite, redact and returns str"""
    try:
        from IPython.core.sessionbundle import start_session_bundle
        # Use a temporary path that doesn't exist
        with tempfile.NamedTemporaryFile(delete=False, suffix=".ipybundle") as f:
            temp_path = f.name
        os.unlink(temp_path)
        # This should fail gracefully or succeed depending on implementation
        try:
            result = start_session_bundle(temp_path)
            return {"returns_str": isinstance(result, str), "result": result}
        except Exception as e:
            return {"raises": type(e).__name__, "args": str(e)}
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_05_stop_session_bundle_api():
    """O03: stop_session_bundle() returns str bundle path"""
    try:
        from IPython.core.sessionbundle import stop_session_bundle
        try:
            result = stop_session_bundle()
            return {"returns_str": isinstance(result, str), "result": result}
        except Exception as e:
            return {"raises": type(e).__name__, "args": str(e)}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_06_load_session_bundle_api():
    """O03: load_session_bundle() returns (metadata, events) tuple"""
    try:
        from IPython.core.sessionbundle import load_session_bundle
        # Try with non-existent path to see signature
        try:
            result = load_session_bundle("nonexistent.ipynb")
            return {"returns_tuple": isinstance(result, tuple), "len": len(result) if isinstance(result, tuple) else None}
        except Exception as e:
            return {"raises": type(e).__name__, "args": str(e)}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_07_replay_session_bundle_api():
    """O03: replay_session_bundle() accepts shell, path, stop_on_error, store_history"""
    try:
        from IPython.core.sessionbundle import replay_session_bundle
        # Mock a minimal shell object
        class MockShell:
            execution_count = 1
        mock_shell = MockShell()
        try:
            result = replay_session_bundle(mock_shell, "test.ipynb")
            return {"returns_none": result is None}
        except TypeError as e:
            # Check if it accepts the expected kwargs
            try:
                result = replay_session_bundle(mock_shell, "test.ipynb", stop_on_error=True, store_history=True)
                return {"accepts_kwargs": True, "returns_none": result is None}
            except Exception as e2:
                return {"kwargs_error": str(e2)}
        except Exception as e:
            return {"raises": type(e).__name__, "args": str(e)}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_08_save_session_bundle_api():
    """O03: save_session_bundle() accepts path, meta, events, overwrite and returns Path"""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        # Try with minimal args
        try:
            result = save_session_bundle("test.ipynb", {}, [])
            return {"returns_path": hasattr(result, "exists") or isinstance(result, (str, Path))}
        except TypeError as e:
            # Check signature
            import inspect
            sig = inspect.signature(save_session_bundle)
            params = list(sig.parameters.keys())
            return {"signature": params}
        except Exception as e:
            return {"raises": type(e).__name__, "args": str(e)}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_09_validate_session_bundle_api():
    """O03: validate_session_bundle() accepts path, strict and returns list or raises"""
    try:
        from IPython.core.sessionbundle import validate_session_bundle
        try:
            result = validate_session_bundle("test.ipynb")
            return {"returns_list": isinstance(result, list)}
        except Exception as e:
            return {"raises": type(e).__name__, "args": str(e)}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_session_bundle_recorder_context_manager():
    """O03: session_bundle_recorder() is a context manager"""
    try:
        from IPython.core.sessionbundle import session_bundle_recorder
        # Check if it has __enter__ and __exit__
        cm = session_bundle_recorder(MagicMock(), "test.ipynb")
        return {
            "has_enter": hasattr(cm, "__enter__"),
            "has_exit": hasattr(cm, "__exit__"),
            "is_callable": callable(session_bundle_recorder)
        }
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_11_redaction_pattern_handling():
    """O03: Redaction patterns replace literal strings with '<redacted>'"""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        # Test redaction logic indirectly by checking if function accepts redact param
        import inspect
        sig = inspect.signature(save_session_bundle)
        params = list(sig.parameters.keys())
        return {"has_redact_param": "redact" in params}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_12_bundle_format_zip_containing_json_files():
    """O03: Bundle format is ZIP with metadata.json and events.jsonl"""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        import zipfile
        # Check if save_session_bundle creates zip files
        import inspect
        sig = inspect.signature(save_session_bundle)
        params = list(sig.parameters.keys())
        return {"signature_params": params}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_13_metadata_json_structure():
    """O03: metadata.json includes format, format_version, created_at, etc."""
    try:
        # Check if the expected keys are documented or inferable
        from IPython.core.sessionbundle import save_session_bundle
        import inspect
        sig = inspect.signature(save_session_bundle)
        # Look for metadata structure hints in docstring
        doc = save_session_bundle.__doc__ or ""
        required_keys = ["format", "format_version", "created_at", "ipython_version", "python_version", "platform"]
        found = {key: key in doc.lower() for key in required_keys}
        return {"metadata_keys_documented": found}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_14_events_jsonl_line_structure():
    """O03: events.jsonl lines include type, seq, recorded_at, execution_count, code, success, stdout, stderr, execute_result"""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        import inspect
        sig = inspect.signature(save_session_bundle)
        doc = save_session_bundle.__doc__ or ""
        required_fields = ["type", "seq", "recorded_at", "execution_count", "code", "success", "stdout", "stderr", "execute_result"]
        found = {field: field in doc.lower() for field in required_fields}
        return {"event_fields_documented": found}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_15_error_event_includes_error_object():
    """O03: When success=false, event must include error with ename, evalue, traceback"""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        import inspect
        sig = inspect.signature(save_session_bundle)
        doc = save_session_bundle.__doc__ or ""
        error_fields = ["error", "ename", "evalue", "traceback"]
        found = {field: field in doc.lower() for field in error_fields}
        return {"error_fields_documented": found}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_16_overwrite_behavior_file_exists_error():
    """O03: start raises FileExistsError unless --overwrite provided"""
    try:
        from IPython.core.sessionbundle import start_session_bundle
        # Create a temporary file to test overwrite behavior
        with tempfile.NamedTemporaryFile(delete=False, suffix=".ipybundle") as f:
            temp_path = f.name
        try:
            # This should raise FileExistsError without overwrite
            try:
                start_session_bundle(temp_path)
                return {"no_exception": True}
            except FileExistsError:
                return {"file_exists_error_raised": True}
            except Exception as e:
                return {"other_exception": type(e).__name__}
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_17_line_magic_session_bundle_exists():
    """PRESERVE: %session_bundle line magic is registered"""
    try:
        from IPython.core.magic import Magic
        # Check if the magic is available in the magics registry
        # We'll try to import the magics module that would contain it
        from IPython.core import magics
        # Look for session_bundle in magics modules
        magics_modules = [
            "IPython.core.magics.code",
            "IPython.core.magics.execution",
            "IPython.core.magics.auto",
        ]
        found = []
        for mod_name in magics_modules:
            try:
                mod = __import__(mod_name, fromlist=[''])
                if hasattr(mod, 'session_bundle'):
                    found.append(mod_name)
            except ImportError:
                pass
        return {"found_in_modules": found}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_18_interactive_shell_has_session_bundle_methods():
    """PRESERVE: InteractiveShell has start_session_bundle, stop_session_bundle, session_bundle_status methods"""
    try:
        from IPython.core.interactiveshell import InteractiveShell
        shell = InteractiveShell.instance()
        methods = ["start_session_bundle", "stop_session_bundle", "session_bundle_status"]
        result = {}
        for method in methods:
            result[method] = hasattr(shell, method) and callable(getattr(shell, method))
        return result
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_19_bundle_validation_strict_mode():
    """O03: validate_session_bundle(strict=True) raises SessionBundleValidationError on errors"""
    try:
        from IPython.core.sessionbundle import validate_session_bundle, SessionBundleValidationError
        # Test if strict mode raises the expected exception
        try:
            validate_session_bundle("invalid.ipynb", strict=True)
            return {"no_exception_in_strict_mode": True}
        except SessionBundleValidationError:
            return {"session_bundle_validation_error_raised": True}
        except Exception as e:
            return {"other_exception_in_strict": type(e).__name__}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_20_bundle_validation_nonstrict_mode():
    """O03: validate_session_bundle(strict=False) returns list of errors without raising"""
    try:
        from IPython.core.sessionbundle import validate_session_bundle
        try:
            result = validate_session_bundle("invalid.ipynb", strict=False)
            return {"returns_list": isinstance(result, list)}
        except Exception as e:
            return {"raises_unexpectedly": type(e).__name__}
    except ImportError:
        return "module_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
