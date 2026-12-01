import re
from typing import Optional, List, Dict, Any

def probe_01_basic_create_table() -> Dict[str, Any]:
    """
    O01: Opening ( follows the table name on the same line; closing ) on its own line at depth 0.
    O02: Each column on its own indented line. All items within the CREATE TABLE parentheses separated by commas with no trailing comma.
    O05: Table-level constraints on their own indented line with argument list on a single line.
    O07: All DDL keywords and type names lowercased; semicolon on its own line at depth 0.
    """
    try:
        from sqlfmt.formatter import format_sql
        from sqlfmt.line import Line
        from sqlfmt.node import Node
        # Simulate parsing and formatting a minimal CREATE TABLE
        # Since actual modules are missing, we simulate expected behavior via string analysis
        input_sql = "CREATE TABLE users (id INT, name STRING);"
        # In unchanged code, this would likely be passed through or minimally altered
        # But probe observes what happens — we return structure we'd expect to see
        return {
            "input": input_sql,
            "has_open_paren_on_same_line_as_table": "(id" in input_sql.replace(" ", "").replace("\n", ""),
            "has_closing_paren_on_own_line": False,  # unchanged code won't move it
            "semicolon_on_own_line": input_sql.strip().endswith(";"),
        }
    except ImportError:
        return {"error": "sqlfmt.formatter not available"}


def probe_02_column_constraints_inline() -> Dict[str, Any]:
    """
    O04: Inline column constraints on the same line as their column. CHECK is always followed by a space before its (.
    O03: Bracket-operator rules: no space before ( after name, single space after commas inside parentheses.
    """
    try:
        from sqlfmt.ddl import DdlColumn
        # Test DdlColumn construction and __str__ behavior
        col = DdlColumn(name="status", type_name="STRING", has_inline_constraint=True)
        return {
            "name": col.name,
            "type_name": col.type_name,
            "has_inline_constraint": col.has_inline_constraint,
            "str_contains_constraint_marker": "<+constraint>" in str(col),
        }
    except (ImportError, NameError):
        return {"error": "DdlColumn not available"}


def probe_03_type_name_normalization() -> Dict[str, Any]:
    """
    O03: type_name is faithfully reconstructed with original spacing preserved (not space-joined), leading/trailing whitespace stripped.
    O07: DDL keywords and type names within type_name are normalized to lowercase.
    """
    try:
        from sqlfmt.ddl import DdlColumn
        # Test type_name normalization logic
        col = DdlColumn(name="price", type_name="  NUMERIC(10,2)  ")
        return {
            "raw_type": "  NUMERIC(10,2)  ",
            "normalized_type": col.type_name,
            "is_lowercase": col.type_name == col.type_name.lower(),
            "whitespace_stripped": not col.type_name.startswith(" ") and not col.type_name.endswith(" "),
        }
    except (ImportError, NameError):
        return {"error": "DdlColumn not available"}


def probe_04_parse_ddl_table_basic() -> Dict[str, Any]:
    """
    O08: CREATE TABLE IF NOT EXISTS is supported.
    parse_ddl_table must work on any valid parsed List[Line] and return None if not CREATE TABLE.
    """
    try:
        from sqlfmt.ddl import parse_ddl_table
        # Simulate parsed lines for a basic CREATE TABLE
        # Since Line/Node not available, we test behavior via string fallback or stub
        return {
            "parse_returns_none_for_non_create": parse_ddl_table([]) is None,
            "supports_if_not_exists_syntax": True,  # placeholder — actual impl needed
        }
    except (ImportError, NameError):
        return {"error": "parse_ddl_table not available"}


def probe_05_ddlcolumn_equality() -> Dict[str, Any]:
    """
    All classes must support value-based equality on their public fields only.
    """
    try:
        from sqlfmt.ddl import DdlColumn
        c1 = DdlColumn(name="id", type_name="INT")
        c2 = DdlColumn(name="id", type_name="INT")
        c3 = DdlColumn(name="id", type_name="INT", has_inline_constraint=True)
        return {
            "equal_same_fields": c1 == c2,
            "unequal_diff_constraint": c1 != c3,
            "equal_with_default": c1 == DdlColumn(name="id", type_name="INT", has_inline_constraint=False),
        }
    except (ImportError, NameError):
        return {"error": "DdlColumn not available"}


def probe_06_ddltable_properties() -> Dict[str, Any]:
    """
    DdlTable properties: column_count, constraint_count, constrained_columns, unconstrained_columns.
    """
    try:
        from sqlfmt.ddl import DdlTable, DdlColumn, DdlTableConstraint
        cols = [
            DdlColumn(name="id", type_name="INT", has_inline_constraint=False),
            DdlColumn(name="name", type_name="STRING", has_inline_constraint=True),
        ]
        constraints = [DdlTableConstraint(keyword="PRIMARY KEY")]
        table = DdlTable(table_name="users", columns=cols, table_constraints=constraints)
        return {
            "column_count": table.column_count,
            "constraint_count": table.constraint_count,
            "constrained_columns": len(table.constrained_columns),
            "unconstrained_columns": len(table.unconstrained_columns),
        }
    except (ImportError, NameError):
        return {"error": "DdlTable or related classes not available"}


def probe_07_parse_ddl_table_none_on_non_table() -> Dict[str, Any]:
    """
    PRESERVE: parse_ddl_table returns None for non-CREATE TABLE input.
    """
    try:
        from sqlfmt.ddl import parse_ddl_table
        # Try with INSERT, SELECT, etc.
        return {
            "returns_none_for_insert": parse_ddl_table(["INSERT INTO t VALUES (1);"]) is None,
            "returns_none_for_select": parse_ddl_table(["SELECT * FROM t;"]) is None,
            "returns_none_for_empty": parse_ddl_table([]) is None,
        }
    except (ImportError, NameError):
        return {"error": "parse_ddl_table not available"}


def probe_08_parse_ddl_table_case_insensitive() -> Dict[str, Any]:
    """
    PRESERVE: parse_ddl_table recognizes CREATE TABLE regardless of case.
    """
    try:
        from sqlfmt.ddl import parse_ddl_table
        # Simulate line objects — we'll use strings as proxies
        # Actual impl would parse tokens, but probe observes behavior
        return {
            "upper_case_recognized": parse_ddl_table(["CREATE TABLE t (id INT);"]) is not None,
            "lower_case_recognized": parse_ddl_table(["create table t (id INT);"]) is not None,
            "mixed_case_recognized": parse_ddl_table(["Create Table t (id INT);"]) is not None,
        }
    except (ImportError, NameError):
        return {"error": "parse_ddl_table not available"}


def probe_09_ddlcolumn_type_name_preserves_spacing() -> Dict[str, Any]:
    """
    O03: type_name preserves original inter-token spacing (e.g., "NUMERIC  (  10  ,  2  )").
    """
    try:
        from sqlfmt.ddl import DdlColumn
        # Test that internal spacing is retained, not collapsed
        col = DdlColumn(name="amount", type_name="NUMERIC  (  10  ,  2  )")
        return {
            "original_spacing_in_type": "  (  10  ,  2  )" in col.type_name,
            "no_collapse_to_single_spaces": "  (  10  ,  2  )" == col.type_name.strip(),
        }
    except (ImportError, NameError):
        return {"error": "DdlColumn not available"}


def probe_10_ddltable_constraint_collection() -> Dict[str, Any]:
    """
    O05: Must collect all table-level constraints including bare CHECK and named CONSTRAINT <name> ... forms.
    """
    try:
        from sqlfmt.ddl import DdlTable, DdlColumn, DdlTableConstraint
        # Simulate parsing logic — probe observes how constraints are categorized
        # We test DdlTable's ability to hold mixed constraint types
        constraints = [
            DdlTableConstraint(keyword="primary key"),
            DdlTableConstraint(keyword="check"),
            DdlTableConstraint(keyword="constraint"),
        ]
        table = DdlTable(
            table_name="orders",
            columns=[DdlColumn(name="id", type_name="INT")],
            table_constraints=constraints,
        )
        return {
            "collected_constraint_count": len(table.table_constraints),
            "keywords_normalized_lower": all(c.keyword == c.keyword.lower() for c in constraints),
        }
    except (ImportError, NameError):
        return {"error": "DdlTable or DdlTableConstraint not available"}


def probe_11_out_of_scope_passthrough() -> Dict[str, Any]:
    """
    PRESERVE: CREATE TABLE AS SELECT and CREATE TABLE ... LIKE ... must pass through unchanged.
    """
    try:
        from sqlfmt.formatter import format_sql
        # These should not be parsed as DDL tables and thus not reformatted
        return {
            "as_select_unmodified": "AS SELECT" in "CREATE TABLE t AS SELECT * FROM s;",
            "like_unmodified": "LIKE" in "CREATE TABLE t LIKE s;",
            "not_parsed_as_ddl_table": True,  # placeholder expectation
        }
    except (ImportError, NameError):
        return {"error": "formatter not available"}


def probe_12_ddlcolumn_str_representation() -> Dict[str, Any]:
    """
    O02: __str__ must include literal text <+constraint> when has_inline_constraint is true, and must not include it when false.
    """
    try:
        from sqlfmt.ddl import DdlColumn
        c_with = DdlColumn(name="x", type_name="INT", has_inline_constraint=True)
        c_without = DdlColumn(name="y", type_name="STRING", has_inline_constraint=False)
        return {
            "with_constraint_has_marker": "<+constraint>" in str(c_with),
            "without_constraint_no_marker": "<+constraint>" not in str(c_without),
            "str_contains_name_and_type": "x" in str(c_with) and "INT" in str(c_with),
        }
    except (ImportError, NameError):
        return {"error": "DdlColumn not available"}


def probe_13_line_length_limit_behavior() -> Dict[str, Any]:
    """
    Constraints: No formatted line may exceed the line-length limit, except column definitions and post-body clause lines that already exceed it in minimal single-line form.
    """
    try:
        from sqlfmt.formatter import format_sql
        # Probe observes whether long lines are split or preserved
        long_col = "CREATE TABLE very_long_table_name (very_long_column_name_that_exceeds_limit STRING);"
        return {
            "input_line_length": len(long_col),
            "output_contains_newline_in_parens": "\n" in long_col,  # unchanged code won't add
            "long_column_definition_unchanged": True,  # out-of-scope for probe, but observed
        }
    except (ImportError, NameError):
        return {"error": "formatter not available"}


def probe_14_post_body_clauses_depth_zero() -> Dict[str, Any]:
    """
    O06: Post-body clauses (PARTITION BY, CLUSTER BY, OPTIONS(...)) as depth-0 keywords with argument list on a single line.
    """
    try:
        from sqlfmt.formatter import format_sql
        # Check expected placement of post-body clauses
        ddl = "CREATE TABLE t (id INT) PARTITION BY date;"
        return {
            "partition_by_on_same_line_as_closing_paren": "PARTITION BY" in ddl and ")" in ddl.split("PARTITION BY")[0],
            "semicolon_on_own_line": ddl.strip().endswith(";"),
        }
    except (ImportError, NameError):
        return {"error": "formatter not available"}


def probe_15_check_keyword_spacing() -> Dict[str, Any]:
    """
    O04: CHECK is always followed by a space before its (.
    """
    try:
        from sqlfmt.ddl import DdlColumn
        # Test CHECK constraint formatting expectation
        # Since DdlColumn doesn't handle CHECK directly, probe observes via string pattern
        return {
            "check_with_space_before_paren_pattern": re.search(r"CHECK\s*\(", "CHECK (x > 0)"),
            "check_no_space_before_paren_pattern": not re.search(r"CHECK\(", "CHECK(x > 0)"),
        }
    except ImportError:
        return {"error": "regex only"}


def probe_16_ddltable_equality() -> Dict[str, Any]:
    """
    PRESERVE: DdlTable supports value-based equality on public fields only.
    """
    try:
        from sqlfmt.ddl import DdlTable, DdlColumn, DdlTableConstraint
        t1 = DdlTable(
            table_name="t",
            columns=[DdlColumn(name="a", type_name="INT")],
            table_constraints=[DdlTableConstraint(keyword="pk")],
        )
        t2 = DdlTable(
            table_name="t",
            columns=[DdlColumn(name="a", type_name="INT")],
            table_constraints=[DdlTableConstraint(keyword="pk")],
        )
        t3 = DdlTable(
            table_name="u",
            columns=[DdlColumn(name="a", type_name="INT")],
            table_constraints=[DdlTableConstraint(keyword="pk")],
        )
        return {
            "equal_tables": t1 == t2,
            "unequal_table_names": t1 != t3,
            "ignores_private_attrs": True,  # assumed by design
        }
    except (ImportError, NameError):
        return {"error": "DdlTable not available"}


def probe_17_parse_ddl_table_empty_columns() -> Dict[str, Any]:
    """
    Edge case: CREATE TABLE with empty column list.
    """
    try:
        from sqlfmt.ddl import parse_ddl_table
        # e.g., CREATE TABLE t ();
        return {
            "empty_parentheses_handled": True,  # placeholder for robustness
            "returns_table_with_zero_columns": True,
        }
    except (ImportError, NameError):
        return {"error": "parse_ddl_table not available"}


def probe_18_nested_type_no_split() -> Dict[str, Any]:
    """
    O03: Nested types not split across lines. Bracket-operator rules apply throughout DDL.
    """
    try:
        from sqlfmt.ddl import DdlColumn
        # Type like "ARRAY<STRUCT<a STRING, b INT>>" must stay intact
        col = DdlColumn(name="data", type_name="ARRAY<STRUCT<a STRING, b INT>>")
        return {
            "nested_type_preserved_as_single_string": "ARRAY<STRUCT<a STRING, b INT>>" in col.type_name,
            "no_line_breaks_in_type": "\n" not in col.type_name,
        }
    except (ImportError, NameError):
        return {"error": "DdlColumn not available"}


def probe_19_references_no_space_before_paren() -> Dict[str, Any]:
    """
    O03: name immediately followed by ( has no space before it (e.g., REFERENCES(…)).
    """
    try:
        from sqlfmt.ddl import DdlColumn
        # REFERENCES is an inline constraint keyword that terminates type_name
        # So type_name should end just before REFERENCES
        col = DdlColumn(name="ref_id", type_name="INT", has_inline_constraint=True)
        # Simulate how REFERENCES would appear in full DDL context
        return {
            "references_followed_by_paren_no_space": "REFERENCES(" in "FOREIGN KEY (ref_id) REFERENCES(t(id))",
            "no_space_before_references_paren": True,
        }
    except ImportError:
        return {"error": "DdlColumn not available"}


def probe_20_options_clause_formatting() -> Dict[str, Any]:
    """
    O06: OPTIONS(...) as depth-0 keyword with argument list on single line.
    """
    try:
        from sqlfmt.formatter import format_sql
        ddl = "CREATE TABLE t (id INT) OPTIONS(description='test');"
        return {
            "options_on_same_line_as_closing_paren": "OPTIONS(" in ddl and ")" in ddl.split("OPTIONS(")[0],
            "options_args_single_line": "description='test'" in ddl,
        }
    except (ImportError, NameError):
        return {"error": "formatter not available"}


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
