# GitHub Development Workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `subagent-driven-development` or `executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give incoming GitHub issues a visible triage queue and each PR a repeatable macOS build/test result.

**Architecture:** GitHub Issues owns work intake and readiness labels; maintainers decide scope and readiness. A read-only Actions job builds and tests PR merge results, while an independent issue-only job labels new reports. Existing plans, domain docs, manual PR creation, release procedures, and signed-app acceptance remain authoritative.

**Tech Stack:** GitHub Issues, GitHub Actions, hosted macOS 26, SwiftPM 6.2, bundled GitHub CLI, Markdown.

## Solo delivery update, 2026-12-26

This section supersedes the original implementation snapshot below.
The [maintainer guide](../../development/github-development-workflow.md) and
[release checklist](../../development/release-checklist.md) describe the current proposal.

- Public `main` and `v0.1.0` both pointed to `2e6ecfc`. The October CI
  branch at `8371d18` was still unmerged. GitHub listed zero workflows,
  zero open PRs and no open milestones. Projects were enabled, but no
  account Project configuration was verified.
- The active main rule blocked deletion and force pushes and required PRs
  with zero approvals. It did not require checks or thread resolution.
  Its allowed methods included merge, squash and rebase. Retain merge
  commits for ancestry. Six old remote branch tips were already ancestors
  of main. No branches were removed.
- The two open bugs retained `needs-triage`. [#1](https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/issues/1)
  identifies the missing XCTest prerequisite addressed in the README.
  [#2](https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/issues/2)
  needs signed-app contrast reproduction on the current version. No UI fix
  or issue transition is included.
- Reuse the October commits. Extend intake with task and time-boxed research
  forms. Use the existing enhancement label for features. Replace the issue
  edit command with an additive labels API call. Run the same read-only
  Swift check on stacked PRs and validate version metadata. Keep signing,
  notarization and publication manual. Verify the public download separately.
- Before rollout, create the missing task, spike, parent and blocked labels.
  The maintainer configures one Project, self-review, rules and release
  settings separately. No automatic PR creation, merge or publication.
- Pending hosted evidence includes the first PR and main runs, real issue
  intake, Project transitions and the next release with a checksum.
  The prior release predates checksum attachments. A matching digest
  cannot establish signature, Gatekeeper, notarization or launch behavior.

### Local verification for this update

- `actionlint .github/workflows/*.yml` passed with actionlint 1.7.12.
  A disposable check parsed the four forms and their privacy fields, checked
  added relative Markdown links and shell syntax, and exercised intake using
  a stub returning both success and failure. No public test issues were created.
- `python3 scripts/check-release.py` passed with the full main SHA in
  `BASE_SHA`. Running the checker against a clean `v0.1.0` checkout with
  `--published v0.1.0` matched the public 2,452,324-byte disk image to GitHub's
  SHA-256 digest. Disposable synthetic inputs rejected a nonnumeric build,
  modified bytes and a mismatched checksum. No Apple or GUI checks ran.
- The initial sandbox blocked SwiftPM manifest and output-map writes.
  With normal Xcode directory access, Swift 6.2.4 `swift build` and
  `swift test` both exited 0 on the December branch. XCTest reported 317 tests,
  zero failures and one skip because the untracked menu artwork was absent.
  `ClaudeOAuthCredential.swift` emitted deprecation warnings for
  `SecKeychainGetUserInteractionAllowed` (113),
  `SecKeychainSetUserInteractionAllowed` (114) and
  `SecKeychainCopyDefault` (138). Charts logged a fixed mark dimension fallback.

## Original October constraints

- The user confirmed “Issue workflow and GitHub Actions”; autonomous implementation is outside this task.
- Start from current public `main`; preserve unrelated local edits. Worktree `.worktrees/github-development-workflow`, branch `chore/github-development-workflow`, base `2e6ecfcbfa258b882652e19ed1e50be504df2a30` (fetched and checked through GitHub on 2026-10-18).
- The user creates every GitHub pull request manually. Publish only this approved issue-workflow and Actions scope to its feature branch after verification, identity review and secret scanning; supply a filled PR draft. Do not create a PR, change branch rules, merge, tag, or publish a release.
- No production Swift, signing, entitlements, assets, app permissions, provider credentials, packaging, notarization, or GUI changes.
- Add automated application tests only for a reproducible defect. This setup runs the existing suite; workflow syntax and disposable CLI checks are verification, not new application tests.
- Keep PR tokens read-only; the issue intake token gets only `issues: write`. Never check out or execute issue text in the intake job; never use `pull_request_target`.
- No new runtime dependencies or autonomous agent service. Retain native macOS visual/interaction acceptance and human scope decisions.

## Starting evidence

- GitHub connector and network-enabled `gh` can read the public repository and issues #1 and #2. Both are open with `bug` only. The sandbox's initial `gh auth status` reported an invalid token; the network-enabled check succeeded without changing credentials.
- Actions is enabled with zero workflows. Existing issue intake offers only a bug form and disables blank issues; non-bug requests have no structured form.
- Existing local, uncommitted October 1/10 plans propose one PR build/test workflow. This isolated plan implements that baseline plus the user's newly requested issue workflow without importing unrelated documentation edits.
- `v0.1.0` is published, its tag resolves to the base above, and its DMG is listed. Artifact installation, signature, Gatekeeper, and notarization were not checked by this task.
- Current runner and checkout documentation list `macos-26` and checkout v7. GitHub's tag API resolves `actions/checkout` v7.0.1 to `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- `Resources/Assets.xcassets` is intentionally absent from a clean checkout; artwork tests explicitly skip. CI cannot prove signed-app packaging or native UI acceptance.

### Task 1: Configure issue intake and deterministic PR checks

**Files:**
- Create `.github/workflows/swift-checks.yml` — read-only diff/build/test check.
- Create `.github/workflows/issue-triage.yml` — label newly opened issues only.
- Create `.github/ISSUE_TEMPLATE/feature_request.yml` — non-bug problem/outcome/acceptance intake.
- Create `docs/development/github-development-workflow.md` — labels, maintainer transitions, exact commands, rollout and rollback.
- Modify `CONTRIBUTING.md` — route contributors to the workflow.
- Modify `AGENTS.md` — short route to the issue workflow; retain every existing instruction.
- Modify `docs/development/public-update-workflow.md` — describe CI and its manual acceptance boundary.
- Modify `docs/product/planning-board.md` — add one development-workflow row with local-versus-hosted acceptance stated.
- Update this plan with actual evidence.

**Interfaces:** Consumes newly opened issues, PRs targeting `main`, pushes to `main`, and manual workflow dispatch. Produces a triage label and one `Swift checks` job. No implementation, PR creation, merge, release, or automatic issue closure.

- [x] Create `.github/workflows/swift-checks.yml` exactly as follows:

```yaml
name: Swift checks

on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: swift-checks-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true

jobs:
  swift-checks:
    name: Swift checks
    runs-on: macos-26
    timeout-minutes: 30
    steps:
      - name: Check out code
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          fetch-depth: 0
          persist-credentials: false
      - name: Check PR diff
        if: github.event_name == 'pull_request'
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
        run: git diff --check "$BASE_SHA" HEAD
      - name: Show toolchain
        run: |
          xcode-select -p
          xcodebuild -version
          swift --version
      - name: Build
        working-directory: CodexUsageMonitor
        run: swift build
      - name: Test
        working-directory: CodexUsageMonitor
        run: swift test
```

- [x] Create `.github/workflows/issue-triage.yml` exactly as follows:

```yaml
name: Issue intake

on:
  issues:
    types: [opened]

permissions:
  issues: write

jobs:
  triage:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Add intake label
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          ISSUE_NUMBER: ${{ github.event.issue.number }}
        run: gh issue edit "$ISSUE_NUMBER" --add-label needs-triage
```

- [x] Add the feature-request form with `enhancement`, required textareas for problem, desired outcome, and acceptance criteria, and the bug form's existing privacy confirmation. Do not request raw logs or credentials.
- [x] Document GitHub Issues as work intake, with the existing product board as an index of plans and evidence. Maintainers use exactly one readiness label on an open actionable issue: `needs-triage`, `needs-info`, `ready-for-agent`, or `ready-for-human`; existing `wontfix` records declined work before closing. `bug`, `enhancement`, and `documentation` remain additive type labels. No separate in-progress state is necessary; an assignee plus linked branch records ownership.
- [x] Document transitions: new issue → `needs-triage`; missing reproduction/scope → `needs-info`; sanitized evidence plus agreed scope, owner/seam, acceptance, verification commands, dependencies and no unresolved decisions → `ready-for-agent`; human account/device/design decisions → `ready-for-human`; declined → `wontfix` and close manually. Readiness authorizes no automatic execution. Reopened issues require manual reevaluation. Intake adds a label only and never responds, assigns, closes, or removes labels.
- [x] Explain the developer loop: inspect issue and linked plan/`CONTEXT.md`/`docs/adr/`; reproduce a defect; use one branch from current public main; add only a defect regression; run local verification; update evidence; user opens the supplied PR draft; inspect CI; manually perform required signed-app acceptance; user reviews and merges; link/close issues according to actual acceptance. Do not pre-label unseen product reports ready.
- [x] Include commands for `gh issue list --state open --label needs-triage`, moving an issue with `gh issue edit NUMBER --remove-label needs-triage --add-label ready-for-human`, and `gh run list --workflow swift-checks.yml` with the explicit public repository. State full Xcode and active developer directory prerequisites for `swift test`, plus `swift build` and `swift test` commands. CI is not a substitute for required production-Swift `xcodebuild` or signed-app checks.
- [x] Add concise links in the existing contributor, agent, public workflow, and board documents. Leave unrelated content intact. The board must say prepared locally / awaiting first hosted run until remote evidence exists.
- [x] Parent agent: create only missing labels `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, preserving existing `wontfix` and type labels. Backfill `needs-triage` on the two observed open issues, preserving `bug`; add `documentation` to #1 because its report requests a documentation correction. Do not comment, close, or assign.
- [x] Verify workflow YAML and GitHub schema with `actionlint` if available; otherwise record the exact alternative syntax/shell check and missing schema validation. Exercise intake's literal shell command against a disposable `gh` stub, including a nonzero exit to prove failure propagation, without creating a public test issue. Validate feature form YAML, required fields and referenced labels, changed Markdown links/anchors, and `git diff --check`.
- [x] Run clean-worktree `swift build` and `swift test` once (parent may run while config is edited, since production code is unchanged). Record command exits, test counts, warnings, skipped artwork checks and any environment limitations. Do not alter application code to force a green setup result.
- [x] Review the full patch for scope, permissions and privacy; use an independent reviewer. Update evidence in this plan and the board. Stage explicit paths only. If committing, set approved handle/noreply author and committer locally without changing repository configuration. Publish only the reviewed feature branch after the public-update checks.
- [x] Parent agent: prepare a filled draft from `.github/pull_request_template.md`, kept outside the tracked branch, with compare URL `https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/compare/main...chore/github-development-workflow?expand=1`. Publish only the scoped feature branch after the public-update checks; verify its remote tip and leave hosted workflow acceptance pending. Never create the PR.

## Rollout and remaining acceptance

- New intake automation activates when its workflow reaches the default branch; existing issues are backfilled separately.
- The first real PR must show successful diff/build/test steps. Inspect one real newly opened issue after merge to verify intake; do not create a junk public issue for testing.
- Do not require a new status check in branch protection until it has passed on a real PR. Branch protection is unchanged in this task.
- Roll back the workflow commit to remove automation. Live labels remain inert metadata; remove only the task-added readiness labels from specific issues if reverting live setup, preserving their other labels.

## Verification evidence

Local implementation evidence (2026-10-18):

- Both workflow files match the approved YAML blocks byte for byte. Ruby `YAML.load_file` parsed both workflows and the feature form successfully (exit 0).
- `actionlint .github/workflows/swift-checks.yml .github/workflows/issue-triage.yml` exited 0 without diagnostics. The parent supplied this verified temporary official binary; no repository dependency was added. `shellcheck` is unavailable, so actionlint's optional ShellCheck analysis was not performed.
- Disposable Python assertions verified the `enhancement` form label, all three required textareas, and exact reuse of the bug form's privacy confirmation. Referenced readiness/type labels are documented; live existence is parent-owned evidence.
- The intake command extracted from YAML passed `bash -n`. Under `bash --noprofile --norc -e -o pipefail`, a disposable `gh` stub observed exactly `issue edit 42 --add-label needs-triage`; success exited 0 and an injected failure exited 23 unchanged. No public test issue or network mutation was used.
- A disposable Python link checker resolved all 11 added/new relative Markdown links; none added an anchor. `git diff --check` exited 0. Existing instruction and documentation content was preserved with small additive routes.
- Clean-worktree `swift build` and `swift test` both exited 0 with full Xcode selected, Apple Swift 6.2.4. XCTest reported 317 tests, one skipped, zero failures. `MenuBarProviderGlyphTests.testMenuBarGlyphsAreNotFullyOpaque` skipped because `CodexMenuBar.imageset` is absent from the untracked asset catalog.
- Pre-existing build warnings: `ClaudeOAuthCredential.swift:113:73` (`SecKeychainGetUserInteractionAllowed`), `114:42` (`SecKeychainSetUserInteractionAllowed`), and `138:30` (`SecKeychainCopyDefault`) are deprecated since macOS 10.10. The test run also emitted: “Charts: Falling back to a fixed dimension size for a mark. Consider adding unit to the data or specifying an exact dimension size.” No compiler errors occurred.
- Live setup and independent readback succeeded: four readiness labels created; existing type and `wontfix` labels preserved. Open #1 has `bug`, `documentation`, `needs-triage`; open #2 has `bug`, `needs-triage`. No comments, assignments or issue closures were made.
- Independent task and whole-branch review passed both spec compliance and quality/security, with no Critical or Important findings. Reviewer independently checked the nine-file staged scope and whitespace; build/test and live GitHub evidence were supplied rather than rerun by the reviewer.
- No Swift, assets, signing, app configuration, or production tests were edited. The filled manual PR draft is retained outside the tracked branch.
- Publication: `fe5cf26` was committed with the approved handle/noreply author and committer. Fresh `git fetch origin --prune`, range identity review, `git diff --check origin/main..HEAD`, and Gitleaks 8.30.1 (`gitleaks git . --log-opts='origin/main..HEAD' --redact=100`) exited 0; the scan found no leaks. The scoped branch push exited 0, and `git ls-remote origin refs/heads/chore/github-development-workflow` returned the expected `fe5cf26cd03c4b158a523c81c3d4b658aeeb3b8e`. This evidence-only follow-up records that successful initial publication; final tip checks are also recorded in the manual PR draft.
- Published to feature branch / awaiting user-created PR and first hosted run. No GitHub PR was created, and no hosted run, real new-issue intake acceptance, signed-app acceptance, or branch-protection change is claimed.
