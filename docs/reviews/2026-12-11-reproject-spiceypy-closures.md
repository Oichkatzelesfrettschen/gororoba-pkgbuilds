# Review record: reproject and spiceypy closures (PR 42, 2026-12-11)

Eleven recipes: cspice 67, python-spiceypy 8.4.0, python-slicerator 1.1.0, python-pims 0.7, python-dask-image
2026.5.0, python-donfig 0.8.1.post1, python-google-crc32c 1.9.1, python-numcodecs 0.17.1, python-zarr 3.4.2,
python-pyavm 0.9.10 and python-reproject 0.21.0. Review tier T3 by size (1461 added lines at the reviewed head).
One pass at be7d1cc on one brief: codex (gpt-6.2-sol, high) as reviewer and agy gemini-4-neon-high as adversarial
reviewer; both exited 0 with the tree unchanged. The owner declined the offer of further readers at 947253e
(2026-12-11), before the second pass. A second pass by the same pair at high read d85de60, the artifact
exclusion (table below); its repair ff9a360 was read by neither local reviewer. The Advisor read last: the
workflow and documentation diff 947253e..cc12995 and the second-pass table, with no disposition falsified. The
hosted Codex round follows this record.

Condition of the pass: be7d1cc held main as of pull request 40 only, so the four astronomy recipes in the tree the
pair read predated the second-pass fixes of pull request 41. Both reports name this. Their findings on the eleven
recipes stand; edb7291 merges main, after which the four recipes and docs/reviews equal main.

| Finding | Reviewer | Disposition |
|---|---|---|
| CI uploads the built cspice package (library and headers) in the public packages artifact, while the NAIF rules bar redistribution of the unmodified toolkit without clearance and call inclusion in a package supporting a tool appropriate | codex 1, Neon 5 | Fixed (d85de60, ff9a360) on the owner's ruling of 2026-12-11, "Keep it out of the artifact": the archive step drops each recipe directory named in ARTIFACT_EXCLUDE (cspice) and fails when one remains; the artifacts of run 48829352027 at d85de60 and of run 48847721656 at cc12995, which ran the repaired step, list eleven recipe directories and no cspice member (D-031). The repository holds the rules text and no toolkit code. The six earlier artifacts of this branch that held the cspice packages were deleted on 2026-12-11 on the owner's approval |
| cspice compiles with -w, which silences every warning | codex 2, Neon 6 | Fixed (f5f45fd, 89e0056): the compile uses the options of the toolkit's own mkprodct.csh (-ansi -m64 -fPIC -DNON_UNIX_STDIO, -O2 from CFLAGS) and no -Wno-error flag; run 48717388050 builds with five upstream warnings printed (three -Wformat=, one -Wunused-result, one -Wpointer-to-int-cast) |
| The spiceypy check cannot tell which CSPICE library it loads, and the CMake fallback routes are unverified | codex 3, Neon 8 | Fixed (f2f75d7): check() requires the set of mapped libcspice files to equal the system library, the DT_NEEDED entry of the Cython extension, and no libcspice file under the install root; the CI log prints {'/usr/lib/libcspice.so.67'}. Read from the sdist: FetchContent is the one fetch route, closed by FETCHCONTENT_FULLY_DISCONNECTED=ON, and build() unsets SPICEYPY_CSPICE_PREFIX |
| A cspice bump removes the SONAME an installed spiceypy needs, and both checks hardcode CSPICE_N0067 | codex 4, Neon 9 | Fixed (f5f45fd, f2f75d7, a8b6b25): cspice provides libcspice.so=67 and python-spiceypy depends on it; both expected strings derive from the version; docs/package-update-ci.md lists the pair as coupled |
| License arrays omit licenses the recipes install | codex 5, Neon 2 | Fixed, each read from the sdist: python-pims adds MIT (a055f3b), python-donfig BSD-3-Clause (cf102ba), python-numcodecs LicenseRef-HDF-Group, since the HDF notice is not the BSD text (5ced85e), python-pyavm BSD-3-Clause (59fa434), and python-reproject BSD-2-Clause for deforest.pyx, found while fixing (9954a1e) |
| sed-range notice extraction can install source code or a partial notice and still pass | codex 6, Neon 3 | Fixed (a055f3b, 5ced85e, 9954a1e): each notice-bearing source installs whole through _notice_source after two fixed-string checks. The pims helper takes a fourth argument for the MIT clause, a departure from the helper on main |
| The ten wheel checks omit python -P, the trailing slash of CHECK_ROOT and the version from the environment | codex 7, Neon 1 | Fixed in all ten (f2f75d7, 9954a1e, 90bf4f0, cf102ba, f4156fb, 5ced85e, a055f3b, 59fa434, fd6942f, 7268ec5): the pattern of main, with compiled modules also required under CHECK_ROOT |
| Value checks pass for wrong results: constant inputs in dask-image and reproject, a NaN-accepting comparison in cspice, no call of numcodecs.jenkins, no XML round trip in pyavm | codex 8, Neon 11 | Fixed (90bf4f0, 9954a1e, f5f45fd, 5ced85e, 59fa434): impulse and ramp inputs, a shifted target grid, a finite-and-within-tolerance comparison, a Jenkins value, a from_xml round trip, and the SONAME and the unversioned link checked with readelf |
| python-google-crc32c masks its import-time RuntimeWarning in check() | codex 9, Neon 4 | Fixed (f4156fb): check() records warnings and admits only the missing-extension RuntimeWarning, and finds no shared object under the install root. Stated as a limit in the recipe: importing the package emits that warning; a C build needs a libcrc32c recipe, which no repository the CI container reads provides |
| python-donfig skips the backend dependency check and never compares donfig.__version__ | codex 10, Neon 10 | Fixed (cf102ba): check() compares the runtime version. The skip stays: read from the sdist, versioneer[toml]==0.28 is the one unmet requirement, and the comment says so |
| Maintainer headers hold a public account and address | codex 11 | Boundary: the header of every recipe of this repository, with the account's public noreply address |
| PROVENANCE.tsv loses its final newline | codex 12, Neon 7 | Fixed (846e8b7) |
| The branch misses main's second-pass fixes of the four astronomy recipes | codex preface, Neon 7 | Fixed (edb7291): main merged; the four recipes equal main |
| numcodecs does not prove it links the system blosc, lz4 and zstd, and passes no wrap-mode flag | Neon 8 | Fixed (5ced85e): check() requires the DT_NEEDED entries. No flag added: the sdist has no wraps or subprojects |
| cspice build hygiene: no pipefail, extraction inside build(), nproc in place of MAKEFLAGS, a _naif format that breaks at three digits, CFLAGS absent from the link | Neon 12 | Fixed (f5f45fd) for pipefail, makepkg's own extraction and the format. Stated in the recipe: the job count follows nproc. Boundary: the link passes LDFLAGS alone, and with LTO off no compile flag is needed there |
| Redundant makedepends, unverified [build-system] bounds, an optdepends name with no recipe | Neon 13 | Fixed and checked: the makedepends of each recipe equal its sdist's [build-system] table with bounds (read 2026-12-11); python-numpy stays in the makedepends of reproject and spiceypy for a build bound that differs from the runtime floor; python-crc32c is in extra |
| The shared CI container can hide a missing makedepends entry | Neon 13 | Boundary: the clean chroot is planned in docs/package-update-ci.md; the row above is the check that stands in for it |

## Second pass: the artifact exclusion (d85de60)

Tier T3 by path (.github/workflows). codex (gpt-6.2-sol, high) and agy gemini-4-neon-high read d85de60 on one brief
of seven claims; both exited 0 with the tree unchanged. Both confirmed that GNU tar 1.35 with --anchored
--no-wildcards drops ./cspice and its members and keeps ./python-cspice and ./cspice-extra, that the YAML block
reaches the shell as written, that no other step, job or workflow uploads or publishes a package, that the added
documentation sentence matches the workflow and the NAIF text, and that a list under ci/ would enforce no more
than the list in the workflow file, since a pull_request run takes the workflow from the merge revision.

| Finding | Reviewer | Disposition |
|---|---|---|
| The check pipes tar -tf into grep -q inside an if, so a failed listing reads as absence | codex (Medium), Neon 1 (High) | Fixed (ff9a360): the step lists the archive once outside a pipeline under set -e and reads the listing in a shell loop; a planted failing listing ends the step with exit 1 |
| The directory name enters a regular expression unescaped | Neon 1 | Fixed (ff9a360): member names are matched as fixed strings by a case pattern, and an ARTIFACT_EXCLUDE entry outside [a-z0-9@._+-] or with a leading dot fails the step |
| A build of cspice alone uploads an archive with no package | Neon 2 (Low) | Fixed (ff9a360): the step removes an archive that holds no package, and upload-artifact ignores the missing file |
| The step expands ARTIFACT_EXCLUDE unquoted without set -f | Neon 3 (Low) | Fixed (ff9a360): set -f follows the one glob the step needs |
| The shellcheck job reads scripts/*.sh and the recipes, not inline steps | Neon 3 (Low) | Boundary: the build job takes scripts/ from the base revision, so a new script would be absent from this pull request's own run. The step text passed shellcheck -S style -s sh in the authoring session, and the run block parsed from the YAML equals that text |
| The file inventory of the python-spiceypy package was not inspected | codex, claim 5 undecided | Refuted as a gap: the package built at 947253e lists one shared object, spiceypy/cyice/cyice.cpython-314-x86_64-linux-gnu.so, no libcspice file, and depends on libcspice.so=67; the debug package built at cc12995 lists the debug file of that extension and no toolkit file |
| Earlier artifacts of the branch stay downloadable | Neon 4 (note) | Fixed: the owner approved the deletion on 2026-12-11; the six artifacts that held the cspice packages (runs at 19f4074, 3f4c912, be7d1cc, a8b6b25, 89e0056, 947253e) are deleted, and the artifacts that remained on the branch on 2026-12-11 after that run (four, then a fifth of run 48847721656) list no cspice member |

The repaired step ran in the authoring session against eight planted cases with GNU tar 1.35: an excluded
directory beside names that contain its name (archive without it), the excluded recipe alone (no archive), a
name with a wildcard (exit 1), the exclusion disabled (exit 1, archive removed), a failing listing (exit 1), no
excluded recipe present, two entries, and no package at all.

## Conditions

- The implementer ran one Python process with an sdist directory as its working directory, which imported
  donfig's package init from the sha256-verified sdist on the build host. Nothing else from an sdist ran.
- nvchecker is not installed on the build host (package nvchecker), so the eleven nvchecker files are not run;
  the cspice pattern was checked against the NAIF index by hand and yields 67.
- LTO stays off for cspice on the type-mismatch warnings of an earlier run; no run with LTO on was made as a
  control at the final flags.

## Validation

Hosted CI run 48717388050 at 89e0056: six jobs pass and the build log prints recipe NAME built for the eleven
recipes and for python-astropy-healpix, with no skipped or refused line. Hosted CI run 48829352027 at d85de60:
six jobs pass and the uploaded archive holds no cspice member. Hosted CI run 48847721656 at cc12995, with the
repaired archive step: six jobs pass and the uploaded archive holds no cspice member. No committed check drives
the failure branches of that step; its eight planted cases ran in the authoring session.
