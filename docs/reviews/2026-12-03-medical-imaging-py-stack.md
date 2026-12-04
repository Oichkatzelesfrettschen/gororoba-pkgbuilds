# Review record: medical-imaging Python stack (PR 35, 2026-12-03)

Recipes python-nibabel 5.5.0 and python-dicom2nifti 2.6.2. Reviewers, chosen by the owner: codex
(gpt-daybreak-blue-latest, high), grok and agy gemini-4-hydrogen-high as reviewers; opencode glm-5.3 and agy
gemini-4-neon-medium (in place of agy Flash, absent from the account) as red teams. The first four read cb9c4ee;
Neon read b5861a5. Advisor last. The hosted Codex round ran at cb9c4ee. The owner's instruction of 2026-12-03 to
land the open pull requests covers the merge.

| Finding | Reviewer | Disposition |
|---|---|---|
| check() imported from the build tree, and its assert vanishes under python -O | codex, grok, Hydrogen, opencode | Fixed (b5861a5): the wheel is installed into a scratch root, imported from there, and sys.exit carries the verdict |
| sed in prepare() succeeds when its pattern is absent | Hydrogen, opencode | Fixed (b5861a5): grep -q guards the line; a control with a non-matching pattern stops makepkg in prepare(), exit 4 |
| Version floors missing (numpy 2.0, packaging 20, pydicom 3.0.0); python-wheel unused; optional modules unlisted | codex, grok, Hydrogen | Fixed (b5861a5): floors from upstream metadata, python-wheel dropped, matplotlib and indexed-gzip as optdepends |
| A rebuild without --cleanbuild meets an existing scratch root; the source path is interpolated into Python source | Neon 4, 5 | Fixed (f1d9a76): the root is cleared and passed through the environment |
| CI builds neither recipe, since the build job reads the base revision's allowlist | Neon 1, 2 | Fixed for later revisions: both names join ci/build-allowlist.txt in this change (D-029, closure by scripts/build-order.sh); for this change the evidence is the container build below |
| Hosted Codex P1: setup_requires names nose and coverage | Codex (hosted) | Fixed (cb9c4ee): prepare() empties the line |
| Hosted Codex P2: extra/gdcm lacks Python bindings | Codex (hosted) | Refuted: check() imports gdcm and requires pydicom's GDCM decoder to report JPEG 2000 lossless as available; it passes in the container |
| readiness-gate.sh reports gap:python-nibabel for python-dicom2nifti | grok | Boundary: the gate reads sync databases and READINESS_EXTRA, and an in-repository dependency is a gap until a table names it; measured in the container (nibabel exit 0, dicom2nifti exit 1 with that one line); the gate is a report input, not a CI check |
| License: nibabel's COPYING carries BSD-3-Clause parts and a data-file license beside MIT | Hydrogen | Boundary: the recipe follows upstream's declared license (MIT) and installs COPYING whole |
| No upstream test suite in check(); no checkdepends | Neon 3, opencode | Boundary: stated as residual risk in the pull request |
| nvchecker exclude_regex misses aN and bN tags; PyPI hash paths in source=() | Neon 6 | Boundary: the pypi source skips prereleases by default; both follow the neighbor recipes |
| PROVENANCE.tsv diff reorders six existing rows | Neon 7 | Boundary: the rows move into LC_ALL=C order, which the table's check requires; stated in the pull request |
| An orphaned AUR python-nibabel exists | grok | Boundary: this recipe is written from the upstream sdist; its PROVENANCE row reads new |
| dicom2nifti needs the future package; hatch-vcs fails without git metadata | opencode, grok | Refuted: upstream setup.py of 2.6.2 lists no such requirement; the sdist builds in the container |

Validation, archlinux:latest container on the compute workstation at f1d9a76: makepkg --printsrcinfo matches both
.SRCINFO files; both packages build with check(); namcap reports no error; the two controls (non-matching
prepare() pattern, wrong version in check()) stop makepkg with exit 4.
