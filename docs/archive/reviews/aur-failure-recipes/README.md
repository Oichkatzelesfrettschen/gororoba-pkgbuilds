# Review: nine AUR recipes whose 2026-11-29 builds failed

Pull request 38, branch `aur-failure-recipes`. Local reviewers: none, by the owner's choice. The Advisor reviews last;
the hosted Codex round follows. CI is the build and test evidence, since the workstation builds nothing.

## Findings and fixes

| Id | Source | Finding | Fix |
|---|---|---|---|
| B1 | Reading of pytest's `--deselect` (a prefix match on the node id, relative to the rootdir `src/cotengra`) | `d0a5ffa` had changed the deselect to `$_name/tests/test_tree.py::test_plot_alt`, which matches no node id; no build ran on that head | Reverted to `tests/test_tree.py::test_plot_alt` (`20cd3e5`); run 47256826634 reads 1 deselected |
| B2 | CI run 47247768295 | The plan was refused: `closure member not allowlisted: python-cytoolz`, through python-quimb's depends | Pull request 39 allowlisted python-cytoolz on the precedent of D-029; run 47256826634 built it fourth of ten |
| B3 | Codex local review of pull request 39 | `python-cytoolz/PKGBUILD:6` named "pkgrel 3" above `pkgrel=1` at version 1.2.0 | The comment names version 1.2.0 (`1d1253c`) |
| B4 | CI run 47254404671 | python-numdifftools `check()` stopped at `src/numdifftools/tests/pytest.ini:6: unexpected line: ']'`; the file writes markers as a bracketed list | `pytest -c pyproject.toml` (`48a2fb2`); run 47256826634: 154 passed, 5 skipped. A source copy in a venv with pytest 9.2.0 reproduced the error (exit 4) and collected 156 tests with `-c pyproject.toml` |
| B5 | Merge with main | Pull request 35 landed first and conflicted on one `PROVENANCE.tsv` row | Main merged in (`8da3563`), both rows kept in order |

## Measured test results, run 47256826634 on `48a2fb2`

All ten recipes built, in the planner's order. python-autoray 3290 passed, 1675 skipped, 49 deselected by its recipe's
`-k 'not cupy]'`; python-cmsis-pack-manager 11 passed; python-xdoctest 405 passed; python-cotengra 1932 passed, 1
deselected (B1); python-ubelt 248 passed; python-quimb 6849 passed, 904 deselected by its recipe's `-k` over two
tolerance-sensitive test families (quimb issue 354), in 10 min 54 s; python-numdifftools 154 passed, 5 skipped.
python-algopy, python-cytoolz and python-lineprofiler define no `check()`; each built.

## Held recipes

python-pylink-square, python-pyocd, python-pypdfium2 and mcp-gearbox-git stay out, with the reasons in the pull-request
body: a proprietary J-Link dependency, a moved upstream tag, a PDFium library in no repository with a non-integer system
version, and a git+ssh lockfile URL that npm 12 refuses.

## Upstream

numdifftools master carried the same `pytest.ini` on 2026-12-04. The `-c pyproject.toml` option goes once a release
ships an ini file that parses; upstream's own test step runs `pdm run pytest -p no:pep8` from the checkout root
(`.github/workflows/test.yml:91` at v0.11.2), where pytest reads `pyproject.toml` and never this file. A report to
upstream is the owner's decision and is not filed.

## Advisor (last)

| Id | Finding | Disposition |
|---|---|---|
| A1 | The merge helper read the head, state and mergeability only; a hosted review can finish before an 18-minute build | Fixed: the merge waits on every check run of the head completing as success or skipped and on zero unresolved threads |
| A2 | B2 claimed D-029 as authority, the table title claimed CI as the source of every row, B1 named no form, and B4 rested on an exit-2 collection | Fixed: the source column, D-029 as precedent, both deselect forms, and the CI result as B4's decisive evidence |
| A3 | The body called upstream's CI invocation a fact on two grep hits, and named no removal condition | Fixed: the step and its line are read, and the removal condition and the unfiled upstream report are stated |

## Hosted Codex round on `0d09141`

| Id | Finding | Disposition |
|---|---|---|
| C1 | python-algopy declares `license=('custom')`, not an SPDX identifier | Fixed in `5a7805b`: `BSD-3-Clause`. `README.rst:131-138` states the license as the opensource.org BSD template of 2009-01-24 (three clauses); GitHub detects no license file, PyPI reads "BSD", and the sdist ships no license file, so the package installs `README.rst` as its license statement |
| C2 | python-quimb optdepends name `pyton-plotly` | Fixed in `66086ca`: `python-plotly` (extra). The class scan over the nine recipes found python-cotengrust and python-kahypar in python-cotengra's optdepends, absent from the sync repositories and the AUR (RPC search, 2026-12-04); both move into a comment, the form python-quimb already used |
| C3 | The python-lineprofiler nvchecker file tracks PyPI while the recipe downloads the GitHub archive of tag `v$pkgver` | Fixed in `db320d9`: GitHub tags (`use_max_tag`, prefix `v`). The scan of all nine nvchecker files against their `source=()` found no other mismatch; the other recipes all declare SPDX identifiers |
