# Review record: linac chain recipes (PR 43, 2026-12-19)

Five recipes and one note: python-linac 1.0.1, python-pycoretools 0.1.1, python-syngular 0.6.2 and the new
python-multiset 3.2.0, which syngular needs, on top of python-pyadic from main; ci/build-allowlist.txt adds the
five; docs/julia-gpu-finite-field-matrices.md surveys the Julia GPU route. Readers: agy gemini-4-neon-low and
opencode subq-savant-1.4-free on one brief at b32e2f0, then agy gemini-4-neon-low on the delta 54ddea0..d970107.
review_tier.py reads T3; the owner's reviewer ruling of 2026-12-19 for this session (agy Neon low, Savant, the
Advisor, no Codex) answers the offer of further readers. The Advisor read last, before the merge. The hosted Codex
round is skipped: Codex usage is exhausted until 2026-12-21 (owner, 2026-12-18).

Build evidence: pull-request CI reads the allowlist from the base branch, so its build job builds none of the
five. A clean archlinux:latest container running makepkg --syncdeps --install --cleanbuild over multiset,
pyadic, pycoretools, syngular and linac in order passes at 3b875a0 with every check(): 344, 29, 81 and
16 tests passed (linac 1 skipped). scripts/build-plan.sh over the branch allowlist plans the same order and
exit 0, so the push run on main builds the chain in dependency order; it is the hosted build.

| Finding | Reviewer | Disposition |
|---|---|---|
| syngular imports mpmath (field.py, variety.py) and does not declare it | agy F-1 | Fixed (3c246b0): python-mpmath in depends |
| The linac README says multiset has no recipe here | agy F-2, savant F1 | Fixed (3c246b0) |
| linac check() skips the two pure-CPU vector-space test files | agy F-3 | Fixed (3c246b0): both run; the comment names each excluded file and its reason |
| Source URLs, checksums, license files and test paths rest on unseen sdists | savant F6 | Fixed by measurement: agy recomputed the four sha256 sums from PyPI, and the container build fetches, verifies, builds and tests each sdist |
| multiset's setup.cfg may not build with --no-isolation | agy | Refuted by the container build: 344 passed |
| The README and recipes name the upstream author | agy F-4, savant F2 | Boundary: public attribution matching the upstream metadata |
| PROVENANCE rows read new with empty fields | savant F5 | Boundary: the format main uses for a new recipe |
| linac installs under NumPy 2 although its wheel pins numpy<2.0; the GPU route is untested there | savant F3 | Boundary: stated in the README; the CPU checks pass under NumPy 2 |
| The README's race measurements have no tracked scripts or logs | savant F4 | Boundary: the README says the measurements are untracked |
| The v0.5.0 dependency summary in the Julia note is incomplete | agy F-5 | Noted; the note states the commits it read |
| Under Python 3.14 (forkserver default) pycoretools fails 5 tests, and linac fails 5 function-field tests because Progress carries an unpicklable SyncManager | container build | Fixed (212d16e): prepare() returns the module default to fork, the default of the Python 3.9 to 3.13 that upstream declares; one upstream test compares with the global method read before mapThreads |
| Singular 4.4.1 lists the primary components of (x1^2*x2) in the opposite order | container build | Fixed (d970107): the assert compares the two pairs as a set |
| prepare() does not guard the inserted test line | agy delta 1 | Fixed (5604976): a grep guard follows the sed |
| The set comparison evaluates primary_decomposition three times | agy delta 2 | Noted: test cost only |
