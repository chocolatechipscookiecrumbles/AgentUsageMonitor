# Contributing to Agent Monitor

## Start with an issue

[Choose a form](https://github.com/chocolatechipscookiecrumbles/AgentUsageMonitor/issues/new/choose)
for a bug, feature, task or research question. Search existing issues first.
Agree on scope, acceptance and a failure case with the maintainer before coding.
Unsolicited implementation PRs may be closed. A single maintainer reviews changes.

Keep credentials, callback URLs, account details, private paths, prompts, source
data, screenshots with personal information and raw records out of issues and
PRs. Follow [SECURITY.md](SECURITY.md) for private vulnerability reporting.

## Build and check the change

Start a short branch from current public `main`, for example
`fix/42/retain-selection`. Follow the [public update workflow](docs/development/public-update-workflow.md)
for identity, privacy review and secret scanning. Use full Xcode with Swift 6.2+
and [select its developer directory](README.md#build-from-source).

```sh
git diff --check
python3 scripts/check-release.py
cd CodexUsageMonitor
swift build
swift test
```

Add automated coverage only for a reproduced defect. Show the smallest
deterministic regression failing before and passing after, or explain why
a manual check is necessary. Follow [AGENTS.md](AGENTS.md) for production
builds, signed-app checks and documentation. Public clones omit artwork.

## Submit and verify

Use the [PR template](.github/pull_request_template.md) and
[evidence guide](docs/development/evidence-rich-pull-requests.md).
A short answer or “Not applicable” is fine. Keep incomplete changes in Draft.
Use `Closes #42` only if merging to `main` satisfies every criterion.
Otherwise write `Related to #42`, link the PR from the issue and name the
remaining check. Keep sensitive evidence private.

The maintainer opens agent-prepared PRs manually, reviews the latest revision,
merges with a merge commit and checks `main`. See the
[maintainer workflow](docs/development/github-development-workflow.md)
for triage, CI and release verification.
