# Why quote-verified verdicts are still wrong (2026-11-08; diagnosis only)

Sample: every harmful verdict that passed S1's verbatim-quote gate on Verified (D-V7 4, D-V8 30 = 34 cases, 13 tasks).
Each case was read against the reference patch and FAIL_TO_PASS names (hidden data used for diagnosis only, never by
the method). One annotator (the assistant), so categories are judgments. Cases: `diag_cases_harmful_quoted.txt`.

| Category | Cases | Tasks | What happened |
|---|---|---|---|
| B. Local property, fix made elsewhere | 16 (47%) | 15732, 25747, 10673, 9258, 14351 | The probe tested one internal function/layer; the verdict usually agrees with the reference fix there, but the "correct" candidate fixed the issue at another layer or in another way, and the "incorrect" ones did the local change yet fail elsewhere. The probed property is not necessary for passing the hidden tests. |
| A. Issue under-determines; checker over-reads | 10 (29%) | 16454, 11141, 11964, 25747 | Quotes are on topic but do not fix the outcome ("copies the relevant arguments" -> which ones?), inputs outside the issue's scenario (scalar output, empty namespace package), or literal wording that the accepted fix did not follow ("differing type"). |
| A2. Suggested implementation taken as requirement | 4 (12%) | 25102, 25775 | "Maybe one could add an argument `dtypes`..." / "replace the access to rcParams" read as requirements. |
| C. Checker reasoning error | 3 (9%) | 14140, 15563 | Description of current behaviour read as the requirement; buggy base result accepted. |
| D. Source-inspection probe | 1 (3%) | 14170 | `inspect.getsource` check. |

Checks on all informative verdicts (not just harmful):
- A syntactic "internal" flag (private names, source inspection, mocks) does not predict harm: helpful share 62% vs 53%
  (D-V8), 67% vs 71% (D-V7), 63% vs 61% (D-P). Consistent with m4_probefilter.
- A semantic proxy, "the probe mainly calls APIs named in the issue text" (>= 60% of called names), is consistently
  better: 67% vs 57% (D-V8), 70% vs 62% (D-V7), 70% vs 61% (D-P, issue text only). Moderate, same direction everywhere.

Reading: pure checker errors are rare (~9%). Most wrong verdicts come from WHAT is probed: local properties that are
not necessary for correctness (B) and behaviour the issue does not determine or only suggests (A, A2). Improving the
checker further has little room; the probe target must change toward the issue's own end-to-end scenario.
