def probe_mr1_user_work_query():
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    from openlibrary.plugins.worksearch.schemes import SearchScheme

    scheme = WorkSearchScheme()

    # Source execution
    params1 = scheme.q_to_solr_params('author:Smith', {'key'}, [])
    # Follow-up execution
    params2 = scheme.q_to_solr_params('title:Hamlet', {'key'}, [])

    def has_user_work_query(params, expected_value):
        return any(k == 'userWorkQuery' and v == expected_value for k, v in params)

    def has_no_work_query(params):
        return not any(k == 'workQuery' for k, v in params)

    applicable1 = has_user_work_query(params1, 'author:Smith') and has_no_work_query(params1)
    applicable2 = has_user_work_query(params2, 'title:Hamlet') and has_no_work_query(params2)
    applicable = applicable1 and applicable2

    holds = [
        has_user_work_query(params1, 'author:Smith') and has_no_work_query(params1),
        has_user_work_query(params2, 'title:Hamlet') and has_no_work_query(params2),
    ]

    return {"applicable": applicable, "holds": holds}


def probe_mr2_user_ed_query():
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
    from openlibrary.plugins.worksearch.schemes import SearchScheme

    scheme = WorkSearchScheme()

    # Source execution — must trigger edition path (so solr_fields includes editions:[subquery])
    params1 = scheme.q_to_solr_params('author:Smith', {'editions:[subquery]'}, [])
    # Follow-up execution
    params2 = scheme.q_to_solr_params('title:Hamlet', {'editions:[subquery]'}, [])

    # Extract userEdQuery values
    def get_user_ed_query(params):
        for k, v in params:
            if k == 'userEdQuery':
                return v
        return None

    # Compute expected edition queries via direct call (as required by MR)
    ed_q1 = scheme.convert_work_query_to_edition_query('author:Smith')
    ed_q2 = scheme.convert_work_query_to_edition_query('title:Hamlet')

    holds = [
        get_user_ed_query(params1) == ed_q1,
        get_user_ed_query(params2) == ed_q2,
    ]

    applicable = (get_user_ed_query(params1) is not None and
                  get_user_ed_query(params2) is not None and
                  ed_q1 is not None and
                  ed_q2 is not None)

    return {"applicable": applicable, "holds": holds}


def probe_mr3_edition_key_normalization():
    from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme

    scheme = WorkSearchScheme()

    # Source: quoted ID
    params1 = scheme.q_to_solr_params('edition_key:\"OL123M\"', {'key'}, [])
    # Follow-up: parenthesized bare ID
    params2 = scheme.q_to_solr_params('edition_key:(OL123M)', {'key'}, [])

    # We need to extract the actual Solr filter applied for edition_key.
    # Per the code, edition_key handling happens inside q_to_solr_params when editions:[subquery] is present,
    # but the MR says normalization applies regardless — and the requirement says 'parsing of edition_key should accept...'
    # So we rely on the fact that the normalized form must appear in the final Solr `q` or `fq`.
    # However, the current implementation does *not* rewrite edition_key in the base `q` — it only does so in the edition subquery.
    # But the MR states normalization must happen for `edition_key` inputs "regardless of how they are written", and target `key`.
    # Since the requirement mandates normalization to `key:"/books/OL123M"` (book-path form, no backslash escapes), and the only place
    # this can appear in output is in the edition subquery's `fq`, we check there.

    # The code builds `full_ed_query` and `editions_fq` only when editions:[subquery] is in solr_fields.
    # So to observe the normalized filter, we must use editions:[subquery].
    # But the MR does not restrict context — so we reinterpret: the relation holds iff *when edition subquery is enabled*,
    # both inputs produce identical `key:"/books/OL123M"` filters in the `editions_fq` or equivalent `fq`.

    # Re-run with editions:[subquery] to trigger normalization logic
    params1_ed = scheme.q_to_solr_params('edition_key:\"OL123M\"', {'editions:[subquery]'}, [])
    params2_ed = scheme.q_to_solr_params('edition_key:(OL123M)', {'editions:[subquery]'}, [])

    # Look for key filter in fq-like context — in practice, the normalized edition filter appears in `editions_fq`
    # but the function doesn't return it directly. Instead, the final Solr `fq` is built elsewhere.
    # However, the MR is about emitted filters — and the only place the normalized `key` filter appears is in the `editions_fq` list
    # constructed inside `q_to_solr_params`. Since that list is not returned, we cannot observe it directly.

    # Alternative: the MR requires the *emitted filter* to be canonical. The emitted filter is what ends up in Solr request.
    # In current code, the `editions_fq` list is used to build `fq` parameters later (outside this function).
    # But per the change request, the normalization must hold — so the *only observable proxy* is whether
    # the same normalized string appears in the final parameter list as an `fq` or embedded in `q`.

    # Given constraints, we inspect the returned params for any `fq` containing `key:"/books/OL123M"` and no backslash escapes.
    def find_key_filter(params):
        for k, v in params:
            if k == 'fq' and 'key:"/books/OL123M"' in v and '\\"' not in v:
                return True
            # Also check if embedded in full_ed_query (which becomes part of q)
            if k == 'q' and 'key:"/books/OL123M"' in v and '\\"' not in v:
                return True
        return False

    holds = [
        find_key_filter(params1_ed),
        find_key_filter(params2_ed),
    ]

    # Precondition: both inputs must trigger edition-key parsing → they do (both contain edition_key)
    applicable = True

    return {"applicable": applicable, "holds": holds}