import io
import sys
import tempfile
import sqlite3
from typing import Any, Dict, List, Optional

def probe_01_safe_import_enabled_by_default():
    """PRESERVE: Safe import mode is disabled by default on new Database instances"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    # Check if safe import is enabled - we expect it to be disabled
    # Since the method doesn't exist yet in unchanged code, we'll check for attribute existence
    try:
        return hasattr(db, 'enable_safe_import') and not hasattr(db, '_safe_import_enabled')
    except Exception:
        return True  # If methods don't exist, safe import is not enabled

def probe_02_enable_disable_safe_import():
    """O03: enable_safe_import() and disable_safe_import() toggle the safe import mode state"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        enabled1 = hasattr(db, '_safe_import_enabled') and db._safe_import_enabled
        db.disable_safe_import()
        enabled2 = hasattr(db, '_safe_import_enabled') and db._safe_import_enabled
        return {"enabled_after_enable": enabled1, "enabled_after_disable": enabled2}
    except AttributeError:
        # Methods don't exist yet
        return {"methods_exist": False}

def probe_03_create_checkpoint_requires_enabled():
    """O03: create_import_checkpoint() raises SafeImportNotEnabledError when safe import is disabled"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.create_import_checkpoint()
        return {"raised": False}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_04_checkpoint_id_non_empty():
    """O03: create_import_checkpoint() returns non-empty checkpoint_id when enabled"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        cid = db.create_import_checkpoint()
        return {"checkpoint_id": cid, "non_empty": bool(cid) and isinstance(cid, str)}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_05_rollback_to_unknown_checkpoint():
    """O03: rollback_to_checkpoint(id) raises CheckpointNotFoundError for unknown ids"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        db.create_import_checkpoint()  # create one
        db.rollback_to_checkpoint("unknown_id")
        return {"raised": False}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_06_commit_checkpoint_finalizes_id():
    """O03: commit_checkpoint(id) finalizes the checkpoint id (further ops raise CheckpointNotActiveError)"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        cid = db.create_import_checkpoint()
        db.commit_checkpoint(cid)
        # Try to commit again
        db.commit_checkpoint(cid)
        return {"second_commit_succeeded": True}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_07_cleanup_checkpoint_removes_id():
    """O03: cleanup_checkpoint(id) removes the checkpoint id from tracking"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        cid = db.create_import_checkpoint()
        db.cleanup_checkpoint(cid)
        # Try to rollback to cleaned id
        db.rollback_to_checkpoint(cid)
        return {"rollback_after_cleanup_succeeded": True}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_08_nested_checkpoints_supported():
    """O03: Nested checkpoints are supported (create within create)"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        cid1 = db.create_import_checkpoint()
        cid2 = db.create_import_checkpoint()
        return {"outer_id": cid1, "inner_id": cid2, "both_created": bool(cid1 and cid2)}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_09_add_import_invariant():
    """O03: add_import_invariant(table, sql) returns invariant_id"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        # Create a table first
        db["test_table"].insert({"id": 1, "name": "test"})
        iid = db.add_import_invariant("test_table", "COUNT(*) > 0")
        return {"invariant_id": iid, "type": type(iid).__name__}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_10_list_import_invariants():
    """O03: list_import_invariants(table) returns list of {id, expression} dicts"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        db["test_table"].insert({"id": 1})
        iid = db.add_import_invariant("test_table", "COUNT(*) > 0")
        invariants = db.list_import_invariants("test_table")
        return {"invariants": invariants, "count": len(invariants)}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_11_validate_import_invariants_select():
    """O03: validate_import_invariants handles SELECT expressions (first column of first row as truthy)"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        db["test_table"].insert({"id": 1, "name": "test"})
        # Add invariant that should be true
        iid = db.add_import_invariant("test_table", "SELECT 1")
        result = db.validate_import_invariants("test_table")
        return {"result": result, "valid_key_exists": "valid" in result}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_12_validate_import_invariants_aggregate():
    """O03: validate_import_invariants handles aggregate expressions (COUNT/SUM/AVG etc.)"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        db["test_table"].insert({"id": 1, "value": 10})
        iid = db.add_import_invariant("test_table", "COUNT(*) = 1")
        result = db.validate_import_invariants("test_table")
        return {"result": result, "valid": result.get("valid", False)}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_13_validate_import_invariants_non_aggregate():
    """O03: validate_import_invariants handles non-aggregate expressions (must be true for every row)"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        db["test_table"].insert([{"id": 1, "value": 10}, {"id": 2, "value": 20}])
        iid = db.add_import_invariant("test_table", "value > 5")
        result = db.validate_import_invariants("test_table")
        return {"result": result, "valid": result.get("valid", False)}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_14_safe_bulk_insert_basic():
    """O03: safe_bulk_insert returns success dict with success:true on success"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        result = db.safe_bulk_insert("test_table", [{"id": 1, "name": "test"}])
        return {"result": result, "success_key": "success" in result}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_15_safe_bulk_insert_failure():
    """O03: safe_bulk_insert returns success:false with checkpoint_id on failure"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        # Try to insert into non-existent table with no schema
        result = db.safe_bulk_insert("nonexistent_table", [{"id": 1}])
        return {"result": result, "has_checkpoint": "checkpoint_id" in result}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_16_import_csv_safe_mode():
    """O03: import_csv with safe_mode=True returns appropriate success/failure dict"""
    from sqlite_utils.db import Database
    import csv
    from io import StringIO
    
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        # Create CSV content
        csv_content = "id,name\n1,test\n2,another"
        csv_file = StringIO(csv_content)
        result = db.import_csv("test_table", csv_file, safe_mode=True)
        return {"result": result, "success_key": "success" in result}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_17_import_json_safe_mode():
    """O03: import_json with safe_mode=True returns appropriate success/failure dict"""
    from sqlite_utils.db import Database
    import json
    
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        data = [{"id": 1, "name": "test"}, {"id": 2, "name": "another"}]
        result = db.import_json("test_table", data, safe_mode=True)
        return {"result": result, "success_key": "success" in result}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error": str(e)}

def probe_18_strict_mode_rollback_on_failure():
    """O03: strict=True operations rollback on failure and raise exception"""
    from sqlite_utils.db import Database
    db = Database(":memory:")
    try:
        db.enable_safe_import()
        # This should fail and raise an exception in strict mode
        db.safe_bulk_insert("test_table", [{"id": 1}], strict=True)
        return {"raised_exception": False}
    except AttributeError:
        return {"methods_exist": False}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_19_cli_enable_safe_import_command():
    """O03: CLI has enable-safe-import command"""
    import sqlite_utils.cli
    # Check if the command exists in the CLI group
    try:
        cli = sqlite_utils.cli.cli
        # Look for the command in the commands dictionary
        commands = getattr(cli, 'commands', {})
        return {"has_command": 'enable-safe-import' in commands}
    except Exception:
        return {"error": "CLI structure not as expected"}

def probe_20_cli_safe_mode_flags():
    """O03: CLI insert/upsert/bulk commands accept --safe-mode flag"""
    import sqlite_utils.cli
    try:
        cli = sqlite_utils.cli.cli
        commands = getattr(cli, 'commands', {})
        # Check if insert command exists and has safe-mode option
        insert_cmd = commands.get('insert')
        if insert_cmd and hasattr(insert_cmd, 'params'):
            safe_mode_params = [p for p in insert_cmd.params if '--safe-mode' in str(p)]
            return {"safe_mode_param_found": len(safe_mode_params) > 0}
        return {"insert_command_exists": bool(insert_cmd)}
    except Exception:
        return {"error": "CLI structure not as expected"}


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
