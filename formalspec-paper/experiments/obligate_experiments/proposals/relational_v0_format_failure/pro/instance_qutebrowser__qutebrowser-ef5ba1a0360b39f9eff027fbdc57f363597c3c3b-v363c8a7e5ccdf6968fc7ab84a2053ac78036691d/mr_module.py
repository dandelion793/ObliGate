RELATIONS = {}

def probe_mr1_locale_override_resolution():
    # The change request explicitly defines behavior under specific conditions:
    # - Only active when config.val.qt.workarounds.locale is enabled
    # - Only on Linux with QtWebEngine exactly 5.15.3
    # - Only when locales directory is available
    # - Original .pak present → no override
    # - Original .pak missing → fallback logic applies, then en-US if fallback .pak missing
    #
    # However, the request does NOT state any metamorphic relation between two executions.
    # It specifies expected behavior for a single input (locale_name, webengine_version, config, OS),
    # but never compares two different inputs or states invariants like "A and B should give same result",
    # "order doesn't matter", "double application equals single", etc.
    #
    # All requirements are about functional correctness for a given input, not relational properties
    # across inputs. No sentence in the request states or implies a relation between two executions.
    #
    # Therefore, no metamorphic relation is supported by the text.
    return {"applicable": False, "holds": []}

def probe_mr2_locale_override_resolution():
    return {"applicable": False, "holds": []}

def probe_mr3_locale_override_resolution():
    return {"applicable": False, "holds": []}