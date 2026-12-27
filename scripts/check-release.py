"""Check versioned source metadata, and optionally the public GitHub download."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess


REPO = "chocolatechipscookiecrumbles/AgentUsageMonitor"
PLIST = "CodexUsageMonitor/Resources/Info.plist"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def git(*args):
    return subprocess.check_output(["git", *args]).rstrip(b"\n")


def metadata(data):
    info = plistlib.loads(data)
    version = info["CFBundleShortVersionString"]
    build = info["CFBundleVersion"]
    require(re.fullmatch(r"(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", version),
            "Expected a MAJOR.MINOR.PATCH version")
    require(re.fullmatch(r"[1-9][0-9]*", build), "Expected a positive integer build")
    return tuple(map(int, version.split("."))), int(build)


def download(url):
    return subprocess.check_output([
        "curl", "--fail", "--silent", "--show-error", "--location",
        "--proto", "=https", "--max-time", "120", url,
    ])


def check_public(tag, filename):
    require(git("rev-parse", "HEAD") == git("rev-parse", f"refs/tags/{tag}^{{commit}}"),
            "Check out the published tag before verifying its download")
    release = json.loads(download(f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"))
    require(release["tag_name"] == tag and not release["draft"], "Release is not public")
    assets = {asset["name"]: asset for asset in release["assets"]}
    require(filename in assets, f"Missing {filename}")
    url = f"https://github.com/{REPO}/releases/download/{tag}/{filename}"
    dmg = download(url)
    require(len(dmg) == assets[filename]["size"] > 0, "Unexpected disk image size")
    digest = hashlib.sha256(dmg).hexdigest()
    require(assets[filename]["digest"] == f"sha256:{digest}", "GitHub digest mismatch")
    if tag not in {"v0.0.1", "v0.1.0"}:
        require(download(url + ".sha256").decode().strip() == f"{digest}  {filename}",
                "Published checksum file differs from the download")
    print(f"{digest}  {filename}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published", metavar="TAG", help="also verify public DMG bytes")
    args = parser.parse_args()
    version, build = metadata(Path(PLIST).read_bytes())
    name = ".".join(map(str, version))
    filename = f"AgentUsageMonitor-{name}.dmg"
    notes = Path(f"docs/release-notes/{name}.md").read_text()
    require(notes.startswith(f"# Agent Monitor {name}\n") and filename in notes,
            f"Release notes must name Agent Monitor {name} and {filename}")
    base = os.environ.get("BASE_SHA")
    if base and base != "0" * 40:
        require(re.fullmatch("[0-9a-f]{40}", base), "BASE_SHA must be a full commit SHA")
        previous, number = metadata(git("show", f"{base}:{PLIST}"))
        require(version >= previous and build >= number, "Version or build decreased")
        require(version == previous or build > number, "A new version needs a newer build")
    print(f"Agent Monitor {name} (build {build})")
    if args.published:
        require(args.published == f"v{name}", "Tag and bundle version differ")
        check_public(args.published, filename)


if __name__ == "__main__":
    main()
