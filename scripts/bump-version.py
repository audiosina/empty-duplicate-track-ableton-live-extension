#!/usr/bin/env python3
"""Bump the version in both files that carry it.

manifest.json is what reaches the .ablx and package.json is what npm reads, so
they have to move together.

    python3 scripts/bump-version.py patch
    python3 scripts/bump-version.py minor --dry-run
    python3 scripts/bump-version.py --show

Edits the version line in place rather than rewriting the JSON, so formatting
and key order survive untouched.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

FILES = [
    (ROOT / "manifest.json", re.compile(r'("version"\s*:\s*")(\d+)\.(\d+)\.(\d+)(")')),
    (ROOT / "package.json", re.compile(r'("version"\s*:\s*")(\d+)\.(\d+)\.(\d+)(")')),
]
PARTS = {"major": 0, "minor": 1, "patch": 2}


def read_version(path, pattern):
    matches = pattern.findall(path.read_text())
    if len(matches) != 1:
        sys.exit(f"{path.name}: expected one version, found {len(matches)}")
    _, major, minor, patch = matches[0][:4]
    return (int(major), int(minor), int(patch))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    dry_run = "--dry-run" in sys.argv
    show = "--show" in sys.argv

    if not show and (len(args) != 1 or args[0] not in PARTS):
        sys.exit("usage: bump-version.py {major|minor|patch} [--dry-run] | --show")

    versions = {path: read_version(path, pattern) for path, pattern in FILES}

    if show:
        for path, version in versions.items():
            print(f"  {path.name:<16} {'.'.join(map(str, version))}")
        # Disagreement is what the release guard catches, so surface it here too.
        return 0 if len(set(versions.values())) == 1 else 1

    part = args[0]
    distinct = set(versions.values())
    if len(distinct) != 1:
        listing = ", ".join(
            f"{p.name} {'.'.join(map(str, v))}" for p, v in versions.items()
        )
        sys.exit(f"versions already disagree: {listing}")

    current = list(distinct.pop())
    index = PARTS[part]
    current[index] += 1
    # A bigger bump resets what follows it: 1.4.2 minor is 1.5.0, not 1.5.2.
    for i in range(index + 1, 3):
        current[i] = 0
    new = ".".join(map(str, current))
    old = ".".join(map(str, versions[FILES[0][0]]))

    for path, pattern in FILES:
        text = path.read_text()
        updated = pattern.sub(lambda m: f"{m.group(1)}{new}{m.group(5)}", text, count=1)
        if not dry_run:
            path.write_text(updated)
        print(f"  {path.name:<16} {old} -> {new}")

    if dry_run:
        print("\n(dry run, nothing written)")
        return

    print(f"\n{old} -> {new}. Next:")
    print("  make release")
    print(f'  git commit -am "Release {new}"')


if __name__ == "__main__":
    sys.exit(main() or 0)
