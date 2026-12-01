"""
PROBES for kbd role HTML generation fix.

Each probe observes behavior without asserting. Probes are run on unchanged code and each patch.
They exercise the KeyboardTransform in sphinx/builders/html/transforms.py via the public API.
"""

def probe_01_single_minus():
    """O01: KeyboardTransform should produce a single <kbd> element containing '-' when input is exactly '-'"""
    from sphinx.roles import generic_docroles
    from docutils.parsers.rst import roles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    # Create a simple document with kbd role
    doc = nodes.document()
    paragraph = nodes.paragraph()
    text_node = nodes.Text('-')
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`-`', text='-')
    paragraph += literal_node
    doc += paragraph
    
    # Apply KeyboardTransform
    transform = KeyboardTransform(doc)
    transform.apply()
    
    # Extract HTML output by simulating writer
    html_parts = []
    def mock_visit_literal(node):
        html_parts.append('<kbd class="kbd docutils literal notranslate">')
        for child in node.children:
            if isinstance(child, nodes.Text):
                html_parts.append(child.astext())
        html_parts.append('</kbd>')
    
    # Walk the document and collect kbd elements
    kbd_elements = []
    for node in doc.traverse(nodes.literal):
        if 'kbd' in node.get('classes', []):
            kbd_elements.append(node)
    
    # Return observed structure - we want to see if it's nested or flat
    result = []
    for node in kbd_elements:
        children = []
        for child in node.children:
            if isinstance(child, nodes.Text):
                children.append(('text', child.astext()))
            elif isinstance(child, nodes.literal) and 'kbd' in child.get('classes', []):
                children.append(('nested_kbd', len(child.children)))
        result.append({'type': 'kbd', 'children': children, 'text': node.astext()})
    
    return result


def probe_02_single_plus():
    """O02: KeyboardTransform should produce a single <kbd> element containing '+' when input is exactly '+'"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`+`', text='+')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    # Collect all kbd nodes and their structure
    kbd_nodes = list(doc.traverse(nodes.literal))
    results = []
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            children_info = []
            for child in node.children:
                if isinstance(child, nodes.Text):
                    children_info.append(('text', child.astext()))
                elif isinstance(child, nodes.literal) and 'kbd' in child.get('classes', []):
                    children_info.append(('nested_kbd', child.astext()))
            results.append({
                'text': node.astext(),
                'child_count': len(node.children),
                'children': children_info
            })
    
    return results


def probe_03_single_caret():
    """O03: KeyboardTransform should produce a single <kbd> element containing '^' when input is exactly '^'"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`^`', text='^')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    results = []
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            results.append({
                'text': node.astext(),
                'child_count': len(node.children),
                'has_nested_kbd': any(isinstance(c, nodes.literal) and 'kbd' in c.get('classes', []) 
                                     for c in node.children)
            })
    
    return results


def probe_04_ctrl_plus():
    """O04: KeyboardTransform should preserve existing compound keystroke behavior for 'Ctrl+C'"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Ctrl+C`', text='Ctrl+C')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    # Count kbd elements and their nesting
    kbd_nodes = list(doc.traverse(nodes.literal))
    kbd_count = 0
    nested_count = 0
    separator_positions = []
    
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            kbd_count += 1
            for i, child in enumerate(node.children):
                if isinstance(child, nodes.Text):
                    if '+' in child.astext():
                        separator_positions.append(('plus', i))
                elif isinstance(child, nodes.literal) and 'kbd' in child.get('classes', []):
                    nested_count += 1
    
    return {
        'kbd_count': kbd_count,
        'nested_kbd_count': nested_count,
        'separator_positions': separator_positions
    }


def probe_05_shift_alt_del():
    """O04: KeyboardTransform should preserve existing compound keystroke behavior for 'Shift+Alt+Del'"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Shift+Alt+Del`', text='Shift+Alt+Del')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    kbd_count = 0
    text_contents = []
    
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            kbd_count += 1
            for child in node.children:
                if isinstance(child, nodes.Text):
                    text_contents.append(child.astext())
    
    return {
        'kbd_count': kbd_count,
        'text_contents': text_contents
    }


def probe_06_ctrl_space():
    """O04: KeyboardTransform should preserve existing compound keystroke behavior for 'Ctrl C' (space separator)"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Ctrl C`', text='Ctrl C')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    kbd_count = 0
    child_structure = []
    
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            kbd_count += 1
            children = []
            for child in node.children:
                if isinstance(child, nodes.Text):
                    children.append(('text', child.astext()))
                elif isinstance(child, nodes.literal) and 'kbd' in child.get('classes', []):
                    children.append(('nested_kbd', child.astext()))
            child_structure.append(children)
    
    return {
        'kbd_count': kbd_count,
        'child_structure': child_structure
    }


def probe_07_shift_minus_plus():
    """O05: KeyboardTransform should handle 'Shift-+' correctly by treating '-' as separator and '+' as keystroke"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Shift-+`', text='Shift-+')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    results = []
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            children_info = []
            for child in node.children:
                if isinstance(child, nodes.Text):
                    children_info.append(('text', child.astext()))
                elif isinstance(child, nodes.literal) and 'kbd' in child.get('classes', []):
                    children_info.append(('nested_kbd', child.astext()))
            results.append({
                'text': node.astext(),
                'children': children_info,
                'child_count': len(node.children)
            })
    
    return results


def probe_08_empty_string():
    """PRESERVE: KeyboardTransform behavior on empty string should remain consistent"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:``', text='')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    return {
        'kbd_count': len([n for n in kbd_nodes if 'kbd' in n.get('classes', [])]),
        'empty_text_count': len([n for n in kbd_nodes if n.astext() == ''])
    }


def probe_09_whitespace_only():
    """PRESERVE: KeyboardTransform behavior on whitespace-only input should remain consistent"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:` `', text=' ')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    return {
        'kbd_count': len([n for n in kbd_nodes if 'kbd' in n.get('classes', [])]),
        'whitespace_text': [n.astext() for n in kbd_nodes if 'kbd' in n.get('classes', [])]
    }


def probe_10_multiple_separators():
    """PRESERVE: KeyboardTransform behavior on multiple separators like 'Ctrl++C' should remain consistent"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Ctrl++C`', text='Ctrl++C')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    results = []
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            results.append({
                'text': node.astext(),
                'child_count': len(node.children),
                'children_text': [c.astext() if isinstance(c, nodes.Text) else 'nested' 
                                for c in node.children]
            })
    
    return results


def probe_11_minus_at_start():
    """O06: KeyboardTransform should not create empty <kbd> elements when regex matches at beginning (e.g., '-A')"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`-A`', text='-A')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    non_empty_kbd_count = 0
    empty_kbd_count = 0
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            if node.astext().strip() == '':
                empty_kbd_count += 1
            else:
                non_empty_kbd_count += 1
    
    return {
        'non_empty_kbd_count': non_empty_kbd_count,
        'empty_kbd_count': empty_kbd_count,
        'all_kbd_texts': [n.astext() for n in kbd_nodes if 'kbd' in n.get('classes', [])]
    }


def probe_12_plus_at_end():
    """O06: KeyboardTransform should not create empty <kbd> elements when regex matches at end (e.g., 'A+')"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`A+`', text='A+')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    non_empty_kbd_count = 0
    empty_kbd_count = 0
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            if node.astext().strip() == '':
                empty_kbd_count += 1
            else:
                non_empty_kbd_count += 1
    
    return {
        'non_empty_kbd_count': non_empty_kbd_count,
        'empty_kbd_count': empty_kbd_count,
        'all_kbd_texts': [n.astext() for n in kbd_nodes if 'kbd' in n.get('classes', [])]
    }


def probe_13_caret_in_middle():
    """O05: KeyboardTransform should handle 'Ctrl^C' correctly with '^' as separator"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Ctrl^C`', text='Ctrl^C')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    results = []
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            children_info = []
            for child in node.children:
                if isinstance(child, nodes.Text):
                    children_info.append(('text', child.astext()))
                elif isinstance(child, nodes.literal) and 'kbd' in child.get('classes', []):
                    children_info.append(('nested_kbd', child.astext()))
            results.append({
                'text': node.astext(),
                'children': children_info,
                'child_count': len(node.children)
            })
    
    return results


def probe_14_mixed_separators():
    """O05: KeyboardTransform should handle mixed separators like 'Ctrl+Shift-Ctrl' correctly"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`Ctrl+Shift-Ctrl`', text='Ctrl+Shift-Ctrl')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    kbd_count = 0
    separator_counts = {'plus': 0, 'minus': 0, 'caret': 0}
    
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            kbd_count += 1
            for child in node.children:
                if isinstance(child, nodes.Text):
                    text = child.astext()
                    if '+' in text:
                        separator_counts['plus'] += 1
                    if '-' in text:
                        separator_counts['minus'] += 1
                    if '^' in text:
                        separator_counts['caret'] += 1
    
    return {
        'kbd_count': kbd_count,
        'separator_counts': separator_counts
    }


def probe_15_double_separator():
    """O06: KeyboardTransform should not create empty <kbd> elements for double separators like 'A++B'"""
    from sphinx.roles import generic_docroles
    from docutils import nodes
    from sphinx.builders.html.transforms import KeyboardTransform
    
    doc = nodes.document()
    paragraph = nodes.paragraph()
    literal_node = generic_docroles['kbd'](rawsource=':kbd:`A++B`', text='A++B')
    paragraph += literal_node
    doc += paragraph
    
    transform = KeyboardTransform(doc)
    transform.apply()
    
    kbd_nodes = list(doc.traverse(nodes.literal))
    empty_kbd_count = 0
    non_empty_texts = []
    for node in kbd_nodes:
        if 'kbd' in node.get('classes', []):
            if node.astext().strip() == '':
                empty_kbd_count += 1
            else:
                non_empty_texts.append(node.astext())
    
    return {
        'empty_kbd_count': empty_kbd_count,
        'non_empty_texts': non_empty_texts
    }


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
