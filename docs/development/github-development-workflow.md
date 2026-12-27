# Solo maintainer workflow

Use [Issues](https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/issues)
for deliverables, one Project for ordering and status, and the
[planning board](../product/planning-board.md) for links to plans and acceptance
evidence. Keep PRs in the [review queue](https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/pulls).
Until the Project exists, work directly from open issues and record the next
action on each. Avoid copying the full historical board into Issues.

## Set up once

1. Keep `bug` and `enhancement` (feature). Add `task`, `spike`, `parent` and
   `blocked` before merging the forms. Choose one type per issue. Keep
   `documentation` as an extra label. Blank issues stay disabled.
2. Reuse an existing account Project if available. Otherwise create one
   private Project linked to this public repository. Issue titles, bodies
   and comments remain public. Use built-in Assignees, Labels and Milestone.
3. Add the Status values below and a Priority field. P0 interrupts current
   work, P1 comes next, P2 is normal and P3 is optional. Use a version
   milestone only for committed release scope. Leave speculative work unscheduled.
4. [Auto-add](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/adding-items-automatically)
   `is:issue is:open` from this repository. Backfill existing open issues once.
   Set added and reopened items to Triage. Disable automatic issue closure
   on card movement and automatic Done for all closure reasons.
5. Save three views. Use `is:issue is:open status:Triage` for intake,
   `is:issue is:open -label:parent -status:Triage` for a board grouped by
   Status and ordered by priority, and `is:issue is:open status:Verify` for
   outstanding acceptance grouped by milestone. Review `no:status`, blockers
   and Verify weekly.

## Work one issue at a time

| Status | Decision |
| --- | --- |
| Triage | Check privacy, duplicates, impact and reproduction. Add `needs-info` when evidence is missing. Close duplicates or declined work as **not planned**, link the reason and archive the card. |
| Backlog | Assign type and priority. Split large outcomes into sub-issues and mark the umbrella `parent`. |
| Ready | Record scope, owner, observable acceptance, a failure case, dependencies and verification. |
| In progress | Assign yourself, start from current public `main` and link one short branch. On a blocker add `blocked` and record the dependency and next action. |
| Review | Open the PR manually. Review the current revision and return blockers to In progress. |
| Verify | Keep the issue open for signed-app, integrated or downloaded-artifact checks. Record owner, revision, environment and result. Reopen implementation on failure. |
| Done | Close as completed only after acceptance. Skip Verify when merge finishes the work. Verify the combined outcome before closing a parent. |

`Issue intake` adds `needs-triage` only on opening an issue. It has only
`issues: write`, uses the issue number and never checks out source.
Remove that flag at triage. On reopen clear any obsolete routing flags and
repeat assessment. Use `ready-for-human` or `ready-for-agent` only to indicate
who can take the next step. Keep at most one routing flag, including
`needs-info` and `needs-triage`. None authorizes execution. For a spike, stop
at the time limit, record evidence, tradeoffs, decision and follow-ups on the
issue. A decision without code needs no empty PR.

## Review and merge

Use [CONTRIBUTING.md](../../CONTRIBUTING.md) for local commands and
[the publication gate](public-update-workflow.md) before every push.
The maintainer receives a filled draft and compare URL for each agent-prepared
branch. Keep the PR in Draft while required evidence is missing.

- Read the issue again in a separate pass. Inspect all commits and the complete
  diff against the actual base. Record the reviewed SHA, criteria, failure
  case, blockers, unverified states and rollback in the PR. Repeat after edits.
- Confirm the base is current, `Swift checks` passed on this revision and
  conversations are resolved. Use zero peer approvals while solo. Add one
  independent review once a second active maintainer can review.
- Use a **merge commit** to preserve the ancestry used by the
  [stack and cleanup checks](evidence-rich-pull-requests.md#keep-stacked-pull-request-bases-moving-in-the-same-direction).
  Prefer one PR to `main`. Retarget any remaining children after a parent
  merges and rerun checks. Keep automatic branch deletion off.
- Check the merged `main` run and issue closure. For regressions, reopen the
  issue and submit a focused fix or revert PR. Keep a release task in Verify
  through [public download acceptance](release-checklist.md).

## Activate checks in order

1. Inspect the first PR run. `Swift checks` uses read-only access on all PRs,
   pushes to `main` and manual dispatch. The PR checks whitespace against its
   actual base. macOS 26 checks version metadata, builds and runs existing
   XCTest coverage. Check the selected Xcode, warnings and artwork skips.
   Require local `xcodebuild` and signed-app evidence where [AGENTS.md](../../AGENTS.md)
   calls for them. CI cannot establish native behavior.
2. After a successful PR run, edit the existing
   [main rule](https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/rules/20110024).
   Keep PRs, zero approvals, force-push and deletion protection. Require
   conversation resolution and the observed `Swift checks` from GitHub Actions
   with an up-to-date branch. Select merge commits only in both the rule and
   repository merge settings. Leave routine bypass empty. Review
   [ruleset options](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).
3. Verify a failing check blocks merge and a green revision is eligible.
   After merge, inspect the next genuine issue for its type, intake flag
   and one Project card. Check reopening and completion separately.
4. Keep release verification outside branch requirements. Consider
   [immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)
   for future versions after rehearsing the draft process. Keep signing
   credentials off Actions. Review pinned checkout revisions monthly.

For a broken workflow, correct it in a PR. Before renaming or retiring a required
check, update its ruleset entry in a coordinated change. Preserve other branch
protections. Disable intake independently if needed and triage manually.
