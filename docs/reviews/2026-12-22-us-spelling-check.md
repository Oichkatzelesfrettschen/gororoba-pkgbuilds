# Review: the American spelling check

Scope: `ci/check_us_spelling.py` and the `spelling` job of `ci.yml`. Tier T3. One brief and one pass covered the checker for every
repository that runs it.

## Claims put to the readers

1. The checker reports a British variant exactly when the added lines of prose and source hold it more often than the
   removed lines do.
2. The exemptions (Markdown code, identifiers a source file already holds, the allow list) hide no ordinary authored word.
3. A failure of git or typos, another typos version or a missing base exits 2.
4. `HEAD^1` of a depth-2 checkout is the base branch in a pull-request job.
5. The job reads with a read-only token, holds no secret and installs typos by hash.

## First pass

Readers: `agy` on gemini-4-neon-low (A) and `opencode` on subq-savant-1.4-free (S, source reading only).

| Finding | Reader | Disposition |
|---|---|---|
| The identifier exemption reads words of old comments, and an identifier exempts new comment prose | A, S | Fixed: both sides read the line up to its line comment. Boundary: a docstring is not told apart from code |
| An allow-list phrase matches inside a longer word | A, S | Fixed: whole-word match |
| Fenced code blocks in Markdown count as prose | A, S | Fixed. Boundary: indented blocks, bare URLs, `.rst` and `.tex` code |
| A carried word in another letter case is reported | A, S | Fixed |
| Paths that git quotes are out of scope | S | Fixed |
| typos output that is not JSON ends in a traceback with exit 1 | A | Fixed: exit 2 |
| HEAD may not be the merge commit | S | Fixed: the job requires `HEAD^2` |
| The self-test lacks rename, CRLF, final-newline and quoted-path cases | S | Fixed: 27 cases; 6 of them fail on the first version |
| A tag, not a commit, names one checkout action | A, S | Fixed in the new job |
| The job has no read-only permission | A, S | Refuted: the workflow sets `contents: read` at its top |
| typos may exit 2 without output and read as clean | S | Refuted for the pinned version and fixed arguments: the self-test in the same job requires reports from the same call |
| A change can edit its own allow list | S | Boundary: the diff shows the entry |
| The checkout keeps its token on disk while code of the pull request runs | S | Boundary: the token is read-only and the repository is public |
| A removal in an unread file does not offset an addition in a read one | S | Boundary: the added word is new to prose |

## Advisor

The owner chose no further reader. The Advisor read the head after those fixes, confirmed them and the refutations, and
found no new defect in the checker. It asked for this record.

## A minimum version in place of one release (2026-12-25)

Scope: `require_typos` of the checker and the lock of its job. The version line must read `typos-cli X.Y.Z` in ASCII digits and state
1.44.0 or later; the self-test, which the job runs before the check on the same install, calibrates the release. The lock moves to
1.53.0 with the eight hashes of PyPI. The checker has the same bytes in every repository that holds it. Tier T3.

| Finding | Reader | Disposition |
|---|---|---|
| The parser took any program name and digits outside ASCII | A (gemini-4-neon-high) | Fixed; a prerelease tag exits 2 on purpose |
| The check tests the version and leaves the self-test to its caller | O (deepseek-v4.1-flash, high) | Boundary: the job runs `--self-test` in the step before |
| gororoba-open runs the checker of a pinned gororoba-math commit | A, O | Boundary: that pin moves after this change is in gororoba-math |

Both readers reran the self-test under 1.53.0 (27 of 27) and compared the hashes with PyPI. The Advisor read last and confirmed the rows.

## An emoji pass (2026-12-25)

Scope: `new_emoji` of the checker and the `emoji GLOB` lines of its allow list. A change fails when it adds more of an emoji than it
removes, in any file git diffs as text. The checker (sha256 `305cfa2b...0d4d`) has the bytes that gororoba-math merged in its pull
request 451, after two readers, the Advisor and three hosted rounds on the emoji pass.

Checks here: the self-test passes 45 of 45. Replayed over the 44 first-parent commits of `main`, the checker flags two, both imports:
one patch, which the allow list now passes, and the import of two theme packages, whose `README.md` and `PROJECT-COMPLETE.md` keep
their emoji as carried text.
