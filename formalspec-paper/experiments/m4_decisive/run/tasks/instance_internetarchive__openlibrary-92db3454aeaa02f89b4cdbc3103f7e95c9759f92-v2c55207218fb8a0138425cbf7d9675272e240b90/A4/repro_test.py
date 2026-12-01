import os
import pytest
import yaml
from pathlib import Path

# Test file for obligations related to Solr boolean clause limit alignment

class TestObligateM4:
    """Tests for keeping Solr boolean clause limit aligned with reading-log filter cap."""

    def test_obligation_o01_solr_opts_contains_max_boolean_clauses(self):
        """O01: The Solr service in docker-compose.yml must include the environment variable SOLR_OPTS containing the JVM flag -Dsolr.max.booleanClauses=<N> where <N> is greater than or equal to the application cap FILTER_BOOK_LIMIT."""
        # Check if docker-compose.yml exists
        compose_path = Path("docker-compose.yml")
        if not compose_path.exists():
            pytest.skip("docker-compose.yml not found")

        # Load docker-compose.yml
        with open(compose_path) as f:
            compose_data = yaml.safe_load(f)

        # Find solr service
        solr_service = compose_data.get("services", {}).get("solr", {})
        env_vars = solr_service.get("environment", [])

        # Convert to dict if it's a list of strings
        env_dict = {}
        if isinstance(env_vars, list):
            for env_var in env_vars:
                if isinstance(env_var, str) and "=" in env_var:
                    key, value = env_var.split("=", 1)
                    env_dict[key.strip()] = value.strip()
                elif isinstance(env_var, dict):
                    env_dict.update(env_var)
        elif isinstance(env_vars, dict):
            env_dict = env_vars

        # Get SOLR_OPTS value
        solr_opts = env_dict.get("SOLR_OPTS", "")
        
        # Parse SOLR_OPTS flags by splitting on whitespace (as required by O02)
        # Handle multi-line values by normalizing whitespace
        solr_opts_flags = solr_opts.split() if solr_opts else []
        
        # Look for -Dsolr.max.booleanClauses flag
        max_boolean_clauses_flag = None
        for flag in solr_opts_flags:
            if flag.startswith("-Dsolr.max.booleanClauses="):
                max_boolean_clauses_flag = flag
                break
        
        # Assert that the flag exists
        assert max_boolean_clauses_flag is not None, "SOLR_OPTS does not contain -Dsolr.max.booleanClauses flag"
        
        # Extract the value
        try:
            solr_limit = int(max_boolean_clauses_flag.split("=", 1)[1])
        except (ValueError, IndexError):
            pytest.fail(f"Could not parse integer from {max_boolean_clauses_flag}")
        
        # Import FILTER_BOOK_LIMIT to compare
        try:
            from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        except ImportError:
            pytest.fail("FILTER_BOOK_LIMIT constant not found in openlibrary.core.bookshelves")
        
        # Check that Solr limit is >= application cap
        assert solr_limit >= FILTER_BOOK_LIMIT, (
            f"SOLR_OPTS -Dsolr.max.booleanClauses={solr_limit} is less than "
            f"application cap FILTER_BOOK_LIMIT={FILTER_BOOK_LIMIT}"
        )

    def test_obligation_o02_solr_opts_whitespace_separated(self):
        """O02: The SOLR_OPTS value may span multiple lines in YAML, but its flags must be whitespace-separated so they can be parsed by splitting on whitespace."""
        # Check if docker-compose.yml exists
        compose_path = Path("docker-compose.yml")
        if not compose_path.exists():
            pytest.skip("docker-compose.yml not found")

        # Load docker-compose.yml
        with open(compose_path) as f:
            compose_data = yaml.safe_load(f)

        # Find solr service
        solr_service = compose_data.get("services", {}).get("solr", {})
        env_vars = solr_service.get("environment", [])

        # Convert to dict if it's a list of strings
        env_dict = {}
        if isinstance(env_vars, list):
            for env_var in env_vars:
                if isinstance(env_var, str) and "=" in env_var:
                    key, value = env_var.split("=", 1)
                    env_dict[key.strip()] = value.strip()
                elif isinstance(env_var, dict):
                    env_dict.update(env_var)
        elif isinstance(env_vars, dict):
            env_dict = env_vars

        # Get SOLR_OPTS value
        solr_opts = env_dict.get("SOLR_OPTS", "")
        
        # Verify it can be split on whitespace into individual flags
        solr_opts_flags = solr_opts.split() if solr_opts else []
        
        # Check that each flag is a valid JVM flag (starts with -D or -X, etc.)
        # At minimum, ensure it's not empty and contains at least one flag
        assert len(solr_opts_flags) > 0, "SOLR_OPTS is empty or cannot be split into flags"
        
        # Verify that the flags are properly formatted (no embedded newlines in individual flags)
        for flag in solr_opts_flags:
            assert "\n" not in flag, f"Flag contains newline: {flag}"
            assert flag.strip(), f"Empty flag found: {repr(flag)}"

    def test_obligation_o03_filter_book_limit_constant_exists(self):
        """O03: The bookshelves logic in openlibrary/core/bookshelves.py must expose an importable integer constant FILTER_BOOK_LIMIT set to 30_000 (i.e., 30000) to define the application's cap for reading-log filtering."""
        # Try to import the constant
        try:
            from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        except ImportError:
            pytest.fail("FILTER_BOOK_LIMIT constant not found in openlibrary.core.bookshelves")
        
        # Check that it's an integer
        assert isinstance(FILTER_BOOK_LIMIT, int), "FILTER_BOOK_LIMIT must be an integer"
        
        # Check that it equals 30000
        assert FILTER_BOOK_LIMIT == 30000, f"FILTER_BOOK_LIMIT must be 30000, got {FILTER_BOOK_LIMIT}"

    def test_obligation_o04_filter_book_limit_constant_location(self):
        """O04: The constant FILTER_BOOK_LIMIT must remain in the module openlibrary.core.bookshelves with the same name so other modules and tests can import it consistently."""
        # Try to import from the exact module path specified
        try:
            from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        except ImportError:
            pytest.fail("FILTER_BOOK_LIMIT cannot be imported from openlibrary.core.bookshelves")
        
        # Verify the module name is correct by checking __module__ attribute if available
        # Since it's a simple constant, we'll just verify it can be imported from the expected location
        # This test passes if the import succeeds and the constant has the right value
        assert isinstance(FILTER_BOOK_LIMIT, int)
        assert FILTER_BOOK_LIMIT == 30000
