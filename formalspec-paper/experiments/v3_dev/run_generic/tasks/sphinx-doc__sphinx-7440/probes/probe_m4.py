"""
PROBES for glossary duplicate term case sensitivity change request.
Each probe observes behavior without asserting; returns plain data for comparison across patches.
"""

def probe_01_make_glossary_term_case_sensitive():
    """
    O01: make_glossary_term should store terms using case-sensitive matching (not .lower())
    when calling std.note_object. This probe checks whether 'MySQL' and 'mysql' are stored
    as distinct keys in the domain's object inventory.
    """
    from sphinx.domains.std import make_glossary_term
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock minimal environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    # Create a minimal document node
    doc = nodes.document()
    
    # Capture what gets passed to note_object by monkey patching
    captured_calls = []
    
    class MockStdDomain:
        def note_object(self, objtype, name, node_id, location=None):
            captured_calls.append((objtype, name, node_id))
    
    env.domains['std'] = MockStdDomain()
    
    # Call make_glossary_term with 'MySQL'
    term_node1 = make_glossary_term(env, [nodes.Text('MySQL')], 'gloss', 'test.rst', 1, document=doc)
    
    # Call make_glossary_term with 'mysql'
    term_node2 = make_glossary_term(env, [nodes.Text('mysql')], 'gloss', 'test.rst', 2, document=doc)
    
    # Return the names that were passed to note_object
    return [call[1] for call in captured_calls]


def probe_02_note_object_duplicate_detection():
    """
    O02: note_object should detect duplicates based on exact string matching (same case only)
    This probe verifies that note_object raises a warning for identical terms but not for case variants.
    """
    from sphinx.domains.std import StandardDomain
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    domain = StandardDomain(env)
    
    # Simulate two calls to note_object with same term
    warnings = []
    
    def mock_warning(msg, *args, **kwargs):
        warnings.append(msg)
    
    # Patch reporter
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            warnings.append(msg)
    
    # First call - should succeed
    domain.note_object('term', 'MySQL', 'id1', location=nodes.term())
    
    # Second call with same case - should trigger duplicate warning
    domain.note_object('term', 'MySQL', 'id2', location=nodes.term())
    
    # Third call with different case - should NOT trigger warning
    domain.note_object('term', 'mysql', 'id3', location=nodes.term())
    
    # Return warnings observed
    return warnings


def probe_03_glossary_directive_single_term():
    """
    O03: Glossary directive should work correctly for single-term entries.
    This probe exercises the basic glossary directive parsing with one term.
    """
    from sphinx.directives.other import Glossary
    from docutils import nodes
    from docutils.parsers.rst import directives
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    # Create minimal state
    class MockState:
        def __init__(self):
            self.document = nodes.document()
            self.reporter = MockReporter()
            self.memo = MockMemo()
    
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            pass
    
    class MockMemo:
        def __init__(self):
            self.title_styles = []
            self.section_level = 0
    
    state = MockState()
    
    # Create glossary directive with single term
    directive = Glossary(
        name='glossary',
        arguments=[],
        options={'sorted': True},
        content=['MySQL', '', 'My Structured Query Language'],
        lineno=1,
        content_offset=0,
        block_text='',
        state=state,
        state_machine=None
    )
    directive.env = env
    
    # Run the directive
    result = directive.run()
    
    # Return count of term nodes and their text content
    term_nodes = []
    for node in result:
        if hasattr(node, 'traverse'):
            for term in node.traverse(nodes.term):
                term_nodes.append(term.astext() if hasattr(term, 'astext') else str(term))
    
    return {'term_count': len(term_nodes), 'terms': term_nodes}


def probe_04_glossary_directive_multi_term():
    """
    O03: Glossary directive should work correctly for multi-term entries.
    This probe exercises glossary with multiple terms on same line.
    """
    from sphinx.directives.other import Glossary
    from docutils import nodes
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    class MockState:
        def __init__(self):
            self.document = nodes.document()
            self.reporter = MockReporter()
            self.memo = MockMemo()
    
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            pass
    
    class MockMemo:
        def __init__(self):
            self.title_styles = []
            self.section_level = 0
    
    state = MockState()
    
    # Create glossary directive with multiple terms
    directive = Glossary(
        name='glossary',
        arguments=[],
        options={},
        content=['MySQL, mysql', '', 'Database systems'],
        lineno=1,
        content_offset=0,
        block_text='',
        state=state,
        state_machine=None
    )
    directive.env = env
    
    # Run the directive
    result = directive.run()
    
    # Extract term texts
    term_texts = []
    for node in result:
        if hasattr(node, 'traverse'):
            for term in node.traverse(nodes.term):
                if hasattr(term, 'astext'):
                    term_texts.append(term.astext())
    
    return {'term_count': len(term_texts), 'terms': term_texts}


def probe_05_glossary_directive_with_classifier():
    """
    O03: Glossary directive should work correctly for entries with classifiers.
    This probe exercises glossary with term : classifier syntax.
    """
    from sphinx.directives.other import Glossary
    from docutils import nodes
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    class MockState:
        def __init__(self):
            self.document = nodes.document()
            self.reporter = MockReporter()
            self.memo = MockMemo()
    
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            pass
    
    class MockMemo:
        def __init__(self):
            self.title_styles = []
            self.section_level = 0
    
    state = MockState()
    
    # Create glossary directive with classifier
    directive = Glossary(
        name='glossary',
        arguments=[],
        options={},
        content=['MySQL : database', '', 'Relational database management system'],
        lineno=1,
        content_offset=0,
        block_text='',
        state=state,
        state_machine=None
    )
    directive.env = env
    
    # Run the directive
    result = directive.run()
    
    # Check for term and classifier nodes
    term_texts = []
    classifier_texts = []
    for node in result:
        if hasattr(node, 'traverse'):
            for term in node.traverse(nodes.term):
                if hasattr(term, 'astext'):
                    term_texts.append(term.astext())
            for classifier in node.traverse(nodes.classifier):
                if hasattr(classifier, 'astext'):
                    classifier_texts.append(classifier.astext())
    
    return {'term_count': len(term_texts), 'classifier_count': len(classifier_texts)}


def probe_06_warning_message_format():
    """
    O04: Warning message format should remain unchanged but only trigger for truly duplicate terms.
    This probe verifies the exact warning message format is preserved.
    """
    from sphinx.domains.std import StandardDomain
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    domain = StandardDomain(env)
    
    # Capture warnings
    warnings = []
    
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            warnings.append(msg)
    
    # Set up mock document with reporter
    doc = nodes.document()
    doc.reporter = MockReporter()
    
    # First call
    domain.note_object('term', 'MySQL', 'id1', location=nodes.term())
    
    # Second call with same term to trigger warning
    domain.note_object('term', 'MySQL', 'id2', location=nodes.term())
    
    # Return the warning message
    return warnings[0] if warnings else None


def probe_07_make_glossary_term_no_document():
    """
    PRESERVE: make_glossary_term should handle missing document gracefully (backward compatibility).
    This probe tests behavior when document=None is passed.
    """
    from sphinx.domains.std import make_glossary_term
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    # Call make_glossary_term without document
    try:
        term_node = make_glossary_term(env, [nodes.Text('MySQL')], 'gloss', 'test.rst', 1)
        return {'has_ids': bool(term_node.get('ids')), 'id_count': len(term_node.get('ids', []))}
    except Exception as e:
        return {'error': str(e)}


def probe_08_make_glossary_term_explicit_node_id():
    """
    PRESERVE: make_glossary_term should respect explicit node_id parameter.
    This probe tests behavior when node_id is explicitly provided.
    """
    from sphinx.domains.std import make_glossary_term
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    # Call with explicit node_id
    term_node = make_glossary_term(
        env, 
        [nodes.Text('MySQL')], 
        'gloss', 
        'test.rst', 
        1, 
        node_id='custom-id'
    )
    
    return {'explicit_id_used': 'custom-id' in term_node.get('ids', [])}


def probe_09_split_term_classifiers():
    """
    PRESERVE: split_term_classifiers should continue to work correctly for classifier parsing.
    This probe tests the helper function's behavior with various inputs.
    """
    from sphinx.domains.std import split_term_classifiers
    
    # Test cases
    test_cases = [
        'MySQL',
        'MySQL : database',
        'MySQL : database : relational',
        'MySQL :',
        ''
    ]
    
    results = []
    for case in test_cases:
        try:
            result = split_term_classifiers(case)
            results.append({'input': case, 'output': result})
        except Exception as e:
            results.append({'input': case, 'error': str(e)})
    
    return results


def probe_10_glossary_directive_empty_content():
    """
    PRESERVE: Glossary directive should handle empty content gracefully.
    This probe tests behavior with empty content list.
    """
    from sphinx.directives.other import Glossary
    from docutils import nodes
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    class MockState:
        def __init__(self):
            self.document = nodes.document()
            self.reporter = MockReporter()
            self.memo = MockMemo()
    
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            pass
    
    class MockMemo:
        def __init__(self):
            self.title_styles = []
            self.section_level = 0
    
    state = MockState()
    
    # Create glossary directive with empty content
    directive = Glossary(
        name='glossary',
        arguments=[],
        options={},
        content=[],
        lineno=1,
        content_offset=0,
        block_text='',
        state=state,
        state_machine=None
    )
    directive.env = env
    
    # Run the directive
    try:
        result = directive.run()
        return {'result_type': type(result).__name__, 'length': len(result)}
    except Exception as e:
        return {'error': str(e)}


def probe_11_make_glossary_term_unicode():
    """
    O01: make_glossary_term should preserve Unicode case distinctions (e.g., 'MySQL' vs 'mysql').
    This probe tests with Unicode characters that have case variants.
    """
    from sphinx.domains.std import make_glossary_term
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    
    # Capture what gets passed to note_object
    captured_calls = []
    
    class MockStdDomain:
        def note_object(self, objtype, name, node_id, location=None):
            captured_calls.append((objtype, name, node_id))
    
    env.domains['std'] = MockStdDomain()
    
    # Call with Unicode terms that differ only in case
    term_node1 = make_glossary_term(env, [nodes.Text('École')], 'gloss', 'test.rst', 1)
    term_node2 = make_glossary_term(env, [nodes.Text('école')], 'gloss', 'test.rst', 2)
    
    # Return the names that were passed to note_object
    return [call[1] for call in captured_calls]


def probe_12_note_object_case_variants_no_warning():
    """
    O02: note_object should not warn for case variants (MySQL vs mysql).
    This probe verifies no warning is raised when registering case variants.
    """
    from sphinx.domains.std import StandardDomain
    from sphinx.environment import BuildEnvironment
    from sphinx.application import Sphinx
    from docutils import nodes
    
    # Mock environment
    class MockApp:
        def __init__(self):
            self.srcdir = "/tmp"
            self.doctreedir = "/tmp/doctrees"
    
    app = MockApp()
    env = BuildEnvironment(app)
    domain = StandardDomain(env)
    
    # Capture warnings
    warnings = []
    
    class MockReporter:
        def warning(self, msg, *args, **kwargs):
            warnings.append(msg)
    
    # Set up mock document with reporter
    doc = nodes.document()
    doc.reporter = MockReporter()
    
    # Register case variants - should not produce warnings
    domain.note_object('term', 'MySQL', 'id1', location=nodes.term())
    domain.note_object('term', 'mysql', 'id2', location=nodes.term())
    domain.note_object('MySQL', 'id3', location=nodes.term())  # different objtype
    
    return {'warning_count': len(warnings), 'warnings': warnings}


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
