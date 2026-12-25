# Two-minute checks on pull requests, builds at night

Predictions, written before the first run of `pr.yml` (2026-12-25):

- A `pr.yml` run ends within 75 s of its runners' start. Falsifier: a job of this pull request above 75 s.
- The first `ci.yml` run on main builds the recipes changed since the last green run and ends in success. Falsifier: a
  refused recipe or a job at its limit.

Baseline (2026-12-24): D-032 in `docs/decisions/package-update-ci.md`.

## Readers and findings
