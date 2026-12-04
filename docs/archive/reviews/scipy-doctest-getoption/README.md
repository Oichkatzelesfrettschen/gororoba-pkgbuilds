# Review record: python-scipy-doctest reads --doctest-modules with a default

Pull request 37 in gororoba-pkgbuilds. The local reviewers read head `60778f9`; the fixes landed in `02b63cd` and in the
pull-request body, and `dd4d93b` and `45dfa56` set the build allowlist. CI on `45dfa56` (run 47242263219) is green.

## Change

`prepare()` gives the two reads of `--doctest-modules` in `scipy_doctest/plugin.py` 2.2.0 a default of `False` and
requires exactly two patched calls and no unpatched spelling in either quoting. `check()` runs a pytest session with
autoload off, the plugin named and the builtin `doctest` plugin blocked, which fails before the patch (exit 4,
measured) and passes after it.

## Reviewers

Chosen by the owner for this pull request: codex (gpt-daybreak-blue) as reviewer, agy (gemini-4-neon-high) as red
team, and the Advisor last.

## Findings and dispositions

| Id | Reviewer, severity | Finding | Disposition |
|---|---|---|---|
| C1 | codex, moderate | The comment and body said the plugin stays inactive; it still loads, installs its configuration and replaces pytest's doctest collector classes (`plugin.py:55-65`) | Fixed in `02b63cd` ("The default turns off only those two branches") and in the body |
| C2 | codex, moderate | `getoption` raises `ValueError` from the `AttributeError`, not the `AttributeError` itself | Fixed in `02b63cd` and the body. Boundary: the body of the published commit `60778f9` keeps the old wording, since history is not rewritten |
| C3 | codex, moderate | The xdoctest, ubelt, lineprofiler and numdifftools failures lacked evidence | Fixed in the body: the traceback frame at `plugin.py` line 158 and the three "deps not satisfied" lines of the 2026-11-29 update log |
| C4 | codex, low | The body said CI "runs" without a run identifier | Fixed in the body (run 47234406105, and this record cites 47242263219) |
| C5 | codex, low | `check()` depended on entry-point autoload | Fixed in `02b63cd`: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, an empty `PYTEST_ADDOPTS` and `-p scipy_doctest.plugin` |
| C6 | codex, low | The `sed` and its guard shared one spelling, so a reformatted file escaped both | Fixed in `02b63cd`: two patched calls counted, unpatched calls in either quoting counted as zero |
| A1 | agy, high | A no-op `sed` passed the guard silently | Fixed in `02b63cd` (same change as C6) |
| A2 | agy, high | `check()` passed unpatched under an exported `PYTEST_DISABLE_PLUGIN_AUTOLOAD` or `PYTEST_ADDOPTS` | Fixed in `02b63cd` (same change as C5) |
| A3 | agy, high | Other reads of doctest options (`getvalue` at `plugin.py:241, 253`, `getini` at 295) and active hooks remain | Fixed in part: the comment and body no longer claim inactivity. Boundary: those reads run only in the plugin's doctest collectors, which a session reaches through `--doctest-modules`, the read this change defaults; the body lists them as residual risk |
| A4 | agy, medium | The first residual-risk sentence was false: `--doctest-modules` with `-p no:doctest` fails as an unrecognized argument before any hook | Fixed in the body (sentence removed) |
| A5 | agy, medium | The exit code depends on which hook meets the option first: exit 3 (INTERNALERROR) or exit 4 (usage error) | Fixed in `02b63cd` and the body, both measured: exit 4 from the parent directory, exit 3 from inside the test directory |
| A6 | agy, medium | The causal attribution lacked durable evidence | Fixed in the body (same evidence as C3). Pull request 38's CI build of python-xdoctest runs without python-scipy-doctest, which no repository of the CI container carries, so it does not test this fix; the evidence stays the traceback and the hermetic session of `check()` |
| A7 | agy, low | The default is never consulted while the builtin plugin is loaded | Confirmed; no change |
| A8 | agy, nit | `$_dir` is unquoted at four lines | Boundary: those lines come from the AUR recipe and sit outside the change; the value `scipy_doctest-$pkgver` holds no whitespace or glob character |

Neither reviewer found a defect in the patched behavior. Both preferred the `getoption` default over a
`has_plugin("doctest")` guard as the narrower distribution patch; an upstream report waits for the owner's word.

## Advisor

The Advisor reviewed last, on `3167d11`, with the dispositions above: no finding on the patch, and two text fixes, both
made. The body cited no run for the head after `60778f9` and now cites run 47242263219; finding A6 counted pull request
38's xdoctest build as a test of this fix, which it is not, since that build runs without python-scipy-doctest.
