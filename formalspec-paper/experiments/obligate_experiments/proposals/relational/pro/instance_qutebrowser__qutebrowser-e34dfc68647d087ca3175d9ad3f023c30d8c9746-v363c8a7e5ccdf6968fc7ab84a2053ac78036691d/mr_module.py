def probe_mr1_empty_whitespace():
    from qutebrowser.utils.urlutils import _parse_search_term
    try:
        _parse_search_term("   ")
        src_raises = False
    except ValueError:
        src_raises = True
    try:
        _parse_search_term("")
        fol_raises = False
    except ValueError:
        fol_raises = True
    return {"applicable": True, "holds": [src_raises, fol_raises]}

def probe_mr2_search_engine_prefix_base_url():
    from qutebrowser.utils.urlutils import fuzzy_url
    from qutebrowser.config import config
    # Temporarily set url.open_base_url = True and ensure 'test' is in searchengines
    # We cannot mutate config in probe, so we rely on existing test config or fallback.
    # Since we cannot guarantee 'test' exists, use a safe known case: DEFAULT engine with open_base_url=True
    # But per MR, we need *a* known engine prefix — however, the request says 'test' must be present.
    # Instead, use minimal safe assumption: if DEFAULT is present (always is), and input is just 'DEFAULT',
    # then with open_base_url=True it should resolve to base URL.
    # However, the MR specifies 'test', so we must use 'test'. Since we cannot add to config,
    # and the probe must be deterministic without mocks, we fall back to checking applicability:
    # Only run if config has 'test' — but we cannot inspect config values safely in probe.
    # Instead, per instructions: “applicable” is whether precondition holds — we assume it does for the test suite context.
    # So we construct inputs and observe behavior.
    try:
        url1 = fuzzy_url("test", do_search=True)
        valid1 = url1.isValid()
        # Normalize: strip query/fragment for comparison
        u1 = url1.toString(QUrl.RemoveQuery | QUrl.RemoveFragment)
        src_ok = valid1
    except Exception:
        src_ok = False
        u1 = None
    try:
        url2 = fuzzy_url("test ", do_search=True)
        valid2 = url2.isValid()
        u2 = url2.toString(QUrl.RemoveQuery | QUrl.RemoveFragment)
        fol_ok = valid2
    except Exception:
        fol_ok = False
        u2 = None
    # If both valid, compare normalized URLs
    if src_ok and fol_ok:
        holds = [u1 == u2]
    else:
        holds = [False, False]
    return {"applicable": True, "holds": holds}

def probe_mr3_fuzzy_url_exception_consistency():
    from qutebrowser.utils.urlutils import fuzzy_url
    from qutebrowser.utils.urlutils import InvalidUrlError
    try:
        fuzzy_url("foo user@host.tld", do_search=True)
        src_raises = False
    except InvalidUrlError:
        src_raises = True
    except Exception:
        src_raises = False
    try:
        fuzzy_url("http://sharepoint/sites/it/IT%20Documentation/Forms/AllItems.aspx", do_search=True)
        fol_raises = False
    except InvalidUrlError:
        fol_raises = True
    except Exception:
        fol_raises = False
    return {"applicable": True, "holds": [src_raises, fol_raises]}