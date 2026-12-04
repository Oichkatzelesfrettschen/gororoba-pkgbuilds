# Review: allowlist python-cytoolz for the quimb closure

Pull request 39, branch `allowlist-cytoolz`. Local reviewer chosen by the owner: codex (gpt-daybreak-blue, high effort,
read-only) on head `41148b5`. The Advisor reviews last; the hosted Codex round follows.

## Claims and verdicts

1. The planner adds the in-repository closure and refuses a plan with a member off the base allowlist: proved
   (`scripts/build-order.sh`, `scripts/build-plan.sh:45-54`, `scripts/calibrate.sh:128-130`, the workflow's base
   extraction). An exact recipe name wins over a sync package, so python-cytoolz cannot resolve from Arch.
2. Run 47247768295 refused all nine recipes on python-cytoolz: measured (CI log; `python-quimb/.SRCINFO:17`).
3. The added line is sufficient: measured with the planner itself, `scripts/build-plan.sh` run on pull request 38's head
   with this branch's allowlist (exit 0, ten `build` lines, python-cytoolz fourth) and with `origin/main`'s allowlist as
   the control (`closure member not allowlisted: python-cytoolz`, exit 1). The reviewer's name scan and a separate
   closure trace over the `.SRCINFO` files agree.
4. python-cytoolz fits the hosted tier: falsified as documented (`docs/package-update-ci.md:114` lists it under
   compute host) and mechanically plausible (no CUDA, proprietary source or long build in the recipe).

## Findings and dispositions

| Id | Finding | Disposition |
|---|---|---|
| C1 | The tier table lists python-cytoolz on the compute host | Fixed: a dated note under the table cites D-029 and the closed D-010 gap and names the allowlist as the current hosted list; the 2026-11-24 table keeps its bytes |
| C2 | The body names a `check()` the recipe lacks | Fixed in the body: `build()` and `package()` only; python-quimb's `check()` imports it |
| C3 | The body claims the closure builds | Fixed in the body: the line lets the planner accept the closure; the build is pull request 38's result |
| C4 | Validation lacks exact commands and check results | Fixed in the body: the diff command, the closure trace, the `pacman -Si` reads and each check with its conclusion |
| C5 | "Arch extra has 1.1.0" is uncited | Fixed in the body: `pacman -Si` against the synced databases on 2026-12-04 reads extra 1.1.0-2 |

The line position carries no meaning (whole-line membership, order from `build-order.sh`); the commit message has no
defect.

## Outside this change

`python-cytoolz/PKGBUILD:6` reads "pkgrel 3 replaces the distribution build 1.1.0-2.1" above `pkgrel=1` at version
1.2.0. Commit `1d1253c` on pull request 38's branch corrects it; that pull request builds python-cytoolz in its
closure, and the commit is pushed once this change is on main.

## Advisor (last)

| Id | Finding | Disposition |
|---|---|---|
| A1 | Claim 3 rested on two re-implementations of the planner; run `scripts/build-plan.sh` itself with a control | Fixed: both runs above, in the body's validation |
| A2 | The record named a correction to pull request 38 that did not exist | Fixed: commit `1d1253c` on its branch |
| A3 | The note and the body asserted when Arch extra gained the dependency and when the databases synced | Fixed: each states the date of the read and cites D-029 as precedent |
| A4 | The body cited checks of `41148b5`, not the final head | Fixed: the body cites the checks of the final head |

## Landing

The hosted Codex round on `8561926` reported no findings. The first merge attempt was refused: pull request 35 had
landed on main a moment earlier and added python-dicom2nifti on the line after python-cotengra, so the branch
conflicted. The cleanup that followed the attempt ran without reading the merge state, deleted the branch and closed the
pull request; the branch was restored at `8561926` and the pull request reopened. Main was merged into the branch with
both lines kept in order (`89498f3`); the diff against main is unchanged, and the planner run on the merged allowlist
still plans the ten builds with exit 0. A second hosted round covers the merged head.
