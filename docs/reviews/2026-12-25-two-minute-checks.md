# Two-minute checks on pull requests, builds at night

Predictions, written before the first run of `pr.yml` (2026-12-25):

- A `pr.yml` run ends within 75 s of its runners' start. Falsifier: a job of this pull request above 75 s.
- The first `ci.yml` run on main builds the recipes changed since the last green run and ends in success. Falsifier: a
  refused recipe or a job at its limit.

Baseline (2026-12-24): D-032 in `docs/decisions/package-update-ci.md`.

## Readers and findings

Reader: opencode Iceman contributor (free Go row), on 6ecea4a.

| # | Finding | Disposition |
|---|---|---|
| 1 | `ci/check_ci_limits.sh` passes a workflow whose `jobs:` stand before its `on:` | Fixed in 89917b7, with a self-test case |
| 2 | The same for a trigger key that YAML 1.1 reads as the boolean true | Fixed in 89917b7, with a self-test case; whether GitHub accepts that key is unchecked |
| 3 | `scrub-check` and `calibrate` run the scripts of the pull request as root in their container, the limits check included | Boundary: both jobs ran that way before; they hold no secret, and a change to a check is read in review |
| 4 | Without a green run on record, no run on main can become green | Fixed in 89917b7: `gh workflow run ci.yml -f base=COMMIT` |
| 5 | The limits check refuses a quoted limit, other indentation and any mention of macOS | Fixed for the quoted limit; the rest refuses in the safe direction |

Measured: the `pr.yml` runs of this pull request ended within 50 s of the first job's start (shellcheck 49 s the
slowest), so the prediction held. A dispatched `ci.yml` run on the branch (51692415612) found no changed recipe and
ended in success.
