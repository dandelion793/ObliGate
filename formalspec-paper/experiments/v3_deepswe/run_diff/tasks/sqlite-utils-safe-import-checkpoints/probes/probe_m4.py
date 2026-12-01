import sqlite_utils
import sqlite_utils.db
import sqlite_utils.cli
import tempfile
import os
import subprocess
import sys
from io import StringIO
from unittest.mock import patch

def probe_01_safe_import_enabled_default():
    """PRESERVE: Database is created with safe import disabled by default"""
    db = sqlite_utils.Database(":memory:")
    # Check if safe import is disabled by default - we need to observe internal state
    # Since _safe_import_enabled is private, we look for method existence and behavior
    try:
        db.enable_safe_import()
        db.disable_safe_import()
        # If these methods exist, safe import mode can be toggled
        return {"has_safe_import_methods": True}
    except AttributeError:
        return {"has_safe_import_methods": False}

def probe_02_enable_safe_import_persists():
    """O01: enable_safe_import() persists the setting in the database file itself"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name
    try:
        db = sqlite_utils.Database(db_path)
        db.enable_safe_import()
        # Create a new connection to check persistence
        db2 = sqlite_utils.Database(db_path)
        # Try to create a checkpoint - if safe import is enabled, it should work
        try:
            checkpoint_id = db2.create_import_checkpoint()
            return {"checkpoint_created": True, "checkpoint_id": checkpoint_id}
        except (AttributeError, sqlite_utils.db.SafeImportNotEnabledError):
            return {"checkpoint_created": False, "error": "Safe import not enabled"}
    finally:
        os.unlink(db_path)

def probe_03_create_checkpoint_requires_enabled():
    """O02: create_import_checkpoint() raises SafeImportNotEnabledError when disabled"""
    db = sqlite_utils.Database(":memory:")
    try:
        db.create_import_checkpoint()
        return {"raised": False}
    except sqlite_utils.db.SafeImportNotEnabledError:
        return {"raised": True}
    except AttributeError:
        # Method doesn't exist yet
        return {"method_exists": False}

def probe_04_checkpoint_id_non_empty():
    """O03: create_import_checkpoint() returns non-empty checkpoint_id"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        checkpoint_id = db.create_import_checkpoint()
        return {"checkpoint_id": checkpoint_id, "non_empty": bool(checkpoint_id)}
    except AttributeError:
        return {"method_exists": False}

def probe_05_nested_checkpoints_supported():
    """O04: nested checkpoints are supported"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        id1 = db.create_import_checkpoint()
        id2 = db.create_import_checkpoint()
        # Try to rollback to inner checkpoint
        db.rollback_to_checkpoint(id2)
        return {"nested_supported": True, "checkpoints": [id1, id2]}
    except (AttributeError, sqlite_utils.db.CheckpointNotFoundError):
        return {"nested_supported": False}

def probe_06_commit_finalize_checkpoint():
    """O05: commit_checkpoint(id) finalizes the id (further commit/rollback => CheckpointNotActiveError)"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        checkpoint_id = db.create_import_checkpoint()
        db.commit_checkpoint(checkpoint_id)
        # Try to commit again
        try:
            db.commit_checkpoint(checkpoint_id)
            return {"second_commit_succeeded": True}
        except sqlite_utils.db.CheckpointNotActiveError:
            return {"second_commit_succeeded": False, "checkpoint_finalized": True}
    except AttributeError:
        return {"method_exists": False}

def probe_07_rollback_finalize_checkpoint():
    """O05: rollback_to_checkpoint(id) finalizes the id (further commit/rollback => CheckpointNotActiveError)"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        checkpoint_id = db.create_import_checkpoint()
        db.rollback_to_checkpoint(checkpoint_id)
        # Try to rollback again
        try:
            db.rollback_to_checkpoint(checkpoint_id)
            return {"second_rollback_succeeded": True}
        except sqlite_utils.db.CheckpointNotActiveError:
            return {"second_rollback_succeeded": False, "checkpoint_finalized": True}
    except AttributeError:
        return {"method_exists": False}

def probe_08_cleanup_removes_id():
    """O06: cleanup_checkpoint(id) removes the id (unknown/cleaned ids => CheckpointNotFoundError)"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        checkpoint_id = db.create_import_checkpoint()
        db.cleanup_checkpoint(checkpoint_id)
        # Try to use cleaned id
        try:
            db.rollback_to_checkpoint(checkpoint_id)
            return {"cleanup_worked": False}
        except sqlite_utils.db.CheckpointNotFoundError:
            return {"cleanup_worked": True}
    except AttributeError:
        return {"method_exists": False}

def probe_09_add_import_invariant_returns_id():
    """O07: add_import_invariant(table, sql) returns invariant_id (opaque)"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        # Create a table first
        db["test"].insert({"id": 1, "name": "test"})
        invariant_id = db.add_import_invariant("test", "count(*) > 0")
        return {"invariant_id": invariant_id, "type": type(invariant_id).__name__}
    except AttributeError:
        return {"method_exists": False}
    except Exception as e:
        return {"error": str(e)}

def probe_10_list_import_invariants_returns_list():
    """O08: list_import_invariants(table) returns [{id, expression}]"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        # Create a table first
        db["test"].insert({"id": 1, "name": "test"})
        invariant_id = db.add_import_invariant("test", "count(*) > 0")
        invariants = db.list_import_invariants("test")
        return {"invariants": invariants, "count": len(invariants)}
    except AttributeError:
        return {"method_exists": False}
    except Exception as e:
        return {"error": str(e)}

def probe_11_validate_import_invariants_returns_dict():
    """O09: validate_import_invariants(table) returns {valid: bool, failures: list[{id, expression, error}]}"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        # Create a table first
        db["test"].insert({"id": 1, "name": "test"})
        invariant_id = db.add_import_invariant("test", "count(*) > 0")
        result = db.validate_import_invariants("test")
        return {
            "valid": result.get("valid"),
            "failures": result.get("failures", []),
            "has_valid_key": "valid" in result,
            "has_failures_key": "failures" in result
        }
    except AttributeError:
        return {"method_exists": False}
    except Exception as e:
        return {"error": str(e)}

def probe_12_safe_bulk_insert_returns_dict():
    """O10: safe_bulk_insert(..., strict=False, ...) returns {success: true} or {success: false, checkpoint_id: str, failures: list, error_report: str}"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        # Try safe_bulk_insert on non-existent table
        result = db.safe_bulk_insert("test", [{"id": 1}])
        return {
            "result_type": type(result).__name__,
            "has_success_key": isinstance(result, dict) and "success" in result,
            "result": result
        }
    except AttributeError:
        return {"method_exists": False}
    except Exception as e:
        return {"error": str(e)}

def probe_13_import_csv_safe_mode_returns_dict():
    """O11: import_csv(table, source, safe_mode=False, strict=False) returns appropriate dict"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        # Create a simple CSV content
        csv_content = "id,name\n1,test"
        from io import StringIO
        result = db.import_csv("test", StringIO(csv_content), safe_mode=True)
        return {
            "result_type": type(result).__name__,
            "has_success_key": isinstance(result, dict) and "success" in result,
            "result": result
        }
    except AttributeError:
        return {"method_exists": False}
    except Exception as e:
        return {"error": str(e)}

def probe_14_cli_enable_safe_import_exits_zero():
    """O12: CLI enable-safe-import command exits 0 on success"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name
    try:
        # Run CLI command
        result = subprocess.run(
            [sys.executable, "-m", "sqlite_utils", "enable-safe-import", db_path],
            capture_output=True,
            text=True
        )
        return {"exit_code": result.returncode, "stdout": result.stdout.strip(), "stderr": result.stderr.strip()}
    except Exception as e:
        return {"error": str(e)}
    finally:
        os.unlink(db_path)

def probe_15_cli_add_import_invariant_returns_id():
    """O13: CLI add-import-invariant prints invariant ID"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name
    try:
        db = sqlite_utils.Database(db_path)
        db.enable_safe_import()
        db["test"].insert({"id": 1})
        
        result = subprocess.run(
            [sys.executable, "-m", "sqlite_utils", "add-import-invariant", db_path, "test", "count(*) > 0"],
            capture_output=True,
            text=True
        )
        output = result.stdout.strip()
        return {
            "exit_code": result.returncode,
            "output": output,
            "non_empty_output": bool(output),
            "has_digits": any(c.isdigit() for c in output)
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        os.unlink(db_path)

def probe_16_cli_list_import_invariants_prints_id_and_sql():
    """O14: CLI list-import-invariants prints id + SQL"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name
    try:
        db = sqlite_utils.Database(db_path)
        db.enable_safe_import()
        db["test"].insert({"id": 1})
        db.add_import_invariant("test", "count(*) > 0")
        
        result = subprocess.run(
            [sys.executable, "-m", "sqlite_utils", "list-import-invariants", db_path, "test"],
            capture_output=True,
            text=True
        )
        output = result.stdout.strip()
        lines = output.split("\n") if output else []
        return {
            "exit_code": result.returncode,
            "line_count": len(lines),
            "first_line": lines[0] if lines else "",
            "contains_sql": "count(*) > 0" in output or bool(lines)
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        os.unlink(db_path)

def probe_17_cli_validate_import_invariants_exits_zero():
    """O15: CLI validate-import-invariants always exits 0"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name
    try:
        db = sqlite_utils.Database(db_path)
        db.enable_safe_import()
        db["test"].insert({"id": 1})
        db.add_import_invariant("test", "count(*) > 0")
        
        result = subprocess.run(
            [sys.executable, "-m", "sqlite_utils", "validate-import-invariants", db_path, "test"],
            capture_output=True,
            text=True
        )
        return {"exit_code": result.returncode, "stdout": result.stdout.strip()}
    except Exception as e:
        return {"error": str(e)}
    finally:
        os.unlink(db_path)

def probe_18_cli_insert_safe_mode_exits_zero_on_commit():
    """O16: CLI insert/upsert/bulk --safe-mode exits 0 only if the operation commits"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".db") as f:
        db_path = f.name
    try:
        # Create test CSV
        csv_content = "id,name\n1,test"
        with open(db_path + ".csv", "w") as f:
            f.write(csv_content)
        
        result = subprocess.run(
            [sys.executable, "-m", "sqlite_utils", "insert", db_path, "test", db_path + ".csv", "--csv", "--safe-mode"],
            capture_output=True,
            text=True
        )
        return {"exit_code": result.returncode, "stdout": result.stdout.strip(), "stderr": result.stderr.strip()}
    except Exception as e:
        return {"error": str(e)}
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)
        if os.path.exists(db_path + ".csv"):
            os.unlink(db_path + ".csv")

def probe_19_safe_import_mode_disabled_by_default():
    """PRESERVE: Safe import mode is disabled by default (no change to existing behavior)"""
    db = sqlite_utils.Database(":memory:")
    # Check if safe import methods exist and what their default state is
    try:
        # If methods exist, check if safe import is disabled by default
        if hasattr(db, 'enable_safe_import') and hasattr(db, 'disable_safe_import'):
            # Try to create checkpoint without enabling - should fail
            try:
                db.create_import_checkpoint()
                return {"default_enabled": True}
            except (sqlite_utils.db.SafeImportNotEnabledError, AttributeError):
                return {"default_enabled": False}
        else:
            return {"methods_exist": False}
    except Exception:
        return {"default_state_unknown": True}

def probe_20_strict_mode_rollback_then_raise():
    """O17: Strict mode: rollback then raise; invariant failures must mention validation/invariants"""
    db = sqlite_utils.Database(":memory:")
    db.enable_safe_import()
    try:
        # Create table and invariant that will fail
        db["test"].insert({"id": 1})
        db.add_import_invariant("test", "count(*) > 10")  # This will fail
        
        # Try safe operation with strict=True
        try:
            db.safe_bulk_insert("test", [{"id": 2}], strict=True)
            return {"strict_mode_raises": False}
        except Exception as e:
            error_str = str(e).lower()
            has_validation = "valid" in error_str or "validation" in error_str or "invariant" in error_str
            return {"strict_mode_raises": True, "mentions_validation": has_validation, "error": str(e)}
    except AttributeError:
        return {"method_exists": False}
    except Exception as e:
        return {"error": str(e)}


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
