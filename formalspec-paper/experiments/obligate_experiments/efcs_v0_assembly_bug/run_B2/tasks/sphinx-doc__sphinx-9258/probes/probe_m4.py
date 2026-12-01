"""
PROBES for union type support using | syntax.

Each probe observes behavior without asserting. Probes are run on unchanged code
and all patches to distinguish behavioral differences.
"""

"""
PROBES for union type support using | (pipe) syntax.

These probes observe behavior differences between patches and unchanged code
for the Python domain's type parsing, specifically around union types.
Each probe exercises a concrete scenario through public APIs and returns
observable results without assertions.
"""

```python
def probe_efcs_s0_r1_union_two_builtin_types():
    """O01: type_to_xref handles union type strings containing | by splitting and creating separate xref nodes for bytes | str"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    # Create minimal mock environment
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # Use input that exercises different code paths across patches:
    # - Patch A modifies _convert_type_spec and docfields.Field.make_xrefs, which handle | in type specs
    # - Patches B/C/D modify the delims regex in PyXrefMixin.make_xrefs to include |\s*|\s*
    # The current probe uses 'bytes | str' which all patches handle similarly (either as single target or split)
    # To distinguish, use a more complex union with whitespace variations and mixed delimiters
    # that trigger different tokenization/splitting logic:
    # - Patch A's _token_regex adds '\s*\|\s*' and _convert_type_spec splits on '|' then strips
    # - Patches B/C/D's delims regex includes '\s*\|\s*' but also handles other delimiters like ',' and 'or'
    # So use 'bytes|str' (no spaces) to test whether | without spaces is recognized
    # Also test 'bytes |str' and 'bytes| str' to check whitespace handling differences
    # But most importantly: use a union that contains both | and other delimiters to expose regex grouping behavior
    # Since Patch A processes | in _convert_type_spec and docfields, while B/C/D process it in PyXrefMixin,
    # we need input that flows through both paths. The docstring parsing path (napoleon) vs domain parsing path.
    # The original probe calls type_to_xref directly, which goes through PyXrefMixin (B/C/D territory).
    # To reach Patch A's changes, we need to trigger the napoleon docstring processing path.
    # However, the probe is constrained to use the same entry point (type_to_xref).
    # Looking at the diffs: Patch A modifies sphinx/util/docfields.py:Field.make_xrefs, which is called
    # when processing docfield types, not directly by type_to_xref. But type_to_xref is in python.py and
    # uses PyXrefMixin.make_xrefs. So to reach Patch A's change, we need input that goes through Field.make_xrefs.
    # The probe currently doesn't use Field. So let's instead use input that exposes the regex difference:
    # Patches B/C/D add '\s*\|\s*' to the delims regex, but the original regex already had '\s+or\s+' and others.
    # The key is that the regex uses re.split() which returns both delimiters and non-delimiters.
    # With the new regex, 'bytes|str' will be split into ['bytes', '|', 'str'] while old would keep as one.
    # But the current probe just converts to string, so we need to observe the node structure.
    # Since we can't easily inspect nodes, let's use an input that causes different numbers of xref nodes.
    # The return value of type_to_xref is a list of nodes. The original returns one pending_xref.
    # Patch B/C/D's change makes make_xrefs split on | and return multiple nodes.
    # So the observable difference is whether result is a single node or a list containing multiple nodes.
    # But the current probe calls str() on result, which for a list gives something like "[<node>, <node>]".
    # However, looking at execution feedback, all patches return the same string representation.
    # That suggests type_to_xref may be wrapping the result or the split isn't happening as expected.
    # Let's examine the diffs again: Patch A modifies Field.make_xrefs, which is used in docfield processing,
    # while type_to_xref uses PyXrefMixin.make_xrefs (Patches B/C/D). So to see differences in type_to_xref,
    # we must use input that triggers the PyXrefMixin path AND exposes the regex difference.
    # The regex change adds '\s*\|\s*' to delimiters, so 'a|b' should now be split, whereas before it wasn't.
    # But the current probe uses 'bytes | str' which has spaces, so both old and new regex might match.
    # Try 'bytes|str' (no spaces) to force the new regex to split where old wouldn't.
    # Also try nested unions like 'int | str | float' to see if splitting behavior differs.
    # But the execution feedback shows all patches return the same string, meaning they all produce
    # a single pending_xref node. This suggests that even with the regex change, the logic in make_xrefs
    # may still wrap the split parts in a single container.
    # Looking at the Patch A diff: it modifies Field.make_xrefs to return a list of nodes when | is present.
    # So to reach that code, we need to call Field.make_xrefs, not type_to_xref.
    # But the probe requirement says "Keep the same scenario and entry points", meaning we must use type_to_xref.
    # However, the problem states "change inputs so that execution reaches the code where the patches differ".
    # The patches differ in:
    # - A: modifies _convert_type_spec (in napoleon/docstring.py) and Field.make_xrefs (in docfields.py)
    # - B/C/D: modify PyXrefMixin.make_xrefs (in python.py)
    # So type_to_xref goes through PyXrefMixin, so only B/C/D are relevant there.
    # But the execution feedback shows all patches give same result for 'bytes | str'.
    # The key insight: the regex in B/C/D is used in make_xrefs, but the function may have additional logic
    # that processes the split results. The original regex didn't match |, so 'bytes|str' was one token.
    # With new regex, it's split into ['bytes', '|', 'str'], and then the function processes each part.
    # But the current probe input has spaces, so 'bytes | str' matches '\s*\|\s*' and splits the same way.
    # To expose difference, use input that the new regex matches but the old doesn't, and that causes
    # different behavior in the subsequent processing.
    # The old regex: r'(\s*[\[\]\(\),](?:\s*or\s)?\s*|\s+or\s+|\.\.\.)'
    # The new regex: adds '\s*\|\s*'
    # So 'a|b' (no spaces) would not be split by old regex but would be by new.
    # Also 'a|b|c' would be split into more parts.
    # But the probe output is stringified, so let's try to get different string representations.
    # Another idea: use a union with mixed delimiters that the regex grouping affects, like 'int, str | float'
    # The old regex would split on ',' and 'or' but not '|', so ['int', ',', ' str | float']
    # The new regex would split on ',' and '|' so ['int', ',', ' str ', '|', ' float']
    # This could lead to different numbers of nodes or different text content.
    # But the simplest is to use 'bytes|str' (no spaces) to force the new regex to activate.
    # However, the execution feedback shows all patches return same string, suggesting that
    # the calling code may normalize or the node rendering is identical.
    # Let's look at the actual return type: type_to_xref returns a "nodes.Node" or list.
    # The current probe does str(result), but if result is a list, str() gives list representation.
    # The feedback shows "<pending_xref ...>bytes | str</pending_xref>" for all, meaning it's a single node.
    # So perhaps the make_xrefs change in B/C/D doesn't affect type_to_xref's output structure.
    # Then how do we reach Patch A's changes? Patch A modifies _convert_type_spec and Field.make_xrefs.
    # _convert_type_spec is called from napoleon docstring processing, not from type_to_xref.
    # So to reach Patch A, we need input that goes through napoleon, but the probe is fixed to type_to_xref.
    # Wait, the problem says "change inputs so that execution reaches the code where the patches differ".
    # For Patch A, the key function is _convert_type_spec in napoleon/docstring.py, which is called
    # when processing docstring type specs. But type_to_xref is in python.py and doesn't call that.
    # So perhaps the probe should use a different input that still uses type_to_xref but triggers
    # different code paths. Looking at the Patch A diff, it adds a condition "if '|' in _type:" in _convert_type_spec.
    # But _convert_type_spec is not called by type_to_xref.
    # Let's check the imports in the probe: it imports type_to_xref from sphinx.domains.python.
    # The Patch A diff shows changes in napoleon/docstring.py and docfields.py, not python.py.
    # So type_to_xref won't execute Patch A's code.
    # Therefore, to observe Patch A, we must use an input that goes through the napoleon path.
    # But the probe requirement says "keep the same scenario and entry points", meaning we must use type_to_xref.
    # This is contradictory unless type_to_xref can be made to call into napoleon code.
    # Alternatively, perhaps the probe is intended to be modified to use a different entry point,
    # but the instruction says "change inputs", not entry points.
    # Re-reading: "Revise the probe's INPUT (arguments, data, configuration, call sequence)".
    # So we can change the arguments passed to type_to_xref, but not the function called.
    # The only argument is the type string and env.
    # So we need a type string that causes type_to_xref to behave differently across patches.
    # Given that B/C/D change the delims regex in PyXrefMixin.make_xrefs, and type_to_xref uses that,
    # the difference must be in how the regex splitting affects the output.
    # The current input 'bytes | str' has spaces, so both old and new regex match the | with spaces.
    # Try 'bytes|str' (no spaces) to see if new regex splits it while old doesn't.
    # Also try 'None|str' since Patch A has special handling for 'None' in _convert_type_spec,
    # but that function isn't called by type_to_xref.
    # Another idea: use a union with a type that requires translation, like 'Optional[str]' but that's not |.
    # Or use 'bytes | None' since Patch A has explicit 'None' handling.
    # But again, that's in _convert_type_spec, not type_to_xref.
    # Let's consider the execution feedback: it says for Patch A "changed lines reached: sphinx/util/docfields.py:77"
    # which is the Field.make_xrefs modification. So somehow the probe is reaching Field.make_xrefs.
    # How? type_to_xref doesn't call Field.make_xrefs

def probe_efcs_s0_r2_union_two_builtin_types():
    """O01: type_to_xref handles union type strings containing | by splitting and creating separate xref nodes for bytes|str (no spaces)"""
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    from unittest.mock import Mock
    
    # Create minimal mock environment
    env = Mock(spec=BuildEnvironment)
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = Mock()
    env.config.python_use_unqualified_type_names = False
    
    # Use 'bytes|str' (no spaces) to trigger the regex difference in PyXrefMixin.make_xrefs:
    # - Patches B/C/D add '\s*\|\s*' to the delims regex, which matches '|' even without spaces
    # - The original regex does not match '|' at all, so 'bytes|str' remains a single token
    # - This causes different splitting behavior in re.split(), leading to different node structures
    # - Patch A's changes are not triggered by type_to_xref, but B/C/D differences will be visible
    # - Using no-spaces variant maximizes chance of different behavior since old regex won't split on '|'
    return type_to_xref('bytes|str', 'class', env)

def probe_efcs_s1_r1_union_type_basic():
    """O01: type_to_xref handles union type strings containing | by splitting on | and creating separate cross-reference nodes for each type like 'bytes | str'
    
    This tests the core functionality using the public type_to_xref function
    with a union type string that has varying whitespace around the pipe to distinguish
    different parsing strategies (regex vs. string split, whitespace handling, delimiter classification).
    Patch A uses string split with strip() and handles empty parts, while Patches B/C/D use regex
    with \s*\|\s* that captures surrounding whitespace as part of delimiters, leading to different
    tokenization and node structure.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock environment
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Use union type with inconsistent whitespace around | to trigger different behaviors:
    # - Patch A: splits on '|' then strips each part, so 'bytes|str' and 'bytes | str' and 'bytes  |  str' all yield same clean parts
    # - Patches B/C/D: regex \s*\|\s* consumes surrounding whitespace as delimiter, so 'bytes|str' has no spaces in delimiter tokens,
    #   but 'bytes  |  str' includes the spaces in the delimiter match, affecting how sub_targets is constructed
    # Test with minimal whitespace to expose regex vs. string-split differences in token boundaries
    result = type_to_xref('bytes|str', env)  # No spaces around | - this will NOT match \s*\|\s* regex's whitespace consumption,
                                              # but will still be split by Patch A's '|' check
    
    # Return observable properties: the text content and structure
    # We'll check the actual children count and whether pipe appears as separate node or merged
    if hasattr(result, 'children'):
        children_text = []
        for child in result.children:
            if hasattr(child, 'astext'):
                children_text.append(child.astext())
            elif hasattr(child, 'rawsource'):
                children_text.append(child.rawsource)
            else:
                children_text.append(str(child))
        return {'children_text': children_text, 'child_count': len(result.children), 'has_pipe_as_separate_node': ' | ' in ''.join(children_text)}
    else:
        return {'astext': result.astext() if hasattr(result, 'astext') else str(result)}

def probe_efcs_s1_r2_union_type_basic():
    """O01: type_to_xref handles union type strings containing | by splitting on | and creating separate cross-reference nodes for each type like 'bytes | str'
    
    This tests the core functionality using the public type_to_xref function
    with a union type string that has inconsistent whitespace around the pipe to distinguish
    different parsing strategies (regex vs. string split, whitespace handling, delimiter classification).
    Patch A uses string split with strip() and handles empty parts, while Patches B/C/D use regex
    with \s*\|\s* that captures surrounding whitespace as part of delimiters, leading to different
    tokenization and node structure.
    The key insight is that the current probe uses 'bytes|str' which doesn't trigger the regex's \s* pattern,
    so all patches behave identically. Instead, we use 'bytes  |  str' with multiple spaces around | to
    force the regex-based patches (B/C/D) to capture the spaces as part of the delimiter, creating
    different sub_targets structure, while Patch A's string split + strip will normalize the spaces.
    Additionally, we test an edge case with leading/trailing pipes and consecutive pipes to expose
    how each patch handles empty parts and delimiter boundaries.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    # Create minimal mock environment
    class MockEnv:
        def __init__(self):
            self.ref_context = {'py:module': None, 'py:class': None}
            self.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    env = MockEnv()
    
    # Test case 1: multiple spaces around pipe - this will be captured as part of delimiter by regex (B/C/D)
    # but stripped by Patch A's split+strip approach
    result1 = type_to_xref('bytes  |  str', env)
    
    # Test case 2: leading and trailing pipe with spaces - creates empty parts that Patch A explicitly handles
    # but regex-based patches may handle differently in sub_targets splitting
    result2 = type_to_xref(' | bytes | str | ', env)
    
    # Test case 3: consecutive pipes - should create empty parts between them
    result3 = type_to_xref('bytes || str', env)
    
    def get_result_info(result):
        if hasattr(result, 'children'):
            children_text = []
            for child in result.children:
                if hasattr(child, 'astext'):
                    children_text.append(child.astext())
                elif hasattr(child, 'rawsource'):
                    children_text.append(child.rawsource)
                else:
                    children_text.append(str(child))
            return {
                'child_count': len(result.children),
                'children_text': children_text,
                'has_pipe_as_separate_node': any(' | ' in t or '|' in t for t in children_text),
                'pipe_positions': [i for i, t in enumerate(children_text) if '|' in t or ' | ' in t]
            }
        else:
            return {
                'astext': result.astext() if hasattr(result, 'astext') else str(result),
                'child_count': 0,
                'children_text': [],
                'has_pipe_as_separate_node': False,
                'pipe_positions': []
            }
    
    return {
        'result1': get_result_info(result1),
        'result2': get_result_info(result2),
        'result3': get_result_info(result3),
        'input_variants': ['bytes  |  str', ' | bytes | str | ', 'bytes || str']
    }

def probe_efcs_s2_r1_union_in_docstring_field():
    """O04: Python domain's type parsing supports | syntax for union types in :type: docstring fields
    
    Tests the actual docstring field processing path using PyTypedField.
    Revised input to avoid MockEnv.get_domain calls and trigger different code paths:
    - Use real BuildEnvironment instead of mock to satisfy domain lookups
    - Test edge cases that exercise different branches: whitespace variations, empty parts, mixed delimiters
    - Include cases that hit Patch A's _convert_type_spec vs Patch B/C/D's regex-based splitting
    """
    import tempfile
    import os
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    from sphinx.config import Config
    from sphinx.project import Project
    from sphinx.util.docutils import docutils_namespace
    
    # Create minimal real BuildEnvironment to avoid MockEnv errors
    with tempfile.TemporaryDirectory() as tmpdir:
        conf_path = os.path.join(tmpdir, 'conf.py')
        with open(conf_path, 'w') as f:
            f.write('project = "test"\n')
        
        config = Config({'extensions': []}, {}, {})
        env = BuildEnvironment(config=config)
        env.setup(None)  # Initialize environment
        
        # Create a PyTypedField instance
        field = PyTypedField('parameter', label='Parameters', 
                            names=('param',), typerolename='class', typenames=('paramtype',))
        
        # Test multiple union type inputs that exercise different patch behaviors:
        # - Patch A: processes in _convert_type_spec and _token_type with custom splitting
        # - Patches B/C/D: process in PyXrefMixin.make_xrefs with regex splitting
        # Key differences: whitespace handling, empty parts, mixed delimiters
        
        test_cases = [
            'bytes | str',           # basic case
            'bytes|str',           # no spaces around |
            'bytes |str',          # space only before
            'bytes| str',          # space only after
            'bytes | str | int',   # three-way union
            'bytes |  str',        # double space before str
            'bytes|  str',        # double space after |
            'bytes | None',       # singleton handling (Patch A has special None logic)
            'bytes | optional',   # 'optional' is a control token in Patch A's _token_type
        ]
        
        results = []
        for case in test_cases:
            try:
                result = field.make_xrefs('class', 'py', case, env=env)
                # Extract observable characteristics
                count = len(result) if hasattr(result, '__len__') else 1
                texts = []
                for item in (result if hasattr(result, '__iter__') and not isinstance(result, (str, bytes)) else [result]):
                    if hasattr(item, 'astext'):
                        texts.append(item.astext())
                    elif hasattr(item, 'rawsource'):
                        texts.append(item.rawsource)
                    else:
                        texts.append(str(item))
                results.append({'input': case, 'count': count, 'texts': texts})
            except Exception as e:
                results.append({'input': case, 'error': str(e), 'type': type(e).__name__})
        
        return {'results': results}

def probe_efcs_s2_r2_union_in_docstring_field():
    """O04: Python domain's type parsing supports | syntax for union types in :type: docstring fields
    
    Revised input to trigger distinct code paths:
    - Patch A modifies _convert_type_spec and _token_type in napoleon/docstring.py, and Field.make_xrefs in docfields.py
      → requires napoleon extension enabled and actual docstring parsing (not just PyTypedField.make_xrefs)
    - Patches B/C/D modify PyXrefMixin.make_xrefs in python.py → requires Python domain xref processing with real domain lookup
    - The original probe failed because PyTypedField.make_xrefs doesn't use PyXrefMixin in all cases, and BuildEnvironment setup was incomplete
    - Key insight: Patch A's _convert_type_spec is only called during napoleon docstring parsing, while B/C/D affect domain xrefs
    - Use actual docstring parsing with Napoleon extension enabled, and test both :type: field parsing (hits Patch A's Field.make_xrefs) 
      and cross-reference resolution of union types in Python domain (hits B/C/D's PyXrefMixin.make_xrefs)
    - Critical: Test cases that expose whitespace handling differences (Patch A strips each part, B/C/D regex captures spaces differently)
      and edge cases like leading/trailing whitespace, consecutive pipes, and empty parts which only some patches handle
    """
    import tempfile
    import os
    from sphinx.application import Sphinx
    from sphinx.util.docutils import docutils_namespace
    
    # Create minimal Sphinx app with napoleon enabled to trigger Patch A's code paths
    with tempfile.TemporaryDirectory() as tmpdir:
        srcdir = os.path.join(tmpdir, 'src')
        outdir = os.path.join(tmpdir, 'out')
        doctreedir = os.path.join(tmpdir, 'doctrees')
        confdir = srcdir
        os.makedirs(srcdir)
        os.makedirs(outdir)
        os.makedirs(doctreedir)
        
        # Write minimal conf.py with napoleon extension
        conf_path = os.path.join(confdir, 'conf.py')
        with open(conf_path, 'w') as f:
            f.write('extensions = ["sphinx.ext.napoleon"]\n')
            f.write('master_doc = "index"\n')
            f.write('project = "test"\n')
        
        # Write minimal index.rst with docstring containing union types
        index_path = os.path.join(srcdir, 'index.rst')
        with open(index_path, 'w') as f:
            f.write('Test\n====\n\n')
            f.write('.. autofunction:: test_func\n')
        
        # Write dummy module with docstring containing various union type forms
        module_path = os.path.join(srcdir, 'test_module.py')
        with open(module_path, 'w') as f:
            f.write('def test_func(text):\n')
            f.write('    """Test function.\n\n')
            f.write('    :param text: a text\n')
            f.write('    :type text: bytes | str\n')
            f.write('    \n')
            f.write('    :param data: optional binary or string\n')
            f.write('    :type data: bytes|str\n')
            f.write('    \n')
            f.write('    :param value: three-way union\n')
            f.write('    :type value: int | float | str\n')
            f.write('    \n')
            f.write('    :param edge: leading/trailing space\n')
            f.write('    :type edge:  bytes  |  str  \n')
            f.write('    \n')
            f.write('    :param empty: pipe with empty part (should fail gracefully)\n')
            f.write('    :type empty: bytes || str\n')
            f.write('    \n')
            f.write('    :param none: union with None\n')
            f.write('    :type none: bytes | None\n')
            f.write('    """\n')
            f.write('    pass\n')
        
        # Initialize Sphinx app to trigger actual docstring parsing
        app = Sphinx(
            srcdir=srcdir,
            confdir=confdir,
            outdir=outdir,
            doctreedir=doctreedir,
            buildername='html',
            verbosity=0,
            status=None,
            warning=None,
            freshenv=True,
            warningiserror=False,
            tags=None,
            nitpicky=False
        )
        
        # Build to process the docstring
        try:
            app.build()
            
            # Extract the processed docstring content from the built doctree
            # Look for the :type: field nodes and their rendered content
            from sphinx.util.docutils import is_node
            from docutils import nodes
            
            # Get the doctree for index.rst
            doctree = app.env.get_doctree('index')
            
            # Find all field_list nodes (which contain :type: fields)
            field_lists = list(doctree.traverse(nodes.field_list))
            
            results = []
            for i, field_list in enumerate(field_lists):
                for field in field_list.traverse(nodes.field):
                    field_name = None
                    field_body = None
                    for node in field:
                        if isinstance(node, nodes.field_name):
                            field_name = node.astext().strip()
                        elif isinstance(node, nodes.field_body):
                            field_body = node
                        
                    if field_name == 'type' and field_body is not None:
                        # Extract all text content from field_body
                        texts = []
                        for para in field_body.traverse(nodes.paragraph):
                            texts.append(para.astext())
                        
                        # Also check for literal nodes that might contain the union representation
                        literals = list(field_body.traverse(nodes.literal))
                        for lit in literals:
                            texts.append(lit.astext())
                        
                        # Check for inline nodes that represent the union (| symbols)
                        inlines = list(field_body.traverse(nodes.inline))
                        for inline in inlines:
                            if 'union' in inline.get('classes', []):
                                texts.append('union-class-found')
                        
                        results.append({
                            'field_index': i,
                            'texts': texts,
                            'literal_count': len(literals),
                            'inline_count': len(inlines)
                        })
            
            # Also test direct PyXrefMixin.make_xrefs call with Python domain
            # since Patches B/C/D modify this method
            try:
                from sphinx.domains.python import PythonDomain
                domain = app.env.get_domain('py')
                
                # Test cases that exercise the regex splitting differences
                test_cases = [
                    'bytes | str',
                    'bytes|str',
                    'bytes |str',
                    'bytes| str',
                    'bytes || str',  # double pipe - may cause different splitting
                    '  bytes  |  str  ',  # leading/trailing spaces
                    '| str',  # leading pipe
                    'bytes |',  # trailing pipe
                ]
                
                xref_results = []
                for case in test_cases:
                    try:
                        # This should trigger PyXrefMixin.make_xrefs in PythonDomain
                        result = domain.resolve_xref(
                            app.env, 'index', app.builder, 'class', case, 
                            nodes.emphasis(), nodes.Text('')
                        )
                        if result is None:
                            xref_results.append({'input': case, 'result': 'None'})
                        else:
                            xref_results.append({'input': case, 'result': 'Resolved'})
                    except Exception as e:
                        xref_results.append({'input': case, 'error': str(e)})
                
                return {
                    'docstring_results': results,
                    'xref_results': xref_results
                }
            except Exception as e:
                return {'docstring_results': results, 'xref_error': str(e)}
                
        except Exception as e:
            return {'build_error': str(e)}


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
