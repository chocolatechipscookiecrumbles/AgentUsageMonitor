# GitHub Development Workflow

GitHub Issues is the work intake for bugs, improvements, and documentation.
Use the bug or feature-request form and sanitize all evidence before posting.
The [product planning board](../product/planning-board.md) remains an index of
plans and acceptance evidence, rather than a second issue queue.

## Intake and readiness

Maintainers keep exactly one readiness label on each open actionable issue.
Type labels `bug`, `enhancement`, and `documentation` are additive and survive
readiness transitions. An assignee and linked branch record ownership; no
separate in-progress label is needed.

| Readiness | Maintainer decision |
| --- | --- |
| `needs-triage` | New report awaiting assessment. Do not mark unseen product reports ready. |
| `needs-info` | Reproduction, evidence, or scope is missing. |
| `ready-for-agent` | Sanitized evidence and agreed scope, owner/seam, acceptance criteria, verification commands, and dependencies are recorded; no unresolved decisions remain. |
| `ready-for-human` | Account, device, design, or other human decisions are needed. |

For declined work, add the existing `wontfix` label and close manually.
Reopened issues require manual reevaluation. Readiness authorizes no automatic
execution; maintainers and the user retain scope and execution decisions.

`Issue intake` runs only when an issue is opened, adding `needs-triage` without
responding, assigning, closing, or removing other labels. It never checks out
code or executes issue text. Its token has only `issues: write`; the Swift check
workflow has only `contents: read`.

Inspect intake and move an assessed issue with the explicit public repository:

```sh
gh issue list --repo chocolatechipscookiecrumbles/AgentUsageMonitor --state open --label needs-triage
gh issue edit NUMBER --repo chocolatechipscookiecrumbles/AgentUsageMonitor --remove-label needs-triage --add-label ready-for-human
```

The example assumes the issue currently has `needs-triage`. For another
transition, remove its current readiness label and add the new one, preserving
type labels. Do not use a bulk readiness change as a substitute for assessment.

## Developer loop

1. Inspect the issue, linked plan, [CONTEXT.md](../../CONTEXT.md), and relevant
   [architecture decisions](../adr/). Agree scope and acceptance before coding;
   reproduce a reported defect before choosing a fix.
2. Start one branch from current public `main` using the
   [public update workflow](public-update-workflow.md). Keep unrelated edits out.
3. Implement the agreed outcome. Add automated application coverage only for a
   reproducible defect: the smallest deterministic regression protecting its fix.
   If infeasible, record the manual regression boundary and why.
4. Run local verification, update the plan and board with observed evidence and
   limitations, and review the exact public patch and commit identity.
5. Supply a filled [PR template](../../.github/pull_request_template.md) and
   compare URL. The user opens every PR manually. Inspect CI and perform all
   required signed-app acceptance before claiming the affected behavior accepted.
6. The user reviews and merges. Link the issue and close it only according to
   actual acceptance; avoid automatic closing language while acceptance remains.

## Local and hosted verification

Install full Xcode and ensure its developer directory is active before running
`swift test`; Command Line Tools alone do not supply the required XCTest setup.
Check the selected toolchain, then run the existing suite:

```sh
xcode-select -p
xcodebuild -version
swift --version
cd CodexUsageMonitor
swift build
swift test
```

`Swift checks` runs on PRs targeting `main`, pushes to `main`, and manual dispatch
on `macos-26`. It reports the toolchain, builds, and tests; PRs also check the diff
against the event's base SHA. Checkout is pinned and does not persist credentials.
A newer run cancels an older run for the same PR or ref.

```sh
gh run list --repo chocolatechipscookiecrumbles/AgentUsageMonitor --workflow swift-checks.yml
```

CI does not replace the required production-Swift `xcodebuild` or signed-app
checks in [AGENTS.md](../../AGENTS.md). A clean checkout intentionally lacks the
artwork catalog, so artwork tests may skip; packaging a signed app needs assets
supplied separately. Compilation cannot prove native layout, permissions,
keyboard/VoiceOver behavior, or Light/Dark interaction. Record those boundaries
and unexercised states in the implementation plan and PR evidence.

## Rollout and rollback

This setup is prepared on a feature branch and awaits its first hosted run. New-issue intake
activates when the workflow reaches the default branch; existing issues need
separate maintainer backfill. Inspect the first real PR's diff/build/test steps,
and one real newly opened issue after merge. Do not create a junk public issue
to test intake. Do not require the new check in branch protection until it has
passed on a real PR; this setup changes no branch rules.

Revert the workflow commit to remove automation. Labels remain inert metadata.
If reverting live setup, remove only the task-added readiness labels from the
specific issues, preserving their other labels. No autonomous implementation,
PR creation, merge, release, or automatic issue closure is part of this workflow.
