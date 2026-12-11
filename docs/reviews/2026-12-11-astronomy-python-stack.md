# Review record: astronomy Python stack (PR 40 and PR 41, 2026-12-11)

Recipes python-pyvo 1.10.0, python-astroquery 0.4.12, python-astropy-healpix 2.0.1 and python-photutils 3.1.1
(PR 41), and ci/build-allowlist.txt (PR 40): the four rows of these recipes and, since b74baf3, eleven rows for
the closures of python-reproject and python-spiceypy, whose recipes arrive in a later pull request. Review tier
T3 by path (a file under ci/). First pass: codex (gpt-6.2-sol, high) and agy gemini-4-neon-high as adversarial
reviewer, one brief, both at 3db6215. Second pass, readers the owner named, one brief at 789de34: agy
gemini-4-carbon-low, grok and opencode muse-ember-1.1-free; the fourth, opencode glm-5.4, did not run. Advisor
last. The hosted Codex round follows this record.

## First pass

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

Three rows above changed in the second pass: the LICENSE.numpy extraction of the first row gave way to a verbatim
install, the license=() Boundary became a fix, and the python-reproject closure is in work.

Checked and found sound by both reviewers: the four sdist digests and source URLs, the runtime depends and their
floors, arch, the SPDX identifiers, byte-equal .SRCINFO files, the format and order of the allowlist, PROVENANCE
and nvchecker rows, the scrub check, and the build order with pyvo before astroquery.

## Second pass

| Finding | Reader | Disposition |
|---|---|---|
| check() runs python -c without -P, so the build directory precedes the scratch root on sys.path; pkgver is interpolated into the Python source; the import-path test accepts a sibling directory named check-root-old | Carbon 1, muse claim 1 | Fixed (803cc77): python -P reads a quoted heredoc, pkgver arrives as PKGVER in the environment, and CHECK_ROOT ends in a separator. PYTHONPATH was already assigned, never appended |
| The offline calls prove little: pyvo and astroquery test that two classes are callable, and HEALPix accepts any pixel in range | Carbon 2, muse 4, grok 4 | Fixed (803cc77): pyvo reads a three-row VOTable through DALResults and compares the column; astroquery parses a sexagesimal position to degrees within 1e-5; HEALPix requires pixel 183 (ring 10) for (0.5, 0.5) at nside 16, its centre within the pixel size, and 3072 pixels; photutils keeps the unit-circle area to 1e-9 |
| check() sets no pipefail | Carbon 2 | Refuted: check() holds no pipeline, and makepkg runs it under errexit |
| _header_notice passes when a reflowed header moves the comment closer: it can ship C source in the license directory or drop a line that shares the closer | Carbon 3 and 7, muse 3 | Fixed (ad3b518): the two sources are installed whole as LICENSE.numpy.ieee754.h and LICENSE.bsd.qsort_reentrant.c after two fixed-string checks, the holder and the binary-redistribution clause. Run on the 2.0.1 sdist: both pass; a source of another holder and a header without the clause each exit 1 |
| license=() of python-astroquery names BSD-3-Clause while utils/schema.py ships under MIT | muse 2, grok 5 | Fixed (ad3b518): license=('BSD-3-Clause' 'MIT'), as reactos-wine-re-tools declares two |
| numpy and scipy stand in depends and are absent from makedepends | Carbon 4 | Refuted, as in the first pass: makepkg installs depends before build(), python-pyscf holds them the same way, and grok and muse checked each bound against the sdist tables |
| The upper bounds on cython and extension-helpers can stop a build once extra passes them | Carbon 7 | Boundary: the bounds are the sdists' own, and the stop is their purpose; the readiness gate holds the bump until upstream lifts them |
| This record lags the tree: four allowlist rows where the branch holds fifteen, no row for LICENSE.qsort or LICENSE.vao, a closure called held out, CI cited three commits back | Carbon 5, grok 3 and claim 6, muse claim 6 | Fixed: this revision |
| A pull request of this head against main builds nothing and passes | grok 1 | Boundary, the stacked design of the first pass: CI built the four recipes against the allowlist of the base branch at every head listed below. After PR 40 merges, main is merged into this branch and that push builds them against main; the merge waits for that run |
| An AUR python-pyvo satisfies python-astroquery's floor of 1.5 and stays installed | muse 1, grok 2, Carbon 6 | Boundary, as in the first pass: the floor is upstream's, AUR 1.9.1 imports under Python 3.14 on the workstation that holds it, and D-027 fences local builds from the AUR there |
| A compiled extension may need libgcc_s while depends names glibc alone | Carbon 6 | Refuted (measured, a CachyOS workstation, GCC 16.2.1, the flags of its makepkg.conf): both wheels built from the sdists, and each of their 17 extension modules lists libc.so.6 alone in DT_NEEDED or lists nothing |
| The extensions are built against the container's NumPy and may refuse an older NumPy 2 | grok 6 | Refuted for HEALPix (astropy_healpix/setup_package.py:41 sets NPY_TARGET_VERSION to NPY_2_0_API_VERSION, the declared floor). photutils sets no target; hypothesis: the default feature version of NumPy's headers trails the release that builds, not measured |
| A Python minor upgrade breaks the two cp314 wheels until a rebuild | Carbon 6, muse 5 | Boundary: true of every compiled python-* recipe here; the planned toolchain watch (D-012) owns it |
| source=() names the tarballs without a pkgname prefix | Carbon 6 | Boundary: valid, and the four names are unique in SRCDEST |
| The SPDX identity of the VAO, Regents and NumPy texts rests on unread texts | muse claim 3 | Confirmed by reading the 2.0.1 and 1.10.0 sdists: the VAO notice, the Regents header (clauses 1, 2 and 4 of the original four, the advertising clause absent), the NumPy header and the astrometry.net license are each a three-clause BSD text |
| check() reads no package data | Carbon 2 | Boundary: the file list of each wheel is upstream's declaration; the astroquery import reads its CITATION file (astroquery/__init__.py:27), and no check enumerates data files |
| namcap reads each PKGBUILD and never a built package | Carbon 6 | Boundary: the srcinfo-namcap job is repository-wide; the one dependency it could have caught here is the linkage row above. A package-level namcap is a change to CI, outside this one |
| Files left by pip under site-packages conflict at install | Carbon 6 | Boundary: pacman stops on the conflict, which is its purpose |
| A user-site copy shadows the installed package; submodules outside the check stay unexercised | muse 5 | Boundary: check() sets HOME to an empty directory, so the build reads no user site; precedence on an installed system is Python's. The check imports a subset by design |
| readiness-gate.sh prints held:NAME<VER for an unmet upper bound, a label that reads as a floor | Carbon claim 4 | Boundary: the gate exits 1 and holds the bump (scripts/readiness-gate.sh:106); the label is outside this change |
| Eleven allowlist names have no recipe directory, and docs/package-update-ci.md calls the allowlist the hosted list | muse 6, grok 3 | Boundary: the names are inert, since build-plan.sh greps the allowlist for changed directories and no script reads it as a list of paths (traced by all three readers); they leave this state when the closure recipes land |

Reader conditions: the Carbon run ended with exit 5 of the review script, a change of tree state during the read:
a branch for the closure recipes was created in the same repository meanwhile; its report is complete. The opencode
runner refused glm-5.4 at an 83 percent monthly allowance against its ceiling of 79,
and ran muse at its default effort after refusing the three higher settings for the same reason; muse had no shell.
The owner then chose to land on the three reports (2026-12-11).
All three reports found the sdist digests, the runtime floors, the bounded makedepends, the formats of the
allowlist, PROVENANCE and nvchecker rows and the installed notices sound.

## Validation

Hosted CI, six jobs pass at each head: 4355a90 (run 48701106045), ad3b518 (run 48705572215) and 56bc390 (run
48706926517). At ad3b518 and at 56bc390 the build
job prints "Starting check()" for each recipe, each import path lies under the scratch root with the recipe's
version, and four lines read "recipe NAME built". The linkage measurement above is the one build outside hosted
CI.
