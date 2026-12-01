import tempfile
import os
import sys
from pathlib import Path

def probe_01_start_twice():
    """O03: start must raise if a recording is already active [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]: 
    Try to start session bundle twice and observe the exception type and message."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    # First start should succeed
    try:
        shell.start_session_bundle("test1.ipybundle", overwrite=True)
    except Exception:
        pass  # ignore first start
    
    # Second start should raise
    try:
        shell.start_session_bundle("test2.ipybundle", overwrite=True)
        return "no_exception"
    except Exception as e:
        return {"type": type(e).__name__, "message": str(e)}

def probe_02_start_existing_no_overwrite():
    """O04: If <path> exists, start must raise FileExistsError unless --overwrite is provided [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Try to start with existing file without overwrite flag."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    # Create existing file
    test_path = "existing.ipybundle"
    with open(test_path, "w") as f:
        f.write("test")
    
    try:
        shell.start_session_bundle(test_path)
        return "no_exception"
    except Exception as e:
        return {"type": type(e).__name__, "message": str(e)}
    finally:
        if os.path.exists(test_path):
            os.unlink(test_path)

def probe_03_start_with_overwrite():
    """O04: With --overwrite, it must replace the bundle and start fresh [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Start with existing file and overwrite=True, then check if it succeeded."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    # Create existing file
    test_path = "overwrite.ipybundle"
    with open(test_path, "w") as f:
        f.write("old content")
    
    try:
        result = shell.start_session_bundle(test_path, overwrite=True)
        return {"result": result, "file_exists": os.path.exists(test_path)}
    except Exception as e:
        return {"exception": type(e).__name__, "message": str(e)}
    finally:
        if os.path.exists(test_path):
            os.unlink(test_path)

def probe_04_status_format():
    """O05: status -> {"recording": bool, "path": str | null} [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Check status format before and after starting."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    # Before starting
    status1 = shell.session_bundle_status()
    
    # After starting
    try:
        shell.start_session_bundle("test.ipybundle", overwrite=True)
        status2 = shell.session_bundle_status()
    except Exception:
        status2 = None
    
    # Clean up
    if os.path.exists("test.ipybundle"):
        os.unlink("test.ipybundle")
    
    return {"before": status1, "after": status2}

def probe_05_stop_without_start():
    """O06: stop should work when no recording is active [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Call stop without prior start and observe behavior."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    try:
        result = shell.stop_session_bundle()
        return {"result": result}
    except Exception as e:
        return {"exception": type(e).__name__, "message": str(e)}

def probe_06_redact_patterns():
    """O07: --redact PATTERN must replace occurrences with <redacted> [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Check if redact parameter is accepted and what happens with it."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    try:
        # Try to start with redact parameter
        result = shell.start_session_bundle("test.ipybundle", overwrite=True, redact=["secret"])
        return {"result": result, "has_redact": True}
    except TypeError as e:
        if "redact" in str(e) or "unexpected" in str(e).lower():
            return {"has_redact": False, "error": str(e)}
        else:
            return {"unknown_error": str(e)}
    except Exception as e:
        return {"other_exception": type(e).__name__}
    finally:
        if os.path.exists("test.ipybundle"):
            os.unlink("test.ipybundle")

def probe_07_magic_registered():
    """O08: %session_bundle magic must be available [E vs Q vs all others that add SessionBundleMagics]:
    Check if the magic is registered and callable."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    # Check if magic exists
    try:
        magic = shell.find_line_magic("session_bundle")
        if magic is not None:
            return {"magic_exists": True}
        else:
            return {"magic_exists": False}
    except Exception as e:
        return {"exception": type(e).__name__}

def probe_08_magic_start_syntax():
    """O03-O04: %session_bundle start syntax handling [E vs Q vs others]:
    Test basic magic start command parsing."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    try:
        # Try to call the magic with minimal args
        # We'll simulate what the magic would do by checking if it accepts the call
        # Since we can't easily capture magic output, we check if it exists and doesn't crash
        magic = shell.find_line_magic("session_bundle")
        if magic is None:
            return {"magic_missing": True}
        
        # Try to call with 'start' - this might fail but we want to see the error type
        try:
            magic("start test.ipybundle --overwrite")
            return {"start_works": True}
        except Exception as e:
            return {"start_error": type(e).__name__}
    except Exception as e:
        return {"magic_error": type(e).__name__}
    finally:
        if os.path.exists("test.ipybundle"):
            os.unlink("test.ipybundle")

def probe_09_import_sessionbundle_module():
    """PRESERVE: IPython.core.sessionbundle module must be importable [all patches that create it]:
    Check if the sessionbundle module can be imported."""
    try:
        import IPython.core.sessionbundle
        return {"importable": True, "has_attributes": [hasattr(IPython.core.sessionbundle, attr) for attr in ["load_session_bundle", "replay_session_bundle", "validate_session_bundle"]]}
    except ImportError:
        return {"importable": False}
    except Exception as e:
        return {"import_error": type(e).__name__}

def probe_10_session_bundle_recorder_attribute():
    """PRESERVE: _session_bundle_recorder attribute presence and type [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Check how the recorder is stored (attribute vs property vs instance trait)."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    # Check different ways the attribute might be defined
    attrs = {}
    for attr_name in ["_session_bundle_recorder", "session_bundle_recorder", "_session_bundle_recorder_instance"]:
        attrs[attr_name] = hasattr(shell, attr_name)
    
    # Check if it's a traitlet Instance
    try:
        from traitlets import Instance
        # This is hard to check without accessing private implementation, so just check type
        if hasattr(shell, '_session_bundle_recorder') and not callable(getattr(shell, '_session_bundle_recorder')):
            attrs['is_plain_attr'] = True
        else:
            attrs['is_plain_attr'] = False
    except:
        attrs['is_plain_attr'] = False
    
    return attrs

def probe_11_execution_count_handling():
    """O09: replay must advance execution_count when store_history=True, not when False [all patches]:
    Check if the API surface for replay exists and accepts parameters."""
    try:
        from IPython.core.sessionbundle import replay_session_bundle
        # Just check if function exists and has expected signature
        import inspect
        sig = inspect.signature(replay_session_bundle)
        params = list(sig.parameters.keys())
        return {"has_replay": True, "params": params, "has_store_history": "store_history" in params}
    except ImportError:
        return {"has_replay": False}
    except Exception as e:
        return {"replay_error": type(e).__name__}

def probe_12_validation_error_type():
    """O10: SessionBundleValidationError must expose .bundle_path and .errors [all patches]:
    Check if the exception type exists and has expected attributes."""
    try:
        from IPython.core.sessionbundle import SessionBundleValidationError
        # Create an instance to check attributes (we'll use dummy values)
        # Since we can't easily create a real instance without validation, check the class
        attrs = {"has_bundle_path": hasattr(SessionBundleValidationError, 'bundle_path'), 
                 "has_errors": hasattr(SessionBundleValidationError, 'errors')}
        return {"exists": True, "attributes": attrs}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_13_context_manager_api():
    """O11: session_bundle_recorder(shell, path, ...) must be context manager [all patches]:
    Check if the context manager function exists and is callable."""
    try:
        from IPython.core.sessionbundle import session_bundle_recorder
        return {"exists": True, "callable": callable(session_bundle_recorder)}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_14_save_bundle_api():
    """O12: save_session_bundle(path, meta, events, ...) must exist [all patches]:
    Check if the save function exists and accepts expected parameters."""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        import inspect
        sig = inspect.signature(save_session_bundle)
        params = list(sig.parameters.keys())
        return {"exists": True, "params": params, "has_overwrite": "overwrite" in params}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_15_load_bundle_api():
    """O13: load_session_bundle(path) must exist [all patches]:
    Check if the load function exists."""
    try:
        from IPython.core.sessionbundle import load_session_bundle
        return {"exists": True, "callable": callable(load_session_bundle)}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_16_validate_strict_behavior():
    """O14: validate_session_bundle must raise when strict=True and errors found [all patches]:
    Check if validate function exists and has strict parameter."""
    try:
        from IPython.core.sessionbundle import validate_session_bundle
        import inspect
        sig = inspect.signature(validate_session_bundle)
        params = list(sig.parameters.keys())
        return {"exists": True, "params": params, "has_strict": "strict" in params}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_17_bundle_format_requirements():
    """O15: Bundle format requirements (metadata.json, events.jsonl, ZIP archive) [all patches]:
    Check if the bundle creation functions exist and what they expect."""
    try:
        from IPython.core.sessionbundle import save_session_bundle
        # Check if it expects metadata and events parameters
        import inspect
        sig = inspect.signature(save_session_bundle)
        params = list(sig.parameters.keys())
        return {"save_exists": True, "expected_params": params}
    except ImportError:
        return {"save_exists": False}
    except Exception as e:
        return {"error": type(e).__name__}

def probe_18_redaction_list_order():
    """O16: redactions must be in same order as provided [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Check if redact parameter accepts list and preserves order."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    try:
        # Try to start with multiple redact patterns
        result = shell.start_session_bundle("test.ipybundle", overwrite=True, redact=["key1", "key2", "key3"])
        return {"redact_list_accepted": True, "result": result}
    except TypeError as e:
        if "redact" in str(e):
            return {"redact_list_accepted": False, "error": str(e)}
        else:
            return {"other_type_error": str(e)}
    except Exception as e:
        return {"other_exception": type(e).__name__}
    finally:
        if os.path.exists("test.ipybundle"):
            os.unlink("test.ipybundle")

def probe_19_session_bundle_status_return():
    """O05: session_bundle_status must return dict with recording and path keys [all patches]:
    Verify the exact return structure."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    status = shell.session_bundle_status()
    
    # Check structure
    keys = list(status.keys()) if isinstance(status, dict) else []
    recording_type = type(status.get("recording")) if isinstance(status, dict) else None
    path_type = type(status.get("path")) if isinstance(status, dict) else None
    
    return {
        "status": status,
        "keys": keys,
        "recording_type": recording_type.__name__ if recording_type else None,
        "path_type": path_type.__name__ if path_type else None
    }

def probe_20_stop_returns_path():
    """O17: stop_session_bundle must return str bundle path [A vs B vs C vs D vs F vs H vs I vs J vs M vs N vs P vs Q vs R vs S vs T vs U vs V]:
    Check return value type of stop_session_bundle."""
    from IPython.core.interactiveshell import InteractiveShell
    shell = InteractiveShell()
    
    try:
        # Start first
        shell.start_session_bundle("test.ipybundle", overwrite=True)
        # Then stop
        result = shell.stop_session_bundle()
        return {"result": result, "type": type(result).__name__}
    except Exception as e:
        return {"exception": type(e).__name__, "message": str(e)}
    finally:
        if os.path.exists("test.ipybundle"):
            os.unlink("test.ipybundle")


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
