def probe_mr1_version_guard():
    import qutebrowser.browser.webengine.webview as webview
    from qutebrowser.qt import qtutils
    
    # Determine if current Qt version is outside the target window: ≤6.2.2 or ≥6.7.0
    # We cannot *change* Qt version, but we can test behavior *as if* version were outside.
    # However, per instructions: no mocks, no private names, no source inspection.
    # So we rely on actual runtime Qt version — but the relation only applies conditionally.
    # Thus: applicability = True iff qtutils.version_check("6.7.0") is True OR qtutils.version_check("6.2.3") is False
    # Note: version_check("6.2.3") returns True if Qt >= 6.2.3; so NOT version_check("6.2.3") means < 6.2.3 → ≤6.2.2
    # And version_check("6.7.0") means ≥6.7.0
    qt_ge_670 = qtutils.version_check("6.7.0")
    qt_lt_623 = not qtutils.version_check("6.2.3")
    applicable = qt_ge_670 or qt_lt_623
    
    if not applicable:
        return {"applicable": False, "holds": []}
    
    # Test two inputs
    inp1 = ['text/plain', '.pdf']
    inp2 = ['image/png', '.jpg']
    
    try:
        out1 = webview.extra_suffixes_workaround(inp1)
        out2 = webview.extra_suffixes_workaround(inp2)
        holds = [len(out1) == 0, len(out2) == 0]
    except Exception:
        # If function doesn't exist yet (e.g., old impl), it may be missing or static — but per CR, it *must* exist
        # So assume implementation exists; if not, let exception propagate (per instructions: don't catch)
        raise
    
    return {"applicable": True, "holds": holds}


def probe_mr2_deduplication():
    import qutebrowser.browser.webengine.webview as webview
    from qutebrowser.qt import qtutils
    
    # Precondition: input contains MIME type + pre-existing suffix that mimetypes would derive from it
    # e.g., 'text/plain' → '.txt' is in mimetypes.types_map, so ['text/plain', '.txt'] satisfies precondition
    # Check if mimetypes actually maps text/plain to .txt
    import mimetypes
    txt_exts = mimetypes.guess_all_extensions('text/plain')
    has_txt = '.txt' in txt_exts
    
    # Also check image/png → .png
    png_exts = mimetypes.guess_all_extensions('image/png')
    has_png = '.png' in png_exts
    
    # Use first valid pair
    if has_txt:
        inp1 = ['text/plain', '.txt']
    else:
        # fallback: use any known MIME→ext mapping; 'application/pdf' → '.pdf' is standard
        inp1 = ['application/pdf', '.pdf']
    
    if has_png:
        inp2 = ['image/png', '.png']
    else:
        inp2 = ['application/json', '.json']
    
    # Applicability: we require at least one MIME and one overlapping suffix — always true for these inputs
    applicable = True
    
    try:
        out1 = webview.extra_suffixes_workaround(inp1)
        out2 = webview.extra_suffixes_workaround(inp2)
        # Check: no returned suffix is in original input
        holds = [
            all(s not in inp1 for s in out1),
            all(s not in inp2 for s in out2)
        ]
    except Exception:
        raise
    
    return {"applicable": applicable, "holds": holds}


def probe_mr3_wildcard_expansion():
    import qutebrowser.browser.webengine.webview as webview
    import mimetypes
    
    # Precondition: input contains wildcard MIME like 'text/*'
    # We know 'text/*' is a valid wildcard and expands to many suffixes (e.g., '.txt', '.html', etc.)
    inp1 = ['text/*']
    inp2 = ['image/*']
    
    # Applicability: always true — inputs satisfy precondition
    applicable = True
    
    try:
        out1 = webview.extra_suffixes_workaround(inp1)
        out2 = webview.extra_suffixes_workaround(inp2)
        # Assertion: non-empty and all start with '.'
        holds = [
            len(out1) > 0 and all(s.startswith('.') for s in out1),
            len(out2) > 0 and all(s.startswith('.') for s in out2)
        ]
    except Exception:
        raise
    
    return {"applicable": applicable, "holds": holds}