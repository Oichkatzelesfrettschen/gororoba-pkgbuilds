# Review: allowlist python-cytoolz for the quimb closure

Pull request 39, branch `allowlist-cytoolz`. Local reviewer chosen by the owner: codex (gpt-daybreak-blue, high effort,
read-only) on head `41148b5`. The Advisor reviews last; the hosted Codex round follows.

## Claims and verdicts

1. The planner adds the in-repository closure and refuses a plan with a member off the base allowlist: proved
   (`scripts/build-order.sh`, `scripts/build-plan.sh:45-54`, `scripts/calibrate.sh:128-130`, the workflow's base
   extraction). An exact recipe name wins over a sync package, so python-cytoolz cannot resolve from Arch.
2. Run 47247768295 refused all nine recipes on python-cytoolz: measured (CI log; `python-quimb/.SRCINFO:17`).
3. The added line is sufficient: computed twice, by the reviewer's name scan and by an independent closure trace over
   the `.SRCINFO` files; the closure is the nine recipes plus python-cytoolz, all allowlisted.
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
1.2.0; the comment is corrected in pull request 38, which builds python-cytoolz in its closure.
