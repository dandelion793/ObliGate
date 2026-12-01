



def probe_efcs_s0_r1_rho_subscript_3():
    """O03 [A vs B vs C vs D]: Different implementations may handle rho_3 differently, but also need to test Greek letters with subscripts that have *numeric* subscripts vs *Unicode subscript digits*, and cases where the base name is not in greek_unicode mapping but has Unicode Greek characters"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    # The key insight: patches B, C, D modify the regex in conventions.py that splits super/sub scripts,
    # which affects how symbols like 'rho_3' are parsed before reaching pretty_symbol.
    # However, the current probe uses 'rho_3' — which all patches handle identically because:
    # - 'rho' is not a Greek letter name in the greek_unicode mapping (it's 'rho' vs 'ρ'), so Patch A's Greek logic doesn't trigger
    # - The regex changes in B/C/D all aim to match Unicode letters (including Greek), but 'rho_3' starts with ASCII 'r', so they behave identically
    
    # To differentiate:
    # - Patch A adds Greek-aware subscript handling in pretty_symbology.py, but only triggers for *Greek letter names* like 'alpha', 'beta', 'rho' — wait, 'rho' *is* in greek_unicode!
    #   Let's verify: yes, 'rho' maps to 'ρ'. So 'rho_3' should trigger Patch A's new logic.
    #   But why did all return same result? Because the probe calls `pretty_symbol('rho_3', False)` — the `False` means "no sub/sup parsing", bypassing conventions.split_super_sub entirely.
    #   So we must call something that *does* use the regex in conventions.py — i.e., go through the full pretty printer path that invokes split_super_sub.
    
    # Instead, use a symbol that:
    # 1. Contains a *Unicode Greek character* (not ASCII 'rho') — e.g., 'ρ_3' — so that Patch B/C/D's broader regex matters for matching the base part
    # 2. Has a subscript that is a digit — but crucially, test both ASCII '3' and Unicode subscript '₃' to see if patches handle composition differently
    # 3. Also test a case where the base is a Greek letter name *not* in greek_unicode (e.g., 'pho' — typo) to trigger fallback paths
    
    # However, the probe must use only public, stable entry points.
    # The most direct way is to use `PrettyPrinter.doprint()` on a Symbol, which goes through full printing pipeline including split_super_sub.
    
    from sympy import Symbol
    
    # Create symbols that will exercise different code paths:
    # - 'ρ_3': Unicode rho + underscore + ASCII digit → relies on conventions.split_super_sub to detect 'ρ' as letter (B/C/D extend regex to match Greek chars)
    # - 'ρ₃': Unicode rho + Unicode subscript three → should be handled as single char, but may expose differences in fallback behavior
    # - 'α_0': alpha (which *is* in greek_unicode) with ASCII zero → Patch A's new logic should apply; others rely on old regex which doesn't match 'α'
    
    # But note: the original problem shows 't₀' (t + Unicode subscript zero) working, but 'ω0' (omega + ASCII zero) failing.
    # So the issue is mixing Unicode subscripts with ASCII base vs ASCII subscripts with Greek base.
    
    # Critical: Patch B/C/D change the regex that identifies the "base" part before underscore/digit.
    # Old regex: r'^([a-zA-Z]+)([0-9]+)$' — only ASCII letters
    # Patch B: r'^([a-zA-Z\u0370-\u03ff\u1f00-\u1fff]+)([0-9]+)$' — explicit Greek blocks
    # Patch C: r'^([^\W\d_]+)(\d+)$' with re.U — \W is Unicode-aware, so [^\W\d_] means "word char except digit/underscore"
    # Patch D: r'^([^\W\d_]+)([0-9]+)$' — same without re.U, so may behave differently in some Python versions
    
    # To distinguish, use a symbol name containing a Greek letter *followed by an ASCII digit*, e.g., 'α0', 'β1', etc.
    # Why? Because split_super_sub is called on the string 'α0', and the regex tries to match base+digits.
    # - Old regex: fails → returns (None, None) or ('α0', None)
    # - Patch B: matches 'α' as base, '0' as digit → ('α', '0')
    # - Patch C: with re.U, [^\W\d_] matches 'α' → ('α', '0')
    # - Patch D: without re.U, [^\W\d_] may *not* match 'α' in some environments → ('α0', None)
    
    # So let's use 'α0' (alpha followed by ASCII zero) — this will be parsed by split_super_sub in the printing pipeline.
    
    # Construct symbol and print it
    s = Symbol('α0')
    printer = PrettyPrinter({"use_unicode": True})
    result = printer.doprint(s)
    
    return result

def probe_efcs_s1_r1_latin_subscript():
    """O02: pretty_symbol should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    # Test Greek letter with subscript: 'omega_0' vs 'w_0' — the issue is about Greek letters like ω vs w
    # The change request shows bad output uses 'ω0' (omega followed by ASCII 0) instead of 'ω₀' (omega with subscript zero)
    # So test both a Greek letter name ('omega') and its unicode equivalent ('ω'), with subscript
    # Also test mixed cases that would trigger different code paths in the patches:
    # - Patch A modifies Greek handling in pretty_symbology.py with complex greek_name matching
    # - Patches B/C/D modify the _name_with_digits_p regex in conventions.py, affecting how split_super_sub parses names
    # The original probe only tested 't_0' which is Latin and doesn't trigger Greek logic or the regex changes deeply
    # To differentiate, test 'omega_0' which should become 'ω₀' (unicode subscript) not 'ω0' (ASCII 0)
    # Also test 'w_0' (Latin w) vs 'omega_0' (Greek name) to see if patches handle naming vs unicode differently
    # And test 'alpha_0' to cover another Greek letter
    result = pretty_symbol('omega_0', False)
    return result

def probe_efcs_s1_r2_latin_subscript():
    """O02: pretty_symbol should preserve existing behavior for Latin letters with subscripts (e.g., 't₀' should continue to work)"""
    from sympy.printing.pretty.pretty_symbology import pretty_symbol
    from sympy.printing.pretty.pretty import PrettyPrinter
    
    printer = PrettyPrinter({"use_unicode": True})
    # The key insight is that the patches differ in how they handle:
    # - Patch A: Greek name matching logic (e.g., 'omega', 'alpha') with subscript parsing, including fallbacks and ordering
    # - Patches B/C/D: regex changes in _name_with_digits_p affect split_super_sub, which is used by pretty_symbol for parsing names like 't0', 'omega0', 'α0'
    # The original probe used 'omega_0' which works the same across all patches because underscore triggers different parsing path.
    # To differentiate, we need inputs that trigger the regex-based split_super_sub (which uses _name_with_digits_p) rather than underscore parsing.
    # Also, test cases that expose differences in Greek name recognition boundaries:
    # - 'omega0': no underscore, so relies on _name_with_digits_p regex to split into ('omega','0') then apply subscript mapping
    # - 'alpha0': same, but different Greek name length (5 vs 5 chars, but ordering matters in Patch A's sorted(greek_unicode.keys(), key=len, reverse=True))
    # - 'w0': Latin letter, should not trigger Greek logic, but regex changes may affect whether 'w0' is split as ('w','0') or not
    # - 'ω0': unicode omega followed by ASCII 0 — this should NOT become ω₀ unless the system handles combining, but the issue shows it incorrectly stays ω0
    # - 't0': baseline Latin case — all patches should handle this, but Patch A's new Greek logic might accidentally interfere with non-Greek names
    # Crucially, Patch A has complex logic that checks greek_name prefixes in sorted order by length (reverse), so 'omegax0' vs 'omega0' vs 'alphax0' may behave differently
    # Also, Patch B adds Greek Unicode ranges to regex, Patch C uses re.U with [^\W\d_]+, Patch D uses [^\W\d_]+ without re.U — these will differ on non-ASCII identifiers
    
    # Test 'omega0' (no underscore) — triggers split_super_sub and _name_with_digits_p regex
    # This will reveal differences in regex capability (B/C/D) and Greek name matching (A)
    # Also test 'α0' (unicode alpha + ASCII 0) — tests whether regex matches Greek unicode chars
    # And test 'omegax0' — longer than 'omega', so Patch A's longest-prefix match won't match 'omega' if 'omegax' isn't a Greek name, exposing fallback behavior
    
    # First, try 'omega0' — should ideally produce ω₀ but may produce ω0 or fail depending on patch
    result_omega0 = pretty_symbol('omega0', False)
    
    # Then 'α0' — unicode alpha + ASCII 0; Patch B explicitly adds Greek ranges to regex, while C/D use \W which may or may not include Greek depending on re.U and Python version
    result_alpha0 = pretty_symbol('α0', False)
    
    # Then 'omegax0' — not a Greek name, so should fall back to Latin handling or fail; Patch A's loop breaks after first match attempt and may not handle this
    result_omegax0 = pretty_symbol('omegax0', False)
    
    # Then 't0' — baseline Latin; all should work, but Patch A's new code might have side effects on non-Greek names
    result_t0 = pretty_symbol('t0', False)
    
    # Return a tuple so differences in any component are observable
    return (result_omega0, result_alpha0, result_omegax0, result_t0)

def probe_efcs_s2_r1_alpha_with_digits_no_underscore():
    """O05 [B vs C vs D]: How different regex patterns handle alpha followed by digits without underscore"""
    from sympy.printing.conventions import split_super_sub
    
    # The patches modify _name_with_digits_p regex in conventions.py
    # which is used by split_super_sub to parse symbol names
    # To distinguish the regex behaviors, we need inputs that:
    # - Contain Greek letters (U+0370–U+03FF, U+1F00–U+1FFF) followed by digits
    # - Contain other Unicode letters (e.g., Latin accented) followed by digits
    # - Contain mixed cases where the regex differences matter (like \u1f00 alpha + '0')
    # Patch B adds Greek ranges explicitly: [\u0370-\u03ff\u1f00-\u1fff]
    # Patch C uses [^\W\d_] with re.U flag - matches any Unicode letter except digits/underscore
    # Patch D uses [^\W\d_] without re.U flag - in Python 3, this is Unicode-aware by default but behavior differs on edge cases
    # The key difference appears when testing Greek letters specifically, since Patch B explicitly targets them
    # while C and D use broader Unicode letter matching. However, all should handle 'alpha0' the same.
    # To distinguish, we need a string that contains a Greek letter name that is NOT in the basic ASCII range
    # but might be handled differently by the regexes - e.g., 'α0' (actual Greek alpha character, not 'alpha')
    # But split_super_sub operates on symbol *names*, not rendered characters.
    # Looking at the function signature and usage, split_super_sub takes a string like 't0' or 'omega0'
    # and splits it into base, superscript, subscript.
    # The regex _name_with_digits_p is used to match the pattern "letters followed by digits"
    # So we need inputs where the regex would match or not match differently.
    # Patch B explicitly adds Greek letter ranges, so 'omega0' should match as ('omega','0') 
    # but 'ω0' (actual omega character) might not be matched by B's regex since it only handles names, not characters.
    # Wait - the problem is about pprint unicode formatting of subscripts on Greek *letters*, 
    # and the example shows 't₀⋅w₀' vs 't₀⋅ω0' - so 'w₀' is good (subscript 0 on w) but 'ω0' is bad (omega followed by plain 0).
    # The issue is that 'omega0' should be rendered as 'ω₀' (omega with subscript 0), not 'ω0'.
    # So the regex needs to recognize 'omega' as a Greek letter name and handle the trailing digits as subscript.
    # Therefore, test inputs should be Greek letter *names* followed by digits: 'omega0', 'alpha0', 'beta1', etc.
    # But the current probe uses 'alpha0' which all patches handle the same.
    # To distinguish, try a Greek name that might be ambiguous: 'phi0', 'psi0', or 'theta0'
    # However, the real distinction is in how the regex handles Unicode letter ranges.
    # Patch B explicitly adds Greek Unicode ranges to the regex pattern for matching letter prefixes.
    # Patches C and D use [^\W\d_] which in Python 3 should match Greek letters too.
    # But let's test with an actual Greek letter name that might not be in the Greek Unicode block but is still a letter
    # Or test with a non-Greek Unicode letter like 'café1' - but the regex is for symbol names, which typically don't have accents.
    # Looking more carefully: the original regex is ^([a-zA-Z]+)([0-9]+)$
    # Patch B extends it to include Greek letter ranges in the first group
    # Patch C uses [^\W\d_] with re.U - this matches any Unicode letter
    # Patch D uses [^\W\d_] without re.U - in Python 3, this is still Unicode-aware for str
    # The critical difference is that Patch B only adds Greek, while C and D add ALL Unicode letters.
    # So to distinguish B from C/D, we need a non-Greek Unicode letter followed by digits, e.g., 'café0' or 'naïve1'
    # But symbol names typically don't contain accents. Instead, try a Cyrillic letter name: 'ф0' won't work because it's not a name.
    # The function split_super_sub is called on symbol names like 'omega0', 'Gamma1', etc.
    # So let's try 'Gamma0' - Gamma is a Greek letter name, should be handled by all.
    # What about 'aleph0'? Aleph is Hebrew, not Greek. Patch B won't match it, but C/D might.
    # Yes! 'aleph0' contains Hebrew letter 'aleph' which is not in Greek Unicode ranges, so:
    # - Patch B: regex only matches ASCII letters + Greek letters, so 'aleph0' won't match (aleph not in Greek ranges)
    # - Patch C/D: [^\W\d_] matches any Unicode letter, so 'aleph0' should match as ('aleph','0')
    # But does 'aleph' appear in the greek_unicode mapping? Probably not, but the regex is just for splitting.
    # The point is the regex behavior in split_super_sub determines whether the digit part is extracted as subscript.
    # So if the regex doesn't match 'aleph0', then split_super_sub won't identify '0' as a subscript candidate.
    # Therefore, test 'aleph0' - Patch B will not split it (returns (base, sup, sub) = ('aleph0', '', '')), 
    # while C/D will split it as ('aleph', '', '0') or similar.
    # Let's check the split_super_sub function signature - it returns (base, sup, sub)
    # So we can call it and see what it returns for 'aleph0'
    # Also test 'omega0' to ensure baseline works, and 'alpha0' as before.
    # But the probe must return a plain value that differs between patches.
    # Since the current probe calls pretty_symbol('alpha0'), which goes through different code paths,
    # and all return the same, we need to call split_super_sub directly with inputs that exercise the regex differences.
    # The patches are in conventions.py, and split_super_sub is the function that uses _name_with_digits_p.
    # So call split_super_sub('aleph0') and see if it returns ('aleph', '', '0') vs ('aleph0', '', '')
    # Also test 'omega0' to confirm it works for all, and 'α0' (actual alpha char) might not be relevant since names are ASCII.
    # The problem statement shows 't₀⋅w₀' vs 't₀⋅ω0', so 'w₀' means 'w' with subscript 0, but 'ω0' means omega followed by plain 0.
    # So 'w0' should become 'w₀', and 'omega0' should become 'ω₀'. 
    # Therefore, the symbol name 'omega0' must be split to extract the '0' as subscript.
    # So for 'omega0', all patches should split it.
    # For 'aleph0', only C/D should split it, B should not.
    # Let's use 'aleph0' as input to split_super_sub.
    result = split_super_sub('aleph0')
    return result

def probe_efcs_s2_r2_alpha_with_digits_no_underscore():
    """O05 [B vs C vs D]: How different regex patterns handle Greek letter names with subscript digits vs non-Greek Unicode letter names; use 'omega0' and 'aleph0' but crucially test 'α0' (actual Greek alpha character) which bypasses name-based matching and hits the unicode mapping logic in pretty_symbology that Patch A modifies — however, since Patch A's changes are in pretty_symbology.py and the others are in conventions.py, we need an input that flows through BOTH paths: a symbol name that contains a Greek letter *character* (not name) followed by digits, e.g., 'ω0', because the original bug shows 'ω0' (bad) vs 'w₀' (good), meaning the renderer must handle 'ω0' as candidate for subscript conversion. Patch A adds Greek-character-aware subscript handling in pretty_list, while B/C/D only affect name splitting. So test 'ω0' — it should be processed by pretty_list's new Greek-character branch in Patch A, but the regex patches B/C/D don't affect 'ω0' since it's not a name like 'omega0'. But all current probes use ASCII names. To force divergence: use 'ω0' as input to the pretty printer — it will trigger Patch A's new Greek-character subscript logic (which tries to decompose ω + '0' using mapping), while B/C/D have no effect on this path. However, the probe must call the same function as before — split_super_sub — but 'ω0' won't match any of the regexes since it starts with a non-ASCII letter and the original regex is ASCII-only; so 'ω0' gives ('ω0','','') for all. Instead, use a string that contains a Greek letter name *and* a subscript digit *and* a non-Greek Unicode letter name *in the same symbol*, e.g., 'omega0alpha0' — but split_super_sub only handles simple patterns. The key insight: Patch A's diff modifies `pretty_list` in `pretty_symbology.py` and introduces logic that checks `s.startswith(greek_name)` where `greek_name` keys are ASCII strings like 'omega', 'alpha'. So it expects symbol names, not characters. Therefore, to trigger Patch A's new branch, we need a string like 'omega0' — but all patches already handle that. Wait — look at Patch A's added code: it iterates `for greek_name in sorted(greek_unicode.keys(), key=len, reverse=True):` and checks `if s.startswith(greek_name)`. So for s='omega0', it matches 'omega' and then processes '0'. But for s='ome0', it would not match 'omega', but might match 'ome'? No, 'ome' isn't a greek_name. The greek_unicode keys are full names: 'alpha', 'beta', 'gamma', ..., 'omega'. So 'omega0' matches. But what about 'omega₁'? That has a subscript digit character, not ASCII '1'. The original bug shows subscript zero '₀' (U+2080), not '0'. The bad case is 'ω0' (omega + ASCII zero), good case is 'w₀' (w + subscript zero). So the system should convert 'omega0' → 'ω₀', i.e., replace ASCII digits with subscript digits when attached to Greek names. Therefore, the critical test is not the regex alone, but whether the pretty printer converts 'omega0' into a string containing subscript digits. So call `pretty_symbol('omega0')` and check if the output contains U+2080 (subscript 0) or ASCII '0'. But the probe currently uses `split_super_sub`, not `pretty_symbol`. Since the execution feedback says "changed lines reached: none" for all patches when calling `split_super_sub('aleph0')`, it means that call does not execute the modified regex — perhaps because the regex is used elsewhere, or the function doesn't exercise the exact pattern. Looking again: the regex `_name_with_digits_p` is used inside `split_super_sub`, and the function is called with 'aleph0'. But all patches return the same — meaning either the regex is not the bottleneck, or 'aleph0' matches all variants. Let's examine the regex differences more carefully:
- Patch B: `r'^([a-zA-Z\u0370-\u03ff\u1f00-\u1fff]+)([0-9]+)$'` — explicitly adds Greek Unicode blocks
- Patch C: `r'^([^\W\d_]+)(\d+)$', re.U` — `[^\W\d_]` means "not a non-alnum, not a digit, not underscore" = Unicode letter, with re.U flag (redundant in Py3 but explicit)
- Patch D: `r'^([^\W\d_]+)([0-9]+)$'` — same character class, no re.U flag
In Python 3, `[^\W\d_]` is Unicode-aware by default for `str`, so C and D should behave identically. But B is narrower — only ASCII + Greek. So to distinguish B from C/D, we need a Unicode letter outside Greek blocks, e.g., Cyrillic 'ф' (U+0444) or Hebrew 'א' (U+05D0). But symbol names are typically ASCII. However, the regex is applied to arbitrary strings passed to `split_super_sub`. So test 'א0' (Hebrew aleph + '0'). In Python, `'א0'` is a string. Patch B's regex does not include Hebrew ranges, so it won't match — returns `('א0', '', '')`. Patches C and D use `[^\W\d_]` which matches Hebrew letters, so they return `('א', '', '0')`. But does `'א0'` actually match `[^\W\d_]`? Yes — Hebrew letters are `\w` in Unicode mode. So try `'א0'`. However, the execution feedback showed `'aleph0'` matched for all — because 'aleph' is ASCII letters, so all regexes match it. So we need a non-ASCII, non-Greek letter. Use `'ф0'` (Cyrillic 'ef'). 'ф' is U+0444, not in Greek ranges, so Patch B fails, C/D succeed. But let's verify: in Python, `re.match(r'^([^\W\d_]+)([0-9]+)$', 'ф0')` should match for C/D, not for B. So change input from `'aleph0'` to `'ф0'`. Also, ensure we're testing the exact same call — `split_super_sub('ф0')`. This will reach the modified regex in all patches, and produce different results: B returns `('ф0', '', '')`, C/D return `('ф', '', '0')`. But the execution feedback said "changed lines reached: none" for `'aleph0'` — maybe the function doesn't execute the regex for that input? Or perhaps the regex is compiled once and cached, but the behavior is still different. Try `'ф0'` — it's short, valid, and forces the Unicode letter test. Also, add a second test to confirm baseline: `'a0'` should work for all. But the probe must return one value. So return `split_super_sub('ф0')`."""
    from sympy.printing.conventions import split_super_sub
    return split_super_sub('ф0')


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
