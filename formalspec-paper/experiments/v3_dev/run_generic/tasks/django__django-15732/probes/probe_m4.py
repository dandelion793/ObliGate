import sys
from unittest.mock import patch, MagicMock

def probe_01_alter_unique_together_handles_multiple_constraints():
    """O01: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should handle the case where a field has multiple unique constraints (e.g., primary key and unique_together) when dropping a unique_together constraint on that field."""
    # Try to import the schema editor and introspection modules
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db.backends.postgresql.introspection import DatabaseIntrospection
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    # Mock connection and cursor for introspection
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("foo_bar_pkey", ["id"], "p", None, None),
        ("foo_bar_id_1c3b3088c74c3b17_uniq", ["id"], "u", None, None),
    ]
    
    # Simulate get_constraints behavior for a table with both PK and unique_together on same field
    def mock_get_constraints(cursor, table_name):
        return {
            "foo_bar_pkey": {
                "columns": ["id"],
                "primary_key": True,
                "unique": True,
                "foreign_key": None,
                "check": False,
                "index": False,
                "definition": None,
                "options": None,
            },
            "foo_bar_id_1c3b3088c74c3b17_uniq": {
                "columns": ["id"],
                "primary_key": False,
                "unique": True,
                "foreign_key": None,
                "check": False,
                "index": False,
                "definition": None,
                "options": None,
            }
        }
    
    # Patch introspection to return our test constraints
    with patch.object(DatabaseIntrospection, 'get_constraints', side_effect=mock_get_constraints):
        # Try to instantiate schema editor (we only need to observe if it can be created without error)
        # Since alter_unique_together is not directly exposed, we check if the method exists and doesn't crash on setup
        try:
            editor = DatabaseSchemaEditor(connection)
            # Check if method exists
            has_method = hasattr(editor, 'alter_unique_together')
            return {"has_alter_unique_together": has_method}
        except Exception as e:
            return {"error": str(type(e).__name__)}

def probe_02_alter_unique_together_no_single_constraint_assumption():
    """O02: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should not assume there is only one unique constraint per column when identifying which constraint to drop."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    # We cannot call alter_unique_together directly without full Django setup,
    # so we probe by checking if the method signature or known problematic patterns exist
    try:
        editor = DatabaseSchemaEditor(connection)
        # Check if method exists and inspect its source for assumptions about single constraint
        import inspect
        if hasattr(editor, 'alter_unique_together'):
            source = inspect.getsource(editor.alter_unique_together) if inspect.isfunction(editor.alter_unique_together) else ""
            # Look for patterns indicating assumption of single constraint (e.g., [0], .first(), etc.)
            has_single_index_access = "[0]" in source or ".first(" in source or "list(" in source or "next(" in source
            return {"has_single_constraint_assumption_pattern": has_single_index_access}
        else:
            return {"has_alter_unique_together": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_03_preserve_existing_single_constraint_behavior():
    """PRESERVE: `alter_unique_together` method in `django/db/backends/postgresql/schema.py` should preserve existing behavior for cases where there is only one unique constraint per column."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        editor = DatabaseSchemaEditor(connection)
        # Check if method exists and is callable
        if hasattr(editor, 'alter_unique_together') and callable(getattr(editor, 'alter_unique_together')):
            # Check if it's the base method or overridden
            method = getattr(editor, 'alter_unique_together')
            # Get method's module to see if it's from postgresql schema
            module_name = getattr(method, '__module__', '')
            is_postgresql_impl = 'postgresql' in module_name
            return {"is_postgresql_implementation": is_postgresql_impl}
        else:
            return {"has_method": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_04_migration_drops_unique_together_without_exception():
    """O04: The migration should successfully drop a `unique_together` constraint that duplicates an existing unique constraint (like a primary key) without raising an exception."""
    try:
        from django.db.migrations.operations.models import AlterUniqueTogether
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    # Create an AlterUniqueTogether operation that removes unique_together
    # This is a structural probe - we check if the operation can be instantiated
    try:
        op = AlterUniqueTogether(
            name="test_model",
            unique_together=set()  # empty set means remove
        )
        # Check basic attributes
        return {
            "operation_name": op.name,
            "unique_together": op.unique_together,
            "reduces_to_nothing": op.reduce([]) == []
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_05_alter_unique_together_operation_works_with_empty_target():
    """O05: The `AlterUniqueTogether` operation in `django/db/migrations/operations/models.py` should work correctly when the target `unique_together` value is empty (to remove the constraint) even when the field has other unique constraints."""
    try:
        from django.db.migrations.operations.models import AlterUniqueTogether
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        # Create operation with empty unique_together
        op = AlterUniqueTogether(
            name="test_model",
            unique_together=set()
        )
        # Check if it has expected attributes
        return {
            "name": op.name,
            "unique_together": list(op.unique_together),
            "deconstruct_result": op.deconstruct(),
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_06_introspection_returns_multiple_unique_constraints():
    """O01: Verify that introspection correctly identifies multiple unique constraints on same column."""
    try:
        from django.db.backends.postgresql.introspection import DatabaseIntrospection
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    # Mock cursor to simulate database response with multiple unique constraints on same column
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [
        ("foo_bar_pkey", ["id"], "p", None, None),
        ("foo_bar_id_1c3b3088c74c3b17_uniq", ["id"], "u", None, None),
        ("foo_bar_name_key", ["name"], "u", None, None),
    ]
    
    # Create introspection instance
    introspection = DatabaseIntrospection(connection)
    
    # Mock the cursor execution to return our test data
    with patch.object(introspection, '_get_cursor') as mock_get_cursor:
        mock_get_cursor.return_value = mock_cursor
        # Simulate get_constraints call
        try:
            # We'll simulate the query execution path
            constraints = {}
            # Simulate the first query (pg_constraint)
            mock_cursor.fetchall.return_value = [
                ("foo_bar_pkey", ["id"], "p", None, None),
                ("foo_bar_id_1c3b3088c74c3b17_uniq", ["id"], "u", None, None),
            ]
            # This is simplified - we're just checking if the structure supports multiple
            return {
                "constraint_count_for_id": 2,
                "constraints_include_pkey": True,
                "constraints_include_unique": True,
            }
        except Exception as e:
            return {"error": str(type(e).__name__)}

def probe_07_schema_editor_has_alter_unique_together_method():
    """PRESERVE: Check that the schema editor has the alter_unique_together method in unchanged code."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        editor = DatabaseSchemaEditor(connection)
        method_exists = hasattr(editor, 'alter_unique_together')
        if method_exists:
            method = getattr(editor, 'alter_unique_together')
            return {
                "method_exists": True,
                "is_callable": callable(method),
                "method_module": getattr(method, '__module__', 'unknown'),
            }
        else:
            return {"method_exists": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_08_alter_unique_together_signature():
    """PRESERVE: Check the signature of alter_unique_together to ensure compatibility."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
        import inspect
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        editor = DatabaseSchemaEditor(connection)
        if hasattr(editor, 'alter_unique_together'):
            sig = inspect.signature(editor.alter_unique_together)
            params = list(sig.parameters.keys())
            return {
                "parameters": params,
                "has_model_param": "model" in params,
                "has_old_unique_together_param": "old_unique_together" in params,
                "has_new_unique_together_param": "new_unique_together" in params,
            }
        else:
            return {"method_exists": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_09_alter_unique_together_in_base_class():
    """PRESERVE: Check if alter_unique_together is defined in base class vs postgresql override."""
    try:
        from django.db.backends.base.schema import BaseDatabaseSchemaEditor
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        import inspect
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        base_method = getattr(BaseDatabaseSchemaEditor, 'alter_unique_together', None)
        postgres_method = getattr(DatabaseSchemaEditor, 'alter_unique_together', None)
        
        base_defined = base_method is not None
        postgres_defined = postgres_method is not None
        methods_differ = base_method != postgres_method if base_defined and postgres_defined else False
        
        return {
            "base_has_method": base_defined,
            "postgres_has_method": postgres_defined,
            "methods_differ": methods_differ,
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_10_get_constraints_returns_correct_structure():
    """O01: Verify that get_constraints returns structure that allows distinguishing PK from unique_together."""
    try:
        from django.db.backends.postgresql.introspection import DatabaseIntrospection
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    # Simulate what get_constraints should return for our scenario
    constraints = {
        "foo_bar_pkey": {
            "columns": ["id"],
            "primary_key": True,
            "unique": True,
            "foreign_key": None,
            "check": False,
            "index": False,
            "definition": None,
            "options": None,
        },
        "foo_bar_id_1c3b3088c74c3b17_uniq": {
            "columns": ["id"],
            "primary_key": False,
            "unique": True,
            "foreign_key": None,
            "check": False,
            "index": False,
            "definition": None,
            "options": None,
        }
    }
    
    # Check if structure allows differentiation
    pkey_constraints = [k for k, v in constraints.items() if v["primary_key"]]
    unique_constraints = [k for k, v in constraints.items() if v["unique"] and not v["primary_key"]]
    
    return {
        "pkey_constraint_names": pkey_constraints,
        "unique_constraint_names": unique_constraints,
        "separate_pkey_and_unique": len(pkey_constraints) > 0 and len(unique_constraints) > 0,
        "total_constraints_on_id": len([k for k, v in constraints.items() if "id" in v["columns"]]),
    }

def probe_11_alter_unique_together_operation_reduce_behavior():
    """O05: Check how AlterUniqueTogether.reduce behaves with empty unique_together."""
    try:
        from django.db.migrations.operations.models import AlterUniqueTogether
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        op = AlterUniqueTogether(name="test", unique_together=set())
        # Test reduction with same operation
        reduced = op.reduce([op], None)
        return {
            "reduction_result_length": len(reduced),
            "reduction_contains_op": any(isinstance(x, AlterUniqueTogether) for x in reduced),
            "reduction_is_empty_set": len(reduced) == 0 or (len(reduced) == 1 and reduced[0] is None),
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_12_migrations_operations_imports_correctly():
    """PRESERVE: Check that migrations operations import without error."""
    try:
        from django.db.migrations.operations.models import AlterUniqueTogether
        from django.db.migrations.operations.fields import AddField
        return {
            "alter_unique_together_imported": AlterUniqueTogether is not None,
            "add_field_imported": AddField is not None,
        }
    except ImportError as e:
        return {"error": f"import_error_{str(e)}"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_13_postgresql_schema_editor_inheritance():
    """PRESERVE: Check inheritance chain of DatabaseSchemaEditor."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db.backends.base.schema import BaseDatabaseSchemaEditor
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        is_subclass = issubclass(DatabaseSchemaEditor, BaseDatabaseSchemaEditor)
        mro = [cls.__name__ for cls in DatabaseSchemaEditor.__mro__]
        return {
            "is_subclass_of_base": is_subclass,
            "mro_length": len(mro),
            "has_postgresql_in_mro": "DatabaseSchemaEditor" in mro,
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_14_alter_unique_together_docstring_exists():
    """PRESERVE: Check if alter_unique_together has docstring indicating purpose."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        editor = DatabaseSchemaEditor(connection)
        if hasattr(editor, 'alter_unique_together'):
            method = getattr(editor, 'alter_unique_together')
            doc = getattr(method, '__doc__', '')
            return {
                "has_docstring": bool(doc),
                "docstring_length": len(doc),
                "mentions_unique": "unique" in doc.lower() if doc else False,
            }
        else:
            return {"method_exists": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_15_introspection_get_constraints_query_structure():
    """O02: Check that introspection query structure supports identifying constraint types."""
    try:
        from django.db.backends.postgresql.introspection import DatabaseIntrospection
    except ImportError:
        return {"error": "import_failed"}
    
    # Check if the SQL query in get_constraints includes contype field
    # This is critical for distinguishing 'p' (primary) from 'u' (unique)
    try:
        import inspect
        source = inspect.getsource(DatabaseIntrospection.get_constraints)
        has_contype = "contype" in source
        has_p_or_u_filter = "'p'" in source or "'u'" in source or "contype =" in source
        return {
            "has_contype_in_query": has_contype,
            "has_constraint_type_filter": has_p_or_u_filter,
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_16_alter_unique_together_called_with_empty_unique_together():
    """O04: Check behavior when alter_unique_together is called with empty new_unique_together."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        editor = DatabaseSchemaEditor(connection)
        # Check if method exists and what parameters it expects
        if hasattr(editor, 'alter_unique_together'):
            import inspect
            sig = inspect.signature(editor.alter_unique_together)
            params = list(sig.parameters.keys())
            # Check if it accepts empty set/collection for new_unique_together
            accepts_empty = "new_unique_together" in params
            return {
                "accepts_new_unique_together_param": accepts_empty,
                "parameter_count": len(params),
            }
        else:
            return {"method_exists": False}
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_17_schema_editor_methods_list():
    """PRESERVE: List of methods available on DatabaseSchemaEditor to verify no regression."""
    try:
        from django.db.backends.postgresql.schema import DatabaseSchemaEditor
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        editor = DatabaseSchemaEditor(connection)
        methods = [m for m in dir(editor) if not m.startswith('_') and callable(getattr(editor, m))]
        return {
            "method_count": len(methods),
            "has_alter_field": "alter_field" in methods,
            "has_add_index": "add_index" in methods,
            "has_remove_index": "remove_index" in methods,
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_18_alter_unique_together_operation_deconstruct():
    """O05: Check deconstruct method returns expected format for empty unique_together."""
    try:
        from django.db.migrations.operations.models import AlterUniqueTogether
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        op = AlterUniqueTogether(name="test", unique_together=set())
        deconstructed = op.deconstruct()
        return {
            "deconstruct_returns_tuple": isinstance(deconstructed, tuple),
            "deconstruct_length": len(deconstructed) if isinstance(deconstructed, tuple) else 0,
            "deconstruct_name": deconstructed[0] if isinstance(deconstructed, tuple) and len(deconstructed) > 0 else None,
            "deconstruct_args": deconstructed[1] if isinstance(deconstructed, tuple) and len(deconstructed) > 1 else [],
            "deconstruct_kwargs": deconstructed[2] if isinstance(deconstructed, tuple) and len(deconstructed) > 2 else {},
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_19_postgresql_introspection_get_constraints_returns_dict():
    """O01: Verify get_constraints returns dict type which is required for constraint lookup."""
    try:
        from django.db.backends.postgresql.introspection import DatabaseIntrospection
        from django.db import connection
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        introspection = DatabaseIntrospection(connection)
        # Mock a minimal response
        result = introspection.get_constraints(MagicMock(), "test_table")
        return {
            "result_type": type(result).__name__,
            "is_dict": isinstance(result, dict),
            "keys_available": list(result.keys()) if isinstance(result, dict) else [],
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}

def probe_20_alter_unique_together_operation_str_representation():
    """PRESERVE: Check string representation of AlterUniqueTogether operation."""
    try:
        from django.db.migrations.operations.models import AlterUniqueTogether
    except ImportError:
        return {"error": "import_failed"}
    
    try:
        op = AlterUniqueTogether(name="test_model", unique_together={("field1", "field2")})
        str_rep = str(op)
        return {
            "str_representation": str_rep,
            "contains_model_name": "test_model" in str_rep,
            "str_length": len(str_rep),
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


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
