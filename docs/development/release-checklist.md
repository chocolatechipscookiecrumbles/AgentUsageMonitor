# Release Agent Monitor

One public version gets one milestone, one release task and one reviewed
`release/X.Y.Z` PR. Use a patch for fixes, a minor version for new features
and deliberate review for breaking changes. For an urgent fix, start from
current public `main` and use the same gates. If main contains unrelated
unreleased changes, resolve the scope before tagging.

## Prepare and review

- Confirm every promised issue has evidence. Leave unresolved items out of
  the release claim and list known limitations. Run the
  [release-boundary audit](public-update-workflow.md#release-boundary-audit).
- Increase `CFBundleShortVersionString` and integer `CFBundleVersion` in
  `CodexUsageMonitor/Resources/Info.plist`. Add `docs/release-notes/X.Y.Z.md`
  headed `# Agent Monitor X.Y.Z`. Name `AgentUsageMonitor-X.Y.Z.dmg`, supported
  macOS and architectures, install and upgrade steps, user-visible changes,
  recovery, limitations and the Claude credential caveat. Keep that disclosure
  in the README and Data & Privacy too. Use the
  [previous notes](../release-notes/0.1.0.md) as a reference.
- Use `Related to #N` for the release task. Merge after separate self-review,
  green checks and required signed-app acceptance. Verify the resulting
  `main` run. Keep the issue open through download verification.

## Build one candidate

Run these blocks in the same maintainer terminal from a clean checkout
with full Xcode, Swift 6.2+, GitHub CLI and the separately supplied
`CodexUsageMonitor/Resources/Assets.xcassets`. Stop on any failure.
Record the commit and the private asset revision locally. Keep certificate,
Keychain and notarization details out of GitHub.

```sh
set -eu
git fetch origin --tags
test "$(git branch --show-current)" = main
test -z "$(git status --porcelain)"
revision=$(git rev-parse HEAD)
test "$revision" = "$(git rev-parse origin/main)"
python3 scripts/check-release.py
plist=CodexUsageMonitor/Resources/Info.plist
version=$(plutil -extract CFBundleShortVersionString raw "$plist")
build=$(plutil -extract CFBundleVersion raw "$plist")
tag="v$version"
test -z "$(git tag --list "$tag")"
git config --local user.name
git config --local user.email
cd CodexUsageMonitor
swift build
swift test
BUILD_CONFIGURATION=release ./Scripts/build-app.sh
./Scripts/verify-signed-app-resources.sh
cd .build
app=CodexUsageMonitor.app
test "$version" = "$(plutil -extract CFBundleShortVersionString raw "$app/Contents/Info.plist")"
test "$build" = "$(plutil -extract CFBundleVersion raw "$app/Contents/Info.plist")"
codesign --verify --deep --strict "$app"
codesign -dvv "$app" 2>&1 | grep -q '^Authority=Developer ID Application:'
lipo -archs "$app/Contents/MacOS/CodexUsageMonitor"
```

Confirm the architecture matches the notes, the expected Developer ID,
hardened runtime, secure timestamp, icons and build. Stop on ad-hoc signing.
The maintainer runs the following Apple commands interactively with their
configured notary profile. Set `PROFILE` to that profile name first. Never submit from PR automation.

```sh
ditto -c -k --keepParent "$app" "submit-$version-$build.zip"
xcrun notarytool submit "submit-$version-$build.zip" --keychain-profile "$PROFILE" --wait
```

## Package and draft

Continue only after **Accepted**. Staple the same app. Never rebuild the
accepted binary. Record the local SHA-256 outside Git before uploading.

```sh
xcrun stapler staple "$app"
xcrun stapler validate "$app"
spctl -a -vv "$app"
stage=$(mktemp -d)
ditto "$app" "$stage/AgentUsageMonitor.app"
ln -s /Applications "$stage/Applications"
codesign --verify --deep --strict "$stage/AgentUsageMonitor.app"
dmg="AgentUsageMonitor-$version.dmg"
hdiutil create -volname AgentUsageMonitor -srcfolder "$stage" -format UDZO "$dmg"
shasum -a 256 "$dmg" > "$dmg.sha256"
shasum -a 256 -c "$dmg.sha256"
cd ../..
```

Mount the candidate, inspect its contents and check the copied app. Confirm
the release commit, version, tagger identity and publication approval before
creating the tag. Stop if the remote tag exists. Push only the new tag.
[Create a draft](https://cli.github.com/manual/gh_release_create) with both
assets and inspect it before publishing.

```sh
git fetch origin --tags
test -z "$(git status --porcelain)"
test "$revision" = "$(git rev-parse HEAD)"
test "$revision" = "$(git rev-parse origin/main)"
git tag -a "$tag" "$revision" -m "Agent Monitor $version"
git push origin "refs/tags/$tag"
gh release create "$tag" --verify-tag --draft --title "Agent Monitor $version" \
  --notes-file "docs/release-notes/$version.md" \
  "CodexUsageMonitor/.build/$dmg" "CodexUsageMonitor/.build/$dmg.sha256"
```

Review the draft on GitHub. Confirm the tag target, DMG, checksum, notes
and latest-release designation. Publish manually only after approval.
Keep previews marked pre-release and off the stable download link.

## Verify the public download

The read-only `Verify published download` workflow checks the tag against
the bundle version and compares public DMG bytes with GitHub's asset digest
and the checksum attachment. Rerun from the tagged checkout with
`python3 scripts/check-release.py --published "$tag"`. This check runs after
publication. It cannot verify signing, code provenance or first launch.

Download both files independently through the public release page to a fresh
folder. Compare the SHA-256 against the pre-upload record, run
`shasum -a 256 -c "$dmg.sha256"` there and mount the downloaded disk image.
Run `codesign --verify --deep --strict`, `xcrun stapler validate` and
`spctl -a -vv` against the downloaded app. Confirm version and build, copy to
Applications on a test Mac, launch and check the menu, upgrade and fresh
enrollment paths. Record the release URL, tag SHA, build, digest, architecture,
macOS and sanitized outcomes on the release task. Close it and the milestone
only after acceptance.

If verification fails, halt promotion, reopen affected work, warn users and
direct them to the last verified compatible release. Investigate before
shipping a corrected PR, higher version, new build and fresh tag. Never move
a public tag or silently replace an asset. Follow [SECURITY.md](../../SECURITY.md)
privately for security incidents.
