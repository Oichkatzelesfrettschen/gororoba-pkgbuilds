# Review record: astronomy Python stack (PR 40 and PR 41, 2026-12-11)

Recipes python-pyvo 1.10.0, python-astroquery 0.4.12, python-astropy-healpix 2.0.1 and python-photutils 3.1.1
(PR 41), and their four rows of ci/build-allowlist.txt (PR 40). Review tier T3 by path (a file under ci/).
Reviewers: codex (gpt-6.2-sol, high) and agy gemini-4-neon-high as adversarial reviewer, one brief, both at
3db6215. Advisor last. The hosted Codex round follows this record.

| Finding | Reviewer | Disposition |
|---|---|---|
| python-astropy-healpix compiles cextern/numpy/ieee754.h into _core and installs no NumPy notice, which that header's binary-redistribution clause requires | codex 1, Neon 3 | Fixed (4355a90): package() writes the header's notice to LICENSE.numpy and stops when either of two clauses is absent; the sed was run on the 2.0.1 sdist (30 lines, both clauses present) |
| No recipe imports its wheel, so extension loading, the NumPy 2 ABI and the setuptools_scm version stamp go untested | codex 3, Neon 1 | Fixed (4355a90): each check() installs the wheel into a scratch root, imports it from there with HOME in the build tree, compares the distribution version with pkgver and runs one offline call: healpy.ang2pix and nside2npix in the compiled HEALPix core, circular_overlap_grid in photutils (area of the unit circle to 1e-9), class lookups in pyvo and astroquery |
| python-astropy-healpix declares setuptools and extension-helpers without the bounds of its [build-system] table | codex 4 | Fixed (4355a90), and extended: read from the four sdists, the makedepends carry setuptools>=77.0.1 and extension-helpers>=1.3,<2 (HEALPix); cython>=3.1.2,<4, extension-helpers>=1.4,<2, setuptools>=77.0.1 and setuptools-scm>=8.2 (photutils); setuptools>=70.1 (astroquery). pyvo's table has no bounds |
| The shared CI container can hide a missing makedepends entry of the three recipes built after the first | Neon 2 | Refuted for these four: each [build-system] table was read from the sha256-verified sdist and every requirement is in makedepends or, for numpy and scipy, in depends, which makepkg installs before build() |
| The brief said makedepends holds the NumPy headers; the recipes hold python-numpy in depends | Neon 2 | Refuted as a recipe defect: the statement in the brief was wrong, the recipes are as intended |
| License files of the other three sdists not inventoried | codex, Neon 3 | Fixed for astroquery (this change): astroquery/utils/schema.py ships under the MIT notice of licenses/SCHEMA.rst, now installed as LICENSE.schema. pyvo installs its own license and the Astropy license it carries; photutils carries LICENSE.rst alone |
| license=() names BSD-3-Clause while astroquery ships one MIT file | found while fixing the row above | Boundary: the recipes follow upstream's declared license expression and install every notice, as the nibabel recipe does |
| A single pull request against main would report four skipped:not_allowlisted lines and build nothing before the merge | codex 2, Neon | Boundary, by design of the stacked pair: PR 40 lands the allowlist rows, PR 41 then targets main; its CI built all four at 3db6215 and at 4355a90 against the allowlist of its base branch |
| Retargeting PR 41 does not rerun CI, since the workflow listens to the default pull_request activities | codex 2, Neon 4 | Fixed in the landing order: main is merged into the branch after PR 40 lands, and that push reruns CI against main |
| -Wdiscarded-qualifiers in astrometry.net bl.c and in two Cython-generated photutils sources | codex 3 | Boundary: upstream and generated sources; the recipes patch no source |
| depends names python without the upstream floors (3.10 and 3.12) | codex | Boundary: every python-* recipe here names python bare and the build container's interpreter is 3.14 |
| An installed AUR python-pyvo 1.9.1 stays in place when python-astroquery alone is installed, and AUR builds of equal version do not upgrade | codex, Neon | Boundary: version ordering is pacman's; the workstation fences local builds from the AUR by the generated IgnorePkg list of D-027, a workstation step outside this change |
| No review record on either branch | Neon 4 | Fixed: this file |
| python-reproject's closure of eight recipes | codex, Neon | Boundary: held out of this change; a zarr 2 pin as a smaller closure is a hypothesis neither reviewer verified |

Checked and found sound by both reviewers: the four sdist digests and source URLs, the runtime depends and their
floors, arch, the SPDX identifiers, byte-equal .SRCINFO files, the format and order of the allowlist, PROVENANCE
and nvchecker rows, the scrub check, and the build order with pyvo before astroquery.

Validation, hosted CI at 4355a90 (run 48701106045): six jobs pass; the build job prints "Starting check()" for
each recipe, each import path lies under the scratch root with the recipe's version, and four lines read
"recipe NAME built". No build ran outside hosted CI.
