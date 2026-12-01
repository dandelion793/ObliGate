def probe_mr1_disable_similar():
    import tempfile
    import os
    from pylint.lint import PyLinter
    from pylint.config import find_pylintrc

    # Create minimal test file with duplicate code (two identical function definitions)
    test_code = '''def foo():
    return 42

def bar():
    return 42
'''

    # Write test file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        test_file = f.name

    try:
        # Configure linter with min-similarity-lines=4 (default behavior triggers R0801)
        linter_default = PyLinter()
        linter_default.load_default_plugins()
        linter_default.set_option('min-similarity-lines', 4)
        linter_default.set_option('disable', 'all')
        linter_default.set_option('enable', 'similarities')

        # Configure linter with min-similarity-lines=0 (should disable duplicate check)
        linter_zero = PyLinter()
        linter_zero.load_default_plugins()
        linter_zero.set_option('min-similarity-lines', 0)
        linter_zero.set_option('disable', 'all')
        linter_zero.set_option('enable', 'similarities')

        # Run both linters on same file
        linter_default.check([test_file])
        linter_zero.check([test_file])

        # Count R0801 messages
        def count_r0801(messages):
            return sum(1 for msg in messages if msg.symbol == 'duplicate-code' or msg.msg_id == 'R0801')

        default_messages = list(linter_default.reporter.messages)
        zero_messages = list(linter_zero.reporter.messages)

        default_r0801 = count_r0801(default_messages)
        zero_r0801 = count_r0801(zero_messages)

        # Precondition: default config must report at least one R0801
        applicable = default_r0801 >= 1

        # Assertion: zero config must report zero R0801
        holds = [zero_r0801 == 0]

        return {"applicable": applicable, "holds": holds}
    finally:
        os.unlink(test_file)