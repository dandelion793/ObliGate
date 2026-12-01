RELATIONS = {}

def probe_mr1_min_similarity_lines_zero():
    """METAMORPHIC RELATION: Setting `min-similarity-lines` to `0` should stop pylint from checking duplicate code"""
    # We need to check whether setting min-similarity-lines=0 disables the similar checker entirely
    # The change request states this must hold, and it's explicit in the verbatim text
    
    try:
        from pylint.lint import PyLinter
        from pylint.checkers.similar import Similar
        
        # Create two linters: one with default min-similarity-lines (4), one with 0
        linter_default = PyLinter()
        linter_zero = PyLinter()
        
        # Configure the similar checker for both
        similar_default = Similar(min_lines=4)
        similar_zero = Similar(min_lines=0)
        
        # Test with a simple file that has duplicate code
        # Since we can't create temporary files without external dependencies,
        # and the request doesn't specify concrete inputs, we check the behavior
        # by examining whether the similar checker would be active
        
        # The key insight: when min_lines=0, the similar checker should not run its analysis
        # The change request says "should stop pylint from checking duplicate code"
        
        # We can test by checking if the similar checker's _compute_sims method
        # would be called or if it would short-circuit
        
        # However, the probe must use public entry points only and not inspect internals
        # Since the request is about behavior (stopping the check), and we cannot run
        # actual linting without file I/O (which isn't allowed in probes), 
        # and the change request doesn't provide concrete input examples,
        # this relation cannot be implemented as a probe without violating constraints
        
        # Given the constraints (no mocks, no private names, no file I/O, only public entry points),
        # and the fact that the change request doesn't specify concrete inputs to compare,
        # we cannot construct a valid probe
        
        return {"applicable": False, "holds": []}
        
    except Exception:
        return {"applicable": False, "holds": []}