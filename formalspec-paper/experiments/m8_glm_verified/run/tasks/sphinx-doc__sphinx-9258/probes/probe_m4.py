"""Behaviour probes for union types pipe separator support."""

import types


def _node_info(node):
    """Extract observable info from a docutils/Sphinx node."""
    info = {'class': type(node).__name__}
    try:
        info['astext'] = node.astext()
    except Exception:
        pass
    if hasattr(node, '__getitem__') and not isinstance(node, str):
        for key in ('reftarget', 'reftype', 'refdomain'):
            try:
                val = node[key]
                if val is not None:
                    info[key] = val
            except (KeyError, TypeError):
                pass
    return info


def _nodes_info(node_list):
    """Extract observable info from a list of nodes."""
    return [_node_info(n) for n in node_list]


def _make_env():
    """Create a minimal BuildEnvironment-like object for testing."""
    return types.SimpleNamespace(
        config=types.SimpleNamespace(python_use_unqualified_type_names=False),
        ref_context={'py:module': None, 'py:class': None},
        get_domain=lambda name: types.SimpleNamespace(
            process_field_xref=lambda x: None
        ),
    )


def _extract_xref_targets(node, depth=0):
    """Recursively extract pending_xref reftarget values from a node tree."""
    targets = []
    if depth > 20:
        return targets
    if hasattr(node, '__getitem__') and not isinstance(node, str):
        try:
            reftarget = node.get('reftarget')
            if reftarget is not None:
                targets.append(reftarget)
        except Exception:
            pass
    if hasattr(node, 'children'):
        for child in node.children:
            targets.extend(_extract_xref_targets(child, depth + 1))
    return targets


def probe_01_single_type_xrefs():
    """O05: Single type without pipe produces one xref node in Field.make_xrefs."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'bytes')
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_02_pipe_two_types_xrefs():
    """O01/O02: Pipe-separated types produce separate xref nodes in Field.make_xrefs."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'bytes | str')
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_03_pipe_separator_rendering():
    """O03: The pipe separator between union members is rendered as a Text node with ' | '."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'bytes | str')
    separators = []
    for n in result:
        info = _node_info(n)
        if 'reftarget' not in info:
            separators.append(info)
    return {
        'total_count': len(result),
        'separator_count': len(separators),
        'separators': separators,
    }


def probe_04_no_spaces_pipe():
    """O04: 'bytes|str' without spaces around pipe is stripped and produces correct xrefs."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'bytes|str')
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_05_extra_spaces_pipe():
    """O04: '  bytes  |  str  ' with extra whitespace is stripped and produces correct xrefs."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xrefs('class', 'py', '  bytes  |  str  ')
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_06_three_types_pipe():
    """O01: Three pipe-separated types produce three xref nodes with two separators."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'int | bytes | str')
    xref_targets = [
        n.get('reftarget') for n in result
        if hasattr(n, 'get') and not isinstance(n, str)
        and n.get('reftarget') is not None
    ]
    return {'count': len(result), 'xref_targets': xref_targets}


def probe_07_typed_field_single_type():
    """O06: TypedField.make_field with a single type (no pipe) works correctly."""
    from docutils import nodes
    from sphinx.util.docfields import TypedField
    tf = TypedField('parameter', typenames=('type',), typerolename='class',
                    rolename='param', label='Parameters')
    types_dict = {'text': [nodes.Text('bytes')]}
    items = (('text', [nodes.Text('a description')]),)
    field = tf.make_field(types_dict, 'py', items, env=None)
    return {'xref_targets': _extract_xref_targets(field), 'field_text': field.astext()}


def probe_08_typed_field_pipe_type():
    """O06: TypedField.make_field with pipe-separated type string works correctly."""
    from docutils import nodes
    from sphinx.util.docfields import TypedField
    tf = TypedField('parameter', typenames=('type',), typerolename='class',
                    rolename='param', label='Parameters')
    types_dict = {'text': [nodes.Text('bytes | str')]}
    items = (('text', [nodes.Text('a description')]),)
    field = tf.make_field(types_dict, 'py', items, env=None)
    return {'xref_targets': _extract_xref_targets(field), 'field_text': field.astext()}


def probe_09_field_no_rolename():
    """PRESERVE: Field.make_xrefs with no rolename returns inner node, not pending_xref."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename=None)
    result = field.make_xrefs(None, 'py', 'bytes')
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_10_make_xref_unchanged():
    """PRESERVE: Field.make_xref still creates a single pending_xref for a simple target."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    result = field.make_xref('class', 'py', 'bytes')
    return _node_info(result)


def probe_11_parse_annotation_simple():
    """O07/PRESERVE: _parse_annotation with simple type 'int' produces expected nodes."""
    from sphinx.domains.python import _parse_annotation
    env = _make_env()
    result = _parse_annotation('int', env)
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_12_parse_annotation_pipe():
    """O07/PRESERVE: _parse_annotation with 'int | str' uses ast.BinOp/BitOr parsing unchanged."""
    from sphinx.domains.python import _parse_annotation
    env = _make_env()
    result = _parse_annotation('int | str', env)
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_13_pyfield_make_xrefs_single():
    """PRESERVE: PyField.make_xrefs with a single type produces one xref."""
    from sphinx.domains.python import PyField
    env = _make_env()
    field = PyField('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'bytes', env=env)
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_14_pyfield_make_xrefs_pipe():
    """O02: PyField.make_xrefs with pipe-separated types produces separate xrefs."""
    from sphinx.domains.python import PyField
    env = _make_env()
    field = PyField('test', rolename='class')
    result = field.make_xrefs('class', 'py', 'bytes | str', env=env)
    xref_targets = [
        n.get('reftarget') for n in result
        if hasattr(n, 'get') and not isinstance(n, str)
        and n.get('reftarget') is not None
    ]
    return {'count': len(result), 'xref_targets': xref_targets, 'nodes': _nodes_info(result)}


def probe_15_edge_cases_pipe():
    """O01: Edge cases for pipe splitting - pipe only, trailing pipe, leading pipe."""
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    results = {}
    for label, target in [('pipe_only', '|'), ('trailing', 'bytes |'), ('leading', '| str')]:
        result = field.make_xrefs('class', 'py', target)
        results[label] = {'count': len(result), 'nodes': _nodes_info(result)}
    return results


def probe_16_grouped_field_make_field():
    """PRESERVE: GroupedField.make_field works correctly (unchanged by pipe support)."""
    from docutils import nodes
    from sphinx.util.docfields import GroupedField
    gf = GroupedField('exceptions', label='Raises', rolename='exc')
    items = (('ValueError', [nodes.Text('when bad')]),)
    field = gf.make_field({}, 'py', items, env=None)
    return {'field_text': field.astext(), 'xref_targets': _extract_xref_targets(field)}


def probe_17_make_xrefs_with_contnode():
    """O01: Field.make_xrefs with pipe target and contnode parameter handles splitting."""
    from docutils import nodes
    from sphinx.util.docfields import Field
    field = Field('test', rolename='class')
    contnode = nodes.Text('bytes | str')
    result = field.make_xrefs('class', 'py', 'bytes | str', contnode=contnode)
    return {'count': len(result), 'nodes': _nodes_info(result)}


def probe_18_parse_annotation_subscript():
    """O07/PRESERVE: _parse_annotation with subscript type 'List[int]' works unchanged."""
    from sphinx.domains.python import _parse_annotation
    env = _make_env()
    result = _parse_annotation('List[int]', env)
    return {'count': len(result), 'nodes': _nodes_info(result)}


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
