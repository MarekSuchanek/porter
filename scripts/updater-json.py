#!/usr/bin/env python3
"""Writes the auto-update feed (latest.json) for a GitHub release from the signed
update packages attached to it, and uploads it to that release.

The release workflow runs this once after all platforms have uploaded, so the
feed can't lose entries to concurrent updates. It works on drafts too:

    scripts/updater-json.py v0.1.0 [--repo OWNER/NAME] [--no-upload]

Needs the GitHub CLI (`gh`), logged in with access to the repository.
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ARCH = {"amd64": "x86_64", "x86_64": "x86_64", "x64": "x86_64", "aarch64": "aarch64", "arm64": "aarch64"}


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def platforms_for(name: str) -> list[str]:
    """Updater platform keys served by an update package, by its file name."""
    arch = next((a for key, a in ARCH.items() if re.search(rf"[_.-]{key}[_.-]", name)), None)
    if name.endswith(".app.tar.gz"):
        archs = ["aarch64", "x86_64"] if "universal" in name else [arch]
        return [key for a in archs if a for key in (f"darwin-{a}", f"darwin-{a}-app")]
    if not arch:
        return []
    if name.endswith(".AppImage"):
        return [f"linux-{arch}", f"linux-{arch}-appimage"]
    if name.endswith(".deb"):
        return [f"linux-{arch}-deb"]
    if name.endswith(".rpm"):
        return [f"linux-{arch}-rpm"]
    if name.endswith(".msi"):
        return [f"windows-{arch}", f"windows-{arch}-msi"]
    if name.endswith("-setup.exe"):
        return [f"windows-{arch}-nsis"]
    return []


def release_notes(version: str) -> str:
    changelog = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
    notes, inside = [], False
    for line in changelog.read_text().splitlines():
        if line.startswith("## "):
            inside = f"[{version}]" in line
        elif inside:
            notes.append(line)
    return "\n".join(notes).strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tag")
    parser.add_argument("--repo", default="MarekSuchanek/porter")
    parser.add_argument("--no-upload", action="store_true", help="only print the feed")
    args = parser.parse_args()

    assets = json.loads(gh("release", "view", args.tag, "--repo", args.repo, "--json", "assets"))["assets"]
    names = {a["name"] for a in assets}
    feed = {
        "version": args.tag.removeprefix("v"),
        "notes": release_notes(args.tag.removeprefix("v")),
        "pub_date": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "platforms": {},
    }
    with tempfile.TemporaryDirectory() as tmp:
        gh("release", "download", args.tag, "--repo", args.repo, "--pattern", "*.sig", "--dir", tmp)
        for sig in sorted(Path(tmp).glob("*.sig")):
            package = sig.name.removesuffix(".sig")
            if package not in names:
                continue
            for platform in platforms_for(package):
                feed["platforms"][platform] = {
                    "signature": sig.read_text().strip(),
                    "url": f"https://github.com/{args.repo}/releases/download/{args.tag}/{package}",
                }
        if not feed["platforms"]:
            print("error: no signed update packages on the release", file=sys.stderr)
            return 1

        text = json.dumps(feed, indent=2) + "\n"
        print(text, end="")
        if not args.no_upload:
            path = Path(tmp) / "latest.json"
            path.write_text(text)
            gh("release", "upload", args.tag, str(path), "--repo", args.repo, "--clobber")
            print(f"uploaded latest.json to {args.tag}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
