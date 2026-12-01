"""
PROBES for the CREATE TABLE DDL formatting change request.

Each probe observes behavior without asserting. Probes are designed to distinguish
between patches based on concrete differences in output, parsing behavior, or
structured representation.
"""

def probe_01_create_table_basic():
    """
    O01: Opening ( follows the table name on the same line; closing ) on its own line at depth 0.
    O02: Each column on its own indented line. All items within the CREATE TABLE parentheses separated by commas with no trailing comma.
    O07: All DDL keywords and type names lowercased; semicolon on its own line at depth 0.
    O08: CREATE TABLE IF NOT EXISTS is supported.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE IF NOT EXISTS my_table (id INT, name STRING);"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_02_create_table_with_constraints():
    """
    O02: Each column on its own indented line.
    O05: Table-level constraints on their own indented line with argument list on a single line; space separates keyword from opening (.
    O06: Post-body clauses as depth-0 keywords with argument list on a single line.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE t (a INT, b STRING, PRIMARY KEY (a), FOREIGN KEY (b) REFERENCES other(c)) PARTITION BY DATE(a);"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_03_inline_constraints():
    """
    O04: Inline column constraints on the same line as their column. CHECK is always followed by a space before its (.
    O03: Nested types not split across lines. Bracket-operator rules apply throughout DDL.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE t (id INT NOT NULL, arr ARRAY<STRING> DEFAULT [], chk CHECK (id > 0));"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_04_parse_ddl_table_basic():
    """
    O09: parse_ddl_table -> Optional[DdlTable]: accepts any parsed List[Line] from a CREATE TABLE query.
    O10: Must work correctly on any valid parsed representation, not only already-formatted output.
    O11: Returns None if not a CREATE TABLE.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        # First get parsed lines via analyzer
        input_sql = "CREATE TABLE t (id INT);"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        # Parse DDL table from lines
        ddl_table = parse_ddl_table(raw_query.lines)
        
        if ddl_table is None:
            return None
        
        return {
            "table_name": ddl_table.table_name,
            "column_count": ddl_table.column_count,
            "constraint_count": ddl_table.constraint_count,
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_05_parse_ddl_table_column_types():
    """
    O12: DdlColumn.type_name is the faithfully reconstructed type expression with original spacing preserved and normalized to lowercase.
    O13: __str__ must include <+constraint> when has_inline_constraint is true.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE t (id   INT   NOT NULL, name   STRING   DEFAULT 'x');"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None or not ddl_table.columns:
            return None
            
        col0 = ddl_table.columns[0]
        col1 = ddl_table.columns[1]
        
        return {
            "col0_name": col0.name,
            "col0_type_name": col0.type_name,
            "col0_has_inline": col0.has_inline_constraint,
            "col0_str": str(col0),
            "col1_name": col1.name,
            "col1_type_name": col1.type_name,
            "col1_has_inline": col1.has_inline_constraint,
            "col1_str": str(col1),
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_06_ctas_and_like_pass_through():
    """
    PRESERVE: CREATE TABLE AS SELECT and CREATE TABLE ... LIKE ... must pass through unchanged.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    # CTAS
    ctas_sql = "CREATE TABLE t AS SELECT * FROM s;"
    ctas_result = format_string(ctas_sql, Mode(line_length=88))
    
    # LIKE
    like_sql = "CREATE TABLE t LIKE s;"
    like_result = format_string(like_sql, Mode(line_length=88))
    
    return {
        "ctas_unchanged": ctas_sql == ctas_result,
        "like_unchanged": like_sql == like_result,
        "ctas_output": ctas_result,
        "like_output": like_result,
    }


def probe_07_parse_ddl_table_none_for_non_create():
    """
    PRESERVE: parse_ddl_table returns None for non-CREATE TABLE statements.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        # Non-CREATE statement
        input_sql = "SELECT * FROM t;"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        return ddl_table is None
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_08_parse_ddl_table_empty_columns():
    """
    O02: Each column on its own indented line.
    Edge case: empty column list.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE t ();"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None:
            return None
            
        return {
            "table_name": ddl_table.table_name,
            "column_count": ddl_table.column_count,
            "columns": [str(c) for c in ddl_table.columns],
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_09_create_table_with_options():
    """
    O06: Post-body clauses (PARTITION BY, CLUSTER BY, OPTIONS(...)) as depth-0 keywords with argument list on a single line.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE t (id INT) OPTIONS(description='test', expiration_timestamp=TIMESTAMP '2025-01-01');"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_10_parse_ddl_table_table_constraints():
    """
    O05: Table-level constraints (PRIMARY KEY, FOREIGN KEY, UNIQUE, CHECK, CONSTRAINT name ...) on their own indented line.
    O14: DdlTableConstraint.keyword normalized to lowercase.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE t (id INT, name STRING, PRIMARY KEY (id), CONSTRAINT fk_name FOREIGN KEY (name) REFERENCES ref(name));"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None or not ddl_table.table_constraints:
            return None
            
        return {
            "constraint_count": ddl_table.constraint_count,
            "constraints": [c.keyword for c in ddl_table.table_constraints],
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_11_create_table_nested_types():
    """
    O03: Nested types not split across lines. Bracket-operator rules apply throughout DDL.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    # Complex nested type that should stay on one line
    input_sql = "CREATE TABLE t (arr ARRAY<STRUCT<id INT64, name STRING>>, map MAP<STRING, ARRAY<INT64>>);"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_12_parse_ddl_table_value_equality():
    """
    O15: All classes must support value-based equality on their public fields only.
    """
    try:
        from sqlfmt.ddl import DdlColumn, DdlTableConstraint, DdlTable
        
        # Test DdlColumn equality
        col1 = DdlColumn(name="id", type_name="INT", has_inline_constraint=False)
        col2 = DdlColumn(name="id", type_name="INT", has_inline_constraint=False)
        col3 = DdlColumn(name="id", type_name="INT", has_inline_constraint=True)
        
        # Test DdlTableConstraint equality
        tc1 = DdlTableConstraint(keyword="primary key")
        tc2 = DdlTableConstraint(keyword="primary key")
        tc3 = DdlTableConstraint(keyword="foreign key")
        
        # Test DdlTable equality
        table1 = DdlTable(table_name="t", columns=[col1], table_constraints=[tc1])
        table2 = DdlTable(table_name="t", columns=[col2], table_constraints=[tc2])
        table3 = DdlTable(table_name="u", columns=[col1], table_constraints=[tc1])
        
        return {
            "DdlColumn_equal": col1 == col2,
            "DdlColumn_not_equal": col1 != col3,
            "DdlTableConstraint_equal": tc1 == tc2,
            "DdlTableConstraint_not_equal": tc1 != tc3,
            "DdlTable_equal": table1 == table2,
            "DdlTable_not_equal": table1 != table3,
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_13_create_table_if_not_exists_case_insensitive():
    """
    O08: CREATE TABLE IF NOT EXISTS is supported.
    Test case insensitivity of keywords.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "create table if not exists my_table (id int);"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_14_parse_ddl_table_mixed_case_input():
    """
    O07: All DDL keywords and type names lowercased.
    O12: type_name normalized to lowercase.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE My_Table (Id INT64, Name STRING, PRIMARY KEY (Id));"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None:
            return None
            
        return {
            "table_name": ddl_table.table_name,  # Should be lowercased
            "columns": [
                {
                    "name": c.name,  # Should be lowercased
                    "type_name": c.type_name,  # Should be lowercased
                }
                for c in ddl_table.columns
            ],
            "constraints": [c.keyword for c in ddl_table.table_constraints],  # Should be lowercased
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_15_create_table_with_comments():
    """
    PRESERVE: Comments should be preserved in formatting (not specified but implied by sqlfmt's general behavior).
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE t (/* id comment */ id INT, -- name comment\n name STRING);"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_16_parse_ddl_table_check_constraint():
    """
    O04: CHECK is always followed by a space before its (.
    O05: Table-level CHECK constraint on its own indented line.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE t (id INT, CHECK (id > 0));"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None:
            return None
            
        return {
            "column_count": ddl_table.column_count,
            "constraint_count": ddl_table.constraint_count,
            "constrained_columns": len(ddl_table.constrained_columns),
            "unconstrained_columns": len(ddl_table.unconstrained_columns),
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_17_create_table_with_cluster_by():
    """
    O06: CLUSTER BY as depth-0 keyword with argument list on a single line.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE t (id INT, name STRING) CLUSTER BY id, name;"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_18_parse_ddl_table_properties():
    """
    O16: DdlTable properties column_count, constraint_count, constrained_columns, unconstrained_columns.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE t (id INT NOT NULL, name STRING, age INT);"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None:
            return None
            
        return {
            "column_count": ddl_table.column_count,
            "constraint_count": ddl_table.constraint_count,
            "constrained_columns_count": len(ddl_table.constrained_columns),
            "unconstrained_columns_count": len(ddl_table.unconstrained_columns),
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_19_create_table_with_partition_by_complex():
    """
    O06: PARTITION BY with complex expression on single line.
    """
    from sqlfmt.api import format_string
    from sqlfmt.mode import Mode
    
    input_sql = "CREATE TABLE t (ts TIMESTAMP, user_id INT) PARTITION BY DATE(ts);"
    result = format_string(input_sql, Mode(line_length=88))
    return result


def probe_20_parse_ddl_table_null_constraint():
    """
    O04: NULL is an inline constraint keyword.
    """
    try:
        from sqlfmt.api import format_string
        from sqlfmt.mode import Mode
        from sqlfmt.analyzer import Analyzer
        from sqlfmt.ddl import parse_ddl_table
        
        input_sql = "CREATE TABLE t (id INT NULL, name STRING NOT NULL);"
        mode = Mode(line_length=88)
        analyzer = mode.dialect.initialize_analyzer(line_length=mode.line_length)
        raw_query = analyzer.parse_query(source_string=input_sql)
        
        ddl_table = parse_ddl_table(raw_query.lines)
        if ddl_table is None or not ddl_table.columns:
            return None
            
        return {
            "col0_has_inline": ddl_table.columns[0].has_inline_constraint,
            "col1_has_inline": ddl_table.columns[1].has_inline_constraint,
        }
    except ImportError:
        return "ddl_module_missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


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
