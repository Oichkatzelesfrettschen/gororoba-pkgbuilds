# Review record: agents land pull requests with a merge commit

Pull request 36 in gororoba-pkgbuilds. The Advisor's first call read head `4216518e3`; its closing call read `cc91cd0b6`.

## Change

`AGENTS.md` ("Landing") names the agent session as the party that merges, with a merge commit, once CI is green and
the hosted Codex round is answered. Squash and rebase merges stay unused. The owner ruled so on 2026-12-03.

The pull request also adds `.coderabbit.yaml`, a copy of the gororoba-quantum file with the section name changed to
"Landing". It turns off every automatic CodeRabbit review, summary, status and chat reply, following the owner's
standing rule that CodeRabbit runs only on request; CodeRabbit had posted automatic summaries on earlier pull requests
here.

In the commands below, `OWNER` stands for the repository owner.

## Reviewers

- Local reviewers and red-teamers: none, by the owner's selection for this pull request.
- Advisor, last: no finding on the wording. It asked for two premise checks before the hosted round:
  - The hosted Codex reviewer answers in this repository. Measured: chatgpt-codex-connector answered pull request 34 with a review-summary comment after an
    `@Codex review` comment (`gh api repos/OWNER/gororoba-pkgbuilds/issues/34/comments`).
  - The repository allows merge commits: `gh api repos/OWNER/gororoba-pkgbuilds --jq .allow_merge_commit`
    reads `true` (2026-12-03).

## Verdict

- Advisor, closing call on `cc91cd0b6`: the `.coderabbit.yaml` copy and the evidence above hold, and CI is green on
  that head.
- Residual risk: CodeRabbit posted one automatic comment on this pull request before the configuration commit. The
  pull requests that added the same file in their first commit received none, which suggests CodeRabbit reads the
  configuration from the pull request's branch; the file governs every later pull request once merged.
- The pull request goes to the hosted Codex round with this record as its final commit.
